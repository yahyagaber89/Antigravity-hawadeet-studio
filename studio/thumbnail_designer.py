"""Studio Thumbnail Designer for Hawadeet Business.

Renders simple, elegant, cinema-grade YouTube thumbnails based strictly on:
1. Dr. Yahya Gaber's real photos in `media/Yahya Photos/`.
2. The user's uploaded benchmarks:
   - Benchmark 1 (Al-Sharq Al-Awsat Al-Jadid: Two-tier power container, dark studio)
   - Benchmark 2 (Atheer / Omar El Shenety: Minimalist luxury editorial, fluted glass, right-aligned typography, vertical accent bar)
   - Benchmark 3 (El-Daheeh: Intense eye contact, cinematic lighting, punchy title)
3. 100% Brand Palette Discipline:
   - Deep Forest Emerald: #134E35 (RGB: 19, 78, 53)
   - Burnished Gold: #C49D4E (RGB: 196, 157, 78)
   - Antique Vellum Parchment: #EFEBE0 (RGB: 239, 235, 224)
   - Comic India Ink / Dark Midnight Slate: #0E1411 (RGB: 14, 20, 17)
   - Zero harsh red, zero neon yellow, zero pure white glare.
4. Title & Subtitle:
   - Title: "مكنوش عارفين ان معاهم الحل"
   - Sub-heading: "حدوتة SLACK"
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

# ---------------------------------------------------------
# Official Brand Color Palette (Strict Compliance)
# ---------------------------------------------------------
RGB_EMERALD_PRI = (19, 78, 53)       # #134E35 - Deep Forest Emerald
RGB_EMERALD_DARK = (11, 44, 30)      # #0B2C1E - Deepest Emerald Shadow
RGB_EMERALD_BG = (14, 34, 25)        # #0E2219 - Ambient Studio Wash

RGB_GOLD_PRIMARY = (196, 157, 78)    # #C49D4E - Burnished Gold
RGB_GOLD_BRIGHT = (218, 182, 106)    # #DAB66A - Highlight Gold
RGB_GOLD_DEEP = (148, 114, 48)       # #947230 - Deep Gold Accent

RGB_VELLUM_LIGHT = (239, 235, 224)   # #EFEBE0 - Antique Vellum (Warm Off-White)
RGB_VELLUM_PAPER = (226, 220, 204)   # #E2DCCC - Textured Vellum

RGB_INK_BLACK = (14, 20, 17)         # #0E1411 - India Ink / Midnight Slate

BGR_EMERALD_PRI = (53, 78, 19)
BGR_EMERALD_DARK = (30, 44, 11)
BGR_GOLD_PRIMARY = (78, 157, 196)
BGR_VELLUM_LIGHT = (224, 235, 239)
BGR_INK_BLACK = (17, 20, 14)


def safe_ar(text: str) -> str:
    """Reshape and reorder Arabic text for correct RTL rendering."""
    return get_display(arabic_reshaper.reshape(text))


def get_bold_font(size: int) -> ImageFont.FreeTypeFont:
    """Load high-coverage bold font for crystal-clear readability."""
    for fn in ["segoeuib.ttf", "arialbd.ttf", "majallab.ttf"]:
        p = f"C:/Windows/Fonts/{fn}"
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def get_regular_font(size: int) -> ImageFont.FreeTypeFont:
    for fn in ["segoeui.ttf", "arial.ttf", "majalla.ttf"]:
        p = f"C:/Windows/Fonts/{fn}"
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


# ---------------------------------------------------------
# Concept 1: The "Atheer Minimalist Masterpiece" (Benchmark 2)
# ---------------------------------------------------------
def render_concept_1_atheer_style(
    photo_path: Path,
    out_path: Path,
    w: int = 1920,
    h: int = 1080,
) -> Path:
    """Directly emulates Benchmark 2 (Atheer / Dr. Omar El Shenety):
    - Presenter on the LEFT side with authentic studio lighting and direct camera engagement.
    - Architectural fluted-glass panel divider in the center (x: 750..1050) with zero ghosting.
    - Clean, dark luxury negative space on the RIGHT in Deep Forest Emerald (#134E35).
    - Large, bold, ultra-readable typography in Antique Vellum (#EFEBE0).
    - Subtitle 'حدوتة SLACK' with delicate gold rule.
    - Signature vertical Burnished Gold (#C49D4E) accent bar on the right edge.
    - Minimalist brand badges in top corners.
    """
    raw_bgr = cv2.imread(str(photo_path))
    raw_bgr = cv2.resize(raw_bgr, (w, h), interpolation=cv2.INTER_LANCZOS4)

    # Base canvas: Pure deep luxury emerald & midnight slate gradient (Zero ghosting!)
    canvas_bgr = np.zeros((h, w, 3), dtype=np.uint8)
    for x in range(w):
        u = x / float(w)
        # Deep forest emerald (#0E2219) on left to midnight slate (#0A130F) on right
        b = int(BGR_EMERALD_DARK[0] * (1.0 - u * 0.5) + BGR_INK_BLACK[0] * (u * 0.5))
        g = int(BGR_EMERALD_DARK[1] * (1.0 - u * 0.5) + BGR_INK_BLACK[1] * (u * 0.5))
        r = int(BGR_EMERALD_DARK[2] * (1.0 - u * 0.5) + BGR_INK_BLACK[2] * (u * 0.5))
        canvas_bgr[:, x] = (b, g, r)

    # 1. Left side (x: 0..880): Yahya's authentic room and portrait
    # Crop Yahya centered in his frame (x: 480..1360 from raw) and position at x: 20..900
    yahya_sub = raw_bgr[:, 480:1360]
    sub_w = yahya_sub.shape[1]
    
    # Smooth alpha feathering on the right edge of Yahya's crop (x: 720..900)
    alpha_mask = np.ones((h, sub_w), dtype=np.float32)
    fade_len = 200
    for ix in range(fade_len):
        alpha_mask[:, sub_w - fade_len + ix] = 1.0 - (ix / float(fade_len)) ** 1.8

    # Blend Yahya's portrait onto the canvas
    canvas_bgr[:, 20 : 20 + sub_w] = (
        yahya_sub.astype(np.float32) * alpha_mask[:, :, None]
        + canvas_bgr[:, 20 : 20 + sub_w].astype(np.float32) * (1.0 - alpha_mask[:, :, None])
    ).astype(np.uint8)

    # 2. Add Fluted Glass Divider Overlay in the center (x: 780..1060)
    # Replicates Benchmark 2's signature frosted glass partition
    fluted_w = 260
    fx0 = 780
    fluted_patch = canvas_bgr[:, fx0 : fx0 + fluted_w].copy().astype(np.float32)
    for col_idx in range(fluted_w):
        # Vertical fluted glass refractive bands
        stripe = math.sin(col_idx * 0.38) * 16.0
        # Add subtle vertical specular highlights
        spec = 14.0 if (col_idx % 16) < 4 else -8.0
        fluted_patch[:, col_idx, 0] = np.clip(fluted_patch[:, col_idx, 0] + stripe * 0.5 + spec * 0.4, 0, 255)
        fluted_patch[:, col_idx, 1] = np.clip(fluted_patch[:, col_idx, 1] + stripe * 0.8 + spec * 0.6, 0, 255)
        fluted_patch[:, col_idx, 2] = np.clip(fluted_patch[:, col_idx, 2] + stripe * 0.4 + spec * 0.3, 0, 255)

    canvas_bgr[:, fx0 : fx0 + fluted_w] = cv2.addWeighted(
        canvas_bgr[:, fx0 : fx0 + fluted_w], 0.30, fluted_patch.astype(np.uint8), 0.70, 0
    )

    # Draw rounded rectangle frame outline for the fluted glass screen (Benchmark 2 signature!)
    cv2.rectangle(canvas_bgr, (fx0, 140), (w - 70, h - 140), (45, 68, 38), thickness=2, lineType=cv2.LINE_AA)

    # 3. Clean Dark Emerald Wash on the Right Side (x: 1040..1920) for 100% pure typography contrast
    for x in range(1000, w):
        fade_right = min(1.0, (x - 1000) / 450.0)
        pure_dark = np.array(BGR_EMERALD_DARK, dtype=np.float32) * 0.25 + np.array(BGR_INK_BLACK, dtype=np.float32) * 0.75
        canvas_bgr[:, x] = (
            canvas_bgr[:, x].astype(np.float32) * (1.0 - fade_right * 0.92)
            + pure_dark * (fade_right * 0.92)
        ).astype(np.uint8)

    # Convert to PIL for Typography and Graphic Accents
    pil_img = Image.fromarray(cv2.cvtColor(canvas_bgr, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img)

    # 4. Signature Vertical Burnished Gold Accent Bar on Far Right (Benchmark 2 feature)
    bar_w = 32
    draw.rectangle([w - bar_w, 0, w, h], fill=RGB_GOLD_PRIMARY)
    draw.line([(w - bar_w - 2, 0), (w - bar_w - 2, h)], fill=RGB_GOLD_BRIGHT, width=2)

    # 5. Top Brand Identity & Category Badges (Benchmark 2 header styling)
    font_brand = get_bold_font(42)
    font_sub_tag = get_bold_font(36)

    # Top-Left: Channel Name ("حواديت بيزنس")
    txt_channel = safe_ar("حواديت بيزنس")
    draw.text((80, 55), txt_channel, font=font_brand, fill=RGB_VELLUM_LIGHT)
    draw.line([(80, 110), (300, 110)], fill=RGB_GOLD_PRIMARY, width=3)

    # Top-Right: Category ("تحقيق استراتيجي")
    txt_cat = safe_ar("تحقيق استراتيجي")
    bb_cat = draw.textbbox((0, 0), txt_cat, font=font_sub_tag)
    cat_w = bb_cat[2] - bb_cat[0]
    draw.text((w - bar_w - 80 - cat_w, 55), txt_cat, font=font_sub_tag, fill=RGB_GOLD_PRIMARY)

    # 6. Large, Ultra-Clean Typography on the Right Side
    # Line 1: "مكنوش عارفين"
    # Line 2: "ان معاهم الحل!"
    font_title = get_bold_font(102)
    font_sub = get_bold_font(56)

    t_line1 = safe_ar("مكنوش عارفين")
    t_line2 = safe_ar("إن معاهم الحل!")

    tx_right = w - bar_w - 110
    text_y0 = 360

    # Line 1
    bb1 = draw.textbbox((0, 0), t_line1, font=font_title)
    w1 = bb1[2] - bb1[0]
    p1_x = tx_right - w1
    p1_y = text_y0
    draw.text((p1_x + 4, p1_y + 5), t_line1, font=font_title, fill=RGB_INK_BLACK)
    draw.text((p1_x, p1_y), t_line1, font=font_title, fill=RGB_VELLUM_LIGHT)

    # Line 2
    bb2 = draw.textbbox((0, 0), t_line2, font=font_title)
    w2 = bb2[2] - bb2[0]
    p2_x = tx_right - w2
    p2_y = text_y0 + 138
    draw.text((p2_x + 4, p2_y + 5), t_line2, font=font_title, fill=RGB_INK_BLACK)
    draw.text((p2_x, p2_y), t_line2, font=font_title, fill=RGB_VELLUM_LIGHT)

    # 7. Sub-heading: "حدوتة SLACK" (Benchmark 2 subtitle style with gold rule)
    t_sub = safe_ar("حدوتة SLACK")
    bb_sub = draw.textbbox((0, 0), t_sub, font=font_sub)
    w_sub = bb_sub[2] - bb_sub[0]
    sub_x = tx_right - w_sub
    sub_y = p2_y + 185

    line_x0 = tx_right - w_sub - 220
    line_x1 = tx_right - w_sub - 30
    draw.line([(line_x0, sub_y + 35), (line_x1, sub_y + 35)], fill=RGB_GOLD_PRIMARY, width=3)

    draw.text((sub_x + 2, sub_y + 3), t_sub, font=font_sub, fill=RGB_INK_BLACK)
    draw.text((sub_x, sub_y), t_sub, font=font_sub, fill=RGB_GOLD_PRIMARY)

    pil_img.save(str(out_path), quality=96)
    return out_path


# ---------------------------------------------------------
# Concept 2: The "Al-Sharq Al-Awsat Two-Tier Power Block" (Benchmark 1)
# ---------------------------------------------------------
def render_concept_2_sharq_style(
    photo_path: Path,
    out_path: Path,
    w: int = 1920,
    h: int = 1080,
) -> Path:
    """Emulates Benchmark 1 (Al-Sharq Al-Awsat Al-Jadid):
    - Presenter on the RIGHT side with strong direct camera contact.
    - Clean, dark luxury backdrop on the left (zero ghosting).
    - Two-tier high-contrast container block on the LEFT side:
      * Tier 1: Burnished Gold container with Dark Slate text: 'حدوتة SLACK'
      * Tier 2: Antique Vellum container with Deep Emerald text: 'مكنوش عارفين ان معاهم الحل'
    """
    raw_bgr = cv2.imread(str(photo_path))
    raw_bgr = cv2.resize(raw_bgr, (w, h), interpolation=cv2.INTER_LANCZOS4)

    # Clean gradient base (no ghosting!)
    canvas_bgr = np.zeros((h, w, 3), dtype=np.uint8)
    for x in range(w):
        u = x / float(w)
        b = int(BGR_INK_BLACK[0] * (1.0 - u * 0.4) + BGR_EMERALD_DARK[0] * (u * 0.5))
        g = int(BGR_INK_BLACK[1] * (1.0 - u * 0.4) + BGR_EMERALD_DARK[1] * (u * 0.5))
        r = int(BGR_INK_BLACK[2] * (1.0 - u * 0.4) + BGR_EMERALD_DARK[2] * (u * 0.5))
        canvas_bgr[:, x] = (b, g, r)

    # Place Yahya on the RIGHT (x: 880..1920)
    yahya_crop = raw_bgr[:, 520:1440]
    cw = yahya_crop.shape[1]
    tx0 = 960
    tx1 = min(w, tx0 + cw)
    cw_fit = tx1 - tx0

    mask = np.ones((h, cw_fit), dtype=np.float32)
    fade_w = 220
    for ix in range(fade_w):
        mask[:, ix] = (ix / float(fade_w)) ** 1.6

    canvas_bgr[:, tx0:tx1] = (
        yahya_crop[:, :cw_fit].astype(np.float32) * mask[:, :, None]
        + canvas_bgr[:, tx0:tx1].astype(np.float32) * (1.0 - mask[:, :, None])
    ).astype(np.uint8)

    # Left half (x: 0..1080) is pure, clean, rich Deep Emerald / Midnight Slate
    for x in range(1100):
        fade_l = max(0.0, 1.0 - (x / 1100.0))
        dark_col = np.array(BGR_INK_BLACK, dtype=np.float32) * 0.85 + np.array(BGR_EMERALD_DARK, dtype=np.float32) * 0.15
        canvas_bgr[:, x] = (
            canvas_bgr[:, x].astype(np.float32) * (1.0 - fade_l * 0.95)
            + dark_col * (fade_l * 0.95)
        ).astype(np.uint8)

    pil_img = Image.fromarray(cv2.cvtColor(canvas_bgr, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img)

    # Top Brand Header
    font_brand = get_bold_font(44)
    draw.text((90, 60), safe_ar("حواديت بيزنس"), font=font_brand, fill=RGB_GOLD_PRIMARY)
    draw.line([(90, 118), (330, 118)], fill=RGB_GOLD_PRIMARY, width=3)

    # Two-Tier Container Banners on Left Side
    # Tier 1 Container: Burnished Gold container with Dark Slate text: "حدوتة SLACK"
    font_pill = get_bold_font(48)
    txt_pill = safe_ar("حدوتة SLACK")
    bb_pill = draw.textbbox((0, 0), txt_pill, font=font_pill)
    pw = bb_pill[2] - bb_pill[0] + 64
    ph = 82
    px0 = 90
    py0 = 420

    draw.rectangle([px0 + 8, py0 + 8, px0 + pw + 8, py0 + ph + 8], fill=RGB_INK_BLACK)
    draw.rectangle([px0, py0, px0 + pw, py0 + ph], fill=RGB_GOLD_PRIMARY)
    draw.rectangle([px0, py0, px0 + pw, py0 + ph], outline=RGB_EMERALD_DARK, width=3)
    draw.text((px0 + 32, py0 + 12), txt_pill, font=font_pill, fill=RGB_INK_BLACK)

    # Tier 2 Container: Antique Vellum solid block with Deep Forest Emerald text
    font_main = get_bold_font(84)
    t_m1 = safe_ar("مكنوش عارفين")
    t_m2 = safe_ar("ان معاهم الحل!")

    bw = 940
    bh = 250
    bx0 = 90
    by0 = py0 + ph + 24

    draw.rectangle([bx0 + 12, by0 + 12, bx0 + bw + 12, by0 + bh + 12], fill=RGB_INK_BLACK)
    draw.rectangle([bx0, by0, bx0 + bw, by0 + bh], fill=RGB_VELLUM_LIGHT)
    draw.rectangle([bx0, by0, bx0 + bw, by0 + bh], outline=RGB_GOLD_PRIMARY, width=5)
    draw.rectangle([bx0 + 6, by0 + 6, bx0 + bw - 6, by0 + bh - 6], outline=RGB_INK_BLACK, width=2)

    bb_m1 = draw.textbbox((0, 0), t_m1, font=font_main)
    w_m1 = bb_m1[2] - bb_m1[0]
    draw.text((bx0 + bw - 45 - w_m1, by0 + 20), t_m1, font=font_main, fill=RGB_EMERALD_PRI)

    bb_m2 = draw.textbbox((0, 0), t_m2, font=font_main)
    w_m2 = bb_m2[2] - bb_m2[0]
    draw.text((bx0 + bw - 45 - w_m2, by0 + 130), t_m2, font=font_main, fill=RGB_INK_BLACK)

    pil_img.save(str(out_path), quality=96)
    return out_path


# ---------------------------------------------------------
# Concept 3: The "Executive Spotlight & Floating Gold Typography"
# ---------------------------------------------------------
def render_concept_3_spotlight_style(
    photo_path: Path,
    out_path: Path,
    w: int = 1920,
    h: int = 1080,
) -> Path:
    """Combines Benchmark 2 elegance with Benchmark 3 cinematic intensity:
    - Presenter on the RIGHT (intense direct eye contact, hands gesturing).
    - Pure clean background gradient (zero ghosting).
    - Large floating typographic lockup with zero boxed clutter:
      * Line 1: 'مكنوش عارفين' (Antique Vellum #EFEBE0)
      * Line 2: 'ان معاهم الحل!' (Burnished Gold #C49D4E)
      * Category Badge: 'حدوتة SLACK' with gold divider.
    """
    raw_bgr = cv2.imread(str(photo_path))
    raw_bgr = cv2.resize(raw_bgr, (w, h), interpolation=cv2.INTER_LANCZOS4)

    # Clean gradient base
    canvas_bgr = np.zeros((h, w, 3), dtype=np.uint8)
    for x in range(w):
        u = x / float(w)
        b = int(BGR_EMERALD_DARK[0] * (1.0 - u * 0.4) + BGR_INK_BLACK[0] * (u * 0.6))
        g = int(BGR_EMERALD_DARK[1] * (1.0 - u * 0.4) + BGR_INK_BLACK[1] * (u * 0.6))
        r = int(BGR_EMERALD_DARK[2] * (1.0 - u * 0.4) + BGR_INK_BLACK[2] * (u * 0.6))
        canvas_bgr[:, x] = (b, g, r)

    # Place Yahya on the RIGHT (x: 940..1920)
    yahya_crop = raw_bgr[:, 520:1440]
    cw = yahya_crop.shape[1]
    tx0 = 960
    tx1 = min(w, tx0 + cw)
    cw_fit = tx1 - tx0

    mask = np.ones((h, cw_fit), dtype=np.float32)
    fade_w = 240
    for ix in range(fade_w):
        mask[:, ix] = (ix / float(fade_w)) ** 1.6

    canvas_bgr[:, tx0:tx1] = (
        yahya_crop[:, :cw_fit].astype(np.float32) * mask[:, :, None]
        + canvas_bgr[:, tx0:tx1].astype(np.float32) * (1.0 - mask[:, :, None])
    ).astype(np.uint8)

    # Left half is dark, clean, and luxurious
    for x in range(1120):
        fade = max(0.0, 1.0 - (x / 1120.0))
        canvas_bgr[:, x] = (
            canvas_bgr[:, x].astype(np.float32) * (1.0 - fade * 0.94)
            + np.array(BGR_INK_BLACK, dtype=np.float32) * (fade * 0.94)
        ).astype(np.uint8)

    pil_img = Image.fromarray(cv2.cvtColor(canvas_bgr, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img)

    # Top Brand Identity
    font_brand = get_bold_font(42)
    draw.text((95, 60), safe_ar("حواديت بيزنس"), font=font_brand, fill=RGB_VELLUM_LIGHT)
    draw.line([(95, 115), (320, 115)], fill=RGB_GOLD_PRIMARY, width=3)

    # Category Pill: "حدوتة SLACK"
    font_cat = get_bold_font(42)
    txt_cat = safe_ar("حدوتة SLACK")
    bb_c = draw.textbbox((0, 0), txt_cat, font=font_cat)
    cw_box = bb_c[2] - bb_c[0] + 54
    ch_box = 72
    cx0, cy0 = 95, 340

    draw.rounded_rectangle([cx0, cy0, cx0 + cw_box, cy0 + ch_box], radius=8, fill=(*RGB_EMERALD_PRI, 240), outline=RGB_GOLD_PRIMARY, width=3)
    draw.text((cx0 + 27, cy0 + 12), txt_cat, font=font_cat, fill=RGB_GOLD_PRIMARY)

    # Floating Dual-Tone Headline
    font_h1 = get_bold_font(104)
    font_h2 = get_bold_font(108)

    t_h1 = safe_ar("مكنوش عارفين")
    t_h2 = safe_ar("ان معاهم الحل!")

    h1_y = cy0 + ch_box + 44
    draw.text((95 + 5, h1_y + 6), t_h1, font=font_h1, fill=RGB_INK_BLACK)
    draw.text((95, h1_y), t_h1, font=font_h1, fill=RGB_VELLUM_LIGHT)

    h2_y = h1_y + 140
    draw.text((95 + 5, h2_y + 6), t_h2, font=font_h2, fill=RGB_INK_BLACK)
    draw.text((95, h2_y), t_h2, font=font_h2, fill=RGB_GOLD_PRIMARY)

    draw.line([(95, h2_y + 155), (480, h2_y + 155)], fill=RGB_GOLD_PRIMARY, width=4)

    pil_img.save(str(out_path), quality=96)
    return out_path


def build_all_thumbnail_options():
    repo_root = Path(".")
    photos_dir = repo_root / "media/Yahya Photos"
    art_dir = Path(r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a")
    out_dir = repo_root / "media/filmora_exports/thumbnails"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Pick best candidates
    photo_open_hands = photos_dir / "Screenshot 2026-11-10 172620.png"
    photo_clasp_hands = photos_dir / "Screenshot 2026-11-10 172504.png"
    photo_thoughtful = photos_dir / "Screenshot 2026-11-10 162930.png"

    # 1. Concept 1: Atheer Style (Benchmark 2)
    c1_out = out_dir / "thumbnail_concept_1_atheer_style.jpg"
    c1_art = art_dir / "thumbnail_concept_1_atheer_style.jpg"
    print("Generating Concept 1 (Atheer Style - Benchmark 2)...")
    render_concept_1_atheer_style(photo_open_hands, c1_out)
    render_concept_1_atheer_style(photo_open_hands, c1_art)

    # 2. Concept 2: Al-Sharq Style (Benchmark 1)
    c2_out = out_dir / "thumbnail_concept_2_sharq_style.jpg"
    c2_art = art_dir / "thumbnail_concept_2_sharq_style.jpg"
    print("Generating Concept 2 (Al-Sharq Style - Benchmark 1)...")
    render_concept_2_sharq_style(photo_clasp_hands, c2_out)
    render_concept_2_sharq_style(photo_clasp_hands, c2_art)

    # 3. Concept 3: Spotlight Dual-Tone Style (Benchmark 3 & 2)
    c3_out = out_dir / "thumbnail_concept_3_spotlight_style.jpg"
    c3_art = art_dir / "thumbnail_concept_3_spotlight_style.jpg"
    print("Generating Concept 3 (Spotlight Dual-Tone Style)...")
    render_concept_3_spotlight_style(photo_thoughtful, c3_out)
    render_concept_3_spotlight_style(photo_thoughtful, c3_art)

    # 4. Generate 3x1 Comparison Contact Sheet
    t1 = cv2.resize(cv2.imread(str(c1_art)), (640, 360), interpolation=cv2.INTER_AREA)
    t2 = cv2.resize(cv2.imread(str(c2_art)), (640, 360), interpolation=cv2.INTER_AREA)
    t3 = cv2.resize(cv2.imread(str(c3_art)), (640, 360), interpolation=cv2.INTER_AREA)

    # Add label bars
    for img, lbl in [(t1, "Concept 1: Atheer Editorial (Benchmark 2)"), (t2, "Concept 2: Al-Sharq Two-Tier (Benchmark 1)"), (t3, "Concept 3: Spotlight Dual-Tone")]:
        cv2.rectangle(img, (0, 0), (640, 40), BGR_EMERALD_DARK, -1)
        cv2.line(img, (0, 40), (640, 40), BGR_GOLD_PRIMARY, 2)
        cv2.putText(img, lbl, (15, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.65, BGR_GOLD_PRIMARY, 2)

    contact = np.hstack([t1, t2, t3])
    contact_path = art_dir / "thumbnail_comparison_grid.jpg"
    cv2.imwrite(str(contact_path), contact, [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(f"Saved contact sheet to {contact_path}")


if __name__ == "__main__":
    build_all_thumbnail_options()
