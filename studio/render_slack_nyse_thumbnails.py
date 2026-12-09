"""Master Thumbnail Engine: Dr. Yahya (Flawless Organic Cutout from Scratch) + Slack NYSE Wall Street Backdrop.

Updates all 3 thumbnail variations and the comparison grid using the newly perfected organic cut and cinema grade.
"""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path
from typing import Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

# -----------------------------------------------------------------------------
# Brand Color System (Hawadeet Business Official)
# -----------------------------------------------------------------------------
RGB_EMERALD_PRI = (19, 78, 53)       # #134E35 (Deep Forest Emerald)
RGB_EMERALD_DARK = (11, 44, 30)      # #0B2C1E (Midnight Emerald)
RGB_GOLD_PRIMARY = (196, 157, 78)    # #C49D4E (Burnished Gold)
RGB_GOLD_BRIGHT = (218, 182, 106)    # #DAB66A (Warm Gold Accent)
RGB_VELLUM_LIGHT = (239, 235, 224)   # #EFEBE0 (Antique Vellum)
RGB_INK_BLACK = (14, 20, 17)         # #0E1411 (Deep India Ink)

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


def load_master_portrait(target_h: int = 1060) -> Tuple[np.ndarray, np.ndarray]:
    """Loads Dr. Yahya's master organic cutout and grades to cinema standard."""
    cutout = cv2.imread("media/filmora_exports/dr_yahya_162857_master_cutout.png", cv2.IMREAD_UNCHANGED)
    bgr = cutout[:, :, :3]
    alpha = cutout[:, :, 3].astype(np.float32) / 255.0

    orig_h, orig_w = bgr.shape[:2]
    scale = target_h / float(orig_h)
    target_w = int(orig_w * scale)

    scaled_bgr = cv2.resize(bgr, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
    scaled_alpha = cv2.resize(alpha, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)

    return scaled_bgr, scaled_alpha


def create_slack_nyse_emerald_background(w: int = 1920, h: int = 1080) -> np.ndarray:
    slack_path = "C:/Users/YahyaGaberTAQAHoldin/.gemini/antigravity/brain/5ff435d0-0054-45b7-a7d5-8a2265e3cd1a/.user_uploaded/media_1794342361268_dd75ec31.jpg"
    slack_raw = cv2.imread(slack_path)
    sh, sw = slack_raw.shape[:2]
    scaled_h = int(sh * w / float(sw))
    slack_scaled = cv2.resize(slack_raw, (w, scaled_h), interpolation=cv2.INTER_LANCZOS4)
    bg_canvas = slack_scaled[:h, :w].copy()

    bg_blurred = cv2.GaussianBlur(bg_canvas, (13, 13), 5.5)

    emerald_mask = np.zeros((h, w, 3), dtype=np.uint8)
    for x in range(w):
        u = x / float(w)
        b = int(BGR_EMERALD_DARK[0] * (1.0 - u * 0.40) + BGR_INK_BLACK[0] * (u * 0.40))
        g = int(BGR_EMERALD_DARK[1] * (1.0 - u * 0.40) + BGR_INK_BLACK[1] * (u * 0.40))
        r = int(BGR_EMERALD_DARK[2] * (1.0 - u * 0.40) + BGR_INK_BLACK[2] * (u * 0.40))
        emerald_mask[:, x] = (b, g, r)

    canvas = cv2.addWeighted(bg_blurred, 0.36, emerald_mask, 0.64, 0)

    fy = np.clip((np.arange(300, h, dtype=np.float32) - 300.0) / 320.0, 0.0, 1.0)[:, None, None]
    fx = np.clip((np.arange(950, w, dtype=np.float32) - 950.0) / 450.0, 0.0, 1.0)[None, :, None]
    fade_2d = fx * fy
    pure_dark = np.array([
        BGR_EMERALD_DARK[0] * 0.20 + BGR_INK_BLACK[0] * 0.80,
        BGR_EMERALD_DARK[1] * 0.20 + BGR_INK_BLACK[1] * 0.80,
        BGR_EMERALD_DARK[2] * 0.20 + BGR_INK_BLACK[2] * 0.80
    ], dtype=np.float32)[None, None, :]

    roi_bgr = canvas[300:h, 950:w].astype(np.float32)
    canvas[300:h, 950:w] = np.clip(roi_bgr * (1.0 - fade_2d * 0.88) + pure_dark * (fade_2d * 0.88), 0, 255).astype(np.uint8)

    return canvas


def composite_yahya_benchmark_depth(
    canvas_bgr: np.ndarray,
    portrait_bgr: np.ndarray,
    alpha_mask: np.ndarray,
    pos_x: int = -100,
    pos_y: int = 20,
) -> np.ndarray:
    ch, cw = canvas_bgr.shape[:2]
    ph, pw = portrait_bgr.shape[:2]

    shadow_layer = np.zeros((ch, cw), dtype=np.float32)
    shadow_dx = 30
    shadow_dy = 18

    sx0 = max(0, pos_x + shadow_dx)
    sy0 = max(0, pos_y + shadow_dy)
    sx1 = min(cw, pos_x + shadow_dx + pw)
    sy1 = min(ch, pos_y + shadow_dy + ph)

    psx0 = sx0 - (pos_x + shadow_dx)
    psy0 = sy0 - (pos_y + shadow_dy)
    psx1 = psx0 + (sx1 - sx0)
    psy1 = psy0 + (sy1 - sy0)

    if sx1 > sx0 and sy1 > sy0:
        shadow_layer[sy0:sy1, sx0:sx1] = alpha_mask[psy0:psy1, psx0:psx1] * 0.60
        shadow_smooth = cv2.GaussianBlur(shadow_layer, (65, 65), 24.0)
        canvas_f = canvas_bgr.astype(np.float32)
        canvas_bgr = np.clip(canvas_f * (1.0 - shadow_smooth[:, :, None] * 0.75), 0, 255).astype(np.uint8)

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

    blended = p_roi * a_roi + roi * (1.0 - a_roi)
    canvas_bgr[y0:y1, x0:x1] = np.clip(blended, 0, 255).astype(np.uint8)

    return canvas_bgr


# -----------------------------------------------------------------------------
# Variation 1: Pure Atheer Editorial (Fluted Glass)
# -----------------------------------------------------------------------------
def render_variation_1_atheer_editorial(
    portrait_bgr: np.ndarray,
    alpha_mask: np.ndarray,
    out_path: Path,
    w: int = 1920,
    h: int = 1080,
) -> Path:
    canvas = create_slack_nyse_emerald_background(w, h)

    fx0 = 820
    fluted_w = 260
    fluted_patch = canvas[:, fx0 : fx0 + fluted_w].copy().astype(np.float32)
    for c in range(fluted_w):
        stripe = math.sin(c * 0.38) * 12.0
        spec = 10.0 if (c % 18) < 3 else -5.0
        fluted_patch[:, c, 0] = np.clip(fluted_patch[:, c, 0] + stripe * 0.4 + spec * 0.3, 0, 255)
        fluted_patch[:, c, 1] = np.clip(fluted_patch[:, c, 1] + stripe * 0.7 + spec * 0.5, 0, 255)
        fluted_patch[:, c, 2] = np.clip(fluted_patch[:, c, 2] + stripe * 0.4 + spec * 0.3, 0, 255)

    canvas[:, fx0 : fx0 + fluted_w] = cv2.addWeighted(
        canvas[:, fx0 : fx0 + fluted_w], 0.35, fluted_patch.astype(np.uint8), 0.65, 0
    )
    cv2.rectangle(canvas, (fx0, 110), (w - 70, h - 110), (45, 72, 40), thickness=2, lineType=cv2.LINE_AA)

    canvas = composite_yahya_benchmark_depth(canvas, portrait_bgr, alpha_mask, pos_x=-100, pos_y=20)

    pil_img = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img)

    bar_w = 28
    draw.rectangle([w - bar_w, 0, w, h], fill=RGB_GOLD_PRIMARY)
    draw.line([(w - bar_w - 2, 0), (w - bar_w - 2, h)], fill=RGB_GOLD_BRIGHT, width=2)

    font_brand = get_segoe_bold(42)
    font_sub_tag = get_tahoma_bold(34)
    draw.text((70, 50), safe_ar("حواديت بيزنس"), font=font_brand, fill=RGB_VELLUM_LIGHT)
    draw.line([(70, 105), (300, 105)], fill=RGB_GOLD_PRIMARY, width=3)

    txt_cat = safe_ar("تحقيق استراتيجي")
    bb_cat = draw.textbbox((0, 0), txt_cat, font=font_sub_tag)
    draw.text((w - bar_w - 70 - (bb_cat[2] - bb_cat[0]), 50), txt_cat, font=font_sub_tag, fill=RGB_GOLD_PRIMARY)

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

    t_sub = safe_ar("حدوتة SLACK")
    bb_sub = draw.textbbox((0, 0), t_sub, font=font_sub)
    sub_w = bb_sub[2] - bb_sub[0]
    sub_x = tx_right - sub_w
    sub_y = p2_y + 185

    draw.line([(tx_right - sub_w - 230, sub_y + 36), (tx_right - sub_w - 30, sub_y + 36)], fill=RGB_GOLD_PRIMARY, width=3)
    draw.text((sub_x + 2, sub_y + 3), t_sub, font=font_sub, fill=RGB_INK_BLACK)
    draw.text((sub_x, sub_y), t_sub, font=font_sub, fill=RGB_GOLD_PRIMARY)

    pil_img.save(str(out_path), quality=98)
    return out_path


# -----------------------------------------------------------------------------
# Variation 2: Executive Badge & Frosted Glass Card
# -----------------------------------------------------------------------------
def render_variation_2_executive_badge(
    portrait_bgr: np.ndarray,
    alpha_mask: np.ndarray,
    out_path: Path,
    w: int = 1920,
    h: int = 1080,
) -> Path:
    canvas = create_slack_nyse_emerald_background(w, h)

    canvas = composite_yahya_benchmark_depth(canvas, portrait_bgr, alpha_mask, pos_x=-100, pos_y=20)

    card_x0, card_y0 = 940, 160
    card_x1, card_y1 = 1840, 920
    card_patch = canvas[card_y0:card_y1, card_x0:card_x1].astype(np.float32)
    card_tint = np.array(BGR_EMERALD_DARK, dtype=np.float32) * 0.70 + np.array(BGR_INK_BLACK, dtype=np.float32) * 0.30
    card_blended = card_patch * 0.28 + card_tint[None, None, :] * 0.72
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

    pil_img.save(str(out_path), quality=98)
    return out_path


# -----------------------------------------------------------------------------
# Variation 3: Cinematic Split
# -----------------------------------------------------------------------------
def render_variation_3_cinematic_split(
    portrait_bgr: np.ndarray,
    alpha_mask: np.ndarray,
    out_path: Path,
    w: int = 1920,
    h: int = 1080,
) -> Path:
    canvas = create_slack_nyse_emerald_background(w, h)

    np.random.seed(42)
    for _ in range(35):
        ex = np.random.randint(650, w - 40)
        ey = np.random.randint(60, h - 60)
        er = np.random.randint(1, 4)
        alpha_ember = np.random.uniform(0.3, 0.75)
        color_ember = (
            int(BGR_GOLD_BRIGHT[0] * alpha_ember),
            int(BGR_GOLD_BRIGHT[1] * alpha_ember),
            int(BGR_GOLD_BRIGHT[2] * alpha_ember),
        )
        cv2.circle(canvas, (ex, ey), er, color_ember, -1, cv2.LINE_AA)

    canvas = composite_yahya_benchmark_depth(canvas, portrait_bgr, alpha_mask, pos_x=-100, pos_y=20)

    pil_img = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img)

    font_brand = get_segoe_bold(42)
    draw.text((70, 50), safe_ar("حواديت بيزنس"), font=font_brand, fill=RGB_VELLUM_LIGHT)
    draw.line([(70, 105), (300, 105)], fill=RGB_GOLD_PRIMARY, width=3)

    font_title = get_segoe_bold(106)
    font_sub = get_tahoma_bold(60)

    t1 = safe_ar("مكنوش عارفين")
    t2 = safe_ar("إن معاهم الحل!")
    t_sub = safe_ar("حدوتة SLACK")

    tx_right = w - 100
    y_start = 330

    bb1 = draw.textbbox((0, 0), t1, font=font_title)
    p1_x = tx_right - (bb1[2] - bb1[0])
    draw.text((p1_x + 4, y_start + 5), t1, font=font_title, fill=RGB_INK_BLACK)
    draw.text((p1_x, y_start), t1, font=font_title, fill=RGB_VELLUM_LIGHT)

    bb2 = draw.textbbox((0, 0), t2, font=font_title)
    p2_x = tx_right - (bb2[2] - bb2[0])
    p2_y = y_start + 145
    draw.text((p2_x + 4, p2_y + 5), t2, font=font_title, fill=RGB_INK_BLACK)
    draw.text((p2_x, p2_y), t2, font=font_title, fill=RGB_GOLD_PRIMARY)

    bb_sub = draw.textbbox((0, 0), t_sub, font=font_sub)
    sw = bb_sub[2] - bb_sub[0]
    sh = bb_sub[3] - bb_sub[1]

    sub_pad_x = 32
    sub_pad_y = 12
    box_x1 = tx_right
    box_x0 = box_x1 - sw - sub_pad_x * 2
    box_y0 = p2_y + 175
    box_y1 = box_y0 + sh + sub_pad_y * 2

    draw.rounded_rectangle([box_x0, box_y0, box_x1, box_y1], radius=14, fill=RGB_INK_BLACK, outline=RGB_GOLD_PRIMARY, width=3)
    draw.text((box_x0 + sub_pad_x, box_y0 + sub_pad_y - 2), t_sub, font=font_sub, fill=RGB_VELLUM_LIGHT)

    pil_img.save(str(out_path), quality=98)
    return out_path


# -----------------------------------------------------------------------------
# Main Execution
# -----------------------------------------------------------------------------
def main():
    out_dir = Path("media/filmora_exports/thumbnails")
    out_dir.mkdir(parents=True, exist_ok=True)

    print("Step 1: Loading Dr. Yahya master organic portrait...")
    portrait_bgr, alpha_mask = load_master_portrait(target_h=1060)

    print("Step 2: Rendering Variation 1 (Pure Atheer Editorial)...")
    v1_path = out_dir / "thumbnail_v1_slack_nyse_atheer.jpg"
    render_variation_1_atheer_editorial(portrait_bgr, alpha_mask, v1_path)

    print("Step 3: Rendering Variation 2 (Executive Badge)...")
    v2_path = out_dir / "thumbnail_v2_slack_nyse_badge.jpg"
    render_variation_2_executive_badge(portrait_bgr, alpha_mask, v2_path)

    print("Step 4: Rendering Variation 3 (Cinematic Split)...")
    v3_path = out_dir / "thumbnail_v3_slack_nyse_split.jpg"
    render_variation_3_cinematic_split(portrait_bgr, alpha_mask, v3_path)

    print("Step 5: Updating side-by-side comparison sheet...")
    im1 = cv2.imread(str(v1_path))
    im2 = cv2.imread(str(v2_path))
    im3 = cv2.imread(str(v3_path))

    r1 = cv2.resize(im1, (960, 540))
    r2 = cv2.resize(im2, (960, 540))
    r3 = cv2.resize(im3, (960, 540))

    slack_raw = cv2.imread("C:/Users/YahyaGaberTAQAHoldin/.gemini/antigravity/brain/5ff435d0-0054-45b7-a7d5-8a2265e3cd1a/.user_uploaded/media_1794342361268_dd75ec31.jpg")
    r4 = cv2.resize(slack_raw, (960, 540))

    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(r1, "1. Pure Atheer (Editorial Luxury)", (30, 480), font, 0.85, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(r2, "2. Executive Badge (Max Mobile CTR)", (30, 480), font, 0.85, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(r3, "3. Cinematic Split (Two-Tone Hierarchy)", (30, 480), font, 0.85, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(r4, "User Uploaded Slack NYSE Photo", (30, 480), font, 0.85, (0, 255, 255), 2, cv2.LINE_AA)

    top_row = cv2.hconcat([r1, r2])
    bot_row = cv2.hconcat([r3, r4])
    grid = cv2.vconcat([top_row, bot_row])

    grid_path = out_dir / "slack_nyse_master_thumbnails_comparison.jpg"
    cv2.imwrite(str(grid_path), grid)

    artifact_dir = Path("C:/Users/YahyaGaberTAQAHoldin/.gemini/antigravity/brain/5ff435d0-0054-45b7-a7d5-8a2265e3cd1a")
    for f in [v1_path, v2_path, v3_path, grid_path]:
        dest = artifact_dir / f.name
        cv2.imwrite(str(dest), cv2.imread(str(f)))

    print("ALL THUMBNAILS AND COMPARISON GRID UPDATED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
