"""Daheeh-Grade Thumbnail Engine: Atheer Concept Evolutions.

Combines:
1. Dr. Yahya Gaber's real portrait with El-Daheeh Studio Treatment:
   - 4K optical sharpness & eye catchlights.
   - Smooth, glowing Burnished Gold / Amber Rim Light (Kickers).
   - Zero background artifacts or jagged masks.
2. Strict Brand Color Discipline:
   - Deep Forest Emerald (#134E35)
   - Deepest Midnight Shadow (#0B2C1E / #0E1411)
   - Burnished Gold (#C49D4E)
   - Highlight Gold (#DAB66A)
   - Antique Vellum (#EFEBE0)
3. Approved Font Mix:
   - Headlines: Segoe UI Bold (segoeuib.ttf)
   - Subtitles & Badges: Tahoma Bold (tahomabd.ttf)
"""

from __future__ import annotations

import math
import os
from pathlib import Path
from typing import Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

# Brand Color Palette
RGB_EMERALD_PRI = (19, 78, 53)       # #134E35
RGB_EMERALD_DARK = (11, 44, 30)      # #0B2C1E
RGB_EMERALD_BG = (14, 34, 25)

RGB_GOLD_PRIMARY = (196, 157, 78)    # #C49D4E
RGB_GOLD_BRIGHT = (218, 182, 106)    # #DAB66A
RGB_GOLD_DEEP = (148, 114, 48)

RGB_VELLUM_LIGHT = (239, 235, 224)   # #EFEBE0
RGB_INK_BLACK = (14, 20, 17)         # #0E1411

BGR_EMERALD_PRI = (53, 78, 19)
BGR_EMERALD_DARK = (30, 44, 11)
BGR_GOLD_PRIMARY = (78, 157, 196)
BGR_GOLD_BRIGHT = (106, 182, 218)
BGR_VELLUM_LIGHT = (224, 235, 239)
BGR_INK_BLACK = (17, 20, 14)


def safe_ar(text: str) -> str:
    """Reshape and reorder Arabic text for correct RTL display."""
    return get_display(arabic_reshaper.reshape(text))


def get_segoe_bold(size: int) -> ImageFont.FreeTypeFont:
    p = "C:/Windows/Fonts/segoeuib.ttf"
    if os.path.exists(p):
        return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def get_tahoma_bold(size: int) -> ImageFont.FreeTypeFont:
    p = "C:/Windows/Fonts/tahomabd.ttf"
    if os.path.exists(p):
        return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def prepare_daheeh_portrait(cutout_path: Path, target_h: int = 1040) -> Tuple[np.ndarray, np.ndarray]:
    """Loads Dr. Yahya's clean cutout, applies Daheeh optical sharpness & pupil catchlights,
    and scales it to fit the thumbnail canvas.
    """
    cutout = cv2.imread(str(cutout_path), cv2.IMREAD_UNCHANGED)
    bgr = cutout[:, :, :3]
    alpha = cutout[:, :, 3].astype(np.float32) / 255.0

    # 1. Filmic contrast lift on luminance
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[:, :, 0] / 255.0
    L_curved = L + 0.05 * np.sin(2.0 * np.pi * L)
    lab[:, :, 0] = np.clip(L_curved * 255.0, 0, 255)
    lab[:, :, 2] = np.clip(lab[:, :, 2] + 2.0, 0, 255) # subtle gold warmth
    bgr_warm = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32) / 255.0

    # 2. Multi-band high-frequency sharpness (beard stubble, glasses, eyes)
    blur = cv2.GaussianBlur(bgr_warm, (0, 0), 1.0)
    hp = bgr_warm - blur
    bgr_sharp = np.clip(bgr_warm + hp * 0.95, 0.0, 1.0)
    sharp_u8 = (bgr_sharp * 255).astype(np.uint8)

    # 3. Add pinpoint eye catchlights (sparkle in pupils)
    # Pupils: left ~ (408, 215), right ~ (522, 214)
    for cx, cy in [(408, 215), (522, 214)]:
        cv2.circle(sharp_u8, (cx, cy), 2, (255, 255, 250), -1, cv2.LINE_AA)
        cv2.circle(sharp_u8, (cx, cy), 4, (180, 210, 240), 1, cv2.LINE_AA)

    # 4. Scale to target height
    orig_h, orig_w = sharp_u8.shape[:2]
    scale = target_h / float(orig_h)
    target_w = int(orig_w * scale)
    scaled_bgr = cv2.resize(sharp_u8, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
    scaled_alpha = cv2.resize(alpha, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)

    return scaled_bgr, scaled_alpha


def composite_daheeh_with_golden_rim(
    canvas_bgr: np.ndarray,
    portrait_bgr: np.ndarray,
    alpha_mask: np.ndarray,
    pos_x: int,
    pos_y: int,
) -> np.ndarray:
    """Composites Dr. Yahya onto canvas with Daheeh-style Golden Amber Rim Lighting."""
    ch, cw = canvas_bgr.shape[:2]
    ph, pw = portrait_bgr.shape[:2]

    # Calculate smooth outer rim ring
    alpha_u8 = (alpha_mask * 255).astype(np.uint8)
    kernel_rim = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    dilated = cv2.dilate(alpha_u8, kernel_rim, iterations=2)
    rim_band = cv2.subtract(dilated, alpha_u8).astype(np.float32) / 255.0
    rim_band_smooth = cv2.GaussianBlur(rim_band, (21, 21), 7.0)

    # Golden Amber Rim Color (Burnished Gold #C49D4E to Highlight Gold #DAB66A)
    rim_color = np.array([BGR_GOLD_BRIGHT[0], BGR_GOLD_BRIGHT[1], BGR_GOLD_BRIGHT[2]], dtype=np.float32)

    # Canvas ROI
    x0 = max(0, pos_x)
    y0 = max(0, pos_y)
    x1 = min(cw, pos_x + pw)
    y1 = min(ch, pos_y + ph)

    px0 = x0 - pos_x
    py0 = y0 - pos_y
    px1 = px0 + (x1 - x0)
    py1 = py0 + (y1 - y0)

    roi = canvas_bgr[y0:y1, x0:x1].astype(np.float32)
    p_roi = portrait_bgr[py0:py1, px0:px1].astype(np.float32)
    a_roi = alpha_mask[py0:py1, px0:px1, None]
    r_roi = rim_band_smooth[py0:py1, px0:px1, None]

    # 1. Glowing golden rim light halo behind Yahya
    rim_glow = rim_color[None, None, :] * r_roi * 1.45
    roi = np.clip(roi + rim_glow, 0, 255)

    # 2. Inner edge highlight along contour (kicker reflection on skin edge)
    inner_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    eroded = cv2.erode(alpha_u8, inner_kernel, iterations=1)
    inner_rim = cv2.subtract(alpha_u8, eroded).astype(np.float32) / 255.0
    inner_rim_smooth = cv2.GaussianBlur(inner_rim, (9, 9), 2.5)[:, :, None]
    
    p_roi_lit = np.clip(p_roi + rim_color[None, None, :] * inner_rim_smooth[py0:py1, px0:px1, :] * 0.45, 0, 255)

    # 3. Alpha blend Yahya onto canvas
    blended = p_roi_lit * a_roi + roi * (1.0 - a_roi)
    canvas_bgr[y0:y1, x0:x1] = np.clip(blended, 0, 255).astype(np.uint8)

    return canvas_bgr


# -----------------------------------------------------------------------------
# Variation 1: The "Pure Atheer Masterpiece" (Benchmark 2 Evolution)
# -----------------------------------------------------------------------------
def render_variation_1_pure_atheer(
    portrait_bgr: np.ndarray,
    alpha_mask: np.ndarray,
    out_path: Path,
    w: int = 1920,
    h: int = 1080,
) -> Path:
    """Evolution of Concept 1 (Atheer):
    - Yahya on LEFT with Daheeh golden kicker light and chiaroscuro.
    - Fluted-glass architectural divider in center with subtle refractive bands.
    - Clean negative space on RIGHT in Deep Emerald & Midnight Slate.
    - Title: 'مكنوش عارفين ان معاهم الحل' in Segoe UI Bold (Antique Vellum).
    - Subtitle: 'حدوتة SLACK' in Tahoma Bold (Burnished Gold) with refined accent rule.
    - Signature vertical gold bar on right edge.
    """
    canvas = np.zeros((h, w, 3), dtype=np.uint8)
    for x in range(w):
        u = x / float(w)
        b = int(BGR_EMERALD_DARK[0] * (1.0 - u * 0.6) + BGR_INK_BLACK[0] * (u * 0.6))
        g = int(BGR_EMERALD_DARK[1] * (1.0 - u * 0.6) + BGR_INK_BLACK[1] * (u * 0.6))
        r = int(BGR_EMERALD_DARK[2] * (1.0 - u * 0.6) + BGR_INK_BLACK[2] * (u * 0.6))
        canvas[:, x] = (b, g, r)

    # Subtle ambient studio glow behind Yahya
    cv2.circle(canvas, (320, 520), 420, (38, 72, 42), -1)
    canvas = cv2.GaussianBlur(canvas, (91, 91), 45.0)

    # Yahya on LEFT side (x: -40..1000)
    canvas = composite_daheeh_with_golden_rim(canvas, portrait_bgr, alpha_mask, pos_x=-40, pos_y=40)

    # Fluted Glass Partition in Center (x: 820..1060)
    fx0 = 820
    fluted_w = 240
    fluted_patch = canvas[:, fx0 : fx0 + fluted_w].copy().astype(np.float32)
    for c in range(fluted_w):
        stripe = math.sin(c * 0.40) * 14.0
        spec = 12.0 if (c % 18) < 4 else -6.0
        fluted_patch[:, c, 0] = np.clip(fluted_patch[:, c, 0] + stripe * 0.4 + spec * 0.3, 0, 255)
        fluted_patch[:, c, 1] = np.clip(fluted_patch[:, c, 1] + stripe * 0.7 + spec * 0.5, 0, 255)
        fluted_patch[:, c, 2] = np.clip(fluted_patch[:, c, 2] + stripe * 0.4 + spec * 0.3, 0, 255)

    canvas[:, fx0 : fx0 + fluted_w] = cv2.addWeighted(
        canvas[:, fx0 : fx0 + fluted_w], 0.35, fluted_patch.astype(np.uint8), 0.65, 0
    )
    # Fluted glass outline
    cv2.rectangle(canvas, (fx0, 120), (w - 70, h - 120), (45, 72, 40), thickness=2, lineType=cv2.LINE_AA)

    # Clean Dark Emerald Wash on Right Side (x: 1040..1920) for 100% typography contrast
    for x in range(1040, w):
        fade = min(1.0, (x - 1040) / 420.0)
        pure_dark = np.array(BGR_EMERALD_DARK, dtype=np.float32) * 0.20 + np.array(BGR_INK_BLACK, dtype=np.float32) * 0.80
        canvas[:, x] = (canvas[:, x].astype(np.float32) * (1.0 - fade * 0.95) + pure_dark * (fade * 0.95)).astype(np.uint8)

    # Typography with PIL
    pil_img = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img)

    # Signature Vertical Gold Bar on Right Edge
    bar_w = 30
    draw.rectangle([w - bar_w, 0, w, h], fill=RGB_GOLD_PRIMARY)
    draw.line([(w - bar_w - 2, 0), (w - bar_w - 2, h)], fill=RGB_GOLD_BRIGHT, width=2)

    # Header Badges
    font_brand = get_segoe_bold(42)
    font_sub_tag = get_tahoma_bold(34)

    # Top-Left: Channel Name
    draw.text((70, 50), safe_ar("حواديت بيزنس"), font=font_brand, fill=RGB_VELLUM_LIGHT)
    draw.line([(70, 105), (300, 105)], fill=RGB_GOLD_PRIMARY, width=3)

    # Top-Right: Category
    txt_cat = safe_ar("تحقيق استراتيجي")
    bb_cat = draw.textbbox((0, 0), txt_cat, font=font_sub_tag)
    draw.text((w - bar_w - 70 - (bb_cat[2] - bb_cat[0]), 50), txt_cat, font=font_sub_tag, fill=RGB_GOLD_PRIMARY)

    # Main Headline in Segoe UI Bold
    font_title = get_segoe_bold(102)
    font_sub = get_tahoma_bold(58)

    t1 = safe_ar("مكنوش عارفين")
    t2 = safe_ar("إن معاهم الحل!")

    tx_right = w - bar_w - 100
    y_start = 360

    # Line 1
    bb1 = draw.textbbox((0, 0), t1, font=font_title)
    p1_x = tx_right - (bb1[2] - bb1[0])
    draw.text((p1_x + 4, y_start + 5), t1, font=font_title, fill=RGB_INK_BLACK)
    draw.text((p1_x, y_start), t1, font=font_title, fill=RGB_VELLUM_LIGHT)

    # Line 2
    bb2 = draw.textbbox((0, 0), t2, font=font_title)
    p2_x = tx_right - (bb2[2] - bb2[0])
    p2_y = y_start + 138
    draw.text((p2_x + 4, p2_y + 5), t2, font=font_title, fill=RGB_INK_BLACK)
    draw.text((p2_x, p2_y), t2, font=font_title, fill=RGB_VELLUM_LIGHT)

    # Subtitle in Tahoma Bold
    t_sub = safe_ar("حدوتة SLACK")
    bb_sub = draw.textbbox((0, 0), t_sub, font=font_sub)
    sub_w = bb_sub[2] - bb_sub[0]
    sub_x = tx_right - sub_w
    sub_y = p2_y + 185

    # Gold accent rule
    draw.line([(tx_right - sub_w - 230, sub_y + 36), (tx_right - sub_w - 30, sub_y + 36)], fill=RGB_GOLD_PRIMARY, width=3)
    draw.text((sub_x + 2, sub_y + 3), t_sub, font=font_sub, fill=RGB_INK_BLACK)
    draw.text((sub_x, sub_y), t_sub, font=font_sub, fill=RGB_GOLD_PRIMARY)

    pil_img.save(str(out_path), quality=96)
    return out_path


# -----------------------------------------------------------------------------
# Variation 2: The "Executive Badge & Glass Card"
# -----------------------------------------------------------------------------
def render_variation_2_executive_badge(
    portrait_bgr: np.ndarray,
    alpha_mask: np.ndarray,
    out_path: Path,
    w: int = 1920,
    h: int = 1080,
) -> Path:
    """Variation with a solid Burnished Gold capsule badge for 'حدوتة SLACK'.
    Maximizes CTR at small mobile thumbnail sizes!
    """
    canvas = np.zeros((h, w, 3), dtype=np.uint8)
    for x in range(w):
        u = x / float(w)
        b = int(BGR_EMERALD_DARK[0] * (1.0 - u * 0.7) + BGR_INK_BLACK[0] * (u * 0.7))
        g = int(BGR_EMERALD_DARK[1] * (1.0 - u * 0.7) + BGR_INK_BLACK[1] * (u * 0.7))
        r = int(BGR_EMERALD_DARK[2] * (1.0 - u * 0.7) + BGR_INK_BLACK[2] * (u * 0.7))
        canvas[:, x] = (b, g, r)

    # Yahya on LEFT with golden rim light
    canvas = composite_daheeh_with_golden_rim(canvas, portrait_bgr, alpha_mask, pos_x=-40, pos_y=40)

    # Tinted glass container on right side (x: 940..1840, y: 160..920)
    card_x0, card_y0 = 940, 160
    card_x1, card_y1 = 1840, 920
    card_patch = canvas[card_y0:card_y1, card_x0:card_x1].astype(np.float32)
    card_tint = np.array(BGR_EMERALD_DARK, dtype=np.float32) * 0.65 + np.array(BGR_INK_BLACK, dtype=np.float32) * 0.35
    card_blended = card_patch * 0.30 + card_tint[None, None, :] * 0.70
    canvas[card_y0:card_y1, card_x0:card_x1] = card_blended.astype(np.uint8)

    # Elegant 2px gold border around the card
    cv2.rectangle(canvas, (card_x0, card_y0), (card_x1, card_y1), BGR_GOLD_PRIMARY, thickness=2, lineType=cv2.LINE_AA)
    cv2.rectangle(canvas, (card_x0 + 4, card_y0 + 4), (card_x1 - 4, card_y1 - 4), (40, 65, 45), thickness=1, lineType=cv2.LINE_AA)

    # Convert to PIL
    pil_img = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img)

    # Header
    font_brand = get_segoe_bold(42)
    draw.text((70, 50), safe_ar("حواديت بيزنس"), font=font_brand, fill=RGB_VELLUM_LIGHT)
    draw.line([(70, 105), (300, 105)], fill=RGB_GOLD_PRIMARY, width=3)

    # Typography inside card
    font_title = get_segoe_bold(96)
    font_badge = get_tahoma_bold(52)

    # 1. Solid Burnished Gold Capsule Badge for "حدوتة SLACK"
    txt_badge = safe_ar("حدوتة SLACK")
    bb_b = draw.textbbox((0, 0), txt_badge, font=font_badge)
    bw = bb_b[2] - bb_b[0]
    bh = bb_b[3] - bb_b[1]
    
    badge_pad_x = 36
    badge_pad_y = 14
    badge_x1 = card_x1 - 70
    badge_x0 = badge_x1 - bw - badge_pad_x * 2
    badge_y0 = card_y0 + 75
    badge_y1 = badge_y0 + bh + badge_pad_y * 2

    # Draw rounded gold badge
    draw.rounded_rectangle([badge_x0, badge_y0, badge_x1, badge_y1], radius=16, fill=RGB_GOLD_PRIMARY)
    draw.text((badge_x0 + badge_pad_x, badge_y0 + badge_pad_y - 2), txt_badge, font=font_badge, fill=RGB_INK_BLACK)

    # 2. Main Title in Segoe UI Bold
    t1 = safe_ar("مكنوش عارفين")
    t2 = safe_ar("إن معاهم الحل!")

    title_y0 = badge_y1 + 80
    bb1 = draw.textbbox((0, 0), t1, font=font_title)
    w1 = bb1[2] - bb1[0]
    p1_x = card_x1 - 70 - w1
    draw.text((p1_x + 4, title_y0 + 5), t1, font=font_title, fill=RGB_INK_BLACK)
    draw.text((p1_x, title_y0), t1, font=font_title, fill=RGB_VELLUM_LIGHT)

    bb2 = draw.textbbox((0, 0), t2, font=font_title)
    w2 = bb2[2] - bb2[0]
    p2_x = card_x1 - 70 - w2
    p2_y = title_y0 + 135
    draw.text((p2_x + 4, p2_y + 5), t2, font=font_title, fill=RGB_INK_BLACK)
    draw.text((p2_x, p2_y), t2, font=font_title, fill=RGB_VELLUM_LIGHT)

    # 3. Bottom Accent Rule with Subtitle Tag
    tag_font = get_tahoma_bold(32)
    txt_tag = safe_ar("دراسة حالة وتحليل رقمي")
    bb_tag = draw.textbbox((0, 0), txt_tag, font=tag_font)
    tag_w = bb_tag[2] - bb_tag[0]
    tag_x = card_x1 - 70 - tag_w
    tag_y = p2_y + 175

    draw.line([(card_x0 + 70, tag_y + 20), (tag_x - 30, tag_y + 20)], fill=RGB_GOLD_PRIMARY, width=2)
    draw.text((tag_x, tag_y), txt_tag, font=tag_font, fill=RGB_GOLD_PRIMARY)

    pil_img.save(str(out_path), quality=96)
    return out_path


# -----------------------------------------------------------------------------
# Variation 3: The "Cinematic Split (Daheeh x Atheer Fusion)"
# -----------------------------------------------------------------------------
def render_variation_3_cinematic_split(
    portrait_bgr: np.ndarray,
    alpha_mask: np.ndarray,
    out_path: Path,
    w: int = 1920,
    h: int = 1080,
) -> Path:
    """Fusion of Daheeh's high-contrast lighting & embers with Atheer's clean typography.
    - Two-tier title coloring: 'مكنوش عارفين' (Vellum) + 'إن معاهم الحل!' (Gold).
    """
    canvas = np.zeros((h, w, 3), dtype=np.uint8)
    for x in range(w):
        u = x / float(w)
        b = int(BGR_EMERALD_DARK[0] * (1.0 - u * 0.5) + BGR_INK_BLACK[0] * (u * 0.5))
        g = int(BGR_EMERALD_DARK[1] * (1.0 - u * 0.5) + BGR_INK_BLACK[1] * (u * 0.5))
        r = int(BGR_EMERALD_DARK[2] * (1.0 - u * 0.5) + BGR_INK_BLACK[2] * (u * 0.5))
        canvas[:, x] = (b, g, r)

    # Yahya on LEFT with golden rim light
    canvas = composite_daheeh_with_golden_rim(canvas, portrait_bgr, alpha_mask, pos_x=-40, pos_y=40)

    # Floating golden ember particles (Daheeh signature)
    np.random.seed(42)
    for _ in range(40):
        ex = np.random.randint(600, w - 40)
        ey = np.random.randint(60, h - 60)
        er = np.random.randint(1, 4)
        alpha_ember = np.random.uniform(0.3, 0.75)
        color_ember = (
            int(BGR_GOLD_BRIGHT[0] * alpha_ember),
            int(BGR_GOLD_BRIGHT[1] * alpha_ember),
            int(BGR_GOLD_BRIGHT[2] * alpha_ember),
        )
        cv2.circle(canvas, (ex, ey), er, color_ember, -1, cv2.LINE_AA)

    # Clean typography right side wash
    for x in range(1060, w):
        fade = min(1.0, (x - 1060) / 400.0)
        pure_dark = np.array(BGR_EMERALD_DARK, dtype=np.float32) * 0.15 + np.array(BGR_INK_BLACK, dtype=np.float32) * 0.85
        canvas[:, x] = (canvas[:, x].astype(np.float32) * (1.0 - fade * 0.95) + pure_dark * (fade * 0.95)).astype(np.uint8)

    pil_img = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img)

    # Header
    font_brand = get_segoe_bold(42)
    draw.text((70, 50), safe_ar("حواديت بيزنس"), font=font_brand, fill=RGB_VELLUM_LIGHT)
    draw.line([(70, 105), (300, 105)], fill=RGB_GOLD_PRIMARY, width=3)

    # Main Headline: Two-Tone Split
    font_title = get_segoe_bold(106)
    font_sub = get_tahoma_bold(60)

    t1 = safe_ar("مكنوش عارفين")
    t2 = safe_ar("إن معاهم الحل!")
    t_sub = safe_ar("حدوتة SLACK")

    tx_right = w - 100
    y_start = 330

    # Line 1 in Antique Vellum
    bb1 = draw.textbbox((0, 0), t1, font=font_title)
    p1_x = tx_right - (bb1[2] - bb1[0])
    draw.text((p1_x + 4, y_start + 5), t1, font=font_title, fill=RGB_INK_BLACK)
    draw.text((p1_x, y_start), t1, font=font_title, fill=RGB_VELLUM_LIGHT)

    # Line 2 in Glowing Burnished Gold
    bb2 = draw.textbbox((0, 0), t2, font=font_title)
    p2_x = tx_right - (bb2[2] - bb2[0])
    p2_y = y_start + 145
    draw.text((p2_x + 4, p2_y + 5), t2, font=font_title, fill=RGB_INK_BLACK)
    draw.text((p2_x, p2_y), t2, font=font_title, fill=RGB_GOLD_PRIMARY)

    # Subtitle with Gold Pill Frame
    bb_sub = draw.textbbox((0, 0), t_sub, font=font_sub)
    sw = bb_sub[2] - bb_sub[0]
    sh = bb_sub[3] - bb_sub[1]

    sub_pad_x = 32
    sub_pad_y = 12
    box_x1 = tx_right
    box_x0 = box_x1 - sw - sub_pad_x * 2
    box_y0 = p2_y + 175
    box_y1 = box_y0 + sh + sub_pad_y * 2

    # Draw dark pill with gold border
    draw.rounded_rectangle([box_x0, box_y0, box_x1, box_y1], radius=14, fill=RGB_INK_BLACK, outline=RGB_GOLD_PRIMARY, width=3)
    draw.text((box_x0 + sub_pad_x, box_y0 + sub_pad_y - 2), t_sub, font=font_sub, fill=RGB_VELLUM_LIGHT)

    pil_img.save(str(out_path), quality=96)
    return out_path


# -----------------------------------------------------------------------------
# Main Execution
# -----------------------------------------------------------------------------
def main():
    cutout_path = Path("media/filmora_exports/dr_yahya_direct_camera_cutout.png")
    out_dir = Path("media/filmora_exports/thumbnails")
    out_dir.mkdir(parents=True, exist_ok=True)

    print("Step 1: Preparing Daheeh-grade enhanced portrait of Dr. Yahya...")
    portrait_bgr, alpha_mask = prepare_daheeh_portrait(cutout_path, target_h=1040)

    print("Step 2: Rendering Variation 1 (Pure Atheer Masterpiece)...")
    v1_path = out_dir / "thumbnail_v1_pure_atheer.jpg"
    render_variation_1_pure_atheer(portrait_bgr, alpha_mask, v1_path)

    print("Step 3: Rendering Variation 2 (Executive Badge & Glass Card)...")
    v2_path = out_dir / "thumbnail_v2_executive_badge.jpg"
    render_variation_2_executive_badge(portrait_bgr, alpha_mask, v2_path)

    print("Step 4: Rendering Variation 3 (Cinematic Split Daheeh x Atheer)...")
    v3_path = out_dir / "thumbnail_v3_cinematic_split.jpg"
    render_variation_3_cinematic_split(portrait_bgr, alpha_mask, v3_path)

    print("Step 5: Generating side-by-side comparison sheet...")
    im1 = cv2.imread(str(v1_path))
    im2 = cv2.imread(str(v2_path))
    im3 = cv2.imread(str(v3_path))

    r1 = cv2.resize(im1, (960, 540))
    r2 = cv2.resize(im2, (960, 540))
    r3 = cv2.resize(im3, (960, 540))

    # Fourth quad: Yahya's Daheeh enhanced portrait on dark emerald
    ph, pw = portrait_bgr.shape[:2]
    quad4 = np.zeros((1080, 1920, 3), dtype=np.uint8)
    quad4[:, :] = BGR_EMERALD_DARK
    quad4 = composite_daheeh_with_golden_rim(quad4, portrait_bgr, alpha_mask, pos_x=460, pos_y=40)
    r4 = cv2.resize(quad4, (960, 540))

    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(r1, "1. Pure Atheer (Editorial Luxury)", (30, 480), font, 0.85, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(r2, "2. Executive Badge (Max Mobile CTR)", (30, 480), font, 0.85, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(r3, "3. Cinematic Split (Daheeh x Atheer)", (30, 480), font, 0.85, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(r4, "Daheeh-Grade Remastered Portrait", (30, 480), font, 0.85, (78, 157, 196), 2, cv2.LINE_AA)

    top_row = cv2.hconcat([r1, r2])
    bot_row = cv2.hconcat([r3, r4])
    grid = cv2.vconcat([top_row, bot_row])

    grid_path = out_dir / "daheeh_atheer_thumbnails_comparison_grid.jpg"
    cv2.imwrite(str(grid_path), grid)

    # Copy to brain artifact directory
    artifact_dir = Path("C:/Users/YahyaGaberTAQAHoldin/.gemini/antigravity/brain/5ff435d0-0054-45b7-a7d5-8a2265e3cd1a")
    for f in [v1_path, v2_path, v3_path, grid_path]:
        dest = artifact_dir / f.name
        cv2.imwrite(str(dest), cv2.imread(str(f)))

    print("ALL THUMBNAILS RENDERED PERFECTLY!")


if __name__ == "__main__":
    main()
