"""Slack-Thematic Thumbnail Generator for Hawadeet Business.

Features:
1. Authentic Slack Visuals in the Background:
   - Iconic Slack 4-Color Geometry / Pinwheel Watermark, masked with Brand Forest Emerald (#134E35).
   - Faint architectural Slack Workspace chat threads & channel metadata (#executive, #acquisition, #growth).
   - Sophisticated luxury documentary aesthetic (Bloomberg Originals & Al-Mokhber Al-Iqtisadi).
2. Dr. Yahya's Daheeh-Grade Portrait:
   - Golden Amber Rim Light (Kickers).
   - Chiaroscuro 3D contrast & sharp pupil catchlights.
3. Strict Brand Palette & Approved Typography:
   - Segoe UI Bold (Headlines in Antique Vellum #EFEBE0).
   - Tahoma Bold (Sub-headings & Badges in Burnished Gold #C49D4E).
"""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path
from typing import Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

# Brand Palette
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


def get_segoe_reg(size: int) -> ImageFont.FreeTypeFont:
    p = "C:/Windows/Fonts/segoeui.ttf"
    if os.path.exists(p):
        return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def create_slack_thematic_background(w: int = 1920, h: int = 1080) -> np.ndarray:
    """Builds a luxury cinematic background featuring Slack UI & Logo,
    masked by the brand's Deep Forest Emerald (#134E35).
    """
    # 1. Base Deep Forest Emerald Canvas
    canvas = np.zeros((h, w, 3), dtype=np.uint8)
    for x in range(w):
        u = x / float(w)
        b = int(BGR_EMERALD_DARK[0] * (1.0 - u * 0.5) + BGR_INK_BLACK[0] * (u * 0.5))
        g = int(BGR_EMERALD_DARK[1] * (1.0 - u * 0.5) + BGR_INK_BLACK[1] * (u * 0.5))
        r = int(BGR_EMERALD_DARK[2] * (1.0 - u * 0.5) + BGR_INK_BLACK[2] * (u * 0.5))
        canvas[:, x] = (b, g, r)

    # 2. Slack Thematic Layer (PIL)
    slack_layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(slack_layer)

    # A. Large Slack Logo Watermark in right-center background (x: 1350, y: 520)
    # The iconic Slack 4-petal pinwheel
    cx, cy = 1380, 520
    scale = 1.8
    slack_colors = [
        (54, 197, 240, 110),   # Blue (#36C5F0)
        (46, 182, 125, 120),   # Green (#2EB67D)
        (224, 30, 90, 110),    # Red (#E01E5A)
        (236, 178, 46, 130),   # Yellow (#ECB22E)
    ]
    for idx, angle in enumerate([0, 90, 180, 270]):
        col = slack_colors[idx]
        local = Image.new('RGBA', (600, 600), (0, 0, 0, 0))
        ldraw = ImageDraw.Draw(local)
        # Pill capsule
        pw_half = int(40 * scale)
        pl_len = int(180 * scale)
        ldraw.rounded_rectangle([150, 300 - pw_half, 150 + pl_len, 300 + pw_half], radius=pw_half, fill=col)
        # Teardrop/circle
        cr = int(40 * scale)
        ldraw.ellipse([80, 200, 80 + cr * 2, 200 + cr * 2], fill=col)
        
        rotated = local.rotate(-angle, resample=Image.BICUBIC, center=(300, 300))
        slack_layer.paste(rotated, (int(cx - 300), int(cy - 300)), rotated)

    # B. Realistic Slack Interface Mockup in Background (x: 900..1820, y: 120..420)
    font_code = get_segoe_bold(26)
    font_msg = get_segoe_reg(22)
    font_large_stat = get_segoe_bold(54)

    # Slack Header bar
    draw.rounded_rectangle([920, 120, 1820, 360], radius=16, fill=(11, 44, 30, 140), outline=(196, 157, 78, 90), width=2)
    # Window controls (3 dots)
    draw.ellipse([945, 145, 960, 160], fill=(224, 30, 90, 180))
    draw.ellipse([975, 145, 990, 160], fill=(236, 178, 46, 180))
    draw.ellipse([1005, 145, 1020, 160], fill=(46, 182, 125, 180))
    draw.text((1050, 140), "Slack | #executive-board | 1,420 members", font=font_code, fill=(239, 235, 224, 180))

    # Channels & Messages inside the Slack window
    draw.text((950, 200), "# product-pivot", font=font_code, fill=(218, 182, 106, 210))
    draw.text((950, 240), "Stewart Butterfield: The internal communication tool has 100% daily active retention.", font=font_msg, fill=(239, 235, 224, 150))
    draw.text((950, 280), "Acquisition Deal: Salesforce acquires Slack for $27.7 Billion.", font=font_code, fill=(196, 157, 78, 190))

    # Left-Center subtle channels (behind Yahya / center divider)
    channels = [
        ("# general", 420, 180),
        ("# glitch-mmo-game", 420, 225),
        ("# pivot-strategy", 420, 270),
        ("# valuation-growth", 420, 315),
        ("# salesforce-deal", 420, 360),
    ]
    for ch_name, ch_x, ch_y in channels:
        draw.text((ch_x, ch_y), ch_name, font=font_code, fill=(218, 182, 106, 65))

    # Convert Slack layer to numpy
    slack_np = np.array(slack_layer)
    s_bgr = slack_np[:, :, :3]
    s_alpha = slack_np[:, :, 3].astype(np.float32) / 255.0

    # 3. Mask Slack Visuals with Brand Deep Forest Emerald (#134E35)
    # We tint it smoothly with the brand's emerald tone while preserving the recognizable shape
    brand_emerald_tint = np.array([BGR_EMERALD_PRI[0], BGR_EMERALD_PRI[1], BGR_EMERALD_PRI[2]], dtype=np.float32)
    s_bgr_tinted = s_bgr.astype(np.float32) * 0.60 + brand_emerald_tint[None, None, :] * 0.40

    # Composite onto canvas
    canvas_f = canvas.astype(np.float32)
    canvas_blended = canvas_f * (1.0 - s_alpha[:, :, None] * 0.85) + s_bgr_tinted * (s_alpha[:, :, None] * 0.85)
    canvas_out = np.clip(canvas_blended, 0, 255).astype(np.uint8)

    # Subtle optical vignette
    vignette = np.zeros((h, w), dtype=np.float32)
    cv2.circle(vignette, (w // 2, h // 2), int(w * 0.65), 1.0, -1)
    vignette = cv2.GaussianBlur(vignette, (151, 151), 75.0)[:, :, None]
    canvas_final = (canvas_out.astype(np.float32) * (0.75 + 0.25 * vignette)).astype(np.uint8)

    return canvas_final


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

    alpha_u8 = (alpha_mask * 255).astype(np.uint8)
    kernel_rim = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    dilated = cv2.dilate(alpha_u8, kernel_rim, iterations=2)
    rim_band = cv2.subtract(dilated, alpha_u8).astype(np.float32) / 255.0
    rim_band_smooth = cv2.GaussianBlur(rim_band, (21, 21), 7.0)

    rim_color = np.array([BGR_GOLD_BRIGHT[0], BGR_GOLD_BRIGHT[1], BGR_GOLD_BRIGHT[2]], dtype=np.float32)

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

    # Golden rim halo
    rim_glow = rim_color[None, None, :] * r_roi * 1.45
    roi = np.clip(roi + rim_glow, 0, 255)

    # Inner contour highlight
    inner_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    eroded = cv2.erode(alpha_u8, inner_kernel, iterations=1)
    inner_rim = cv2.subtract(alpha_u8, eroded).astype(np.float32) / 255.0
    inner_rim_smooth = cv2.GaussianBlur(inner_rim, (9, 9), 2.5)[:, :, None]
    p_roi_lit = np.clip(p_roi + rim_color[None, None, :] * inner_rim_smooth[py0:py1, px0:px1, :] * 0.45, 0, 255)

    blended = p_roi_lit * a_roi + roi * (1.0 - a_roi)
    canvas_bgr[y0:y1, x0:x1] = np.clip(blended, 0, 255).astype(np.uint8)
    return canvas_bgr


def render_slack_concept_a_atheer_editorial(
    portrait_bgr: np.ndarray,
    alpha_mask: np.ndarray,
    out_path: Path,
    w: int = 1920,
    h: int = 1080,
) -> Path:
    """Concept A: Atheer Editorial Luxury with Slack Thematic Emerald Backdrop."""
    canvas = create_slack_thematic_background(w, h)

    # Yahya on LEFT side
    canvas = composite_daheeh_with_golden_rim(canvas, portrait_bgr, alpha_mask, pos_x=-40, pos_y=40)

    # Fluted Glass Divider in Center (x: 820..1060)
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
    cv2.rectangle(canvas, (fx0, 120), (w - 70, h - 120), (45, 72, 40), thickness=2, lineType=cv2.LINE_AA)

    # Typography with PIL
    pil_img = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img)

    # Signature Vertical Gold Bar
    bar_w = 30
    draw.rectangle([w - bar_w, 0, w, h], fill=RGB_GOLD_PRIMARY)
    draw.line([(w - bar_w - 2, 0), (w - bar_w - 2, h)], fill=RGB_GOLD_BRIGHT, width=2)

    # Header
    font_brand = get_segoe_bold(42)
    font_sub_tag = get_tahoma_bold(34)
    draw.text((70, 50), safe_ar("حواديت بيزنس"), font=font_brand, fill=RGB_VELLUM_LIGHT)
    draw.line([(70, 105), (300, 105)], fill=RGB_GOLD_PRIMARY, width=3)

    txt_cat = safe_ar("تحقيق استراتيجي")
    bb_cat = draw.textbbox((0, 0), txt_cat, font=font_sub_tag)
    draw.text((w - bar_w - 70 - (bb_cat[2] - bb_cat[0]), 50), txt_cat, font=font_sub_tag, fill=RGB_GOLD_PRIMARY)

    # Headline in Segoe UI Bold
    font_title = get_segoe_bold(102)
    font_sub = get_tahoma_bold(58)

    t1 = safe_ar("مكنوش عارفين")
    t2 = safe_ar("إن معاهم الحل!")

    tx_right = w - bar_w - 100
    y_start = 360

    bb1 = draw.textbbox((0, 0), t1, font=font_title)
    p1_x = tx_right - (bb1[2] - bb1[0])
    draw.text((p1_x + 4, y_start + 5), t1, font=font_title, fill=RGB_INK_BLACK)
    draw.text((p1_x, y_start), t1, font=font_title, fill=RGB_VELLUM_LIGHT)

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

    draw.line([(tx_right - sub_w - 230, sub_y + 36), (tx_right - sub_w - 30, sub_y + 36)], fill=RGB_GOLD_PRIMARY, width=3)
    draw.text((sub_x + 2, sub_y + 3), t_sub, font=font_sub, fill=RGB_INK_BLACK)
    draw.text((sub_x, sub_y), t_sub, font=font_sub, fill=RGB_GOLD_PRIMARY)

    pil_img.save(str(out_path), quality=96)
    return out_path


def render_slack_concept_b_executive_badge(
    portrait_bgr: np.ndarray,
    alpha_mask: np.ndarray,
    out_path: Path,
    w: int = 1920,
    h: int = 1080,
) -> Path:
    """Concept B: Executive Frosted Card with High-CTR Solid Gold Slack Badge."""
    canvas = create_slack_thematic_background(w, h)

    canvas = composite_daheeh_with_golden_rim(canvas, portrait_bgr, alpha_mask, pos_x=-40, pos_y=40)

    # Tinted glass container on right side (x: 940..1840, y: 160..920)
    card_x0, card_y0 = 940, 160
    card_x1, card_y1 = 1840, 920
    card_patch = canvas[card_y0:card_y1, card_x0:card_x1].astype(np.float32)
    card_tint = np.array(BGR_EMERALD_DARK, dtype=np.float32) * 0.70 + np.array(BGR_INK_BLACK, dtype=np.float32) * 0.30
    card_blended = card_patch * 0.30 + card_tint[None, None, :] * 0.70
    canvas[card_y0:card_y1, card_x0:card_x1] = card_blended.astype(np.uint8)

    cv2.rectangle(canvas, (card_x0, card_y0), (card_x1, card_y1), BGR_GOLD_PRIMARY, thickness=2, lineType=cv2.LINE_AA)
    cv2.rectangle(canvas, (card_x0 + 4, card_y0 + 4), (card_x1 - 4, card_y1 - 4), (40, 65, 45), thickness=1, lineType=cv2.LINE_AA)

    pil_img = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img)

    font_brand = get_segoe_bold(42)
    draw.text((70, 50), safe_ar("حواديت بيزنس"), font=font_brand, fill=RGB_VELLUM_LIGHT)
    draw.line([(70, 105), (300, 105)], fill=RGB_GOLD_PRIMARY, width=3)

    font_title = get_segoe_bold(96)
    font_badge = get_tahoma_bold(52)

    # Solid Gold Capsule Badge for "حدوتة SLACK"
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

    draw.rounded_rectangle([badge_x0, badge_y0, badge_x1, badge_y1], radius=16, fill=RGB_GOLD_PRIMARY)
    draw.text((badge_x0 + badge_pad_x, badge_y0 + badge_pad_y - 2), txt_badge, font=font_badge, fill=RGB_INK_BLACK)

    # Title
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


def main():
    cutout_path = Path("media/filmora_exports/dr_yahya_direct_camera_cutout.png")
    out_dir = Path("media/filmora_exports/thumbnails")
    out_dir.mkdir(parents=True, exist_ok=True)

    # Load and prepare portrait
    from studio.render_daheeh_atheer_thumbnails import prepare_daheeh_portrait
    portrait_bgr, alpha_mask = prepare_daheeh_portrait(cutout_path, target_h=1040)

    # Render Slack Thematic Concepts
    p1 = out_dir / "thumbnail_slack_thematic_atheer.jpg"
    p2 = out_dir / "thumbnail_slack_thematic_executive.jpg"

    print("Rendering Slack Thematic Concept A (Atheer Editorial)...")
    render_slack_concept_a_atheer_editorial(portrait_bgr, alpha_mask, p1)

    print("Rendering Slack Thematic Concept B (Executive Badge)...")
    render_slack_concept_b_executive_badge(portrait_bgr, alpha_mask, p2)

    # Comparison Grid
    im1 = cv2.imread(str(p1))
    im2 = cv2.imread(str(p2))
    r1 = cv2.resize(im1, (960, 540))
    r2 = cv2.resize(im2, (960, 540))

    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(r1, "Slack Emerald Backdrop (Atheer Editorial)", (30, 480), font, 0.85, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(r2, "Slack Emerald Backdrop (Executive Badge)", (30, 480), font, 0.85, (255, 255, 255), 2, cv2.LINE_AA)

    grid = cv2.hconcat([r1, r2])
    grid_path = out_dir / "slack_thematic_thumbnails_comparison.jpg"
    cv2.imwrite(str(grid_path), grid)

    # Copy to brain artifact directory
    artifact_dir = Path("C:/Users/YahyaGaberTAQAHoldin/.gemini/antigravity/brain/5ff435d0-0054-45b7-a7d5-8a2265e3cd1a")
    for f in [p1, p2, grid_path]:
        dest = artifact_dir / f.name
        cv2.imwrite(str(dest), cv2.imread(str(f)))

    print("SLACK THEMATIC THUMBNAILS RENDERED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
