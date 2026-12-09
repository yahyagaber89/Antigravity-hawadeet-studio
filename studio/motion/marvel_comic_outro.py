"""Marvel-Style Business Comic Outro Engine for Hawadeet Business (v2 — "The Detective's Evidence Board & Case Dossier Desk").

Implements a 100% NEW creative comic-book outro concept (12.0s @ 30fps) that belongs to the
exact same graphic-novel universe & brand palette as the Intro (Antique Vellum Parchment #EFEBE0,
Burnished Gold #C49D4E, Deep Forest Emerald #134E35, Comic India Ink #0E1411, and `PTBLDHAD.TTF`),
without repeating the intro's comic pages or page-flipping mechanic:

- ACT 1 (0.0s - 3.8s): "The Detective's Corporate Evidence Board & Golden Thread"
  * A 2.5D virtual camera tracks across a hand-inked comic corkboard pinned with 4 brand-new
    investigative comic polaroids (fallen CEO in rain, midnight café USB whistleblower, shattered
    unicorn trophy, and glowing bank vault) and hand-lettered vellum clue cards.
  * A glowing Burnished Gold & Emerald Investigation Thread draws itself live from brass pin to
    brass pin as the camera follows the trail of clues.

- ACT 2 (3.8s - 6.2s): "The Investigator's Night Desk & Physical Case-Closed Stamp Impact"
  * Cross-wipes down onto the Investigator's emerald leather & mahogany desk lit by a green banker's
    lamp next to a steaming coffee mug and brass magnifying glass.
  * A heavy, distressed Graphic-Novel Rubber Stamp slams onto the angled Antique Vellum Case Dossier
    cover with physical camera shake and ink splatter:
    `"تم إغلاق هذا الملف // القضية الجاية أخطر!"`

- ACT 3 (6.2s - 12.0s): "The Open Vellum Detective Spread End Screen (Comic-on-Paper)"
  * Pulls up to a top-down 2-page Antique Vellum Parchment spread framed at the corners by hand-inked
    comic tools (magnifying glass, brass compass, fountain pen, steaming coffee — zero golden frame).
  * Right Page: Official `حواديت BUSINESS` logo printed directly onto the vellum paper (70% scale,
    zero circle, zero drop shadow) + printed comic ribbon (`"اشترك في القناة // انضم لفريق التحقيقات"`).
  * Left Page: Pinned 16:9 Next-Case Evidence Frame (`620x350`) engineered for YouTube's End-Screen
    video card (`"الملف القادم // افتح القضية السرية!"`).
"""

from __future__ import annotations

import math
import os
import shutil
import subprocess
import sys
import wave
from pathlib import Path
from typing import List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from studio.motion.easing import ease_in_out_cubic, ease_out_back, ease_out_cubic
from studio.motion.motion_renderer import FFMPEG
from studio.motion.marvel_comic_intro import (
    BGR_EMERALD_DARK,
    BGR_EMERALD_PRI,
    BGR_GOLD_PRIMARY,
    BGR_INK_BLACK,
    BGR_VELLUM_LIGHT,
    RGB_EMERALD_BRIGHT,
    RGB_EMERALD_DARK,
    RGB_EMERALD_PRI,
    RGB_GOLD_BRIGHT,
    RGB_GOLD_DEEP,
    RGB_GOLD_PRIMARY,
    RGB_INK_BLACK,
    RGB_VELLUM_LIGHT,
    build_hand_inked_comic_strip_rgba,
    composite_floating_3d_strip,
    draw_comic_hand_lettered_text,
    generate_halftone_overlay,
    get_comic_arabic_font,
    harmonize_comic_to_brand_palette,
    pan_and_zoom_panel,
    safe_ar,
)


def letter_rotated_vellum_note(
    canvas_rgba: Image.Image,
    lines_ar: List[str],
    center_xy: Tuple[int, int],
    font_size: int,
    angle_deg: float,
    max_width: int = 335,
    text_rgb: Tuple[int, int, int] = RGB_EMERALD_PRI,
    shadow_rgb: Tuple[int, int, int] = RGB_GOLD_DEEP,
) -> None:
    """Letter multi-line Arabic comic notes directly onto an angled vellum card/tag on the corkboard."""
    patch_w, patch_h = 540, 290
    patch = Image.new("RGBA", (patch_w, patch_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(patch)

    shaped_lines = [safe_ar(ln) for ln in lines_ar]
    sz = font_size
    while sz > 14:
        font = get_comic_arabic_font(sz)
        bboxes = [draw.textbbox((0, 0), sl, font=font) for sl in shaped_lines]
        max_lw = max((bb[2] - bb[0]) for bb in bboxes)
        if max_lw <= max_width:
            break
        sz -= 1

    font = get_comic_arabic_font(sz)
    bboxes = [draw.textbbox((0, 0), sl, font=font) for sl in shaped_lines]
    heights = [bb[3] - bb[1] for bb in bboxes]
    line_gap = 8
    total_h = sum(heights) + max(0, len(lines_ar) - 1) * line_gap

    curr_y = patch_h // 2 - total_h // 2
    for ln, lh in zip(lines_ar, heights):
        line_cy = curr_y + lh // 2
        draw_comic_hand_lettered_text(
            patch,
            ln,
            center_xy=(patch_w // 2, line_cy),
            font_size=sz,
            fill_top_rgb=text_rgb,
            fill_bot_rgb=RGB_INK_BLACK,
            stroke_rgb=RGB_VELLUM_LIGHT,
            shadow_rgb=shadow_rgb,
            stroke_width=1,
            shadow_offset=(2, 2),
            shear_x=-0.04,
        )
        curr_y += lh + line_gap

    if abs(angle_deg) > 0.1:
        patch = patch.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)

    cx, cy = center_xy
    canvas_rgba.alpha_composite(patch, (cx - patch.width // 2, cy - patch.height // 2))


def shrink_tabletop_usb_stick(bgr: np.ndarray) -> np.ndarray:
    """Ensure the USB flash drive on the café table in the bottom-left polaroid (`x=624..695, y=804..848`)
    is realistically small (thumb-sized) compared to the informant's hand."""
    out = bgr.copy()
    # 1. Cleanly paint over the lower-left oversized body & connector of the USB stick (`x=622..678, y=806..848`)
    # using the smooth warm café tabletop gradient while preserving the informant's fingertips (`x>=665, y<=816`)
    for y in range(806, 849):
        c_left = out[y, 608].astype(np.float32)
        c_right = out[y, 704].astype(np.float32)
        for x in range(620, 686):
            # Keep the man's thumb & index finger intact at top-right (`x >= 662` and `y <= 816`)
            if not (x >= 662 and y <= 816):
                u = (x - 608) / 96.0
                out[y, x] = np.clip(c_left * (1.0 - u) + c_right * u, 0, 255).astype(np.uint8)

    # 2. Redraw a crisp, tiny thumb-sized comic USB stick right under the informant's fingertips (`x=652..676, y=807..825`)
    usb_body = np.array([[657, 816], [671, 807], [677, 813], [663, 822]], dtype=np.int32)
    usb_tip = np.array([[650, 820], [657, 816], [662, 821], [655, 825]], dtype=np.int32)
    # Cast shadow on table
    cv2.fillPoly(out, [usb_body + np.array([2, 3])], BGR_INK_BLACK, cv2.LINE_AA)
    cv2.fillPoly(out, [usb_tip + np.array([2, 3])], BGR_INK_BLACK, cv2.LINE_AA)
    # Dark emerald-slate USB casing + comic ink outline
    cv2.fillPoly(out, [usb_body], (68, 86, 76), cv2.LINE_AA)
    cv2.polylines(out, [usb_body], True, BGR_INK_BLACK, 2, cv2.LINE_AA)
    # Metallic gold USB connector tip + comic ink outline
    cv2.fillPoly(out, [usb_tip], (155, 185, 198), cv2.LINE_AA)
    cv2.polylines(out, [usb_tip], True, BGR_INK_BLACK, 2, cv2.LINE_AA)
    return out


def prepare_evidence_board_plate(raw_bgr: np.ndarray) -> np.ndarray:
    """Letter Arabic detective notes onto the blank vellum cards & tags of `outro_plate_1_evidence_board`."""
    harmonized = shrink_tabletop_usb_stick(harmonize_comic_to_brand_palette(raw_bgr))
    pil_img = Image.fromarray(cv2.cvtColor(harmonized, cv2.COLOR_BGR2RGB)).convert("RGBA")

    # 1. Top-Center Vellum Note Card (`cx=805, cy=230`, tilted +4.5 deg CCW)
    letter_rotated_vellum_note(
        pil_img,
        [
            "كل رقم في السوق وراه حدوتة",
            "بتحكي أسرار نجاح",
            "و سقوط امبراطوريات",
        ],
        center_xy=(805, 228),
        font_size=30,
        angle_deg=4.5,
        max_width=325,
        text_rgb=RGB_EMERALD_PRI,
    )

    # 2. Bottom-Center Vellum Note Card (`cx=1215, cy=765`, tilted +4.8 deg CCW)
    letter_rotated_vellum_note(
        pil_img,
        ["الحكاية دي خلصت..", "بس الدفاتر لسه مفتوحة!"],
        center_xy=(1215, 768),
        font_size=32,
        angle_deg=4.8,
        max_width=325,
        text_rgb=RGB_EMERALD_PRI,
    )

    # 3. Bottom-Left Vertical Hanging Tag (`cx=192, cy=785`, tilted -6.0 deg)
    letter_rotated_vellum_note(
        pil_img,
        ["دليل سري", "رقم ٠١"],
        center_xy=(192, 785),
        font_size=26,
        angle_deg=-6.0,
        max_width=165,
        text_rgb=RGB_INK_BLACK,
    )

    # 4. Top-Right Vertical Hanging Tag (`cx=1735, cy=265`, tilted +4.5 deg)
    letter_rotated_vellum_note(
        pil_img,
        ["ملف الحدوتة", "الجديدة"],
        center_xy=(1735, 265),
        font_size=26,
        angle_deg=4.5,
        max_width=165,
        text_rgb=RGB_INK_BLACK,
    )

    return cv2.cvtColor(np.array(pil_img.convert("RGB")), cv2.COLOR_RGB2BGR)


def build_distressed_comic_stamp_rgba(
    line1_ar: str,
    line2_ar: str,
    halftone_grid: np.ndarray,
) -> Image.Image:
    """Create a heavy, distressed Graphic-Novel Rubber Ink Stamp (`تم إغلاق هذا الملف // القضية الجاية أخطر!`)
    in Deep Forest Emerald (#134E35), Burnished Gold (#C49D4E), and Comic India Ink (#0E1411)."""
    sw, sh = 640, 230
    stamp = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(stamp)

    # Heavy double-line rubber stamp border
    draw.rounded_rectangle([12, 12, sw - 13, sh - 13], radius=14, fill=(*RGB_VELLUM_LIGHT, 215), outline=(*RGB_EMERALD_PRI, 255), width=9)
    draw.rounded_rectangle([26, 26, sw - 27, sh - 27], radius=8, outline=(*RGB_INK_BLACK, 255), width=4)

    # Divider line between top and bottom stamp clauses
    draw.line([(48, sh // 2), (sw - 48, sh // 2)], fill=(*RGB_GOLD_DEEP, 240), width=4)

    # Top line: "تم إغلاق هذا الملف"
    draw_comic_hand_lettered_text(
        stamp,
        line1_ar,
        center_xy=(sw // 2, sh // 2 - 44),
        font_size=44,
        fill_top_rgb=RGB_EMERALD_PRI,
        fill_bot_rgb=RGB_INK_BLACK,
        stroke_rgb=RGB_VELLUM_LIGHT,
        shadow_rgb=RGB_GOLD_PRIMARY,
        stroke_width=2,
        shadow_offset=(2, 2),
        shear_x=-0.04,
    )

    # Bottom line: "القضية الجاية أخطر!"
    draw_comic_hand_lettered_text(
        stamp,
        line2_ar,
        center_xy=(sw // 2, sh // 2 + 46),
        font_size=40,
        fill_top_rgb=RGB_GOLD_DEEP,
        fill_bot_rgb=RGB_INK_BLACK,
        stroke_rgb=RGB_VELLUM_LIGHT,
        shadow_rgb=RGB_EMERALD_DARK,
        stroke_width=2,
        shadow_offset=(2, 2),
        shear_x=-0.04,
    )

    # Apply realistic vintage rubber-stamp ink grunging / halftone grain to alpha channel
    arr = np.array(stamp)
    rng = np.random.default_rng(77)
    grunge = rng.uniform(0.72, 1.08, size=(sh, sw)).astype(np.float32)
    ht_sub = halftone_grid[:sh, :sw]
    alpha_mod = np.clip(grunge * (0.85 + 0.15 * ht_sub), 0.55, 1.0)
    arr[:, :, 3] = (arr[:, :, 3].astype(np.float32) * alpha_mod).astype(np.uint8)

    return Image.fromarray(arr, mode="RGBA")


def draw_live_golden_thread(
    board_bgr: np.ndarray,
    waypoints: List[Tuple[int, int]],
    progress: float,
) -> Tuple[np.ndarray, Tuple[float, float]]:
    """Draw a glowing Burnished Gold & Emerald Investigation Thread connecting the brass pins on the
    evidence board, returning `(annotated_bgr, current_thread_tip_xy)`."""
    out = board_bgr.copy()
    p = float(np.clip(progress, 0.0, 1.0))
    n_segs = len(waypoints) - 1
    if n_segs <= 0 or p <= 0.001:
        return out, waypoints[0]

    total_p = p * n_segs
    full_segs = int(total_p)
    seg_rem = total_p - full_segs

    tip_x, tip_y = float(waypoints[0][0]), float(waypoints[0][1])

    # Draw completed segments
    for i in range(min(full_segs, n_segs)):
        p0 = waypoints[i]
        p1 = waypoints[i + 1]
        # Dark comic ink shadow under the string
        cv2.line(out, (p0[0] + 4, p0[1] + 6), (p1[0] + 4, p1[1] + 6), BGR_INK_BLACK, 8, cv2.LINE_AA)
        # Deep Emerald outer cord
        cv2.line(out, p0, p1, BGR_EMERALD_PRI, 7, cv2.LINE_AA)
        # Burnished Gold inner thread
        cv2.line(out, p0, p1, BGR_GOLD_PRIMARY, 4, cv2.LINE_AA)
        tip_x, tip_y = float(p1[0]), float(p1[1])

    # Draw active growing segment
    if full_segs < n_segs and seg_rem > 0.001:
        p0 = waypoints[full_segs]
        p1 = waypoints[full_segs + 1]
        cx = int(p0[0] + (p1[0] - p0[0]) * seg_rem)
        cy = int(p0[1] + (p1[1] - p0[1]) * seg_rem)
        cv2.line(out, (p0[0] + 4, p0[1] + 6), (cx + 4, cy + 6), BGR_INK_BLACK, 8, cv2.LINE_AA)
        cv2.line(out, p0, (cx, cy), BGR_EMERALD_PRI, 7, cv2.LINE_AA)
        cv2.line(out, p0, (cx, cy), BGR_GOLD_PRIMARY, 4, cv2.LINE_AA)
        tip_x, tip_y = float(cx), float(cy)

    # Highlight each reached brass pin with a comic ink & gold ring
    for i in range(min(full_segs + 1, len(waypoints))):
        px, py = waypoints[i]
        cv2.circle(out, (px, py), 16, BGR_INK_BLACK, -1, cv2.LINE_AA)
        cv2.circle(out, (px, py), 12, BGR_GOLD_PRIMARY, -1, cv2.LINE_AA)
        cv2.circle(out, (px, py), 6, BGR_EMERALD_PRI, -1, cv2.LINE_AA)

    return out, (tip_x, tip_y)


class MarvelDetectiveOutroEngine:
    """Orchestrates the 12.0s 'Detective Evidence Board & Case Dossier Desk' Comic Outro."""

    def __init__(self, plate1_path: Path, plate2_path: Path, plate3_path: Path):
        self.w = 1920
        self.h = 1080
        self.fps = 30
        self.duration = 12.0
        self.total_frames = int(self.duration * self.fps)

        self.halftone = generate_halftone_overlay(self.w, self.h, dot_spacing=10)

        full_logo_path = Path("media/branding/Final Logo.png")
        vellum_pil = Image.open(full_logo_path).convert("RGB").resize((self.w, self.h), Image.Resampling.LANCZOS)
        self.vellum_full_rgb = np.array(vellum_pil)
        self.vellum_tex_rgb = self.vellum_full_rgb[:300, :500, :].copy()

        logo_crop_path = Path("media/branding/logo_tight_crop.png")
        self.logo_rgba = Image.open(logo_crop_path).convert("RGBA")

        # Load & prepare the 3 brand-new custom comic plates
        raw_p1 = cv2.resize(cv2.imread(str(plate1_path)), (self.w, self.h), interpolation=cv2.INTER_LANCZOS4)
        raw_p2 = cv2.resize(cv2.imread(str(plate2_path)), (self.w, self.h), interpolation=cv2.INTER_LANCZOS4)
        raw_p3 = cv2.resize(cv2.imread(str(plate3_path)), (self.w, self.h), interpolation=cv2.INTER_LANCZOS4)

        self.board_bgr = prepare_evidence_board_plate(raw_p1)
        self.desk_bgr = harmonize_comic_to_brand_palette(raw_p2)
        self.endscreen_desk_bgr = harmonize_comic_to_brand_palette(raw_p3)

        # Save canonical copies in media/branding/comics/
        comics_dir = Path("media/branding/comics")
        comics_dir.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(comics_dir / "outro_plate_1_evidence_board.jpg"), self.board_bgr, [cv2.IMWRITE_JPEG_QUALITY, 95])
        cv2.imwrite(str(comics_dir / "outro_plate_2_detective_desk_dossier.jpg"), self.desk_bgr, [cv2.IMWRITE_JPEG_QUALITY, 95])
        cv2.imwrite(str(comics_dir / "outro_plate_3_comic_endscreen_desk.jpg"), self.endscreen_desk_bgr, [cv2.IMWRITE_JPEG_QUALITY, 95])

        # Brass pin coordinates on Plate 1 (Evidence Corkboard)
        self.pin_waypoints: List[Tuple[int, int]] = [
            (312, 68),    # Pin 1: Fallen CEO polaroid
            (738, 446),   # Pin 2: Midnight cafe USB whistleblower polaroid
            (1356, 70),   # Pin 3: Shattered unicorn trophy polaroid
            (1214, 628),  # Pin 4: Bottom vellum clue note
            (1662, 486),  # Pin 5: Bank vault polaroid
        ]

        # Prepare Act 2 Dossier Stamp (`تم اغلاق هذا الملف // في انتظار حدوتة جديدة`)
        self.dossier_stamp_rgba = build_distressed_comic_stamp_rgba(
            "تم اغلاق هذا الملف",
            "في انتظار حدوتة جديدة",
            halftone_grid=self.halftone,
        )

        # Prepare Act 3 End-Screen Printed Logo (70% proportion, printed flat on comic vellum paper)
        self._prepare_endscreen_elements()

    def _prepare_endscreen_elements(self) -> None:
        """Prepare the 70%-scale printed comic-on-paper logo and comic dossier labels for Act 3."""
        target_lw = 540
        target_lh = int(self.logo_rgba.height * (target_lw / float(self.logo_rgba.width)))
        raw_logo_rgba = self.logo_rgba.resize((target_lw, target_lh), Image.Resampling.LANCZOS)

        logo_arr = np.array(raw_logo_rgba)
        logo_rgb_f = logo_arr[:, :, :3].astype(np.float32)
        logo_alpha = logo_arr[:, :, 3]

        ht_logo = self.halftone[:target_lh, :target_lw]
        paper_crop = cv2.resize(self.vellum_tex_rgb, (target_lw, target_lh), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255.0

        ink_mod = (0.88 + 0.12 * ht_logo[:, :, None]) * (0.92 + 0.08 * paper_crop)
        printed_rgb = np.clip(logo_rgb_f * ink_mod, 0, 255).astype(np.uint8)

        logo_edges = cv2.Canny(logo_alpha, 60, 160)
        logo_edges_dil = cv2.dilate(logo_edges, np.ones((2, 2), np.uint8), iterations=1) > 0
        printed_rgb[logo_edges_dil] = RGB_INK_BLACK

        printed_rgba = np.dstack([printed_rgb, logo_alpha])
        self.printed_logo_rgba = Image.fromarray(printed_rgba, mode="RGBA")

        sketch_rgba = np.zeros_like(logo_arr)
        sketch_rgba[:, :, 0] = RGB_INK_BLACK[0]
        sketch_rgba[:, :, 1] = RGB_EMERALD_PRI[1]
        sketch_rgba[:, :, 2] = RGB_INK_BLACK[2]
        sketch_alpha = np.clip(
            logo_edges_dil.astype(np.float32) * 255.0 + (logo_alpha.astype(np.float32) * ht_logo * 0.55),
            0, 255,
        ).astype(np.uint8)
        sketch_rgba[:, :, 3] = sketch_alpha
        self.sketch_logo_rgba = Image.fromarray(sketch_rgba, mode="RGBA")

        # Hand-inked comic strips for the Detective Desk End Screen
        self.next_case_strip = build_hand_inked_comic_strip_rgba(
            "تابع أيضاً",
            strip_w=380, strip_h=86, style="emerald",
            vellum_tex_rgb=self.vellum_tex_rgb, halftone_grid=self.halftone,
        )
        self.subscribe_strip = build_hand_inked_comic_strip_rgba(
            "اشترك في القناة عشان تتابع حواديت أكتر",
            strip_w=640, strip_h=88, style="vellum",
            vellum_tex_rgb=self.vellum_tex_rgb, halftone_grid=self.halftone,
        )
        self.comment_strip = build_hand_inked_comic_strip_rgba(
            "شاركنا رأيك في التعليقات",
            strip_w=580, strip_h=88, style="vellum",
            vellum_tex_rgb=self.vellum_tex_rgb, halftone_grid=self.halftone,
        )

    def apply_comic_paper_finish(self, frame_bgr: np.ndarray) -> np.ndarray:
        """Apply subtle Ben-Day halftone paper modulation (zero golden frame)."""
        f = frame_bgr.astype(np.float32)
        ht = 0.94 + 0.06 * self.halftone[:, :, None]
        return np.clip(f * ht, 0, 255).astype(np.uint8)

    def _render_act1_evidence_board(self, p_act1: float) -> np.ndarray:
        """Act 1 (`0.0s - 3.8s`): 2.5D Detective Camera following the live-drawing Golden Investigation
        Thread across the 4 pinned comic polaroids and hand-lettered vellum clue cards."""
        thread_p = float(np.clip(p_act1 / 0.82, 0.0, 1.0))
        board_with_thread, (tip_x, tip_y) = draw_live_golden_thread(
            self.board_bgr, self.pin_waypoints, progress=thread_p
        )

        # Smoothly guide the 2.5D virtual camera from left side of the board to right side, then pull back
        if p_act1 < 0.78:
            u = ease_in_out_cubic(p_act1 / 0.78)
            cam_cx = 0.36 + 0.28 * u
            cam_cy = 0.44 + 0.10 * math.sin(u * math.pi)
            cam_zoom = 1.34 - 0.08 * u
            cam_ang = -1.8 + 3.6 * u
        else:
            u = ease_in_out_cubic((p_act1 - 0.78) / 0.22)
            cam_cx = 0.64 * (1.0 - u) + 0.50 * u
            cam_cy = 0.44 * (1.0 - u) + 0.50 * u
            cam_zoom = 1.26 * (1.0 - u) + 1.03 * u
            cam_ang = 1.8 * (1.0 - u)

        framed = pan_and_zoom_panel(board_with_thread, cam_zoom, cam_cx, cam_cy, cam_ang)
        return self.apply_comic_paper_finish(framed)

    def _render_act2_desk_dossier_stamp(self, p_act2: float) -> np.ndarray:
        """Act 2 (`3.8s - 6.2s`): The Investigator's Night Desk & Physical Case-Closed Stamp Impact.
        Uses a 4-point 3D perspective homography (`cv2.getPerspectiveTransform`) mapped directly onto
        the angled vellum folder cover (`[(928, 260), (1392, 388), (1055, 832), (562, 668)]`) so that
        `"حواديت بيزنس"` and the stamp (`"تم اغلاق هذا الملف" / "في انتظار حدوتة جديدة"`) sit 100% flush
        with the 3D surface perspective of the folder."""
        # Create a fronto-parallel folder cover plane (`fw=640, fh=760`)
        fw, fh = 640, 760
        folder_plane = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))

        # 1. Top Header on Folder Cover: "حواديت بيزنس"
        draw_comic_hand_lettered_text(
            folder_plane,
            "حواديت بيزنس",
            center_xy=(fw // 2, 135),
            font_size=52,
            fill_top_rgb=RGB_INK_BLACK,
            fill_bot_rgb=RGB_EMERALD_DARK,
            stroke_rgb=RGB_VELLUM_LIGHT,
            shadow_rgb=RGB_GOLD_PRIMARY,
            stroke_width=2,
            shadow_offset=(2, 2),
            shear_x=-0.03,
        )

        # 2. Stamp slams down at `p_act2 = 0.20` onto the center of the folder cover (`y=415`)
        stamp_u = (p_act2 - 0.20) / 0.16
        shake_x, shake_y = 0.0, 0.0
        if stamp_u > 0.0:
            u_clamped = min(1.0, stamp_u)
            if u_clamped < 1.0:
                s_scale = 1.65 - 0.77 * ease_out_cubic(u_clamped)
                s_alpha = u_clamped
            else:
                s_scale = 0.88
                s_alpha = 1.0
                impact_age = (p_act2 - 0.36)
                if 0.0 <= impact_age < 0.28:
                    decay = math.exp(-impact_age * 18.0)
                    shake_x = math.sin(impact_age * 140.0) * 0.014 * decay
                    shake_y = math.cos(impact_age * 165.0) * 0.014 * decay

            rw = max(10, int(self.dossier_stamp_rgba.width * s_scale))
            rh = max(10, int(self.dossier_stamp_rgba.height * s_scale))
            stamp_scaled = self.dossier_stamp_rgba.resize((rw, rh), Image.Resampling.LANCZOS)
            if s_alpha < 0.99:
                arr_s = np.array(stamp_scaled)
                arr_s[:, :, 3] = (arr_s[:, :, 3].astype(np.float32) * s_alpha).astype(np.uint8)
                stamp_scaled = Image.fromarray(arr_s, mode="RGBA")

            folder_plane.alpha_composite(stamp_scaled, (fw // 2 - rw // 2, 415 - rh // 2))

        # 3. Warp the flat `fw x fh` folder plane onto the exact 3D quad of the folder cover on the desk
        plane_arr = np.array(folder_plane)
        plane_bgr = cv2.cvtColor(plane_arr[:, :, :3], cv2.COLOR_RGB2BGR)
        plane_alpha = plane_arr[:, :, 3].astype(np.float32) / 255.0

        src_pts = np.float32([[0, 0], [fw, 0], [fw, fh], [0, fh]])
        # Exact 4 corners of the vellum folder cover on `outro_plate_2_detective_desk_dossier`:
        # Top-Left (928, 260), Top-Right (1392, 388), Bottom-Right (1055, 832), Bottom-Left (562, 668)
        dst_pts = np.float32([[928, 260], [1392, 388], [1055, 832], [562, 668]])
        H = cv2.getPerspectiveTransform(src_pts, dst_pts)

        warped_bgr = cv2.warpPerspective(
            plane_bgr, H, (self.w, self.h),
            flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0)
        )
        warped_alpha = cv2.warpPerspective(
            plane_alpha, H, (self.w, self.h),
            flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0.0
        )[:, :, None]

        desk_composed = (
            self.desk_bgr.astype(np.float32) * (1.0 - warped_alpha)
            + warped_bgr.astype(np.float32) * warped_alpha
        ).astype(np.uint8)

        zoom = 1.04 + 0.08 * ease_out_cubic(p_act2)
        framed = pan_and_zoom_panel(desk_composed, zoom, 0.50 + shake_x, 0.50 + shake_y, 0.0)
        return self.apply_comic_paper_finish(framed)

    def _render_act3_endscreen_spread(self, p_act3: float) -> np.ndarray:
        """Act 3 (`6.2s - 12.0s`): Top-down Open Vellum Detective Spread End Screen (Comic-on-Paper).
        - Right Page (`cx=1410`): Printed 70%-scale `حواديت BUSINESS` Logo on paper + Subscribe Strip.
        - Left Page (`cx=535`): Pinned 16:9 Next-Case Evidence Frame (`600x338`) + Next-Case Header.
        - Bottom Center (`cx=960, cy=955`): Cliffhanger Comment Strip.
        """
        ink_to_color = float(np.clip((p_act3 - 0.04) / 0.30, 0.0, 1.0))
        blended_logo = Image.blend(self.sketch_logo_rgba, self.printed_logo_rgba, ink_to_color)

        page_pil = Image.fromarray(cv2.cvtColor(self.endscreen_desk_bgr, cv2.COLOR_BGR2RGB)).convert("RGBA")
        draw = ImageDraw.Draw(page_pil)

        # 1. Right Page: Official `حواديت BUSINESS` Logo printed directly onto the vellum paper
        lw, lh = blended_logo.size
        logo_cx, logo_cy = 1410, 425
        lx = logo_cx - lw // 2
        ly = logo_cy - lh // 2
        page_pil.alpha_composite(blended_logo, (lx, ly))

        # 2. Left Page: Pinned 16:9 "Next Case" Comic Polaroid / Evidence Frame (`600x338`)
        pw, ph = 600, 338
        pcx, pcy = 535, 495
        px0, py0 = pcx - pw // 2, pcy - ph // 2
        px1, py1 = px0 + pw, py0 + ph

        # Polaroid / Evidence Card outer vellum frame + solid comic ink shadow
        pad_pol = 16
        draw.polygon(
            [
                (px0 - pad_pol + 10, py0 - pad_pol + 12),
                (px1 + pad_pol + 12, py0 - pad_pol + 10),
                (px1 + pad_pol + 10, py1 + pad_pol + 14),
                (px0 - pad_pol + 8, py1 + pad_pol + 12),
            ],
            fill=(*RGB_INK_BLACK, 230),
        )
        draw.rectangle(
            [px0 - pad_pol, py0 - pad_pol, px1 + pad_pol, py1 + pad_pol],
            fill=(*RGB_VELLUM_LIGHT, 255),
            outline=(*RGB_INK_BLACK, 255),
            width=5,
        )

        # Animated 2.5D preview inside the 16:9 Next-Case slot (panning across the Vault & USB polaroids)
        preview_bgr = pan_and_zoom_panel(self.board_bgr, 1.55 + 0.10 * p_act3, 0.58, 0.62, -1.5 + 3.0 * p_act3)
        preview_crop = cv2.resize(preview_bgr, (pw, ph), interpolation=cv2.INTER_AREA)
        page_pil.paste(Image.fromarray(cv2.cvtColor(preview_crop, cv2.COLOR_BGR2RGB)), (px0, py0))

        # Inner comic ink border around the 16:9 video area
        draw.rectangle([px0, py0, px1, py1], outline=(*RGB_EMERALD_PRI, 255), width=4)

        # Hand-drawn comic brass pin holding the Next-Case frame to the vellum page
        pin_x, pin_y = pcx, py0 - pad_pol + 2
        draw.ellipse([pin_x - 14, pin_y - 14, pin_x + 14, pin_y + 14], fill=(*RGB_GOLD_PRIMARY, 255), outline=(*RGB_INK_BLACK, 255), width=4)
        draw.ellipse([pin_x - 5, pin_y - 5, pin_x + 5, pin_y + 5], fill=(*RGB_VELLUM_LIGHT, 255))

        page_bgr = cv2.cvtColor(np.array(page_pil.convert("RGB")), cv2.COLOR_RGB2BGR)

        # 3. Float in the 3 Comic Strips onto the Vellum Spread
        def strip_pose(delay: float, side: int):
            u = float(np.clip((p_act3 - delay) / 0.24, 0.0, 1.0))
            if u <= 0.0:
                return 0.0, 0.0, 1.30, 0.0, 0.0, 0.0, 0.0, 28.0
            e = ease_out_back(u)
            alpha = ease_out_cubic(min(1.0, u * 1.5))
            scale = 1.28 - 0.28 * e
            dx = side * (1.0 - e) * 120.0
            dy = (1.0 - e) * 45.0
            yaw = side * (1.0 - e) * 14.0
            pitch = (1.0 - e) * 9.0
            roll = -side * 1.0 + side * (1.0 - e) * 3.5
            sh_px = 26.0 - 16.0 * min(1.0, e)
            return dx, dy, scale, yaw, pitch, roll, alpha, sh_px

        # A. Next-Case Header Strip (above the pinned 16:9 frame on Left Page)
        dx, dy, sc, yw, pt, rl, al, sh = strip_pose(delay=0.05, side=-1)
        page_bgr = composite_floating_3d_strip(
            page_bgr, self.next_case_strip,
            target_cx=pcx + dx, target_cy=py0 - 52 + dy,
            scale=sc, yaw_deg=yw, pitch_deg=pt, roll_deg=rl,
            opacity=al, shadow_drop_px=sh,
        )

        # B. Subscribe CTA Strip (below the Printed Logo on Right Page)
        dx, dy, sc, yw, pt, rl, al, sh = strip_pose(delay=0.12, side=+1)
        page_bgr = composite_floating_3d_strip(
            page_bgr, self.subscribe_strip,
            target_cx=logo_cx + dx, target_cy=ly + lh + 60 + dy,
            scale=sc, yaw_deg=yw, pitch_deg=pt, roll_deg=rl,
            opacity=al, shadow_drop_px=sh,
        )

        # C. Bottom Cliffhanger Strip
        dx, dy, sc, yw, pt, rl, al, sh = strip_pose(delay=0.18, side=-1)
        page_bgr = composite_floating_3d_strip(
            page_bgr, self.comment_strip,
            target_cx=self.w * 0.50 + dx, target_cy=948 + dy,
            scale=sc, yaw_deg=yw, pitch_deg=pt, roll_deg=rl * 0.4,
            opacity=al, shadow_drop_px=sh,
        )

        page_bgr = pan_and_zoom_panel(
            page_bgr,
            zoom=1.04 - 0.04 * ease_out_cubic(min(1.0, p_act3 * 1.2)),
            cx_ratio=0.5, cy_ratio=0.5, angle_deg=0.0,
        )
        return self.apply_comic_paper_finish(page_bgr)

    def render_frame_at_time(self, t: float) -> np.ndarray:
        """Render exact frame at time `t` in [0.0, 12.0] seconds."""
        if t < 3.8:
            p_act1 = t / 3.8
            return self._render_act1_evidence_board(p_act1)

        elif t < 6.2:
            p_act2 = (t - 3.8) / 2.4
            act2_bgr = self._render_act2_desk_dossier_stamp(p_act2)
            # Smooth diagonal comic wipe from Act 1 (Evidence Board) to Act 2 (Night Desk) in first 0.35s
            if p_act2 < 0.15:
                w_p = ease_in_out_cubic(p_act2 / 0.15)
                act1_end = self._render_act1_evidence_board(1.0)
                yy, xx = np.indices((self.h, self.w), dtype=np.float32)
                diag = (xx / self.w * 0.7 + yy / self.h * 0.3)
                mask = np.clip((w_p * 1.25 - diag) * 18.0, 0.0, 1.0)[:, :, None]
                return (act2_bgr.astype(np.float32) * mask + act1_end.astype(np.float32) * (1.0 - mask)).astype(np.uint8)
            return act2_bgr

        else:
            p_act3 = (t - 6.2) / (self.duration - 6.2)
            act3_bgr = self._render_act3_endscreen_spread(p_act3)
            # Smooth camera pull-up transition from the stamped folder to the overhead Vellum Spread
            if p_act3 < 0.08:
                u = ease_in_out_cubic(p_act3 / 0.08)
                act2_end = self._render_act2_desk_dossier_stamp(1.0)
                return cv2.addWeighted(act2_end, 1.0 - u, act3_bgr, u, 0)
            return act3_bgr


def synthesize_detective_outro_audio(wav_path: Path, duration: float = 12.0, sr: int = 48000) -> Path:
    """Synthesize a custom 48kHz stereo soundtrack for 'The Detective's Evidence Board & Dossier Desk':
    - Act 1 (0.0s - 3.8s): 120 BPM thriller pulse + taut string-pull / pin-snap foley cues as the
      Golden Investigation Thread connects the 5 pins.
    - Act 2 (3.8s - 6.2s): Desk transition whoosh + massive physical Rubber Stamp SLAM impact at `t=4.4s`
      with sub-bass shockwave.
    - Act 3 (6.2s - 12.0s): Warm resolving D-major9th detective epilogue chord + soft 120 BPM heartbeat.
    """
    n_samples = int(duration * sr)
    t = np.linspace(0.0, duration, n_samples, endpoint=False)

    rng = np.random.default_rng(2026)
    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    # 1. Deep Investigative Sub Drone (D1 = 36.71Hz & A1 = 55.0Hz)
    drone_env = np.clip(t / 0.4, 0.0, 1.0) * np.clip((duration - t) / 1.4, 0.0, 1.0)
    drone = (0.17 * np.sin(2 * np.pi * 36.71 * t) + 0.11 * np.sin(2 * np.pi * 55.0 * t + 0.3)) * drone_env
    left += drone
    right += drone

    # 2. 120 BPM Detective Pulse
    for beat_t in np.arange(0.0, 11.2, 0.5):
        idx0 = int(beat_t * sr)
        pulse_len = int(0.18 * sr)
        if idx0 + pulse_len < n_samples:
            lt = np.linspace(0, 0.18, pulse_len)
            freq_sweep = 92.0 * np.exp(-lt * 18.0) + 38.0
            phase = 2 * np.pi * np.cumsum(freq_sweep) / sr
            amp = 0.24 if beat_t < 6.0 else 0.12 * max(0.2, (11.5 - beat_t) / 5.5)
            kick = amp * np.sin(phase) * np.exp(-lt * 16.0)
            left[idx0 : idx0 + pulse_len] += kick
            right[idx0 : idx0 + pulse_len] += kick

    # 3. Act 1 Pin-Snap & Golden Thread Tension Cues (`0.1s, 0.8s, 1.5s, 2.2s, 2.9s`)
    pin_times = [0.10, 0.82, 1.55, 2.28, 2.95]
    for idx_p, pt in enumerate(pin_times):
        idx0 = int(pt * sr)
        plen = int(0.16 * sr)
        if idx0 + plen < n_samples:
            lt = np.linspace(0, 0.16, plen)
            # Crisp metallic brass pin click + taut string zip
            click = 0.24 * np.sin(2 * np.pi * (1400.0 * np.exp(-lt * 25.0) + 420.0) * lt) * np.exp(-lt * 22.0)
            zip_noise = 0.18 * rng.normal(0, 1.0, plen) * np.sin(np.pi * (lt / 0.16)) * np.exp(-lt * 9.0)
            pan = 0.25 + 0.15 * idx_p
            left[idx0 : idx0 + plen] += (click + zip_noise) * (1.0 - pan)
            right[idx0 : idx0 + plen] += (click + zip_noise) * pan

    # 4. Act 2 Heavy Rubber Stamp SLAM Impact (`t = 4.42s`)
    idx_st = int(4.42 * sr)
    slen = int(0.85 * sr)
    if idx_st + slen < n_samples:
        lt = np.linspace(0, 0.85, slen)
        # Massive desk thud + paper crunch + low sub boom
        sub_slam = 0.55 * np.sin(2 * np.pi * (68.0 * np.exp(-lt * 8.0) + 34.0) * lt) * np.exp(-lt * 4.5)
        crunch = 0.35 * rng.normal(0, 1.0, slen) * np.exp(-lt * 28.0)
        left[idx_st : idx_st + slen] += sub_slam + crunch
        right[idx_st : idx_st + slen] += sub_slam + crunch * 0.9

    # 5. Act 3 End-Screen Spread Whooshes & Resolving D-major9th Epilogue Chord (`t = 6.20s`)
    for wt in [3.80, 6.20, 6.50, 6.85, 7.20]:
        idx0 = int(wt * sr)
        wlen = int(0.15 * sr)
        if idx0 + wlen < n_samples:
            lt = np.linspace(0, 0.15, wlen)
            burst = 0.24 * rng.normal(0, 1.0, wlen) * (np.sin(np.pi * (lt / 0.15)) ** 1.8) * np.exp(-lt * 8.0)
            left[idx0 : idx0 + wlen] += burst * 0.5
            right[idx0 : idx0 + wlen] += burst * 0.5

    idx_c = int(6.20 * sr)
    clen = n_samples - idx_c
    if clen > 0:
        lt = np.linspace(0, clen / sr, clen)
        sub_drop = 0.42 * np.sin(2 * np.pi * (45.0 * np.exp(-lt * 1.4) + 36.71) * lt) * np.exp(-lt * 1.1)
        chord_freqs = [146.83, 185.00, 220.00, 277.18, 329.63, 440.00]
        chord = np.zeros(clen, dtype=np.float64)
        env_c = np.clip(lt / 0.25, 0.0, 1.0) * np.exp(-lt * 0.35) * np.clip((clen / sr - lt) / 1.2, 0.0, 1.0)
        for cf in chord_freqs:
            chord += 0.055 * np.sin(2 * np.pi * cf * lt) * env_c
        bell = 0.12 * np.sin(2 * np.pi * 1174.66 * lt) * np.exp(-lt * 2.8)

        left[idx_c:] += sub_drop + chord + bell
        right[idx_c:] += sub_drop + chord * 0.94 + bell

    peak = max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-6)
    left_i16 = np.clip((left / peak) * 0.88 * 32767, -32767, 32767).astype(np.int16)
    right_i16 = np.clip((right / peak) * 0.88 * 32767, -32767, 32767).astype(np.int16)
    stereo = np.column_stack([left_i16, right_i16]).ravel()

    wav_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())

    return wav_path


def build_marvel_comic_outro():
    art_dir = Path(r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a")
    p1 = art_dir / "outro_plate_1_evidence_board_fixed_1794141674530.jpg"
    p2 = art_dir / "outro_plate_2_detective_desk_dossier_1793994471605.jpg"
    p3 = art_dir / "outro_plate_3_comic_endscreen_desk_1793994573559.jpg"

    for p in (p1, p2, p3):
        if not p.exists():
            raise FileNotFoundError(f"Missing outro comic plate: {p}")

    engine = MarvelDetectiveOutroEngine(p1, p2, p3)

    out_dir = Path("media/filmora_exports/motion_graphics")
    out_dir.mkdir(parents=True, exist_ok=True)
    silent_mp4 = out_dir / "marvel_business_outro_silent.mp4"
    wav_path = out_dir / "marvel_business_outro_audio.wav"
    final_mp4 = out_dir / "hawadeet_marvel_comic_outro_12s.mp4"
    art_mp4 = art_dir / "hawadeet_marvel_comic_outro_12s.mp4"

    print("1. Synthesizing 48kHz Stereo Detective Outro Sound Design (Golden Thread + Stamp Slam + Epilogue)...")
    synthesize_detective_outro_audio(wav_path, duration=engine.duration)

    print("2. Rendering 360 frames (12.0s @ 30fps) of 'Detective Evidence Board & Dossier Desk' Comic Outro...")
    cmd_video = [
        FFMPEG, "-y",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{engine.w}x{engine.h}", "-r", str(engine.fps),
        "-i", "-",
        "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-pix_fmt", "yuv420p",
        str(silent_mp4),
    ]
    proc = subprocess.Popen(cmd_video, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    assert proc.stdin is not None

    for f_idx in range(engine.total_frames):
        t = f_idx / float(engine.fps)
        frame_bgr = engine.render_frame_at_time(t)
        proc.stdin.write(frame_bgr.tobytes())

    proc.stdin.close()
    proc.wait()

    print("3. Multiplexing Outro Video + Synchronized Stereo Audio into Master MP4...")
    cmd_mux = [
        FFMPEG, "-y",
        "-i", str(silent_mp4),
        "-i", str(wav_path),
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        str(final_mp4),
    ]
    subprocess.run(cmd_mux, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if silent_mp4.exists():
        silent_mp4.unlink()

    shutil.copy2(final_mp4, art_mp4)
    print(f"Master Outro Video saved to: {final_mp4}")

    # 4. Export 6 Keyframe Stills + 3x2 Outro Storyboard Grid
    sample_times = [
        (0.85, "1. Evidence Board: CEO & USB Clues"),
        (2.35, "2. Golden Thread Connects All Clues"),
        (3.40, "3. Full Evidence Corkboard Reveal"),
        (4.10, "4. Detective Night Desk & Dossier"),
        (5.20, "5. Case-Closed Ink Stamp Slam!"),
        (8.50, "6. Vellum Spread End Screen & Next Case"),
    ]
    tw, th = 640, 360
    grid = np.zeros((th * 2, tw * 3, 3), dtype=np.uint8)

    for idx, (st, label) in enumerate(sample_times):
        f_bgr = engine.render_frame_at_time(st)
        kf_path = art_dir / f"marvel_outro_kf_{idx+1}.jpg"
        cv2.imwrite(str(kf_path), f_bgr, [cv2.IMWRITE_JPEG_QUALITY, 95])

        r = idx // 3
        c = idx % 3
        small = cv2.resize(f_bgr, (tw, th), interpolation=cv2.INTER_AREA)
        cv2.rectangle(small, (0, 0), (tw, 42), BGR_EMERALD_DARK, -1)
        cv2.line(small, (0, 42), (tw, 42), BGR_GOLD_PRIMARY, 2)
        cv2.putText(small, label, (14, 29), cv2.FONT_HERSHEY_SIMPLEX, 0.62, BGR_GOLD_PRIMARY, 2)
        grid[r * th : (r + 1) * th, c * tw : (c + 1) * tw] = small

    grid_path = art_dir / "marvel_comic_outro_storyboard.jpg"
    cv2.imwrite(str(grid_path), grid, [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(f"Saved 6-panel outro storyboard to: {grid_path}")

    # 5. Side-by-side comparison: Intro Climax vs New Detective Spread Outro End Screen
    intro_climax = cv2.imread(str(art_dir / "marvel_intro_kf_6.jpg"))
    outro_endscreen = cv2.imread(str(art_dir / "marvel_outro_kf_6.jpg"))
    if intro_climax is not None and outro_endscreen is not None:
        ic_s = cv2.resize(intro_climax, (960, 540), interpolation=cv2.INTER_AREA)
        oe_s = cv2.resize(outro_endscreen, (960, 540), interpolation=cv2.INTER_AREA)
        cv2.rectangle(ic_s, (0, 0), (960, 48), BGR_EMERALD_DARK, -1)
        cv2.line(ic_s, (0, 48), (960, 48), BGR_GOLD_PRIMARY, 2)
        cv2.putText(ic_s, "INTRO: Flip-Book Opens into Centered Comic Splash Logo", (18, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.70, BGR_GOLD_PRIMARY, 2)

        cv2.rectangle(oe_s, (0, 0), (960, 48), BGR_EMERALD_DARK, -1)
        cv2.line(oe_s, (0, 48), (960, 48), BGR_GOLD_PRIMARY, 2)
        cv2.putText(oe_s, "OUTRO: Evidence Board -> Stamped Dossier -> Detective Desk Spread", (18, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.70, BGR_GOLD_PRIMARY, 2)

        bookend = np.hstack([ic_s, oe_s])
        cv2.imwrite(str(art_dir / "intro_outro_bookend_symmetry.jpg"), bookend, [cv2.IMWRITE_JPEG_QUALITY, 95])


if __name__ == "__main__":
    build_marvel_comic_outro()
