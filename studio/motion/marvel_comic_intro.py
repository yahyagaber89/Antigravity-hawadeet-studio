"""Marvel-Style Business Comic Flip-Book Intro Engine for Hawadeet Business (v2 — Brand-Compliant).

Synthesizes a 14.0-second (420 frames @ 30fps) cinema-grade comic intro strictly following the
official 'حواديت BUSINESS' brand palette (Antique Vellum Parchment, Burnished Gold, Deep Forest
Emerald, and Comic India Ink — zero harsh red, zero pure white, zero neon yellow):

1. 3D Perspective Page-Flipping (`cv2.warpPerspective`) across brand-harmonized multi-panel
   business comic strips (Boardroom battles, frustrated managers, stock crashes, war rooms, launches).
2. Comic-Consistent Floating Manifesto Quotes:
   - Styled as authentic hand-inked Graphic Novel Narrator Parchment & Emerald Comic Strips with
     Ben-Day halftone dots, double ink-and-gold borders, and sheared 3D comic hand-lettering (`DUBAI-BOLD`).
   - Dramatic 3D perspective float-in, opposing 2.5D parallax levitation with moving cast shadows,
     and 3D perspective float-out before the next comic page flip.
3. Comic-Consistent Channel Logo Climax (No Circle, No Extra Subtitle Font):
   - Rapid comic flips pull back into a full-frame Graphic Novel Splash Page where brand-toned
     comic panels frame the official 'حواديت BUSINESS' logo emerging from hand-inked comic linework
     and halftone shading directly onto the warm Antique Vellum Parchment canvas.
4. Synchronized 48kHz Stereo Procedural Audio Track muxed directly into the MP4.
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
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

from studio.motion.easing import ease_in_out_cubic, ease_out_back, ease_out_cubic
from studio.motion.motion_renderer import FFMPEG

# ---------------------------------------------------------------------------
# OFFICIAL BRAND PALETTE (Sampled from media/branding/Final Logo.png)
# Zero Red, Zero Pure White, Zero Bright Yellow
# ---------------------------------------------------------------------------
RGB_VELLUM_LIGHT = (239, 235, 224)     # #EFEBE0 — Warm Antique Vellum Parchment
RGB_VELLUM_MID   = (224, 215, 195)     # #E0D7C3 — Aged Comic Paper
RGB_GOLD_BRIGHT  = (212, 175, 95)      # #D4AF5F — Burnished Gold Highlight
RGB_GOLD_PRIMARY = (196, 157, 78)      # #C49D4E — Official 'حواديت' Gold
RGB_GOLD_DEEP    = (138, 102, 42)      # #8A662A — Deep Antique Bronze
RGB_EMERALD_BRIGHT = (28, 104, 72)     # #1C6848 — Lit Emerald
RGB_EMERALD_PRI  = (19, 78, 53)        # #134E35 — Official 'BUSINESS' Deep Forest Emerald
RGB_EMERALD_DARK = (11, 44, 30)        # #0B2C1E — Dark Emerald Shadow
RGB_INK_BLACK    = (14, 20, 17)        # #0E1411 — Hand-Inked Comic India Ink

BGR_VELLUM_LIGHT = (224, 235, 239)
BGR_GOLD_PRIMARY = (78, 157, 196)
BGR_EMERALD_PRI  = (53, 78, 19)
BGR_EMERALD_DARK = (30, 44, 11)
BGR_INK_BLACK    = (17, 20, 14)


def safe_ar(text: str) -> str:
    if not text:
        return ""
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text


def get_comic_arabic_font(size: int, bubble_mode: bool = False) -> ImageFont.FreeTypeFont:
    """Return a 100% tofu-free, bold Arabic comic/display font (`PTBLDHAD.TTF` / `majallab.ttf`)."""
    candidates = (
        [
            "C:\\Windows\\Fonts\\PTBLDHAD.TTF",
            "C:\\Windows\\Fonts\\majallab.ttf",
            "C:\\Windows\\Fonts\\segoeuib.ttf",
        ]
        if not bubble_mode
        else [
            "C:\\Windows\\Fonts\\PTBLDHAD.TTF",
            "C:\\Windows\\Fonts\\majallab.ttf",
            "C:\\Windows\\Fonts\\tahomabd.ttf",
        ]
    )
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def generate_halftone_overlay(w: int, h: int, dot_spacing: int = 10) -> np.ndarray:
    """Create a vintage Marvel Ben-Day halftone dot screen overlay (float32 [0..1])."""
    y_idx, x_idx = np.indices((h, w))
    cos_a, sin_a = math.cos(math.radians(15)), math.sin(math.radians(15))
    rx = x_idx * cos_a - y_idx * sin_a
    ry = x_idx * sin_a + y_idx * cos_a
    dx = (rx % dot_spacing) - (dot_spacing / 2.0)
    dy = (ry % dot_spacing) - (dot_spacing / 2.0)
    dist = np.sqrt(dx * dx + dy * dy)
    dots = np.clip(1.0 - (dist / (dot_spacing * 0.48)), 0.0, 1.0)
    return dots.astype(np.float32)


def harmonize_comic_to_brand_palette(page_bgr: np.ndarray) -> np.ndarray:
    """Shift raw comic colors so they strictly harmonize with the Brand Palette:
    - Pure whites -> Warm Antique Vellum (#EFEBE0)
    - Harsh reds/magentas -> Warm Burnished Amber-Gold (#C49D4E / #8A662A)
    - Cool blues/cyans -> Deep Forest Emerald / Teal-Slate (#134E35)
    Preserves crisp black comic ink outlines and dramatic contrast.
    """
    img_f = page_bgr.astype(np.float32) / 255.0
    b, g, r = img_f[:, :, 0], img_f[:, :, 1], img_f[:, :, 2]
    lum = 0.114 * b + 0.587 * g + 0.299 * r

    # 1. Detect red dominance (e.g. red monitors/charts) and shift into Burnished Gold / Amber Bronze
    red_excess = np.clip(r - np.maximum(g, b), 0.0, 1.0)
    g_new = np.clip(g + red_excess * 0.52, 0.0, 1.0)
    b_new = np.clip(b + red_excess * 0.12, 0.0, 1.0)
    r_new = np.clip(r - red_excess * 0.08, 0.0, 1.0)

    # 2. Shift blue/cyan shadows slightly toward Brand Emerald-Teal
    blue_excess = np.clip(b_new - r_new, 0.0, 1.0)
    g_new = np.clip(g_new + blue_excess * 0.22, 0.0, 1.0)
    b_new = np.clip(b_new - blue_excess * 0.15, 0.0, 1.0)

    # 3. Map highlights (pure white) to Warm Antique Vellum (R:0.94, G:0.92, B:0.86)
    hi_mask = np.clip((lum - 0.70) / 0.30, 0.0, 1.0)
    r_new = r_new * (1.0 - 0.35 * hi_mask) + (0.937 * hi_mask * 0.35)
    g_new = g_new * (1.0 - 0.35 * hi_mask) + (0.918 * hi_mask * 0.35)
    b_new = b_new * (1.0 - 0.45 * hi_mask) + (0.855 * hi_mask * 0.45)

    # 4. Subtle warm sepia-emerald duotone tie-in (8% blend) for 100% cohesive comic mood
    duo_r = np.clip(lum * 0.92, 0.0, 1.0)
    duo_g = np.clip(lum * 0.85, 0.0, 1.0)
    duo_b = np.clip(lum * 0.68, 0.0, 1.0)

    r_out = np.clip(r_new * 0.90 + duo_r * 0.10, 0.0, 1.0)
    g_out = np.clip(g_new * 0.90 + duo_g * 0.10, 0.0, 1.0)
    b_out = np.clip(b_new * 0.90 + duo_b * 0.10, 0.0, 1.0)

    out = np.stack([b_out, g_out, r_out], axis=-1)
    return (out * 255.0).astype(np.uint8)


def draw_comic_hand_lettered_text(
    canvas_rgba: Image.Image,
    text_ar: str,
    center_xy: Tuple[int, int],
    font_size: int,
    fill_top_rgb: Tuple[int, int, int],
    fill_bot_rgb: Tuple[int, int, int],
    stroke_rgb: Tuple[int, int, int] = RGB_INK_BLACK,
    shadow_rgb: Tuple[int, int, int] = RGB_INK_BLACK,
    stroke_width: int = 4,
    shadow_offset: Tuple[int, int] = (4, 4),
    shear_x: float = -0.10,
) -> None:
    """Render Arabic text with authentic Comic Book Hand-Lettering styling:
    - Forward graphic-novel italic slant (`shear_x = -0.10`)
    - 3D extruded comic ink block shadow
    - Crisp hand-inked outline
    - Vertical metallic/parchment gradient fill across glyphs
    """
    shaped = safe_ar(text_ar)
    font = get_comic_arabic_font(font_size)

    tmp_draw = ImageDraw.Draw(canvas_rgba)
    bbox = tmp_draw.textbbox((0, 0), shaped, font=font, stroke_width=stroke_width)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    pad = 28
    layer_w = tw + pad * 2
    layer_h = th + pad * 2

    # 1. Create glyph gradient fill mask
    glyph_mask = Image.new("L", (layer_w, layer_h), 0)
    gm_draw = ImageDraw.Draw(glyph_mask)
    tx = pad - bbox[0]
    ty = pad - bbox[1]
    gm_draw.text((tx, ty), shaped, font=font, fill=255)

    # Vertical gradient between fill_top_rgb and fill_bot_rgb
    y_grad = np.linspace(0.0, 1.0, layer_h, dtype=np.float32)[:, None]
    grad_rgb = np.zeros((layer_h, layer_w, 3), dtype=np.uint8)
    for c in range(3):
        grad_rgb[:, :, c] = np.clip(
            fill_top_rgb[c] * (1.0 - y_grad) + fill_bot_rgb[c] * y_grad, 0, 255
        ).astype(np.uint8)
    grad_img = Image.fromarray(grad_rgb, mode="RGB")

    # 2. Compose shadow + stroke + gradient fill onto local RGBA patch
    patch = Image.new("RGBA", (layer_w, layer_h), (0, 0, 0, 0))
    p_draw = ImageDraw.Draw(patch)

    sx, sy = shadow_offset
    if sx != 0 or sy != 0:
        p_draw.text(
            (tx + sx, ty + sy),
            shaped,
            font=font,
            fill=(*shadow_rgb, 255),
            stroke_width=stroke_width,
            stroke_fill=(*shadow_rgb, 255),
        )

    if stroke_width > 0:
        p_draw.text(
            (tx, ty),
            shaped,
            font=font,
            fill=(*stroke_rgb, 255),
            stroke_width=stroke_width,
            stroke_fill=(*stroke_rgb, 255),
        )

    patch.paste(grad_img, (0, 0), glyph_mask)

    # 3. Apply graphic-novel italic shear transform
    if abs(shear_x) > 1e-4:
        patch = patch.transform(
            (layer_w + int(abs(shear_x) * layer_h), layer_h),
            Image.Transform.AFFINE,
            (1.0, shear_x, -shear_x * layer_h / 2.0, 0.0, 1.0, 0.0),
            resample=Image.Resampling.BICUBIC,
        )

    cx, cy = center_xy
    px = cx - patch.width // 2
    py = cy - patch.height // 2
    canvas_rgba.alpha_composite(patch, (px, py))


def letter_comic_bubbles(page_bgr: np.ndarray, bubble_lines: List[str]) -> np.ndarray:
    """Detect speech bubbles & caption boxes, tint their interior to Warm Antique Vellum / Gold,
    and letter comic Arabic dialogue inside using Deep Emerald & Comic Ink."""
    h, w = page_bgr.shape[:2]
    hsv = cv2.cvtColor(page_bgr, cv2.COLOR_BGR2HSV)
    mask = ((hsv[:, :, 2] > 205) & (hsv[:, :, 1] < 120)).astype(np.uint8) * 255
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    mask_clean = cv2.erode(mask, kernel, iterations=2)

    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(mask_clean)
    boxes = []
    for lbl in range(1, num_labels):
        x, y, bw, bh, area = stats[lbl]
        if 3500 < area < 110000 and 55 < bw < 650 and 32 < bh < 350:
            if x > 8 and y > 8 and (x + bw) < (w - 8) and (y + bh) < (h - 8):
                roi_v = hsv[y + bh // 4 : y + (3 * bh) // 4, x + bw // 4 : x + (3 * bw) // 4, 2]
                if roi_v.size > 0 and float(np.std(roi_v)) < 16.0 and float(np.mean(roi_v)) > 210.0:
                    cx, cy = centroids[lbl]
                    boxes.append((lbl, y // 240, x, int(cx), int(cy), bw, bh))

    # Tint all detected bright speech bubbles from stark white/yellow into Warm Brand Vellum / Soft Gold
    page_tinted = page_bgr.copy()
    for lbl, _, _, _, _, _, _ in boxes:
        comp_mask = cv2.dilate((labels == lbl).astype(np.uint8) * 255, kernel, iterations=2) > 0
        # Blend interior toward Warm Antique Vellum (BGR: 215, 232, 239)
        page_tinted[comp_mask, 0] = np.clip(page_tinted[comp_mask, 0] * 0.85 + 28, 0, 224).astype(np.uint8)
        page_tinted[comp_mask, 1] = np.clip(page_tinted[comp_mask, 1] * 0.92 + 16, 0, 235).astype(np.uint8)
        page_tinted[comp_mask, 2] = np.clip(page_tinted[comp_mask, 2] * 0.95 + 10, 0, 240).astype(np.uint8)

    boxes.sort(key=lambda item: (item[1], item[2]))

    pil_img = Image.fromarray(cv2.cvtColor(page_tinted, cv2.COLOR_BGR2RGB)).convert("RGBA")
    draw = ImageDraw.Draw(pil_img)

    for idx, (_, _, _, cx, cy, bw, bh) in enumerate(boxes):
        if idx >= len(bubble_lines):
            break
        raw_txt = bubble_lines[idx]
        if not raw_txt:
            continue
        lines = raw_txt.split("\n")
        rendered_lines = [safe_ar(ln) for ln in lines]

        font_sz = 30
        max_w_allowed = int(bw * 0.66)
        max_h_allowed = int(bh * 0.64)
        while font_sz > 12:
            font = get_comic_arabic_font(font_sz)
            line_bboxes = [draw.textbbox((0, 0), rln, font=font) for rln in rendered_lines]
            max_lw = max((bb[2] - bb[0]) for bb in line_bboxes)
            total_lh = sum((bb[3] - bb[1]) for bb in line_bboxes) + max(0, len(rendered_lines) - 1) * 4
            if max_lw <= max_w_allowed and total_lh <= max_h_allowed:
                break
            font_sz -= 1

        line_heights = [
            (draw.textbbox((0, 0), safe_ar(ln), font=get_comic_arabic_font(font_sz))[3]
             - draw.textbbox((0, 0), safe_ar(ln), font=get_comic_arabic_font(font_sz))[1])
            for ln in lines
        ]
        total_h = sum(line_heights) + max(0, len(lines) - 1) * 4
        curr_y = cy - total_h // 2

        for ln, lh in zip(lines, line_heights):
            line_cy = curr_y + lh // 2
            draw_comic_hand_lettered_text(
                pil_img,
                ln,
                center_xy=(cx, line_cy),
                font_size=font_sz,
                fill_top_rgb=RGB_EMERALD_PRI,
                fill_bot_rgb=RGB_INK_BLACK,
                stroke_rgb=RGB_VELLUM_LIGHT,
                shadow_rgb=(205, 190, 160),
                stroke_width=1,
                shadow_offset=(1, 1),
                shear_x=-0.08,
            )
            curr_y += lh + 4

    return cv2.cvtColor(np.array(pil_img.convert("RGB")), cv2.COLOR_RGB2BGR)


def warp_page_flip_3d(
    page_bgr: np.ndarray,
    flip_progress: float,
    direction: str = "top_down",
) -> Tuple[np.ndarray, np.ndarray]:
    """Warp a 1920x1080 comic page in 3D perspective as it flips toward/away from camera."""
    h, w = page_bgr.shape[:2]
    p = float(np.clip(flip_progress, 0.0, 1.0))
    if p <= 0.001:
        return page_bgr.copy(), np.ones((h, w), dtype=np.float32)

    src_pts = np.float32([[0, 0], [w, 0], [w, h], [0, h]])

    if direction == "top_down":
        angle = p * (math.pi * 0.58)
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        new_top_y = h - int(h * cos_a)
        persp_spread = int(w * 0.28 * sin_a)
        dst_pts = np.float32([
            [-persp_spread, new_top_y],
            [w + persp_spread, new_top_y],
            [w, h],
            [0, h],
        ])
    elif direction == "right_to_left":
        angle = p * (math.pi * 0.58)
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        new_right_x = int(w * cos_a)
        persp_spread = int(h * 0.22 * sin_a)
        dst_pts = np.float32([
            [0, 0],
            [new_right_x, -persp_spread],
            [new_right_x, h + persp_spread],
            [0, h],
        ])
    else:
        angle = p * (math.pi * 0.55)
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        new_top_y = h - int(h * cos_a)
        shift_x = int(w * 0.18 * sin_a)
        dst_pts = np.float32([
            [-shift_x, new_top_y],
            [w + shift_x * 2, new_top_y + int(h * 0.08 * sin_a)],
            [w, h],
            [0, h],
        ])

    matrix = cv2.getPerspectiveTransform(src_pts, dst_pts)
    page_edged = page_bgr.copy()
    # Brand-consistent Vellum & Ink page edge
    cv2.rectangle(page_edged, (0, 0), (w - 1, h - 1), BGR_VELLUM_LIGHT, thickness=10)
    cv2.rectangle(page_edged, (10, 10), (w - 11, h - 11), BGR_INK_BLACK, thickness=6)

    warped = cv2.warpPerspective(page_edged, matrix, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    mask = cv2.warpPerspective(np.ones((h, w), dtype=np.float32), matrix, (w, h), flags=cv2.INTER_LINEAR)

    shade = float(np.clip(1.0 - 0.55 * (p ** 1.2), 0.30, 1.0))
    warped_f = warped.astype(np.float32) * shade
    edge_band = ((mask > 0.05) & (mask < 0.95)).astype(np.float32)
    # Warm gold-vellum paper curl specular highlight
    warped_f[:, :, 0] += edge_band * 45.0
    warped_f[:, :, 1] += edge_band * 58.0
    warped_f[:, :, 2] += edge_band * 68.0
    warped = np.clip(warped_f, 0, 255).astype(np.uint8)

    return warped, mask


def pan_and_zoom_panel(page_bgr: np.ndarray, zoom: float, cx_ratio: float, cy_ratio: float, angle_deg: float = 0.0) -> np.ndarray:
    """Perform a 2.5D Ken Burns camera pan, zoom, and subtle Dutch tilt across a comic page."""
    h, w = page_bgr.shape[:2]
    cx = w * cx_ratio
    cy = h * cy_ratio
    m = cv2.getRotationMatrix2D((cx, cy), angle_deg, zoom)
    m[0, 2] += (w / 2.0) - cx
    m[1, 2] += (h / 2.0) - cy
    return cv2.warpAffine(page_bgr, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def build_hand_inked_comic_strip_rgba(
    text_ar: str,
    strip_w: int,
    strip_h: int,
    style: str,
    vellum_tex_rgb: np.ndarray,
    halftone_grid: np.ndarray,
) -> Image.Image:
    """Create a single hand-inked Graphic Novel Narrator Strip in RGBA:
    - `style == 'vellum'`: Textured Antique Vellum Parchment (#EFEBE0) with Burnished Gold halftone edge,
      double Emerald-Ink hand-drawn borders, comic corner ticks, and Deep Forest Emerald 3D comic lettering.
    - `style == 'emerald'`: Deep Forest Emerald (#134E35 -> #0B2C1E) comic wash with Burnished Gold
      halftone dots, double Gold-and-Ink borders, and Burnished Antique Gold 3D comic lettering.
    """
    pad = 24
    full_w = strip_w + pad * 2
    full_h = strip_h + pad * 2

    # 1. Sample base texture
    tex_crop = cv2.resize(vellum_tex_rgb, (strip_w, strip_h), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255.0
    ht_crop = halftone_grid[:strip_h, :strip_w]

    # Create edge mask for Ben-Day halftone shading near edges of the comic box
    yy, xx = np.indices((strip_h, strip_w), dtype=np.float32)
    edge_dist = np.minimum(
        np.minimum(xx / (strip_w * 0.25), (strip_w - xx) / (strip_w * 0.25)),
        np.minimum(yy / (strip_h * 0.35), (strip_h - yy) / (strip_h * 0.35)),
    )
    edge_vignette = np.clip(1.0 - edge_dist, 0.0, 1.0)
    ht_mod = edge_vignette * ht_crop

    bg_rgb = np.zeros((strip_h, strip_w, 3), dtype=np.uint8)
    if style == "vellum":
        # Warm Vellum Parchment modulated by paper grain + Burnished Gold Ben-Day dots at borders
        base_r = tex_crop[:, :, 0] * 239.0
        base_g = tex_crop[:, :, 1] * 234.0
        base_b = tex_crop[:, :, 2] * 220.0
        bg_rgb[:, :, 0] = np.clip(base_r - ht_mod * 32.0, 0, 255).astype(np.uint8)
        bg_rgb[:, :, 1] = np.clip(base_g - ht_mod * 45.0, 0, 255).astype(np.uint8)
        bg_rgb[:, :, 2] = np.clip(base_b - ht_mod * 75.0, 0, 255).astype(np.uint8)
        outer_border = RGB_INK_BLACK
        inner_border = RGB_EMERALD_PRI
        accent_corner = RGB_GOLD_PRIMARY
        txt_top = RGB_EMERALD_BRIGHT
        txt_bot = RGB_EMERALD_DARK
        txt_stroke = RGB_VELLUM_LIGHT
        txt_shadow = RGB_GOLD_DEEP
        stroke_w = 2
    else:
        # Deep Forest Emerald comic panel with Gold Ben-Day halftone dots & paper grain
        grain = (tex_crop[:, :, 0] - 0.85) * 35.0
        y_norm = yy / float(strip_h)
        r_em = RGB_EMERALD_PRI[0] * (1.0 - y_norm) + RGB_EMERALD_DARK[0] * y_norm + grain
        g_em = RGB_EMERALD_PRI[1] * (1.0 - y_norm) + RGB_EMERALD_DARK[1] * y_norm + grain
        b_em = RGB_EMERALD_PRI[2] * (1.0 - y_norm) + RGB_EMERALD_DARK[2] * y_norm + grain
        # Gold halftone dots along the edges
        bg_rgb[:, :, 0] = np.clip(r_em + ht_mod * 65.0, 0, 255).astype(np.uint8)
        bg_rgb[:, :, 1] = np.clip(g_em + ht_mod * 45.0, 0, 255).astype(np.uint8)
        bg_rgb[:, :, 2] = np.clip(b_em + ht_mod * 15.0, 0, 255).astype(np.uint8)
        outer_border = RGB_INK_BLACK
        inner_border = RGB_GOLD_PRIMARY
        accent_corner = RGB_GOLD_BRIGHT
        txt_top = RGB_VELLUM_LIGHT
        txt_bot = RGB_GOLD_PRIMARY
        txt_stroke = RGB_INK_BLACK
        txt_shadow = RGB_INK_BLACK
        stroke_w = 4

    card = Image.new("RGBA", (full_w, full_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(card)

    x0, y0 = pad, pad
    x1, y1 = pad + strip_w, pad + strip_h

    # Heavy hand-inked comic block shadow (offset +12px, +12px in Deep Comic Ink)
    draw.polygon(
        [(x0 + 12, y0 + 12), (x1 + 14, y0 + 10), (x1 + 10, y1 + 14), (x0 + 10, y1 + 12)],
        fill=(*RGB_INK_BLACK, 240),
    )

    # Paste textured strip body
    card.paste(Image.fromarray(bg_rgb, mode="RGB"), (x0, y0))

    # Hand-inked double comic borders + graphic novel corner cross-ticks
    draw.rectangle([x0, y0, x1, y1], outline=(*outer_border, 255), width=6)
    draw.rectangle([x0 + 9, y0 + 9, x1 - 9, y1 - 9], outline=(*inner_border, 255), width=3)

    # Graphic-novel corner ink ticks & gold bevel accents (authentic comic panel framing)
    tick_len = 22
    for cx_c, cy_c, dx_s, dy_s in [
        (x0 + 9, y0 + 9, 1, 1),
        (x1 - 9, y0 + 9, -1, 1),
        (x0 + 9, y1 - 9, 1, -1),
        (x1 - 9, y1 - 9, -1, -1),
    ]:
        draw.line([(cx_c - dx_s * 5, cy_c), (cx_c + dx_s * tick_len, cy_c)], fill=(*accent_corner, 255), width=4)
        draw.line([(cx_c, cy_c - dy_s * 5), (cx_c, cy_c + dy_s * tick_len)], fill=(*accent_corner, 255), width=4)

        # Auto-fit font size so the Arabic quote breathes comfortably inside the comic strip
    font_sz = 46 if style == "emerald" else 42
    while font_sz > 22:
        f_test = get_comic_arabic_font(font_sz)
        bb = draw.textbbox((0, 0), safe_ar(text_ar), font=f_test, stroke_width=stroke_w)
        if (bb[2] - bb[0]) <= int(strip_w * 0.86) and (bb[3] - bb[1]) <= int(strip_h * 0.72):
            break
        font_sz -= 2

    draw_comic_hand_lettered_text(
        card,
        text_ar,
        center_xy=(full_w // 2, full_h // 2 - 2),
        font_size=font_sz,
        fill_top_rgb=txt_top,
        fill_bot_rgb=txt_bot,
        stroke_rgb=txt_stroke,
        shadow_rgb=txt_shadow,
        stroke_width=stroke_w,
        shadow_offset=(4, 4) if style == "emerald" else (3, 3),
        shear_x=-0.04,
    )

    return card


def composite_floating_3d_strip(
    canvas_bgr: np.ndarray,
    strip_rgba: Image.Image,
    target_cx: float,
    target_cy: float,
    scale: float,
    yaw_deg: float,
    pitch_deg: float,
    roll_deg: float,
    opacity: float,
    shadow_drop_px: float,
) -> np.ndarray:
    """Warp a comic narrator strip in 3D perspective (yaw/pitch/roll/scale) with a soft 3D parallax
    shadow cast onto the underlying comic panel, and composite onto `canvas_bgr`."""
    if opacity <= 0.01:
        return canvas_bgr

    h, w = canvas_bgr.shape[:2]
    sw, sh = strip_rgba.size
    arr_rgba = np.array(strip_rgba)
    strip_bgr = cv2.cvtColor(arr_rgba[:, :, :3], cv2.COLOR_RGB2BGR)
    strip_alpha = (arr_rgba[:, :, 3].astype(np.float32) / 255.0) * float(np.clip(opacity, 0.0, 1.0))

    # Compute 3D-like perspective quad corners around (target_cx, target_cy)
    hw = (sw * scale) / 2.0
    hh = (sh * scale) / 2.0

    rad_r = math.radians(roll_deg)
    cos_r, sin_r = math.cos(rad_r), math.sin(rad_r)

    # Perspective keystone offsets from yaw and pitch
    yaw_k = math.sin(math.radians(yaw_deg)) * hh * 0.45
    pitch_k = math.sin(math.radians(pitch_deg)) * hw * 0.28

    local_pts = np.float32([
        [-hw - pitch_k, -hh + yaw_k],
        [+hw + pitch_k, -hh - yaw_k],
        [+hw - pitch_k, +hh + yaw_k],
        [-hw + pitch_k, +hh - yaw_k],
    ])

    # Apply 2D roll rotation + translation to (target_cx, target_cy)
    dst_pts = np.zeros_like(local_pts)
    for i in range(4):
        lx, ly = local_pts[i]
        rx = lx * cos_r - ly * sin_r
        ry = lx * sin_r + ly * cos_r
        dst_pts[i, 0] = target_cx + rx
        dst_pts[i, 1] = target_cy + ry

    src_pts = np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]])

    # 1. Cast floating parallax shadow onto the comic background first
    sh_pts = dst_pts.copy()
    sh_pts[:, 0] += shadow_drop_px * 0.65
    sh_pts[:, 1] += shadow_drop_px
    m_sh = cv2.getPerspectiveTransform(src_pts, sh_pts)
    warped_sh_a = cv2.warpPerspective(strip_alpha, m_sh, (w, h), flags=cv2.INTER_LINEAR)
    blur_k = max(3, int(shadow_drop_px * 1.2) | 1)
    warped_sh_a = cv2.GaussianBlur(warped_sh_a, (blur_k, blur_k), shadow_drop_px * 0.45)

    out_f = canvas_bgr.astype(np.float32)
    out_f *= (1.0 - warped_sh_a[:, :, None] * 0.68)

    # 2. Warp the comic strip itself and alpha-blend
    m_card = cv2.getPerspectiveTransform(src_pts, dst_pts)
    warped_bgr = cv2.warpPerspective(strip_bgr, m_card, (w, h), flags=cv2.INTER_LINEAR)
    warped_a = cv2.warpPerspective(strip_alpha, m_card, (w, h), flags=cv2.INTER_LINEAR)[:, :, None]

    out_f = warped_bgr.astype(np.float32) * warped_a + out_f * (1.0 - warped_a)
    return np.clip(out_f, 0, 255).astype(np.uint8)


def render_comic_floating_quote_scene(
    base_bgr: np.ndarray,
    strip1_rgba: Image.Image,
    strip2_rgba: Image.Image,
    reveal_progress: float,
    layout_variant: int = 0,
) -> np.ndarray:
    """Render two staggered Graphic Novel Narrator Strips floating in and out in 3D perspective
    over a brand-toned (Deep Emerald & Burnished Gold) comic frame."""
    h, w = base_bgr.shape[:2]
    p = float(np.clip(reveal_progress, 0.0, 1.0))

    # 1. Tone the background comic panel smoothly into a rich Brand Emerald & Antique Gold wash
    gray = cv2.cvtColor(base_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    yy, xx = np.indices((h, w), dtype=np.float32)
    rad_dist = np.sqrt(((xx - w * 0.5) / (w * 0.6)) ** 2 + ((yy - h * 0.5) / (h * 0.6)) ** 2)
    vignette = np.clip(1.12 - 0.55 * rad_dist, 0.25, 1.0)

    # Brand Emerald shadows + Burnished Gold highlights comic wash
    wash_bgr = np.zeros_like(base_bgr)
    wash_bgr[:, :, 0] = np.clip((18.0 + gray * 75.0) * vignette, 0, 255).astype(np.uint8)   # B
    wash_bgr[:, :, 1] = np.clip((38.0 + gray * 135.0) * vignette, 0, 255).astype(np.uint8)  # G (Emerald)
    wash_bgr[:, :, 2] = np.clip((22.0 + (gray ** 1.2) * 175.0) * vignette, 0, 255).astype(np.uint8)  # R (Gold highlights)

    wash_alpha = float(np.clip(min(p * 4.5, (1.0 - p) * 4.5), 0.0, 0.72))
    scene_bgr = cv2.addWeighted(base_bgr, 1.0 - wash_alpha, wash_bgr, wash_alpha, 0)

    # 2. Compute dramatic 3D Float-In -> Parallax Drift -> 3D Float-Out trajectories for Strip 1 & Strip 2
    def compute_strip_pose(p_norm: float, delay: float, side: int) -> Tuple[float, float, float, float, float, float, float]:
        """Return (dx, dy, scale, yaw, pitch, roll, alpha, shadow_px)."""
        local_t = (p_norm - delay) / (1.0 - delay)
        if local_t <= 0.0:
            return 0.0, 0.0, 1.5, 0.0, 0.0, 0.0, 0.0, 40.0

        if local_t < 0.30:
            # Float IN from foreground 3D space onto the comic page
            u = local_t / 0.30
            e = ease_out_back(u)
            alpha = ease_out_cubic(min(1.0, u * 1.4))
            scale = 1.48 - 0.48 * e
            dx = side * (1.0 - e) * 240.0
            dy = -side * (1.0 - e) * 110.0
            yaw = side * (1.0 - e) * 22.0
            pitch = (1.0 - e) * 14.0
            roll = -side * 1.6 + side * (1.0 - e) * 6.0
            sh_px = 46.0 - 30.0 * min(1.0, e)
        elif local_t < 0.76:
            # Living 2.5D Parallax Levitation across the comic panel
            u = (local_t - 0.30) / 0.46
            alpha = 1.0
            scale = 1.0 + 0.03 * math.sin(u * math.pi)
            dx = -side * (u - 0.5) * 36.0
            dy = side * (u - 0.5) * 14.0
            yaw = side * math.sin(u * math.pi) * 2.5
            pitch = math.cos(u * math.pi) * 1.5
            roll = -side * 1.6 + side * u * 0.8
            sh_px = 16.0 + 8.0 * math.sin(u * math.pi)
        else:
            # Float OUT in 3D perspective toward camera / edge before next page flip
            u = (local_t - 0.76) / 0.24
            e = ease_in_out_cubic(u)
            alpha = 1.0 - e
            scale = 1.0 + 0.38 * e
            dx = -side * 18.0 - side * e * 220.0
            dy = side * 7.0 - e * 85.0
            yaw = -side * e * 20.0
            pitch = -e * 12.0
            roll = -side * 0.8 - side * e * 5.0
            sh_px = 16.0 + 32.0 * e

        return dx, dy, scale, yaw, pitch, roll, alpha, sh_px

    # Staggered Graphic Novel positions (Upper-Right Setup Strip + Lower-Left Punchline Strip)
    if layout_variant % 2 == 0:
        base_cx1, base_cy1 = w * 0.60, h * 0.33
        base_cx2, base_cy2 = w * 0.42, h * 0.68
    else:
        base_cx1, base_cy1 = w * 0.58, h * 0.30
        base_cx2, base_cy2 = w * 0.44, h * 0.66

    dx1, dy1, sc1, yw1, pt1, rl1, al1, sh1 = compute_strip_pose(p, delay=0.00, side=+1)
    dx2, dy2, sc2, yw2, pt2, rl2, al2, sh2 = compute_strip_pose(p, delay=0.14, side=-1)

    scene_bgr = composite_floating_3d_strip(
        scene_bgr, strip1_rgba,
        target_cx=base_cx1 + dx1, target_cy=base_cy1 + dy1,
        scale=sc1, yaw_deg=yw1, pitch_deg=pt1, roll_deg=rl1,
        opacity=al1, shadow_drop_px=sh1,
    )
    scene_bgr = composite_floating_3d_strip(
        scene_bgr, strip2_rgba,
        target_cx=base_cx2 + dx2, target_cy=base_cy2 + dy2,
        scale=sc2, yaw_deg=yw2, pitch_deg=pt2, roll_deg=rl2,
        opacity=al2, shadow_drop_px=sh2,
    )

    return scene_bgr


class MarvelBusinessIntroEngine:
    """Orchestrates the 14-second Brand-Compliant Marvel-Style Business Comic Flip-Book Intro."""

    def __init__(self, comic_paths: List[Path]):
        self.w = 1920
        self.h = 1080
        self.fps = 30
        self.duration = 14.0
        self.total_frames = int(self.duration * self.fps)

        self.halftone = generate_halftone_overlay(self.w, self.h, dot_spacing=10)

        # Load Official Brand Assets (`Final Logo.png` for Vellum Parchment & `logo_tight_crop.png`)
        full_logo_path = Path("media/branding/Final Logo.png")
        vellum_pil = Image.open(full_logo_path).convert("RGB").resize((self.w, self.h), Image.Resampling.LANCZOS)
        self.vellum_full_rgb = np.array(vellum_pil)
        # Extract pure vellum paper texture patch from top-left margin of Final Logo.png
        self.vellum_tex_rgb = self.vellum_full_rgb[:300, :500, :].copy()

        logo_crop_path = Path("media/branding/logo_tight_crop.png")
        self.logo_rgba = Image.open(logo_crop_path).convert("RGBA")

        # Load & harmonize comic pages to Brand Palette
        self.pages: List[np.ndarray] = []
        for p in comic_paths:
            img = cv2.imread(str(p))
            if img is None:
                raise FileNotFoundError(f"Missing comic page: {p}")
            img_res = cv2.resize(img, (self.w, self.h), interpolation=cv2.INTER_LANCZOS4)
            self.pages.append(img_res)

        # Create 12 distinct comic panel views
        self.flip_deck: List[np.ndarray] = []
        zoom_specs = [
            (0, 1.05, 0.50, 0.50, 0.0),
            (0, 1.45, 0.32, 0.38, -1.5),
            (0, 1.50, 0.72, 0.35, 1.2),
            (1, 1.05, 0.50, 0.50, 0.0),
            (1, 1.48, 0.30, 0.42, 1.5),
            (1, 1.45, 0.70, 0.62, -1.2),
            (2, 1.05, 0.50, 0.50, 0.0),
            (2, 1.45, 0.32, 0.40, -1.0),
            (2, 1.48, 0.68, 0.58, 1.2),
            (3, 1.05, 0.50, 0.50, 0.0),
            (3, 1.40, 0.35, 0.45, 1.5),
            (3, 1.40, 0.65, 0.55, -1.5),
        ]
        for pg_idx, z, cx, cy, ang in zoom_specs:
            base = self.pages[pg_idx % len(self.pages)]
            self.flip_deck.append(pan_and_zoom_panel(base, z, cx, cy, ang))

        # Pre-build the 3 pairs of Graphic Novel Floating Narrator Strips (Concept 2 Manifesto)
        self.quote_pairs: List[Tuple[Image.Image, Image.Image]] = [
            (
                build_hand_inked_comic_strip_rgba(
                    "البيزنس مش شوية أسهم وأرقام محاسبية مملة..",
                    strip_w=980, strip_h=126, style="vellum",
                    vellum_tex_rgb=self.vellum_tex_rgb, halftone_grid=self.halftone,
                ),
                build_hand_inked_comic_strip_rgba(
                    "البيزنس أشرس وأمتع دراما بشرية على كوكب الأرض!",
                    strip_w=1080, strip_h=138, style="emerald",
                    vellum_tex_rgb=self.vellum_tex_rgb, halftone_grid=self.halftone,
                ),
            ),
            (
                build_hand_inked_comic_strip_rgba(
                    "إمبراطوريات بتتبني في سنين من العرق والذكاء..",
                    strip_w=980, strip_h=126, style="vellum",
                    vellum_tex_rgb=self.vellum_tex_rgb, halftone_grid=self.halftone,
                ),
                build_hand_inked_comic_strip_rgba(
                    "وتتبخر في مكالمة تليفون الساعة ٢ بالليل!",
                    strip_w=1020, strip_h=138, style="emerald",
                    vellum_tex_rgb=self.vellum_tex_rgb, halftone_grid=self.halftone,
                ),
            ),
            (
                build_hand_inked_comic_strip_rgba(
                    "ورا كل مليار دولار بيطير.. طمع، غرور، أو رهان عبقري",
                    strip_w=1060, strip_h=126, style="vellum",
                    vellum_tex_rgb=self.vellum_tex_rgb, halftone_grid=self.halftone,
                ),
                build_hand_inked_comic_strip_rgba(
                    "هنا.. إحنا بنربط الحكاية بالرقم!",
                    strip_w=860, strip_h=138, style="emerald",
                    vellum_tex_rgb=self.vellum_tex_rgb, halftone_grid=self.halftone,
                ),
            ),
        ]

        # Pre-compute the Master Comic Splash Climax Canvas (No Circle, No Extra Subtitle Font!)
        self._prepare_comic_splash_climax_assets()

    def _prepare_comic_splash_climax_assets(self) -> None:
        """Prepare the Comic-Consistent Channel Logo Climax:
        1. Full-screen Antique Vellum Parchment background tiled with the warm paper grain of `Final Logo.png`.
        2. Hand-inked Comic Book Panel Grid around the frame where the business comic scenes are etched
           as vintage Emerald & Gold halftone comic line-art into the vellum paper.
        3. The official `حواديت BUSINESS` logo in two states:
           - Hand-inked Comic Sketch + Halftone Linework state (drawn in Deep Emerald & Gold ink),
           - Full-color Official Brand Logo state (`logo_tight_crop.png`) with comic speed-lines & ink contour.
        """
        # Create seamless full-screen Antique Vellum Parchment canvas from vellum_tex_rgb
        tile_h, tile_w = self.vellum_tex_rgb.shape[:2]
        vellum_canvas = cv2.resize(self.vellum_tex_rgb, (self.w, self.h), interpolation=cv2.INTER_CUBIC)
        self.vellum_bg_bgr = cv2.cvtColor(vellum_canvas, cv2.COLOR_RGB2BGR)

        # Convert Page 4 (Empire Mosaic) into an authentic Emerald & Gold Comic Ink Etching on Vellum
        mosaic_gray = cv2.cvtColor(self.pages[3], cv2.COLOR_BGR2GRAY)
        edges = cv2.adaptiveThreshold(
            mosaic_gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 15, 6
        )
        ink_mask = (255 - edges).astype(np.float32) / 255.0
        halftone_shade = (1.0 - (mosaic_gray.astype(np.float32) / 255.0)) * self.halftone

        # Etch comic lines in Deep Forest Emerald & Burnished Gold onto the Vellum Parchment
        etched = self.vellum_bg_bgr.astype(np.float32).copy()
        # Radial clearing in the center so the official logo stands out with crystal clarity on vellum
        yy, xx = np.indices((self.h, self.w), dtype=np.float32)
        rx = (xx - self.w * 0.5) / (self.w * 0.34)
        ry = (yy - self.h * 0.5) / (self.h * 0.34)
        r_dist = np.sqrt(rx * rx + ry * ry)
        border_weight = np.clip((r_dist - 0.72) / 0.45, 0.08, 0.48)

        etch_strength = np.clip(ink_mask * 0.75 + halftone_shade * 0.45, 0.0, 1.0) * border_weight
        # Blend toward Deep Forest Emerald / Gold ink
        etched[:, :, 0] = etched[:, :, 0] * (1.0 - etch_strength) + BGR_EMERALD_PRI[0] * etch_strength
        etched[:, :, 1] = etched[:, :, 1] * (1.0 - etch_strength) + BGR_EMERALD_PRI[1] * etch_strength
        etched[:, :, 2] = etched[:, :, 2] * (1.0 - etch_strength) + BGR_EMERALD_PRI[2] * etch_strength

        # Pure borderless comic paper on vellum (zero golden frame)
        self.splash_vellum_base_bgr = etched.astype(np.uint8)

        # Prepare the Official Logo (`logo_tight_crop.png`) at 70% size (630px wide) printed as comic ink on paper
        target_lw = 630
        target_lh = int(self.logo_rgba.height * (target_lw / float(self.logo_rgba.width)))
        raw_logo_rgba = self.logo_rgba.resize((target_lw, target_lh), Image.Resampling.LANCZOS)

        # Apply Comic-on-Paper finish to the logo: hand-inked contour + Ben-Day halftone paper grain modulation
        logo_arr = np.array(raw_logo_rgba)
        logo_rgb_f = logo_arr[:, :, :3].astype(np.float32)
        logo_alpha = logo_arr[:, :, 3]

        ht_logo = self.halftone[:target_lh, :target_lw]
        paper_crop = cv2.resize(self.vellum_tex_rgb, (target_lw, target_lh), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255.0

        # Modulate logo ink with paper grain and subtle halftone dots so it looks printed on comic paper
        ink_mod = (0.88 + 0.12 * ht_logo[:, :, None]) * (0.92 + 0.08 * paper_crop)
        printed_rgb = np.clip(logo_rgb_f * ink_mod, 0, 255).astype(np.uint8)

        # Add crisp hand-inked comic outline around the logo characters
        logo_edges = cv2.Canny(logo_alpha, 60, 160)
        logo_edges_dil = cv2.dilate(logo_edges, np.ones((2, 2), np.uint8), iterations=1) > 0
        printed_rgb[logo_edges_dil] = RGB_INK_BLACK

        printed_rgba = np.dstack([printed_rgb, logo_alpha])
        self.splash_logo_rgba = Image.fromarray(printed_rgba, mode="RGBA")

        # Create a hand-inked Comic Sketch version of the official logo (ink outlines + halftone dots)
        sketch_rgba = np.zeros_like(logo_arr)
        sketch_rgba[:, :, 0] = RGB_INK_BLACK[0]
        sketch_rgba[:, :, 1] = RGB_EMERALD_PRI[1]
        sketch_rgba[:, :, 2] = RGB_INK_BLACK[2]
        sketch_alpha = np.clip(
            logo_edges_dil.astype(np.float32) * 255.0 + (logo_alpha.astype(np.float32) * ht_logo * 0.55),
            0, 255,
        ).astype(np.uint8)
        sketch_rgba[:, :, 3] = sketch_alpha
        self.splash_logo_sketch_rgba = Image.fromarray(sketch_rgba, mode="RGBA")

    def apply_comic_finish(self, frame_bgr: np.ndarray, draw_border: bool = True) -> np.ndarray:
        """Apply subtle Ben-Day halftone texture and clean comic ink edge (no golden frame)."""
        f = frame_bgr.astype(np.float32)
        ht = 0.94 + 0.06 * self.halftone[:, :, None]
        f = np.clip(f * ht, 0, 255).astype(np.uint8)
        if draw_border:
            cv2.rectangle(f, (0, 0), (self.w - 1, self.h - 1), BGR_INK_BLACK, thickness=12)
        return f

    def render_frame_at_time(self, t: float) -> np.ndarray:
        """Render exact frame at time `t` in [0.0, 14.0] seconds."""
        directions = ["top_down", "right_to_left", "diagonal"]

        def render_flip_segment(t_local: float, seg_dur: float, start_deck_idx: int, num_flips: int) -> np.ndarray:
            flip_dur = seg_dur / float(num_flips)
            flip_idx = min(int(t_local / flip_dur), num_flips - 1)
            local_p = (t_local - flip_idx * flip_dur) / flip_dur

            curr_card = self.flip_deck[(start_deck_idx + flip_idx) % len(self.flip_deck)]
            next_card = self.flip_deck[(start_deck_idx + flip_idx + 1) % len(self.flip_deck)]

            drift_card = pan_and_zoom_panel(curr_card, 1.0 + 0.05 * local_p, 0.5, 0.5, 0.0)
            if local_p < 0.28:
                return self.apply_comic_finish(drift_card)
            else:
                flip_p = ease_in_out_cubic((local_p - 0.28) / 0.72)
                d_mode = directions[(start_deck_idx + flip_idx) % len(directions)]
                warped_top, mask_top = warp_page_flip_3d(drift_card, flip_p, direction=d_mode)
                shadow_mask = cv2.GaussianBlur(mask_top, (45, 45), 18.0)
                shadow_factor = np.clip(1.0 - 0.65 * shadow_mask * (1.0 - mask_top), 0.28, 1.0)[:, :, None]
                under_shaded = (next_card.astype(np.float32) * shadow_factor).astype(np.uint8)
                m3 = mask_top[:, :, None]
                comp = (warped_top.astype(np.float32) * m3 + under_shaded.astype(np.float32) * (1.0 - m3)).astype(np.uint8)
                return self.apply_comic_finish(comp)

        if t < 1.7:
            return render_flip_segment(t, 1.7, start_deck_idx=0, num_flips=3)

        elif t < 3.7:
            p_myst = (t - 1.7) / 2.0
            base = pan_and_zoom_panel(self.flip_deck[2], 1.02 + 0.10 * p_myst, 0.5, 0.5, -1.2 + 2.0 * p_myst)
            s1, s2 = self.quote_pairs[0]
            out = render_comic_floating_quote_scene(base, s1, s2, reveal_progress=p_myst, layout_variant=0)
            return self.apply_comic_finish(out)

        elif t < 5.2:
            return render_flip_segment(t - 3.7, 1.5, start_deck_idx=3, num_flips=3)

        elif t < 7.2:
            p_myst = (t - 5.2) / 2.0
            base = pan_and_zoom_panel(self.flip_deck[5], 1.02 + 0.10 * p_myst, 0.5, 0.5, 1.2 - 2.0 * p_myst)
            s1, s2 = self.quote_pairs[1]
            out = render_comic_floating_quote_scene(base, s1, s2, reveal_progress=p_myst, layout_variant=1)
            return self.apply_comic_finish(out)

        elif t < 8.6:
            return render_flip_segment(t - 7.2, 1.4, start_deck_idx=6, num_flips=3)

        elif t < 10.5:
            p_myst = (t - 8.6) / 1.9
            base = pan_and_zoom_panel(self.flip_deck[8], 1.02 + 0.10 * p_myst, 0.5, 0.5, -1.0 + 1.8 * p_myst)
            s1, s2 = self.quote_pairs[2]
            out = render_comic_floating_quote_scene(base, s1, s2, reveal_progress=p_myst, layout_variant=0)
            return self.apply_comic_finish(out)

        elif t < 11.5:
            return render_flip_segment(t - 10.5, 1.0, start_deck_idx=9, num_flips=6)

        else:
            # -----------------------------------------------------------------
            # 11.5s - 14.0s: COMIC-ON-PAPER CHANNEL LOGO CLIMAX (70% Size, No Golden Frame)
            # The last comic page flips open onto the Antique Vellum Comic Page where
            # the official 'حواديت BUSINESS' logo is printed directly onto the paper.
            # -----------------------------------------------------------------
            p_brand = (t - 11.5) / 2.5

            # Blend from Comic Ink Sketch of the Logo -> Full Printed Comic-on-Paper Logo (`حواديت BUSINESS`)
            ink_to_color = float(np.clip((p_brand - 0.10) / 0.42, 0.0, 1.0))
            blended_logo_rgba = Image.blend(self.splash_logo_sketch_rgba, self.splash_logo_rgba, ink_to_color)

            # Print the logo directly onto the vellum comic page (zero drop shadow, flat on paper)
            page_pil = Image.fromarray(cv2.cvtColor(self.splash_vellum_base_bgr, cv2.COLOR_BGR2RGB)).convert("RGBA")
            lw, lh = blended_logo_rgba.size
            lx = (self.w - lw) // 2
            ly = (self.h - lh) // 2
            page_pil.alpha_composite(blended_logo_rgba, (lx, ly))
            page_with_logo_bgr = cv2.cvtColor(np.array(page_pil.convert("RGB")), cv2.COLOR_RGB2BGR)

            # Subtle camera settle across the comic page as it opens
            splash_with_logo = pan_and_zoom_panel(
                page_with_logo_bgr,
                zoom=1.06 - 0.06 * ease_out_cubic(min(1.0, p_brand * 1.2)),
                cx_ratio=0.5, cy_ratio=0.5, angle_deg=0.0,
            )

            # First 0.35s of the climax: the last comic page peels off in 3D to reveal the logo comic page underneath
            if p_brand < 0.24:
                flip_p = ease_in_out_cubic(p_brand / 0.24)
                warped_top, mask_top = warp_page_flip_3d(self.pages[3], flip_p, direction="top_down")
                shadow_mask = cv2.GaussianBlur(mask_top, (45, 45), 18.0)
                shadow_factor = np.clip(1.0 - 0.55 * shadow_mask * (1.0 - mask_top), 0.35, 1.0)[:, :, None]
                under_shaded = (splash_with_logo.astype(np.float32) * shadow_factor).astype(np.uint8)
                m3 = mask_top[:, :, None]
                comp = (warped_top.astype(np.float32) * m3 + under_shaded.astype(np.float32) * (1.0 - m3)).astype(np.uint8)
                return self.apply_comic_finish(comp, draw_border=False)

            return self.apply_comic_finish(splash_with_logo, draw_border=False)


def synthesize_marvel_intro_audio(wav_path: Path, duration: float = 14.0, sr: int = 48000) -> Path:
    """Synthesize a custom 48kHz stereo soundtrack with comic page flips, dark pulse, and 808 climax."""
    n_samples = int(duration * sr)
    t = np.linspace(0.0, duration, n_samples, endpoint=False)

    rng = np.random.default_rng(42)
    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    # 1. Deep Atmospheric Thriller Drone (D1 = 36.7Hz & D2 = 73.4Hz)
    drone_env = np.clip(t / 1.0, 0.0, 1.0) * np.clip((duration - t) / 0.8, 0.0, 1.0)
    drone = (0.18 * np.sin(2 * np.pi * 36.71 * t) + 0.10 * np.sin(2 * np.pi * 73.42 * t + 0.4)) * drone_env
    left += drone
    right += drone

    # 2. Driving 120 BPM Cinematic Pulse (every 0.5s)
    for beat_t in np.arange(0.0, 11.5, 0.5):
        idx0 = int(beat_t * sr)
        pulse_len = int(0.18 * sr)
        if idx0 + pulse_len < n_samples:
            lt = np.linspace(0, 0.18, pulse_len)
            freq_sweep = 95.0 * np.exp(-lt * 18.0) + 40.0
            phase = 2 * np.pi * np.cumsum(freq_sweep) / sr
            kick = 0.25 * np.sin(phase) * np.exp(-lt * 16.0)
            left[idx0 : idx0 + pulse_len] += kick
            right[idx0 : idx0 + pulse_len] += kick

    # 3. Comic Book Page-Flip Foley Bursts + Floating Strip Whooshes
    flip_times = [
        0.22, 0.78, 1.35,
        1.75, 2.02,                # Strip 1 & 2 float-in whooshes
        3.90, 4.40, 4.90,
        5.25, 5.52,                # Strip 1 & 2 float-in whooshes
        7.38, 7.85, 8.30,
        8.65, 8.92,                # Strip 1 & 2 float-in whooshes
        10.52, 10.68, 10.84, 11.00, 11.16, 11.32,
    ]
    for idx_f, ft in enumerate(flip_times):
        idx0 = int(ft * sr)
        flen = int(0.15 * sr)
        if idx0 + flen < n_samples:
            lt = np.linspace(0, 0.15, flen)
            noise = rng.normal(0, 1.0, flen)
            env = np.sin(np.pi * (lt / 0.15)) ** 1.8 * np.exp(-lt * 8.0)
            whoosh_mod = np.sin(2 * np.pi * (300 + 580 * (lt / 0.15)) * lt)
            burst = 0.28 * noise * env * (0.6 + 0.4 * whoosh_mod)
            pan = 0.3 + 0.4 * (idx_f % 2)
            left[idx0 : idx0 + flen] += burst * pan
            right[idx0 : idx0 + flen] += burst * (1.0 - pan)

    # 4. Mystery Quote Deep Impact Hits (t = 1.7s, 5.2s, 8.6s)
    for mt in [1.70, 5.20, 8.60]:
        idx0 = int(mt * sr)
        mlen = int(0.65 * sr)
        if idx0 + mlen < n_samples:
            lt = np.linspace(0, 0.65, mlen)
            sub_hit = 0.42 * np.sin(2 * np.pi * (55.0 * np.exp(-lt * 3.0) + 36.7) * lt) * np.exp(-lt * 4.5)
            metallic = 0.10 * np.sin(2 * np.pi * 880.0 * lt) * np.exp(-lt * 18.0)
            left[idx0 : idx0 + mlen] += sub_hit + metallic
            right[idx0 : idx0 + mlen] += sub_hit + metallic * 0.8

    # 5. Climax Marvel Convergence Impact & Golden Chord (t = 11.5s)
    idx_c = int(11.50 * sr)
    clen = n_samples - idx_c
    if clen > 0:
        lt = np.linspace(0, clen / sr, clen)
        sub_drop = 0.48 * np.sin(2 * np.pi * (48.0 * np.exp(-lt * 1.5) + 36.71) * lt) * np.exp(-lt * 1.4)
        chord_freqs = [146.83, 185.00, 220.00, 293.66, 329.63, 440.00]
        chord = np.zeros(clen, dtype=np.float64)
        for cf in chord_freqs:
            chord += 0.06 * np.sin(2 * np.pi * cf * lt) * np.exp(-lt * 0.9)
        bell_env = np.exp(-lt * 3.5)
        bell = 0.14 * np.sin(2 * np.pi * 1174.66 * lt) * bell_env

        left[idx_c:] += sub_drop + chord + bell
        right[idx_c:] += sub_drop + chord * 0.95 + bell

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


def build_marvel_comic_intro():
    art_dir = Path(r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a")
    raw_candidates = [
        ("comic_page_1_boardroom_war_fixed_1794144637115.jpg", "comic_page_1_boardroom_war.jpg", [
            "اجتماع طارئ!\nالأسهم بتنهار!",
            "شوفولي حل\nحالاً!",
            "وقف التداول\nفوراً!",
            "كارثة!",
            "الصفقة لازم تتم\nالنهاردة",
            "هاحاول\nبكل الطرق",
            "صفقة الفجر\nتمت بالكامل!",
            "احرق الملفات!",
        ]),
        ("comic_page_2_crisis_and_grind_1793963051374.jpg", "comic_page_2_crisis_and_grind.jpg", [
            "مقر الشركة // ١:٤٧ ص",
            "ضاعت الشركة\nفي ليلة واحدة!",
            "غرفة الطوارئ // ٢:١٥ ص",
            "السيرفرات بتقع!\nالحقوا النظام!",
            "كواليس الأزمة",
            "راجعوا كل\nالحسابات فوراً!",
            "أمرك يا فندم!",
        ]),
        ("comic_page_3_eureka_and_launch_1793963073778.jpg", "comic_page_3_eureka_and_launch.jpg", [
            "معمل الابتكار",
            "لقينا الفكرة\nاللي هتغير السوق!",
            "معادلة المليار\nدولار!",
            "يوم الإطلاق",
            "ليلة التاريخ!",
            "المستقبل يبدأ\nالنهاردة!",
            "قيمة الشركة\nتخطت المليار!",
            "اكتساح شامل!",
            "نجحنا يا أبطال!",
        ]),
        ("comic_page_4_empire_mosaic_1793963100578.jpg", "comic_page_4_empire_mosaic.jpg", []),
    ]

    comics_dir = Path("media/branding/comics")
    comics_dir.mkdir(parents=True, exist_ok=True)
    comic_files = []

    for src_name, dst_name, dialogues in raw_candidates:
        src_path = art_dir / src_name
        dst_path = art_dir / dst_name
        if not src_path.exists() and dst_path.exists():
            src_path = dst_path
        img = cv2.imread(str(src_path))
        if img is None:
            raise FileNotFoundError(f"Missing comic page: {src_path}")
        img_1080 = cv2.resize(img, (1920, 1080), interpolation=cv2.INTER_LANCZOS4)
        # First letter the blank speech bubbles, then harmonize the entire comic page to the Brand Palette
        if dialogues:
            img_1080 = letter_comic_bubbles(img_1080, dialogues)
        img_1080 = harmonize_comic_to_brand_palette(img_1080)
        cv2.imwrite(str(dst_path), img_1080, [cv2.IMWRITE_JPEG_QUALITY, 95])
        cv2.imwrite(str(comics_dir / dst_name), img_1080, [cv2.IMWRITE_JPEG_QUALITY, 95])
        comic_files.append(dst_path)

    engine = MarvelBusinessIntroEngine(comic_files)

    out_dir = Path("media/filmora_exports/motion_graphics")
    out_dir.mkdir(parents=True, exist_ok=True)
    silent_mp4 = out_dir / "marvel_business_intro_silent.mp4"
    wav_path = out_dir / "marvel_business_intro_audio.wav"
    final_mp4 = out_dir / "hawadeet_marvel_comic_intro_14s.mp4"
    art_mp4 = art_dir / "hawadeet_marvel_comic_intro_14s.mp4"

    print("1. Synthesizing 48kHz Stereo Sound Design (Page Flips + Floating Strip Whooshes + 808 Drop)...")
    synthesize_marvel_intro_audio(wav_path, duration=engine.duration)

    print("2. Rendering 420 frames (14.0s @ 30fps) of Brand-Compliant Marvel Comic Flip-Book Intro...")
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

    print("3. Multiplexing Video + Synchronized Audio into Master MP4...")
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
    print(f"Master Video saved to: {final_mp4}")

    # 4. Export 6 Keyframe Stills + 3x2 Storyboard Grid (using Brand Gold & Emerald labels!)
    sample_times = [
        (0.40, "1. 3D Page Flip: Boardroom Showdown"),
        (2.65, "2. Floating Comic Strips 1: Human Drama"),
        (4.20, "3. 3D Page Flip: 2AM Crisis & War Room"),
        (6.15, "4. Floating Comic Strips 2: Midnight Call"),
        (9.50, "5. Floating Comic Strips 3: Story & Number"),
        (13.00, "6. Climax: Comic Splash Brand Logo"),
    ]
    tw, th = 640, 360
    grid = np.zeros((th * 2, tw * 3, 3), dtype=np.uint8)

    for idx, (st, label) in enumerate(sample_times):
        f_bgr = engine.render_frame_at_time(st)
        kf_path = art_dir / f"marvel_intro_kf_{idx+1}.jpg"
        cv2.imwrite(str(kf_path), f_bgr, [cv2.IMWRITE_JPEG_QUALITY, 95])

        r = idx // 3
        c = idx % 3
        small = cv2.resize(f_bgr, (tw, th), interpolation=cv2.INTER_AREA)
        cv2.rectangle(small, (0, 0), (tw, 42), BGR_EMERALD_DARK, -1)
        cv2.line(small, (0, 42), (tw, 42), BGR_GOLD_PRIMARY, 2)
        cv2.putText(small, label, (14, 29), cv2.FONT_HERSHEY_SIMPLEX, 0.65, BGR_GOLD_PRIMARY, 2)
        grid[r * th : (r + 1) * th, c * tw : (c + 1) * tw] = small

    grid_path = art_dir / "marvel_comic_intro_storyboard.jpg"
    cv2.imwrite(str(grid_path), grid, [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(f"Saved 6-panel storyboard to: {grid_path}")


if __name__ == "__main__":
    build_marvel_comic_intro()
