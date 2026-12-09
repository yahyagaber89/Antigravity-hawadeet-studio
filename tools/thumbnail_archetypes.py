"""Archetype-Aware Visual Props & Thumbnail Compositor for Hawadeet Business.

Implements all 12 proven YouTube thumbnail archetypes from the studio training
guideline (docs/thumbnail_design_guidelines.md) using supersampled vector drawing,
Highlight Yellow focal pills, Market Crimson circles/curved arrows, 2.5D tilted
SEC/forensic dossier cards, VS showdown panels, and massive number lockups.
"""

from __future__ import annotations

import logging
import math
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import arabic_reshaper
from bidi.algorithm import get_display
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

logger = logging.getLogger("studio.tools.thumbnail_archetypes")

ARCHETYPE_CATALOG: Dict[int, Dict[str, str]] = {
    1: {"slug": "face_text", "name_ar": "الوش + النص", "name_en": "Face + Text", "portrait_mode": "direct"},
    2: {"slug": "pointing", "name_ar": "الإشارة للعنصر", "name_en": "Pointing at Element", "portrait_mode": "pointing"},
    3: {"slug": "center_face", "name_ar": "الوش في النص", "name_en": "Centered Face + Flanking Text", "portrait_mode": "center"},
    4: {"slug": "top_banner", "name_ar": "البانر العلوي", "name_en": "Top Full-Width Banner", "portrait_mode": "direct"},
    5: {"slug": "hero_object", "name_ar": "العنصر البطل", "name_en": "Hero Object (No Face)", "portrait_mode": "none"},
    6: {"slug": "before_after", "name_ar": "قبل / بعد", "name_en": "Before / After Split", "portrait_mode": "direct"},
    7: {"slug": "vs_showdown", "name_ar": "المواجهة VS", "name_en": "VS Showdown", "portrait_mode": "direct"},
    8: {"slug": "massive_number", "name_ar": "الرقم الضخم", "name_en": "Massive Number", "portrait_mode": "direct"},
    9: {"slug": "reaction_screenshot", "name_ar": "رد الفعل + السكرين شوت", "name_en": "Reaction + Forensic Dossier", "portrait_mode": "direct"},
    10: {"slug": "circle_arrow", "name_ar": "الدايرة والسهم", "name_en": "Red Circle & Curved Arrow", "portrait_mode": "direct"},
    11: {"slug": "three_choices", "name_ar": "التلات خيارات", "name_en": "3 Choices Ranking", "portrait_mode": "direct"},
    12: {"slug": "time_promise", "name_ar": "الوعد الزمني", "name_en": "Time Promise", "portrait_mode": "pointing"},
}

SLUG_TO_ID: Dict[str, int] = {meta["slug"]: idx for idx, meta in ARCHETYPE_CATALOG.items()}

PALETTE = {
    "emerald": (13, 59, 42),
    "obsidian": (9, 20, 16),
    "slate": (15, 23, 42),
    "slate_border": (45, 62, 80),
    "gold": (212, 175, 55),
    "highlight_yellow": (250, 204, 21),
    "crimson": (220, 38, 38),
    "parchment": (245, 242, 235),
    "ivory": (246, 244, 238),
    "muted": (148, 163, 184),
    "dark_ink": (10, 16, 20),
}

_RESHAPER = arabic_reshaper.ArabicReshaper(
    {
        "use_unshaped_instead_of_isolated": True,
        "delete_harakat": True,
        "delete_tatweel": False,
    }
)


def shape_text(text: str) -> str:
    """Shape Arabic strings while keeping pure Latin/numeric tokens intact."""
    if not text:
        return ""
    has_ar = any("\u0600" <= c <= "\u06FF" or "\u0750" <= c <= "\u077F" for c in text)
    if not has_ar:
        return text
    return get_display(_RESHAPER.reshape(text), base_dir="R")


def resolve_archetype_id(archetype: Any) -> int:
    """Normalize archetype id or slug into integer 1..12 (defaults to 10)."""
    if isinstance(archetype, int) and 1 <= archetype <= 12:
        return archetype
    if isinstance(archetype, str):
        stripped = archetype.strip().lower()
        if stripped.isdigit() and 1 <= int(stripped) <= 12:
            return int(stripped)
        if stripped in SLUG_TO_ID:
            return SLUG_TO_ID[stripped]
    return 10


def _draw_shadowed_text(
    draw: ImageDraw.ImageDraw,
    xy: Tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int, int],
    stroke_weld: int = 1,
    shadow: bool = True,
) -> Tuple[int, int, int, int]:
    """Draw seam-welded Arabic/Latin text with soft drop shadow and return bbox."""
    shaped = shape_text(text)
    x, y = xy
    if shadow:
        for dx, dy, alpha in [(8, 10, 165), (4, 5, 220)]:
            draw.text(
                (x + dx, y + dy),
                shaped,
                font=font,
                fill=(0, 0, 0, alpha),
                stroke_width=stroke_weld,
                stroke_fill=(0, 0, 0, alpha),
            )
    draw.text(
        (x, y),
        shaped,
        font=font,
        fill=fill,
        stroke_width=stroke_weld,
        stroke_fill=fill if stroke_weld > 0 else None,
    )
    bb = draw.textbbox((x, y), shaped, font=font, stroke_width=stroke_weld)
    return (int(bb[0]), int(bb[1]), int(bb[2] - bb[0]), int(bb[3] - bb[1]))


def _measure_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    stroke_weld: int = 1,
) -> Tuple[int, int]:
    """Return rendered (width, height) of shaped text."""
    bb = draw.textbbox((0, 0), shape_text(text), font=font, stroke_width=stroke_weld)
    return int(bb[2] - bb[0]), int(bb[3] - bb[1])


def _draw_highlight_pill(
    layer: Image.Image,
    x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    bg_color: Tuple[int, int, int] = PALETTE["highlight_yellow"],
    text_color: Tuple[int, int, int] = PALETTE["dark_ink"],
    pad_x: int = 24,
    pad_y: int = 10,
    radius: int = 14,
) -> Tuple[int, int, int, int]:
    """Render a high-contrast marker pill behind key hook text or timestamp badges."""
    draw = ImageDraw.Draw(layer)
    shaped = shape_text(text)
    bb = draw.textbbox((0, 0), shaped, font=font, stroke_width=1)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pw, ph = int(tw + pad_x * 2), int(th + pad_y * 2 + 6)

    # Drop shadow behind pill
    shadow_layer = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow_layer)
    s_draw.rounded_rectangle([x + 6, y + 8, x + pw + 6, y + ph + 8], radius=radius, fill=(0, 0, 0, 175))
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=8))
    layer.alpha_composite(shadow_layer)

    draw = ImageDraw.Draw(layer)
    draw.rounded_rectangle([x, y, x + pw, y + ph], radius=radius, fill=bg_color + (255,))
    tx = x + pad_x - bb[0]
    ty = y + pad_y - bb[1] + 2
    draw.text(
        (tx, ty),
        shaped,
        font=font,
        fill=text_color + (255,),
        stroke_width=1,
        stroke_fill=text_color + (255,),
    )
    return (x, y, pw, ph)


def _split_hook_lines(hook: str, highlight_phrase: Optional[str] = None) -> Tuple[str, str]:
    """Split a 3-4 word headline cleanly without scrambling middle Arabic word order."""
    clean = " ".join((hook or "أسرار الصفقة").strip().split())
    words = clean.split(" ")
    if highlight_phrase and highlight_phrase.strip():
        hp = highlight_phrase.strip()
        if clean == hp:
            return ("", hp)
        if clean.endswith(" " + hp):
            return (clean[: -len(hp)].strip(" -:|"), hp)
        if clean.startswith(hp + " "):
            return (clean[len(hp) :].strip(" -:|"), hp)
        return (clean, hp)
    if len(words) >= 3:
        return (" ".join(words[:-1]), words[-1])
    if len(words) == 2:
        return (words[0], words[1])
    return ("", clean)


def _paste_card_with_shadow(
    canvas: Image.Image,
    card: Image.Image,
    x: int,
    y: int,
    tilt_deg: float = 0.0,
) -> Tuple[int, int, int, int]:
    """Composite an RGBA card with soft 2.5D ambient occlusion shadow and optional tilt."""
    target = card.rotate(tilt_deg, resample=Image.Resampling.BICUBIC, expand=True) if abs(tilt_deg) > 0.1 else card
    cw, ch = target.size
    shadow = Image.new("RGBA", (cw + 60, ch + 60), (0, 0, 0, 0))
    alpha = target.split()[3]
    shadow.paste((0, 0, 0, 185), (30, 34), alpha)
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=16))
    canvas.alpha_composite(shadow, (max(0, x - 20), max(0, y - 16)))
    canvas.alpha_composite(target, (x, y))
    return (x, y, cw, ch)


def _load_optional_prop_logo(logo_path: Optional[str], max_dim: int = 110) -> Optional[Image.Image]:
    """Load raster company/archival asset (PNG/JPG/WEBP) safely for card badging."""
    if not logo_path:
        return None
    p = Path(logo_path)
    if not p.exists() or p.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
        return None
    try:
        im = Image.open(p).convert("RGBA")
        rgb_arr = np.asarray(im.convert("RGB"), dtype=np.float32)
        if float(rgb_arr.mean()) < 45.0 and float(rgb_arr.std()) < 18.0:
            # Skip dark test-mode dummy wireframe placeholders
            return None
        scale = min(max_dim / max(1, im.width), max_dim / max(1, im.height))
        return im.resize((max(16, int(im.width * scale)), max(16, int(im.height * scale))), Image.Resampling.LANCZOS)
    except Exception:
        return None


def _draw_left_scrim(layer: Image.Image, strength: float = 0.78, width_ratio: float = 0.62) -> None:
    """Apply smooth directional dark emerald/obsidian wash across text side."""
    bw, bh = layer.size
    limit = int(bw * width_ratio)
    x_grid = np.linspace(1.0, 0.0, limit, dtype=np.float32) ** 1.35
    alpha_cols = np.clip(x_grid * strength * 238.0, 0, 238).astype(np.uint8)
    scrim = np.zeros((bh, bw, 4), dtype=np.uint8)
    scrim[:, :limit, 0] = 9
    scrim[:, :limit, 1] = 20
    scrim[:, :limit, 2] = 16
    scrim[:, :limit, 3] = alpha_cols[np.newaxis, :]
    layer.alpha_composite(Image.fromarray(scrim, mode="RGBA"))


def _draw_chart_card(
    width: int,
    height: int,
    trend: str,
    topic_label: str,
    metric_label: str,
    get_font_fn: Callable[[str, int], ImageFont.FreeTypeFont],
    with_circle_arrow: bool = True,
) -> Image.Image:
    """Supersampled (2x) financial terminal card with optional red circle & curved arrow."""
    s = 2
    sw, sh = width * s, height * s
    card = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)

    # Dark slate glass card with subtle bullion gold trim
    d.rounded_rectangle([0, 0, sw - 1, sh - 1], radius=24 * s, fill=(11, 20, 26, 235), outline=(212, 175, 55, 220), width=3 * s)
    d.rounded_rectangle([0, 0, sw - 1, 56 * s], radius=24 * s, fill=(15, 32, 30, 250))
    d.rectangle([0, 32 * s, sw - 1, 56 * s], fill=(15, 32, 30, 250))
    d.line([(0, 56 * s), (sw, 56 * s)], fill=(212, 175, 55, 190), width=2 * s)

    f_hdr = get_font_fn("Cairo-Bold.ttf", 22 * s)
    f_metric = get_font_fn("Cairo-Black.ttf", 34 * s)
    _draw_shadowed_text(d, (28 * s, 12 * s), f"{topic_label.upper()} // VALUATION", f_hdr, PALETTE["gold"] + (255,), stroke_weld=0, shadow=False)
    mw, _ = _measure_text(d, metric_label, f_metric, stroke_weld=1)
    _draw_shadowed_text(d, (sw - mw - 28 * s, 6 * s), metric_label, f_metric, PALETTE["highlight_yellow"] + (255,), stroke_weld=1, shadow=False)

    # Subtle technical grid
    gx0, gy0, gx1, gy1 = 44 * s, 82 * s, sw - 44 * s, sh - 36 * s
    for r in range(4):
        gy = int(gy0 + (gy1 - gy0) * r / 3)
        d.line([(gx0, gy), (gx1, gy)], fill=(45, 70, 68, 120), width=1 * s)
    for c in range(6):
        gx = int(gx0 + (gx1 - gx0) * c / 5)
        d.line([(gx, gy0), (gx, gy1)], fill=(45, 70, 68, 90), width=1 * s)

    # Stock curve points
    if trend == "crash":
        norm_pts = [(0.0, 0.72), (0.18, 0.62), (0.36, 0.25), (0.50, 0.16), (0.62, 0.28), (0.76, 0.68), (0.94, 0.88)]
        focus_idx = 5
        curve_col = PALETTE["crimson"] + (255,)
    elif trend == "volatile":
        norm_pts = [(0.0, 0.80), (0.20, 0.55), (0.38, 0.70), (0.55, 0.22), (0.72, 0.48), (0.90, 0.14)]
        focus_idx = 3
        curve_col = PALETTE["highlight_yellow"] + (255,)
    else:  # surge / buyout spike
        norm_pts = [(0.0, 0.86), (0.22, 0.78), (0.40, 0.66), (0.56, 0.54), (0.70, 0.24), (0.86, 0.16), (0.96, 0.14)]
        focus_idx = 4
        curve_col = (52, 211, 153, 255)

    pts = [(int(gx0 + nx * (gx1 - gx0)), int(gy0 + ny * (gy1 - gy0))) for nx, ny in norm_pts]

    # Translucent fill under curve
    poly_pts = pts + [(pts[-1][0], gy1), (pts[0][0], gy1)]
    fill_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    ImageDraw.Draw(fill_layer).polygon(poly_pts, fill=(curve_col[0], curve_col[1], curve_col[2], 45))
    card.alpha_composite(fill_layer)
    d = ImageDraw.Draw(card)

    # Thick crisp trendline + inflection node
    d.line(pts, fill=curve_col, width=8 * s, joint="curve")
    fx, fy = pts[focus_idx]
    d.ellipse([fx - 12 * s, fy - 12 * s, fx + 12 * s, fy + 12 * s], fill=PALETTE["ivory"] + (255,), outline=PALETTE["crimson"] + (255,), width=4 * s)

    if with_circle_arrow:
        # Bold Crimson hand-drawn focus ellipse around inflection anomaly (Archetype 10)
        rx, ry = 74 * s, 58 * s
        circle_overlay = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        cd = ImageDraw.Draw(circle_overlay)
        cd.arc([fx - rx, fy - ry, fx + rx, fy + ry], start=10, end=370, fill=PALETTE["crimson"] + (245,), width=11 * s)
        cd.arc([fx - rx - 4 * s, fy - ry + 3 * s, fx + rx + 4 * s, fy + ry - 3 * s], start=15, end=340, fill=(255, 110, 110, 190), width=4 * s)
        card.alpha_composite(circle_overlay)
        d = ImageDraw.Draw(card)

        # Curved vector crimson arrow pointing onto the circle from left-above
        ax0, ay0 = max(gx0 + 30 * s, fx - 215 * s), max(gy0 + 25 * s, fy - 95 * s)
        ax_ctrl, ay_ctrl = (ax0 + fx) // 2 + 25 * s, min(ay0, fy) - 60 * s
        ax1, ay1 = fx - rx - 8 * s, fy - 12 * s
        curve = []
        for t_i in range(25):
            t = t_i / 24.0
            bx = (1 - t) ** 2 * ax0 + 2 * (1 - t) * t * ax_ctrl + t ** 2 * ax1
            by = (1 - t) ** 2 * ay0 + 2 * (1 - t) * t * ay_ctrl + t ** 2 * ay1
            curve.append((bx, by))
        d.line(curve, fill=PALETTE["crimson"] + (255,), width=11 * s, joint="curve")
        # Arrowhead oriented along final tangent segment
        vx, vy = curve[-1][0] - curve[-3][0], curve[-1][1] - curve[-3][1]
        ang = math.atan2(vy, vx)
        head_len = 34 * s
        p_tip = (ax1 + 8 * s * math.cos(ang), ay1 + 8 * s * math.sin(ang))
        p_left = (p_tip[0] - head_len * math.cos(ang - 0.52), p_tip[1] - head_len * math.sin(ang - 0.52))
        p_right = (p_tip[0] - head_len * math.cos(ang + 0.52), p_tip[1] - head_len * math.sin(ang + 0.52))
        d.polygon([p_tip, p_left, p_right], fill=PALETTE["crimson"] + (255,))

    return card.resize((width, height), Image.Resampling.LANCZOS)


def _draw_forensic_dossier_card(
    width: int,
    height: int,
    doc_title: str,
    quote_line: str,
    highlight_metric: str,
    get_font_fn: Callable[[str, int], ImageFont.FreeTypeFont],
    logo_img: Optional[Image.Image] = None,
) -> Image.Image:
    """Render a 2.5D realistic SEC / memo screenshot card with Yellow Highlighter sweep (Archetype 9)."""
    s = 2
    sw, sh = width * s, height * s
    card = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)

    # Ivory executive paper base + slate header bar
    d.rounded_rectangle([0, 0, sw - 1, sh - 1], radius=22 * s, fill=PALETTE["ivory"] + (255,), outline=(180, 175, 165, 255), width=2 * s)
    d.rounded_rectangle([0, 0, sw - 1, 66 * s], radius=22 * s, fill=PALETTE["slate"] + (255,))
    d.rectangle([0, 38 * s, sw - 1, 66 * s], fill=PALETTE["slate"] + (255,))
    d.line([(0, 66 * s), (sw, 66 * s)], fill=PALETTE["gold"] + (255,), width=4 * s)

    f_hdr = get_font_fn("Cairo-Bold.ttf", 22 * s)
    f_body = get_font_fn("Cairo-Black.ttf", 34 * s)
    f_tag = get_font_fn("Cairo-Black.ttf", 38 * s)

    _draw_shadowed_text(d, (28 * s, 16 * s), f"EXHIBIT A // {doc_title.upper()}", f_hdr, PALETTE["gold"] + (255,), stroke_weld=0, shadow=False)

    if logo_img is not None:
        li = logo_img.resize((88 * s, int(logo_img.height * (88 * s / max(1, logo_img.width)))), Image.Resampling.LANCZOS)
        card.alpha_composite(li, (sw - li.width - 28 * s, 90 * s))
        d = ImageDraw.Draw(card)

    # Faint redacted document skeleton bars above main quote
    d.rounded_rectangle([32 * s, 96 * s, int(sw * 0.58), 116 * s], radius=6 * s, fill=(203, 213, 225, 255))
    d.rounded_rectangle([32 * s, 130 * s, int(sw * 0.44), 146 * s], radius=6 * s, fill=(215, 222, 232, 255))

    # Smoking-gun yellow highlighter sweep band + crisp dark ink quote
    hl_y = 182 * s
    hl_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    ImageDraw.Draw(hl_layer).rounded_rectangle([26 * s, hl_y, sw - 28 * s, hl_y + 72 * s], radius=10 * s, fill=(250, 204, 21, 215))
    card.alpha_composite(hl_layer)
    d = ImageDraw.Draw(card)

    qw, _ = _measure_text(d, quote_line, f_body, stroke_weld=1)
    qx = max(38 * s, sw - 46 * s - qw) if any("\u0600" <= c <= "\u06FF" for c in quote_line) else 42 * s
    _draw_shadowed_text(d, (qx, hl_y + 10 * s), quote_line, f_body, PALETTE["dark_ink"] + (255,), stroke_weld=1, shadow=False)

    # Crimson/Obsidian Bottom Forensic Metric Seal
    box_y = sh - 118 * s
    d.rounded_rectangle([28 * s, box_y, sw - 28 * s, sh - 26 * s], radius=14 * s, fill=(254, 242, 242, 255), outline=PALETTE["crimson"] + (255,), width=4 * s)
    mw, _ = _measure_text(d, highlight_metric, f_tag, stroke_weld=1)
    _draw_shadowed_text(d, ((sw - mw) // 2, box_y + 18 * s), highlight_metric, f_tag, PALETTE["crimson"] + (255,), stroke_weld=1, shadow=False)

    return card.resize((width, height), Image.Resampling.LANCZOS)


def _draw_vs_or_before_after_panel(
    width: int,
    height: int,
    mode: str,
    left_label: str,
    right_label: str,
    get_font_fn: Callable[[str, int], ImageFont.FreeTypeFont],
    logo_img: Optional[Image.Image] = None,
) -> Image.Image:
    """Render VS Showdown (Archetype 7) or Before/After Transformation Panel (Archetype 6)."""
    s = 2
    sw, sh = width * s, height * s
    card = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)

    mid = sw // 2
    gap = 12 * s
    f_lbl = get_font_fn("Cairo-Black.ttf", 48 * s)
    f_sub = get_font_fn("Cairo-Bold.ttf", 24 * s)
    f_badge = get_font_fn("Cairo-Black.ttf", 38 * s)

    if mode == "vs":
        c_left = (14, 52, 42, 240)
        b_left = PALETTE["gold"] + (235,)
        c_right = (65, 16, 22, 240)
        b_right = PALETTE["crimson"] + (235,)
        top_l, top_r = "ENTITY A", "RIVAL B"
        center_txt = "VS"
        badge_col = PALETTE["highlight_yellow"]
    else:
        c_left = (28, 34, 44, 240)
        b_left = (120, 130, 145, 220)
        c_right = (13, 59, 42, 245)
        b_right = PALETTE["gold"] + (245,)
        top_l, top_r = "قبل", "بعد"
        center_txt = "->"
        badge_col = PALETTE["gold"]

    d.rounded_rectangle([0, 0, mid - gap, sh - 1], radius=22 * s, fill=c_left, outline=b_left, width=4 * s)
    d.rounded_rectangle([mid + gap, 0, sw - 1, sh - 1], radius=22 * s, fill=c_right, outline=b_right, width=4 * s)

    # Optional brand logo on left card
    if logo_img is not None:
        li = logo_img.resize((72 * s, int(logo_img.height * (72 * s / max(1, logo_img.width)))), Image.Resampling.LANCZOS)
        card.alpha_composite(li, (28 * s, 26 * s))
        d = ImageDraw.Draw(card)

    tl_w, _ = _measure_text(d, top_l, f_sub, stroke_weld=1)
    tr_w, _ = _measure_text(d, top_r, f_sub, stroke_weld=1)
    _draw_shadowed_text(d, ((mid - gap - tl_w) // 2, 34 * s), top_l, f_sub, PALETTE["muted"] + (255,), stroke_weld=1, shadow=False)
    _draw_shadowed_text(d, (mid + gap + (sw - mid - gap - tr_w) // 2, 34 * s), top_r, f_sub, PALETTE["highlight_yellow"] + (255,), stroke_weld=1, shadow=False)

    def _fit_panel_font(txt: str, base_sz: int, max_w: int) -> ImageFont.FreeTypeFont:
        f_try = get_font_fn("Cairo-Black.ttf", base_sz)
        tw, _ = _measure_text(d, txt, f_try, stroke_weld=1)
        if tw <= max_w or tw <= 0:
            return f_try
        return get_font_fn("Cairo-Black.ttf", max(28 * s, int(base_sz * (max_w / tw) * 0.92)))

    f_lbl_l = _fit_panel_font(left_label, 48 * s, mid - gap - 90 * s)
    f_lbl_r = _fit_panel_font(right_label, 48 * s, (sw - mid - gap) - 90 * s)
    lw, _ = _measure_text(d, left_label, f_lbl_l, stroke_weld=1)
    rw, _ = _measure_text(d, right_label, f_lbl_r, stroke_weld=1)
    _draw_shadowed_text(d, ((mid - gap - lw) // 2, sh // 2 - 22 * s), left_label, f_lbl_l, PALETTE["parchment"] + (255,), stroke_weld=1)
    _draw_shadowed_text(d, (mid + gap + (sw - mid - gap - rw) // 2, sh // 2 - 22 * s), right_label, f_lbl_r, PALETTE["highlight_yellow"] + (255,), stroke_weld=1)

    # Central glowing dashed VS seam + circular badge
    r = 48 * s
    cx, cy = mid, sh // 2
    for dy in range(28 * s, sh - 28 * s, 26 * s):
        d.line([(cx, dy), (cx, min(sh - 28 * s, dy + 14 * s))], fill=(250, 204, 21, 175), width=4 * s)
    d.ellipse([cx - r - 6 * s, cy - r - 6 * s, cx + r + 6 * s, cy + r + 6 * s], fill=PALETTE["obsidian"] + (255,))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=badge_col + (255,))
    cw, ch = _measure_text(d, center_txt, f_badge, stroke_weld=1)
    c_bb = d.textbbox((0, 0), shape_text(center_txt), font=f_badge, stroke_width=1)
    _draw_shadowed_text(d, (cx - (c_bb[2] + c_bb[0]) // 2, cy - (c_bb[3] + c_bb[1]) // 2), center_txt, f_badge, PALETTE["dark_ink"] + (255,), stroke_weld=1, shadow=False)

    return card.resize((width, height), Image.Resampling.LANCZOS)


def _draw_three_choices_card(
    width: int,
    height: int,
    items: List[str],
    get_font_fn: Callable[[str, int], ImageFont.FreeTypeFont],
) -> Image.Image:
    """Render 3 comparative verdict columns (Archetype 11)."""
    s = 2
    sw, sh = width * s, height * s
    card = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    col_w = (sw - 36 * s) // 3
    f_mark = get_font_fn("Cairo-Black.ttf", 48 * s)
    f_txt = get_font_fn("Cairo-Bold.ttf", 28 * s)
    styles = [
        ((55, 16, 22, 235), PALETTE["crimson"], "X"),
        ((24, 34, 46, 235), PALETTE["muted"], "--"),
        ((14, 62, 44, 245), PALETTE["highlight_yellow"], "WIN"),
    ]
    labels = (items + ["فشل", "منافسة", "الرابح"])[:3]
    for idx in range(3):
        x0 = idx * (col_w + 18 * s)
        bg, accent, mark = styles[idx]
        d.rounded_rectangle([x0, 0, x0 + col_w, sh - 1], radius=18 * s, fill=bg, outline=accent + (240,), width=4 * s)
        mw, _ = _measure_text(d, mark, f_mark, stroke_weld=1)
        _draw_shadowed_text(d, (x0 + (col_w - mw) // 2, 34 * s), mark, f_mark, accent + (255,), stroke_weld=1, shadow=False)
        tw, _ = _measure_text(d, labels[idx], f_txt, stroke_weld=1)
        _draw_shadowed_text(d, (x0 + (col_w - tw) // 2, sh // 2 + 12 * s), labels[idx], f_txt, PALETTE["parchment"] + (255,), stroke_weld=1, shadow=False)
    return card.resize((width, height), Image.Resampling.LANCZOS)


def _draw_stopwatch_badge(
    size: int,
    get_font_fn: Callable[[str, int], ImageFont.FreeTypeFont],
    time_label: str,
) -> Image.Image:
    """Render sleek vector stopwatch emblem + time promise for Archetype 12."""
    s = 2
    ss = size * s
    im = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = ss // 2, int(ss * 0.56)
    r = int(ss * 0.36)
    d.rectangle([cx - 18 * s, cy - r - 26 * s, cx + 18 * s, cy - r + 4 * s], fill=PALETTE["gold"] + (255,))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PALETTE["slate"] + (245,), outline=PALETTE["highlight_yellow"] + (255,), width=10 * s)
    d.line([(cx, cy), (cx + int(r * 0.58), cy - int(r * 0.42))], fill=PALETTE["crimson"] + (255,), width=8 * s)
    d.ellipse([cx - 8 * s, cy - 8 * s, cx + 8 * s, cy + 8 * s], fill=PALETTE["highlight_yellow"] + (255,))
    f_t = get_font_fn("Cairo-Black.ttf", 30 * s)
    tw, _ = _measure_text(d, time_label, f_t, stroke_weld=1)
    _draw_shadowed_text(d, (cx - tw // 2, cy + int(r * 0.28)), time_label, f_t, PALETTE["parchment"] + (255,), stroke_weld=1, shadow=False)
    return im.resize((size, size), Image.Resampling.LANCZOS)


def render_archetype_overlay(
    archetype_id: int,
    hook_arabic: str,
    topic: str,
    get_font_fn: Callable[[str, int], ImageFont.FreeTypeFont],
    canvas_size: Tuple[int, int] = (1920, 1080),
    highlight_phrase: Optional[str] = None,
    hero_number: str = "$27.7B",
    dossier_quote: str = "$27.7B ACQUISITION CLAUSE",
    vs_entities: Optional[List[str]] = None,
    chart_trend: str = "surge",
    prop_image_path: Optional[str] = None,
    font_scale: float = 1.0,
    vignette_strength: float = 0.78,
) -> Image.Image:
    """Render full RGBA overlay layer tailored to any of the 12 PDF thumbnail archetypes.

    Attaches accurate DOM bounding boxes to `layer.info["layout_boxes"]`.
    """
    arch_id = resolve_archetype_id(archetype_id)
    bw, bh = canvas_size
    layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    boxes: Dict[str, Tuple[int, int, int, int]] = {}
    clean_topic = topic.replace("حدوتة", "").strip() or "HAWADEET"
    logo_img = _load_optional_prop_logo(prop_image_path, max_dim=115)

    # Scrim placement depends on whether portrait is right, center, or omitted
    if arch_id == 3:
        _draw_left_scrim(layer, strength=vignette_strength * 0.65, width_ratio=0.45)
    elif arch_id == 4:
        _draw_left_scrim(layer, strength=vignette_strength * 0.60, width_ratio=0.58)
    elif arch_id == 5:
        _draw_left_scrim(layer, strength=vignette_strength * 0.80, width_ratio=1.0)
    else:
        _draw_left_scrim(layer, strength=vignette_strength, width_ratio=0.62)

    draw = ImageDraw.Draw(layer)
    f_hook_lg = get_font_fn("Cairo-Black.ttf", int(bh * 0.088 * font_scale))
    f_hook_md = get_font_fn("Cairo-Black.ttf", int(bh * 0.072 * font_scale))
    f_pill = get_font_fn("Cairo-Black.ttf", int(bh * 0.076 * font_scale))
    f_kicker = get_font_fn("Cairo-Bold.ttf", int(bh * 0.036 * font_scale))
    f_huge = get_font_fn("Cairo-Black.ttf", int(bh * 0.175 * font_scale))

    upper_line, focus_line = _split_hook_lines(hook_arabic, highlight_phrase)
    left_x = int(bw * 0.055)

    # Helpers for crisp RTL-aligned left column (left_x .. left_x + 820)
    col_w = 820
    col_right = left_x + col_w

    def _fit_text_font(txt: str, font_name: str, base_px: int, max_w: int) -> ImageFont.FreeTypeFont:
        f_try = get_font_fn(font_name, base_px)
        tw, _ = _measure_text(draw, txt, f_try)
        if tw <= max_w or tw <= 0:
            return f_try
        scaled = max(36, int(base_px * (max_w / tw) * 0.96))
        return get_font_fn(font_name, scaled)

    def _right_x(txt: str, fnt: ImageFont.FreeTypeFont, pad_w: int = 0) -> int:
        tw, _ = _measure_text(draw, txt, fnt)
        return max(left_x, col_right - tw - pad_w)

    if arch_id == 4:
        # Archetype 4: Top Full-Width Banner
        banner_h = int(bh * 0.215)
        draw.rectangle([0, 0, bw, banner_h], fill=(9, 20, 16, 245))
        draw.line([(0, banner_h), (bw, banner_h)], fill=PALETTE["highlight_yellow"] + (255,), width=6)
        pb = _draw_highlight_pill(layer, left_x, 42, focus_line, f_hook_md)
        if upper_line:
            uw, _ = _measure_text(draw, upper_line, f_hook_md)
            ux = max(pb[0] + pb[2] + 32, bw - uw - 90)
            _draw_shadowed_text(ImageDraw.Draw(layer), (ux, 54), upper_line, f_hook_md, PALETTE["parchment"] + (255,))
        chart = _draw_chart_card(col_w, 420, chart_trend, clean_topic, hero_number, get_font_fn, with_circle_arrow=True)
        cb = _paste_card_with_shadow(layer, chart, left_x, int(bh * 0.44), tilt_deg=-1.5)
        boxes["subtitle"] = (left_x, 24, 340, 44)
        boxes["headline"] = (left_x, 42, bw - 140, banner_h - 60)
        boxes["prop_card"] = cb

    elif arch_id == 3:
        # Archetype 3: Centered Face flanked by large high-contrast text on both sides
        f_flank_size = int(bh * 0.088 * font_scale)
        f_pill_r = _fit_text_font(focus_line, "Cairo-Black.ttf", f_flank_size, 470)
        fw_p, _ = _measure_text(draw, focus_line, f_pill_r)
        pill_x = max(int(bw * 0.65), bw - (fw_p + 56) - 70)
        sub_box = _draw_highlight_pill(layer, pill_x, int(bh * 0.36), focus_line, f_pill_r)
        line_r = upper_line or clean_topic
        f_flank_l = _fit_text_font(line_r, "Cairo-Black.ttf", f_flank_size, 470)
        hx, hy, hw, hh = _draw_shadowed_text(ImageDraw.Draw(layer), (left_x, int(bh * 0.38)), line_r, f_flank_l, PALETTE["parchment"] + (255,))
        boxes["subtitle"] = sub_box
        boxes["headline"] = (hx, hy, hw, hh)

    elif arch_id == 8:
        # Archetype 8: Massive Number + Kicker + Underline (use exact glyph bottom nbb[3]!)
        k_txt = f"حدوتة {clean_topic}"
        kx = _right_x(k_txt, f_kicker)
        k_box = _draw_shadowed_text(draw, (kx, int(bh * 0.14)), k_txt, f_kicker, PALETTE["gold"] + (255,))
        f_num = _fit_text_font(hero_number, "Cairo-Black.ttf", int(bh * 0.18 * font_scale), col_w)
        num_w, _ = _measure_text(draw, hero_number, f_num)
        num_x = max(left_x, col_right - num_w)
        num_y = int(bh * 0.21)
        _draw_shadowed_text(draw, (num_x, num_y), hero_number, f_num, PALETTE["highlight_yellow"] + (255,))
        nbb = draw.textbbox((num_x, num_y), shape_text(hero_number), font=f_num, stroke_width=1)
        bar_y = int(nbb[3]) + 22
        bar_w = max(400, min(col_w, int(nbb[2] - nbb[0])))
        draw.rounded_rectangle([col_right - bar_w, bar_y, col_right, bar_y + 18], radius=9, fill=PALETTE["crimson"] + (255,))
        f_hook_fit = _fit_text_font(hook_arabic, "Cairo-Black.ttf", int(bh * 0.070 * font_scale), col_w - 60)
        pw_est, _ = _measure_text(draw, hook_arabic, f_hook_fit)
        pill_x = max(left_x, col_right - (pw_est + 48))
        pill_box = _draw_highlight_pill(layer, pill_x, bar_y + 42, hook_arabic, f_hook_fit, bg_color=PALETTE["ivory"], text_color=PALETTE["dark_ink"])
        boxes["subtitle"] = k_box
        hl_x0 = min(int(nbb[0]), pill_box[0])
        hl_x1 = max(int(nbb[2]), pill_box[0] + pill_box[2])
        boxes["headline"] = (hl_x0, num_y, max(1, hl_x1 - hl_x0), (pill_box[1] + pill_box[3]) - num_y)

    elif arch_id == 9:
        # Archetype 9: Reaction + 2.5D Forensic Screenshot / Dossier with Highlighter Sweep
        k_txt = f"وثائق {clean_topic}"
        k_box = _draw_shadowed_text(draw, (_right_x(k_txt, f_kicker), int(bh * 0.12)), k_txt, f_kicker, PALETTE["gold"] + (255,))
        cur_y = int(bh * 0.185)
        if upper_line:
            f_up = _fit_text_font(upper_line, "Cairo-Black.ttf", int(bh * 0.072 * font_scale), col_w)
            hb = _draw_shadowed_text(draw, (_right_x(upper_line, f_up), cur_y), upper_line, f_up, PALETTE["parchment"] + (255,))
            cur_y = hb[1] + hb[3] + 18
        f_pf = _fit_text_font(focus_line, "Cairo-Black.ttf", int(bh * 0.076 * font_scale), col_w - 60)
        pw_est, _ = _measure_text(draw, focus_line, f_pf)
        pb = _draw_highlight_pill(layer, max(left_x, col_right - (pw_est + 48)), cur_y, focus_line, f_pf)
        dossier = _draw_forensic_dossier_card(
            col_w,
            395,
            doc_title=f"{clean_topic} // SEC DOSSIER",
            quote_line=dossier_quote,
            highlight_metric=hero_number,
            get_font_fn=get_font_fn,
            logo_img=logo_img,
        )
        cb = _paste_card_with_shadow(layer, dossier, left_x, pb[1] + pb[3] + 30, tilt_deg=-2.2)
        boxes["subtitle"] = k_box
        boxes["headline"] = (left_x, int(bh * 0.185), col_w, (pb[1] + pb[3]) - int(bh * 0.185))
        boxes["prop_card"] = cb

    elif arch_id == 10:
        # Archetype 10: Circle & Arrow on Financial Chart
        k_txt = f"حدوتة {clean_topic}"
        k_box = _draw_shadowed_text(draw, (_right_x(k_txt, f_kicker), int(bh * 0.12)), k_txt, f_kicker, PALETTE["gold"] + (255,))
        cur_y = int(bh * 0.185)
        if upper_line:
            f_up = _fit_text_font(upper_line, "Cairo-Black.ttf", int(bh * 0.072 * font_scale), col_w)
            hb = _draw_shadowed_text(draw, (_right_x(upper_line, f_up), cur_y), upper_line, f_up, PALETTE["parchment"] + (255,))
            cur_y = hb[1] + hb[3] + 18
        f_pf = _fit_text_font(focus_line, "Cairo-Black.ttf", int(bh * 0.076 * font_scale), col_w - 60)
        pw_est, _ = _measure_text(draw, focus_line, f_pf)
        pb = _draw_highlight_pill(layer, max(left_x, col_right - (pw_est + 48)), cur_y, focus_line, f_pf)
        chart = _draw_chart_card(
            col_w,
            405,
            trend=chart_trend,
            topic_label=clean_topic,
            metric_label=hero_number,
            get_font_fn=get_font_fn,
            with_circle_arrow=True,
        )
        cb = _paste_card_with_shadow(layer, chart, left_x, pb[1] + pb[3] + 30, tilt_deg=0.0)
        boxes["subtitle"] = k_box
        boxes["headline"] = (left_x, int(bh * 0.185), col_w, (pb[1] + pb[3]) - int(bh * 0.185))
        boxes["prop_card"] = cb

    elif arch_id in (6, 7):
        # Archetype 6 (Before/After) & Archetype 7 (VS Showdown)
        k_txt = f"تحليل {clean_topic}"
        k_box = _draw_shadowed_text(draw, (_right_x(k_txt, f_kicker), int(bh * 0.12)), k_txt, f_kicker, PALETTE["gold"] + (255,))
        cur_y = int(bh * 0.185)
        if upper_line:
            f_up = _fit_text_font(upper_line, "Cairo-Black.ttf", int(bh * 0.072 * font_scale), col_w)
            hb = _draw_shadowed_text(draw, (_right_x(upper_line, f_up), cur_y), upper_line, f_up, PALETTE["parchment"] + (255,))
            cur_y = hb[1] + hb[3] + 16
        f_pf = _fit_text_font(focus_line, "Cairo-Black.ttf", int(bh * 0.076 * font_scale), col_w - 60)
        pw_est, _ = _measure_text(draw, focus_line, f_pf)
        pb = _draw_highlight_pill(layer, max(left_x, col_right - (pw_est + 48)), cur_y, focus_line, f_pf)
        ents = vs_entities or ([clean_topic.upper(), "THE MARKET"] if arch_id == 7 else ["$0", hero_number])
        panel = _draw_vs_or_before_after_panel(
            col_w,
            390,
            mode="vs" if arch_id == 7 else "ba",
            left_label=str(ents[0]),
            right_label=str(ents[1] if len(ents) > 1 else hero_number),
            get_font_fn=get_font_fn,
            logo_img=logo_img,
        )
        cb = _paste_card_with_shadow(layer, panel, left_x, pb[1] + pb[3] + 30, tilt_deg=0.0)
        boxes["subtitle"] = k_box
        boxes["headline"] = (left_x, int(bh * 0.185), col_w, (pb[1] + pb[3]) - int(bh * 0.185))
        boxes["prop_card"] = cb

    elif arch_id == 2:
        # Archetype 2: Pointing at Floating Framed Element
        k_txt = f"ملف {clean_topic}"
        k_box = _draw_shadowed_text(draw, (_right_x(k_txt, f_kicker), int(bh * 0.12)), k_txt, f_kicker, PALETTE["gold"] + (255,))
        cur_y = int(bh * 0.185)
        if upper_line:
            f_up = _fit_text_font(upper_line, "Cairo-Black.ttf", int(bh * 0.082 * font_scale), col_w)
            hb = _draw_shadowed_text(draw, (_right_x(upper_line, f_up), cur_y), upper_line, f_up, PALETTE["parchment"] + (255,))
            cur_y = hb[1] + hb[3] + 18
        f_pf = _fit_text_font(focus_line, "Cairo-Black.ttf", int(bh * 0.076 * font_scale), col_w - 60)
        pw_est, _ = _measure_text(draw, focus_line, f_pf)
        pb = _draw_highlight_pill(layer, max(left_x, col_right - (pw_est + 48)), cur_y, focus_line, f_pf)
        spotlight = Image.new("RGBA", (580, 340), (0, 0, 0, 0))
        sd = ImageDraw.Draw(spotlight)
        sd.rounded_rectangle([0, 0, 579, 339], radius=26, fill=(11, 24, 30, 242), outline=PALETTE["highlight_yellow"] + (255,), width=6)
        sd.rounded_rectangle([0, 0, 579, 54], radius=26, fill=(18, 42, 36, 250))
        sd.rectangle([0, 28, 579, 54], fill=(18, 42, 36, 250))
        sd.line([(0, 54), (579, 54)], fill=PALETTE["gold"] + (210,), width=2)
        f_sl_hdr = get_font_fn("Cairo-Bold.ttf", 22)
        _draw_shadowed_text(sd, (26, 12), f"EVIDENCE // {clean_topic.upper()}", f_sl_hdr, PALETTE["gold"] + (255,), stroke_weld=0, shadow=False)
        if logo_img is not None:
            li = logo_img.resize((120, int(logo_img.height * (120 / max(1, logo_img.width)))), Image.Resampling.LANCZOS)
            spotlight.alpha_composite(li, ((580 - li.width) // 2, 72))
            sd = ImageDraw.Draw(spotlight)
        else:
            # Embossed focal seal + dossier line when external bitmap logo isn't supplied
            f_badge_big = _fit_text_font(clean_topic.upper(), "Cairo-Black.ttf", 62, 480)
            tw_b, _ = _measure_text(sd, clean_topic.upper(), f_badge_big)
            _draw_shadowed_text(sd, ((580 - tw_b) // 2, 74), clean_topic.upper(), f_badge_big, PALETTE["parchment"] + (255,))
            f_q = _fit_text_font(dossier_quote, "Cairo-Bold.ttf", 30, 500)
            qw, _ = _measure_text(sd, dossier_quote, f_q)
            _draw_shadowed_text(sd, ((580 - qw) // 2, 162), dossier_quote, f_q, PALETTE["muted"] + (255,), stroke_weld=0, shadow=False)
        f_num_s = _fit_text_font(hero_number, "Cairo-Black.ttf", 58, 500)
        ew, _ = _measure_text(sd, hero_number, f_num_s)
        _draw_shadowed_text(sd, ((580 - ew) // 2, 224), hero_number, f_num_s, PALETTE["highlight_yellow"] + (255,))
        cb = _paste_card_with_shadow(layer, spotlight, col_right - 590, pb[1] + pb[3] + 34, tilt_deg=2.0)
        boxes["subtitle"] = k_box
        boxes["headline"] = (left_x, int(bh * 0.185), col_w, (pb[1] + pb[3]) - int(bh * 0.185))
        boxes["prop_card"] = cb

    elif arch_id == 5:
        # Archetype 5: Hero Object / No Face
        chart = _draw_chart_card(940, 520, chart_trend, clean_topic, hero_number, get_font_fn, with_circle_arrow=True)
        cb = _paste_card_with_shadow(layer, chart, (bw - 940) // 2, int(bh * 0.34), tilt_deg=-1.0)
        f_hl = _fit_text_font(hook_arabic, "Cairo-Black.ttf", int(bh * 0.088 * font_scale), 1100)
        pw_est, _ = _measure_text(draw, hook_arabic, f_hl)
        pb = _draw_highlight_pill(layer, (bw - (pw_est + 56)) // 2, int(bh * 0.13), hook_arabic, f_hl)
        boxes["subtitle"] = ((bw - 320) // 2, 48, 320, 48)
        boxes["headline"] = pb
        boxes["prop_card"] = cb

    elif arch_id == 11:
        # Archetype 11: 3 Choices
        k_txt = f"مقارنة {clean_topic}"
        k_box = _draw_shadowed_text(draw, (_right_x(k_txt, f_kicker), int(bh * 0.14)), k_txt, f_kicker, PALETTE["gold"] + (255,))
        f_hl = _fit_text_font(hook_arabic, "Cairo-Black.ttf", int(bh * 0.072 * font_scale), col_w - 60)
        pw_est, _ = _measure_text(draw, hook_arabic, f_hl)
        pb = _draw_highlight_pill(layer, max(left_x, col_right - (pw_est + 48)), int(bh * 0.21), hook_arabic, f_hl)
        rack = _draw_three_choices_card(col_w, 380, vs_entities or ["تجاهل", "تقليد", clean_topic], get_font_fn)
        cb = _paste_card_with_shadow(layer, rack, left_x, pb[1] + pb[3] + 45)
        boxes["subtitle"] = k_box
        boxes["headline"] = pb
        boxes["prop_card"] = cb

    elif arch_id == 12:
        # Archetype 12: Time Promise
        k_txt = f"ملخص {clean_topic}"
        k_box = _draw_shadowed_text(draw, (_right_x(k_txt, f_kicker), int(bh * 0.14)), k_txt, f_kicker, PALETTE["gold"] + (255,))
        cur_y = int(bh * 0.20)
        if upper_line:
            f_up = _fit_text_font(upper_line, "Cairo-Black.ttf", int(bh * 0.082 * font_scale), col_w)
            hb = _draw_shadowed_text(draw, (_right_x(upper_line, f_up), cur_y), upper_line, f_up, PALETTE["parchment"] + (255,))
            cur_y = hb[1] + hb[3] + 20
        f_pf = _fit_text_font(focus_line, "Cairo-Black.ttf", int(bh * 0.076 * font_scale), col_w - 60)
        pw_est, _ = _measure_text(draw, focus_line, f_pf)
        pb = _draw_highlight_pill(layer, max(left_x, col_right - (pw_est + 48)), cur_y, focus_line, f_pf)
        watch = _draw_stopwatch_badge(310, get_font_fn, "10 MIN")
        cb = _paste_card_with_shadow(layer, watch, col_right - 350, pb[1] + pb[3] + 34)
        boxes["subtitle"] = k_box
        boxes["headline"] = (left_x, int(bh * 0.20), col_w, (pb[1] + pb[3]) - int(bh * 0.20))
        boxes["prop_card"] = cb

    else:
        # Archetype 1: Classic Face + Text with Highlight Yellow Focal Word + Metric Chip
        k_txt = f"حدوتة {clean_topic}"
        k_box = _draw_shadowed_text(draw, (_right_x(k_txt, f_kicker), int(bh * 0.19)), k_txt, f_kicker, PALETTE["gold"] + (255,))
        cur_y = int(bh * 0.26)
        if upper_line:
            f_up = _fit_text_font(upper_line, "Cairo-Black.ttf", int(bh * 0.088 * font_scale), col_w)
            hb = _draw_shadowed_text(draw, (_right_x(upper_line, f_up), cur_y), upper_line, f_up, PALETTE["parchment"] + (255,))
            cur_y = hb[1] + hb[3] + 24
        f_pf = _fit_text_font(focus_line, "Cairo-Black.ttf", int(bh * 0.080 * font_scale), col_w - 60)
        pw_est, _ = _measure_text(draw, focus_line, f_pf)
        pb = _draw_highlight_pill(layer, max(left_x, col_right - (pw_est + 48)), cur_y, focus_line, f_pf)
        cw_est, _ = _measure_text(draw, hero_number, f_kicker)
        chip = _draw_highlight_pill(
            layer,
            max(left_x, col_right - (cw_est + 44)),
            pb[1] + pb[3] + 44,
            hero_number,
            f_kicker,
            bg_color=PALETTE["slate"],
            text_color=PALETTE["gold"],
            pad_x=22,
            pad_y=12,
        )
        boxes["subtitle"] = k_box
        boxes["headline"] = (left_x, int(bh * 0.26), col_w, (pb[1] + pb[3]) - int(bh * 0.26))
        boxes["prop_card"] = chip

    layer.info["layout_boxes"] = boxes
    layer.info["archetype_id"] = arch_id
    return layer


def hex_to_rgb(hex_str: str, default: Tuple[int, int, int] = (250, 204, 21)) -> Tuple[int, int, int]:
    """Parse '#RRGGBB' hex color string safely to (R, G, B)."""
    cleaned = str(hex_str or "").strip().lstrip("#")
    if len(cleaned) == 6:
        try:
            return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))
        except Exception:
            pass
    return default


def synthesize_themed_studio_backdrop(
    width: int,
    height: int,
    primary_rgb: Tuple[int, int, int] = (12, 24, 48),
    secondary_rgb: Optional[Tuple[int, int, int]] = None,
    accent_rgb: Tuple[int, int, int] = (250, 204, 21),
    split_mode: bool = False,
) -> Image.Image:
    """Synthesize a themed 1920x1080 studio atmosphere using dynamic palette colors (not fixed emerald)."""
    px = np.linspace(0.0, 1.0, width, dtype=np.float32)[None, :]
    py = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None]

    c1 = np.array(primary_rgb, dtype=np.float32)
    c2 = np.array(secondary_rgb if secondary_rgb is not None else tuple(max(4, int(v * 0.45)) for v in primary_rgb), dtype=np.float32)
    c_acc = np.array(accent_rgb, dtype=np.float32)

    if split_mode:
        # Smoothly steepened 50/50 split blend across center x = 0.5
        t = np.clip((px - 0.485) / 0.03, 0.0, 1.0)[:, :, None]
        # Edge darkening vignette for depth
        edge_dark = 1.0 - 0.42 * (((px - 0.5) * 1.35) ** 2 + ((py - 0.48) * 1.25) ** 2)
        edge_dark = np.clip(edge_dark, 0.35, 1.0)[:, :, None]
        bg = (c1[None, None, :] * (1.0 - t) + c2[None, None, :] * t) * edge_dark
    else:
        dist = np.sqrt(((px - 0.45) * 1.1) ** 2 + ((py - 0.45) * 1.3) ** 2)
        t = np.clip(dist / 0.85, 0.0, 1.0)[:, :, None]
        inner = np.clip(c1 * 1.35 + c_acc * 0.10, 0, 255)
        outer = np.clip(c1 * 0.38, 0, 255)
        bg = inner * (1.0 - t) + outer * t

    # Blend real studio bokeh plate luminance (grayscale -> colorized by theme!) so there is zero green leak
    for cand in (
        Path("media/backgrounds/el_daheeh_style_executive_wide_4k.jpg"),
        Path("media/backgrounds/el_daheeh_style_study_bokeh_4k.jpg"),
        Path("media/backgrounds/room_corner_3_zoom10.jpg"),
    ):
        if cand.exists():
            try:
                plate = Image.open(cand).convert("L")
                scale = max(width / max(1, plate.width), height / max(1, plate.height))
                rw, rh = int(plate.width * scale), int(plate.height * scale)
                plate = plate.resize((rw, rh), Image.Resampling.LANCZOS)
                left_c, top_c = (rw - width) // 2, (rh - height) // 2
                plate = plate.crop((left_c, top_c, left_c + width, top_c + height)).filter(ImageFilter.GaussianBlur(radius=6.0))
                lum = (np.asarray(plate, dtype=np.float32) / 255.0)[:, :, None]
                lum_mult = 0.72 + lum * 0.68
                bg = np.clip(bg * lum_mult, 0, 255)
            except Exception:
                pass
            break

    base = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

    # Architectural subtle grid overlay in accent glow color
    grid = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)
    line_col = (int(c_acc[0]), int(c_acc[1]), int(c_acc[2]), 34)
    for rx in (0.08, 0.22, 0.36, 0.50, 0.64, 0.78, 0.92):
        x = int(width * rx)
        gd.line([(x, 0), (x, height)], fill=line_col, width=1)
    for ry in (0.16, 0.34, 0.52, 0.70, 0.86):
        y = int(height * ry)
        gd.line([(0, y), (width, y)], fill=line_col, width=1)
    return Image.alpha_composite(base, grid)


def draw_z_depth_midground_number(
    canvas: Image.Image,
    hero_text: str,
    get_font_fn: Callable[[str, int], ImageFont.FreeTypeFont],
    glow_rgb: Tuple[int, int, int] = (250, 204, 21),
    x_center_ratio: float = 0.58,
    y_top: int = 42,
    target_size_px: int = 390,
    opacity: int = 235,
) -> Tuple[int, int, int, int]:
    """Draw a massive 350-400px volumetric glowing numeral/headline on the midground BEFORE host cutout."""
    bw, bh = canvas.size
    clean_txt = str(hero_text or "$27B").strip()
    shaped = shape_text(clean_txt)

    font = get_font_fn("Cairo-Black.ttf", target_size_px)
    probe = ImageDraw.Draw(canvas)
    bb = probe.textbbox((0, 0), shaped, font=font, stroke_width=4)
    tw, th = max(1, bb[2] - bb[0]), max(1, bb[3] - bb[1])
    max_w = int(bw * 0.78)
    if tw > max_w:
        font = get_font_fn("Cairo-Black.ttf", max(140, int(target_size_px * (max_w / tw))))
        bb = probe.textbbox((0, 0), shaped, font=font, stroke_width=3)
        tw, th = max(1, bb[2] - bb[0]), max(1, bb[3] - bb[1])

    cx = int(bw * x_center_ratio)
    draw_x = max(40, min(bw - tw - 40, cx - tw // 2)) - bb[0]
    draw_y = y_top - bb[1]

    # Volumetric outer glow layer
    glow_layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    g_draw = ImageDraw.Draw(glow_layer)
    g_draw.text(
        (draw_x, draw_y),
        shaped,
        font=font,
        fill=glow_rgb + (185,),
        stroke_width=8,
        stroke_fill=glow_rgb + (140,),
    )
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=34))
    canvas.alpha_composite(glow_layer)

    # Metallic vertical fade across giant numeral for crisp foreground contrast
    txt_mask = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(txt_mask).text((draw_x, draw_y), shaped, font=font, fill=opacity, stroke_width=3, stroke_fill=opacity)
    grad_y = np.linspace(1.0, 0.35, bh, dtype=np.float32)[:, None]
    mask_arr = np.asarray(txt_mask, dtype=np.float32) * grad_y
    fill_arr = np.zeros((bh, bw, 4), dtype=np.uint8)
    bright_col = tuple(min(255, int(c * 0.55 + 255 * 0.45)) for c in glow_rgb)
    fill_arr[:, :, 0] = bright_col[0]
    fill_arr[:, :, 1] = bright_col[1]
    fill_arr[:, :, 2] = bright_col[2]
    fill_arr[:, :, 3] = np.clip(mask_arr, 0, 255).astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(fill_arr, mode="RGBA"))

    return (draw_x + bb[0], draw_y + bb[1], tw, th)


def draw_tilted_3d_entity_plaque(
    label: str,
    sublabel: str,
    get_font_fn: Callable[[str, int], ImageFont.FreeTypeFont],
    tint_rgb: Tuple[int, int, int] = (20, 48, 82),
    accent_rgb: Tuple[int, int, int] = (250, 204, 21),
    prop_img_path: Optional[str] = None,
    size: int = 340,
) -> Image.Image:
    """Create a 2x-supersampled translucent frosted-glass 3D entity plaque for shoulder flanking."""
    s = 2
    ss = size * s
    card = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)

    fill_col = (tint_rgb[0], tint_rgb[1], tint_rgb[2], 215)
    border_col = (accent_rgb[0], accent_rgb[1], accent_rgb[2], 235)
    d.rounded_rectangle([8 * s, 8 * s, ss - 8 * s, ss - 8 * s], radius=34 * s, fill=fill_col, outline=border_col, width=5 * s)
    # Specular bevel top gloss strip
    d.rounded_rectangle([18 * s, 18 * s, ss - 18 * s, int(ss * 0.34)], radius=24 * s, fill=(255, 255, 255, 28))

    loaded_prop = None
    if prop_img_path and Path(prop_img_path).exists() and Path(prop_img_path).suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
        try:
            im = Image.open(prop_img_path).convert("RGBA")
            frame_w = int(ss * 0.80)
            frame_h = int(ss * 0.56)
            alpha_min = int(np.asarray(im.split()[3]).min())
            if alpha_min >= 200:
                # Cover-crop archival photograph neatly into rounded exhibit frame
                sc = max(frame_w / max(1, im.width), frame_h / max(1, im.height))
                resized = im.resize((max(24, int(im.width * sc)), max(24, int(im.height * sc))), Image.Resampling.LANCZOS)
                cx0 = max(0, (resized.width - frame_w) // 2)
                cy0 = max(0, (resized.height - frame_h) // 2)
                cropped = resized.crop((cx0, cy0, cx0 + frame_w, cy0 + frame_h))
                rmask = Image.new("L", (frame_w, frame_h), 0)
                ImageDraw.Draw(rmask).rounded_rectangle([0, 0, frame_w, frame_h], radius=22 * s, fill=255)
                framed = Image.new("RGBA", (frame_w, frame_h), (0, 0, 0, 0))
                framed.paste(cropped, (0, 0), rmask)
                ImageDraw.Draw(framed).rounded_rectangle([0, 0, frame_w - 1, frame_h - 1], radius=22 * s, outline=accent_rgb + (210,), width=3 * s)
                loaded_prop = framed
            else:
                sc = min((frame_w * 0.86) / max(1, im.width), (frame_h * 0.86) / max(1, im.height))
                loaded_prop = im.resize((max(24, int(im.width * sc)), max(24, int(im.height * sc))), Image.Resampling.LANCZOS)
        except Exception:
            loaded_prop = None

    if loaded_prop is not None:
        px_prop = (ss - loaded_prop.width) // 2
        py_prop = int(ss * 0.11) if loaded_prop.height >= int(ss * 0.50) else int(ss * 0.11 + (int(ss * 0.56) - loaded_prop.height) // 2)
        card.alpha_composite(loaded_prop, (px_prop, py_prop))
        d = ImageDraw.Draw(card)
        clean_l = shape_text(str(label or "").strip().upper()[:24])
        lbl_px = 32 * s
        f_lbl = get_font_fn("Cairo-Black.ttf", lbl_px)
        lw, _ = _measure_text(d, clean_l, f_lbl, stroke_weld=1)
        max_lbl_w = ss - 56 * s
        if lw > max_lbl_w:
            lbl_px = max(18 * s, int(lbl_px * (max_lbl_w / max(1, lw))))
            f_lbl = get_font_fn("Cairo-Black.ttf", lbl_px)
            lw, _ = _measure_text(d, clean_l, f_lbl, stroke_weld=1)
        _draw_shadowed_text(d, ((ss - lw) // 2, int(ss * 0.74)), clean_l, f_lbl, (255, 255, 255, 255), stroke_weld=1)
    else:
        clean_l = shape_text(str(label or "ENTITY").strip().upper()[:24])
        f_main = get_font_fn("Cairo-Black.ttf", 52 * s)
        tw, _ = _measure_text(d, clean_l, f_main, stroke_weld=1)
        if tw > ss - 64 * s:
            f_main = get_font_fn("Cairo-Black.ttf", max(22 * s, int(52 * s * ((ss - 64 * s) / max(1, tw)))))
            tw, _ = _measure_text(d, clean_l, f_main, stroke_weld=1)
        _draw_shadowed_text(d, ((ss - tw) // 2, int(ss * 0.36)), clean_l, f_main, (255, 255, 255, 255), stroke_weld=2)
        f_sub = get_font_fn("Cairo-Bold.ttf", 22 * s)
        clean_s = shape_text(str(sublabel or "").strip()[:24])
        sw_t, _ = _measure_text(d, clean_s, f_sub, stroke_weld=0)
        if sw_t > ss - 56 * s:
            f_sub = get_font_fn("Cairo-Bold.ttf", max(14 * s, int(22 * s * ((ss - 56 * s) / max(1, sw_t)))))
            sw_t, _ = _measure_text(d, clean_s, f_sub, stroke_weld=0)
        _draw_shadowed_text(d, ((ss - sw_t) // 2, int(ss * 0.62)), clean_s, f_sub, accent_rgb + (235,), stroke_weld=0, shadow=False)

    return card.resize((size, size), Image.Resampling.LANCZOS)


def draw_electric_split_seam(
    canvas: Image.Image,
    x_pos: int = 960,
    glow_rgb: Tuple[int, int, int] = (250, 204, 21),
    badge_text: str = "VS",
    get_font_fn: Optional[Callable[[str, int], ImageFont.FreeTypeFont]] = None,
    badge_y: int = 620,
    draw_line: bool = True,
) -> None:
    """Draw full-height electric lightning plasma seam and high-tension VS / transition badge."""
    bw, bh = canvas.size
    if draw_line:
        pts: List[Tuple[int, int]] = []
        offsets = [0, -18, 12, -24, 16, -12, 22, -16, 10, -20, 14, 0]
        for idx, off in enumerate(offsets):
            py = int(bh * (idx / max(1, len(offsets) - 1)))
            pts.append((x_pos + off, py))

        glow = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.line(pts, fill=glow_rgb + (230,), width=22, joint="curve")
        glow = glow.filter(ImageFilter.GaussianBlur(radius=16))
        canvas.alpha_composite(glow)

        core = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        cd = ImageDraw.Draw(core)
        cd.line(pts, fill=glow_rgb + (255,), width=8)
        cd.line(pts, fill=(255, 255, 255, 245), width=3)
        canvas.alpha_composite(core)

    if badge_text and get_font_fn is not None:
        r = 62
        bd = ImageDraw.Draw(canvas)
        bd.ellipse([x_pos - r - 8, badge_y - r - 8, x_pos + r + 8, badge_y + r + 8], fill=(10, 14, 20, 255), outline=glow_rgb + (255,), width=5)
        bd.ellipse([x_pos - r + 4, badge_y - r + 4, x_pos + r - 4, badge_y + r - 4], fill=(205, 32, 42, 255))
        f_vs = get_font_fn("Cairo-Black.ttf", 50)
        vbb = bd.textbbox((0, 0), badge_text, font=f_vs, stroke_width=2)
        vw, vh = vbb[2] - vbb[0], vbb[3] - vbb[1]
        bd.text((x_pos - vw // 2 - vbb[0], badge_y - vh // 2 - vbb[1]), badge_text, font=f_vs, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))

