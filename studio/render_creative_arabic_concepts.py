"""Creative YouTube Concepts Engine for Hawadeet Business: The Slack Masterclass.

Synthesizes 4 distinct, non-basic visual archetypes inspired by top Arabic creators:
1. Concept A: Al-Daheeh Visual Paradox (The $27B Accidental Goldmine / Holographic Neon Artifact).
2. Concept B: Al-Mokhber Al-Iqtisadi Forensic Crime Scene (Investigative Redlines, Crime Tape, SEC Stamp).
3. Concept C: Droos Online / Magnates Media Two-Realities Split (0$ Game Failure vs $27B NYSE Empire).
4. Concept D: Bloomberg / Thmanyah Minimalist Corporate Thriller (The Microsoft Threat & Boardroom Panic).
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

# Color definitions
RGB_GOLD = (245, 158, 11)
RGB_WHITE = (255, 255, 255)
RGB_CRIMSON = (220, 38, 38)
RGB_CYAN = (6, 182, 212)
RGB_NAVY = (10, 17, 40)
RGB_EMERALD = (16, 185, 129)
RGB_PURPLE = (147, 51, 234)


def safe_ar(text: str) -> str:
    """Format Arabic text with proper glyph shaping and RTL reordering."""
    if not text:
        return ""
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text


def get_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    p = Path("C:/Windows/Fonts") / name
    if p.exists():
        return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def load_calibrated_yahya(target_h: int = 1060) -> Tuple[np.ndarray, np.ndarray]:
    """Load Dr. Yahya with calibrated Mediterranean skin science."""
    cutout_path = Path("media/filmora_exports/dr_yahya_cinema_calibrated.png")
    if not cutout_path.exists():
        cutout_path = Path("media/filmora_exports/dr_yahya_162857_master_cutout.png")

    img = cv2.imread(str(cutout_path), cv2.IMREAD_UNCHANGED)
    bgr = img[:, :, :3]
    alpha = img[:, :, 3].astype(np.float32) / 255.0

    orig_h, orig_w = bgr.shape[:2]
    scale = target_h / float(orig_h)
    target_w = int(orig_w * scale)

    scaled_bgr = cv2.resize(bgr, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
    scaled_alpha = cv2.resize(alpha, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)

    return scaled_bgr, scaled_alpha


def load_slack_logo(target_size: int = 360) -> Tuple[np.ndarray, np.ndarray]:
    """Load isolated Slack multi-color hashtag logo."""
    p = Path("assets/slack_logo_isolated.png")
    img = cv2.imread(str(p), cv2.IMREAD_UNCHANGED)
    if img is None:
        # Fallback dummy
        img = np.zeros((target_size, target_size, 4), dtype=np.uint8)
        img[:, :, 0] = 200
        img[:, :, 3] = 255

    bgr = img[:, :, :3]
    alpha = img[:, :, 3].astype(np.float32) / 255.0

    h, w = bgr.shape[:2]
    scale = target_size / float(max(h, w))
    tw, th = int(w * scale), int(h * scale)

    sbgr = cv2.resize(bgr, (tw, th), interpolation=cv2.INTER_LANCZOS4)
    salpha = cv2.resize(alpha, (tw, th), interpolation=cv2.INTER_LANCZOS4)
    return sbgr, salpha


def composite_alpha(canvas: np.ndarray, bgr: np.ndarray, alpha: np.ndarray, x: int, y: int) -> np.ndarray:
    """Composite RGBA onto BGR canvas."""
    ch, cw = canvas.shape[:2]
    bh, bw = bgr.shape[:2]

    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(cw, x + bw)
    y1 = min(ch, y + bh)

    if x1 <= x0 or y1 <= y0:
        return canvas

    px0 = x0 - x
    py0 = y0 - y
    px1 = px0 + (x1 - x0)
    py1 = py0 + (y1 - y0)

    roi = canvas[y0:y1, x0:x1].astype(np.float32)
    p_roi = bgr[py0:py1, px0:px1].astype(np.float32)
    a_roi = alpha[py0:py1, px0:px1, np.newaxis]

    canvas[y0:y1, x0:x1] = np.clip(p_roi * a_roi + roi * (1.0 - a_roi), 0, 255).astype(np.uint8)
    return canvas


# =============================================================================
# CONCEPT 1: Al-Daheeh Visual Paradox ("الكنز اللي في الزبالة" / Accidental 27B)
# =============================================================================
def render_concept_1_daheeh_paradox(yahya_bgr: np.ndarray, yahya_alpha: np.ndarray, out_file: Path):
    """Concept 1: Glowing 3D Slack artifact emerging from retro failed game, dark studio volumetric lighting."""
    w, h = 1920, 1080

    # 1. Dark Cinematic Studio Backdrop with volumetric purple & amber glow
    canvas = np.zeros((h, w, 3), dtype=np.uint8)
    # Radial glow from center-left where the artifact floats
    cx, cy = 600, 520
    y_coords, x_coords = np.ogrid[:h, :w]
    dist = np.sqrt((x_coords - cx) ** 2 + (y_coords - cy) ** 2)

    # Base dark gradient (Obsidian Navy)
    grad = np.clip(35.0 - (dist / 1400.0) * 28.0, 6.0, 35.0)
    canvas[:, :, 0] = grad.astype(np.uint8)  # Blue
    canvas[:, :, 1] = (grad * 0.5).astype(np.uint8)  # Green
    canvas[:, :, 2] = (grad * 0.4).astype(np.uint8)  # Red

    # Volumetric purple god-rays and halo behind the Slack logo
    halo = np.exp(-((dist / 380.0) ** 2))
    canvas[:, :, 0] = np.clip(canvas[:, :, 0] + halo * 140, 0, 255).astype(np.uint8)
    canvas[:, :, 1] = np.clip(canvas[:, :, 1] + halo * 30, 0, 255).astype(np.uint8)
    canvas[:, :, 2] = np.clip(canvas[:, :, 2] + halo * 110, 0, 255).astype(np.uint8)

    # NYSE subtle silhouette in the upper right background
    slack_bg = cv2.imread("C:/Users/YahyaGaberTAQAHoldin/.gemini/antigravity/brain/5ff435d0-0054-45b7-a7d5-8a2265e3cd1a/.user_uploaded/media_1794342361268_dd75ec31.jpg")
    if slack_bg is not None:
        s_crop = cv2.resize(slack_bg[0:350, 300:700], (900, 600))
        s_blur = cv2.GaussianBlur(s_crop, (25, 25), 8.0)
        canvas[:600, 1020:] = cv2.addWeighted(canvas[:600, 1020:], 0.65, s_blur, 0.35, 0)

    # 2. Glowing 3D Slack Holographic Logo Artifact
    logo_bgr, logo_alpha = load_slack_logo(target_size=420)
    lh, lw = logo_bgr.shape[:2]
    # Invert/boost colors for holographic neon radiance
    logo_neon = logo_bgr.astype(np.float32) * 1.35
    logo_neon = np.clip(logo_neon, 0, 255).astype(np.uint8)

    # Drop outer neon aura
    aura = cv2.GaussianBlur(logo_alpha, (41, 41), 18.0)
    aura_bgr = np.zeros((lh, lw, 3), dtype=np.uint8)
    aura_bgr[:, :, 0] = 250  # Neon Purple Blue
    aura_bgr[:, :, 2] = 230  # Red/Magenta
    canvas = composite_alpha(canvas, aura_bgr, aura * 0.85, cx - lw // 2, cy - lh // 2)
    canvas = composite_alpha(canvas, logo_neon, logo_alpha, cx - lw // 2, cy - lh // 2)

    # 3. Retro "GAME OVER / فشل المشروع" Broken CRT Screen below the artifact
    crt_w, crt_h = 480, 240
    crt_x, crt_y = cx - crt_w // 2, cy + lh // 2 - 30
    cv2.rectangle(canvas, (crt_x, crt_y), (crt_x + crt_w, crt_y + crt_h), (25, 30, 45), -1)
    cv2.rectangle(canvas, (crt_x, crt_y), (crt_x + crt_w, crt_y + crt_h), (80, 95, 130), 3)
    # Retro scanlines
    for sl in range(crt_y + 4, crt_y + crt_h - 4, 8):
        cv2.line(canvas, (crt_x + 4, sl), (crt_x + crt_w - 4, sl), (15, 20, 30), 1)

    # 4. Composite Dr. Yahya on Right Side (flipped to look at the artifact)
    flipped_yahya = cv2.flip(yahya_bgr, 1)
    flipped_alpha = cv2.flip(yahya_alpha, 1)

    # Add magenta rim light reflection from the artifact on Yahya's left side
    yw = flipped_yahya.shape[1]
    magenta_rim = np.array([180, 30, 160], dtype=np.float32)
    x_map = np.linspace(1.0, 0.0, yw, dtype=np.float32)[np.newaxis, :, np.newaxis]
    yahya_relit = np.clip(flipped_yahya.astype(np.float32) + magenta_rim * x_map * 0.40 * flipped_alpha[:, :, np.newaxis], 0, 255).astype(np.uint8)

    pos_x = w - yw + 50
    canvas = composite_alpha(canvas, yahya_relit, flipped_alpha, pos_x, 20)

    # 5. Master Typography in PIL (Less is More - 2 Massive Shock Words)
    pil = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil)

    font_huge = get_font("segoeuib.ttf", 128)
    font_sub = get_font("tahomabd.ttf", 52)
    font_crt = get_font("tahomabd.ttf", 36)

    # Text inside CRT monitor
    draw.text((crt_x + 60, crt_y + 35), safe_ar("مشروع فاشل: GLITCH"), fill=(220, 50, 50), font=font_crt)
    draw.text((crt_x + 120, crt_y + 110), safe_ar("الخسارة: 100%"), fill=(160, 175, 195), font=font_crt)
    draw.line([(crt_x + 50, crt_y + 180), (crt_x + crt_w - 50, crt_y + 180)], fill=(220, 50, 50), width=3)

    # Massive Curiosity Hook in Upper Left
    txt1 = safe_ar("كنز بالصدفة!")
    txt2 = safe_ar("27 مليار دولار")

    # Multi-tier drop shadows
    draw.text((85, 115), txt1, fill=(0, 0, 0), font=font_huge)
    draw.text((80, 110), txt1, fill=(255, 255, 255), font=font_huge)

    # Glowing Gold Badge for $27 Billion
    bb = draw.textbbox((0, 0), txt2, font=font_sub)
    bw = bb[2] - bb[0] + 40
    bh = bb[3] - bb[1] + 20
    draw.rounded_rectangle([80, 280, 80 + bw, 280 + bh], radius=12, fill=(245, 158, 11), outline=(255, 255, 255), width=2)
    draw.text((100, 286), txt2, fill=(10, 17, 40), font=font_sub)

    # Channel Brand Monogram Top Right
    draw.text((w - 380, 50), safe_ar("حواديت بيزنس"), fill=(245, 158, 11), font=font_sub)

    out = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    cv2.imwrite(str(out_file), out, [cv2.IMWRITE_JPEG_QUALITY, 98])
    return out_file


# =============================================================================
# CONCEPT 2: Al-Mokhber Al-Iqtisadi Forensic Crime Scene ($27B Wall Street Audit)
# =============================================================================
def render_concept_2_mokhber_forensic(yahya_bgr: np.ndarray, yahya_alpha: np.ndarray, out_file: Path):
    """Concept 2: High-contrast investigative financial crime scene with laser lines, stamps, and Wall Street."""
    w, h = 1920, 1080

    # 1. Gritty Dark Background with Wall Street NYSE building
    slack_bg = cv2.imread("C:/Users/YahyaGaberTAQAHoldin/.gemini/antigravity/brain/5ff435d0-0054-45b7-a7d5-8a2265e3cd1a/.user_uploaded/media_1794342361268_dd75ec31.jpg")
    canvas = np.zeros((h, w, 3), dtype=np.uint8)
    if slack_bg is not None:
        scaled = cv2.resize(slack_bg, (w, h))
        # Desaturate and darken to create high-stakes financial thriller mood
        gray = cv2.cvtColor(scaled, cv2.COLOR_BGR2GRAY)
        canvas = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        canvas = (canvas.astype(np.float32) * 0.45).astype(np.uint8)
        # Add cold teal tint to shadows
        canvas[:, :, 0] = np.clip(canvas[:, :, 0] + 25, 0, 255)

    # 2. Forensic Red Investigative String & Laser Graph
    # Rising stock valuation laser line from bottom left to top center
    pts = np.array([[100, 920], [450, 780], [700, 680], [980, 380], [1200, 220]], dtype=np.int32)
    cv2.polylines(canvas, [pts], isClosed=False, color=(30, 30, 230), thickness=6, lineType=cv2.LINE_AA)
    # Glowing nodes
    for p in pts:
        cv2.circle(canvas, tuple(p), 12, (20, 220, 255), -1)
        cv2.circle(canvas, tuple(p), 18, (0, 0, 255), 3)

    # 3. Composite Dr. Yahya on Right Side
    yw = yahya_bgr.shape[1]
    # Add warm amber rim on camera side
    canvas = composite_alpha(canvas, yahya_bgr, yahya_alpha, w - yw + 80, 20)

    # 4. Yellow Crime Scene Tape & Forensic Evidence Docket
    pil = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil)

    font_title = get_font("segoeuib.ttf", 108)
    font_sub = get_font("tahomabd.ttf", 48)
    font_stamp = get_font("segoeuib.ttf", 52)
    font_docket = get_font("tahomabd.ttf", 36)

    # Forensic Crimson Rubber Stamp Impact: [سري للغاية: سر الـ 27 مليار]
    stamp_w, stamp_h = 580, 110
    stamp_x, stamp_y = 100, 120
    # Angled stamp
    draw.rectangle([stamp_x, stamp_y, stamp_x + stamp_w, stamp_y + stamp_h], fill=(220, 38, 38, 230), outline=(255, 255, 255), width=3)
    draw.text((stamp_x + 35, stamp_y + 22), safe_ar("تحقيق خاص: سر الصفقة"), fill=(255, 255, 255), font=font_stamp)

    # Main Bold Typography with Yellow Highlighter Sweep
    y_text = 290
    t1 = safe_ar("مكنوش عارفين")
    t2 = safe_ar("إن الحل معاهم!")

    # Yellow highlighter bar behind Line 2
    draw.rectangle([90, y_text + 155, 820, y_text + 250], fill=(250, 204, 21))

    # Line 1: Pure White on dark set
    draw.text((105, y_text + 5), t1, fill=(0, 0, 0), font=font_title)
    draw.text((100, y_text), t1, fill=(255, 255, 255), font=font_title)

    # Line 2: Heavy Black on Yellow Highlighter
    draw.text((100, y_text + 145), t2, fill=(10, 17, 40), font=font_title)

    # Bottom Investigative Evidence Pill: "من إفلاس مؤكد ➔ استحواذ تاريخي"
    pill_y = 660
    draw.rounded_rectangle([100, pill_y, 760, pill_y + 80], radius=10, fill=(15, 23, 42, 240), outline=(220, 38, 38), width=3)
    draw.text((125, pill_y + 14), safe_ar("من إفلاس مؤكد ➔ 27,000,000,000 $"), fill=(245, 158, 11), font=font_sub)

    # Channel Brand Monogram Top Right
    draw.text((w - 380, 50), safe_ar("المخبر الاستراتيجي"), fill=(220, 38, 38), font=font_sub)

    out = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    cv2.imwrite(str(out_file), out, [cv2.IMWRITE_JPEG_QUALITY, 98])
    return out_file


# =============================================================================
# CONCEPT 3: Droos Online / Magnates Media Two-Realities Split (0$ vs 27B$)
# =============================================================================
def render_concept_3_split_reality(yahya_bgr: np.ndarray, yahya_alpha: np.ndarray, out_file: Path):
    """Concept 3: Dynamic split screen: 0$ Bankrupt Gaming Studio vs $27B Golden Wall Street Empire."""
    w, h = 1920, 1080
    canvas = np.zeros((h, w, 3), dtype=np.uint8)

    # 1. Left Half: 0$ Failure (Cold Desaturated Cyan/Blue)
    canvas[:, :w//2, 0] = 70   # Cold blue
    canvas[:, :w//2, 1] = 40
    canvas[:, :w//2, 2] = 20

    # 2. Right Half: 27B$ Empire (Rich Warm Golden Wall Street)
    slack_bg = cv2.imread("C:/Users/YahyaGaberTAQAHoldin/.gemini/antigravity/brain/5ff435d0-0054-45b7-a7d5-8a2265e3cd1a/.user_uploaded/media_1794342361268_dd75ec31.jpg")
    if slack_bg is not None:
        s_half = cv2.resize(slack_bg, (w // 2, h))
        # Warm golden grade
        s_half[:, :, 2] = np.clip(s_half[:, :, 2] * 1.25, 0, 255)
        canvas[:, w//2:] = s_half

    # 3. Glowing Energy Lightning Seam down the center
    seam_x = w // 2
    cv2.line(canvas, (seam_x - 10, 0), (seam_x - 10, h), (0, 180, 255), 4)
    cv2.line(canvas, (seam_x + 10, 0), (seam_x + 10, h), (255, 200, 0), 4)

    # 4. Composite Dr. Yahya Right in the Center
    yw = yahya_bgr.shape[1]
    center_x = (w - yw) // 2
    # Dual-lighting: cold blue on left, golden glow on right
    h_y, w_y = yahya_bgr.shape[:2]
    split_map = np.linspace(-1.0, 1.0, w_y, dtype=np.float32)[np.newaxis, :, np.newaxis]
    yahya_split = yahya_bgr.astype(np.float32)
    # Left side (+ blue, - red)
    yahya_split[:, :, 0] += np.clip(-split_map[:, :, 0] * 35.0, 0, 50)
    # Right side (+ red/amber, - blue)
    yahya_split[:, :, 2] += np.clip(split_map[:, :, 0] * 40.0, 0, 60)
    yahya_split = np.clip(yahya_split, 0, 255).astype(np.uint8)

    canvas = composite_alpha(canvas, yahya_split, yahya_alpha, center_x, 20)

    # 5. Master Typography in PIL (Extreme Contrast Split Labels)
    pil = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil)

    font_giant_num = get_font("segoeuib.ttf", 110)
    font_lbl = get_font("tahomabd.ttf", 46)
    font_main = get_font("segoeuib.ttf", 92)

    # Left Side: [ 0 $ | لعبة مفلسة ]
    draw.text((80, 140), safe_ar("لعبة مفلسة"), fill=(148, 163, 184), font=font_lbl)
    draw.text((80, 220), "$ 0", fill=(239, 68, 68), font=font_giant_num)

    # Right Side: [ 27,000,000,000 $ | استحواذ تاريخي ]
    draw.text((w - 480, 140), safe_ar("استحواذ تاريخي"), fill=(245, 158, 11), font=font_lbl)
    draw.text((w - 560, 220), "$ 27B", fill=(34, 197, 94), font=font_giant_num)

    # Bottom Center Curiosity Anchor
    hook_text = safe_ar("مكنوش عارفين إن معاهم الكنز!")
    hbb = draw.textbbox((0, 0), hook_text, font=font_main)
    hw = hbb[2] - hbb[0] + 60
    hh = hbb[3] - hbb[1] + 28
    hx = (w - hw) // 2
    hy = h - 160

    draw.rounded_rectangle([hx, hy, hx + hw, hy + hh], radius=16, fill=(10, 17, 40, 245), outline=(245, 158, 11), width=4)
    draw.text((hx + 30, hy + 10), hook_text, fill=(255, 255, 255), font=font_main)

    out = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    cv2.imwrite(str(out_file), out, [cv2.IMWRITE_JPEG_QUALITY, 98])
    return out_file


# =============================================================================
# CONCEPT 4: Bloomberg / Thmanyah Corporate Thriller (Microsoft Threat & Boardroom)
# =============================================================================
def render_concept_4_bloomberg_thriller(yahya_bgr: np.ndarray, yahya_alpha: np.ndarray, out_file: Path):
    """Concept 4: Ultra-luxurious boardroom thriller: Dr. Yahya with Slack vs Microsoft corporate standoff."""
    w, h = 1920, 1080

    # 1. Luxurious Midnight Navy & Emerald Architecture
    canvas = np.zeros((h, w, 3), dtype=np.uint8)
    for x in range(w):
        u = x / float(w)
        canvas[:, x, 0] = int(35 * (1.0 - u) + 15 * u)
        canvas[:, x, 1] = int(18 * (1.0 - u) + 38 * u)
        canvas[:, x, 2] = int(10 * (1.0 - u) + 12 * u)

    # 2. Glowing Slack Logo on Left with Prismatic Color Reflection
    logo_bgr, logo_alpha = load_slack_logo(target_size=360)
    canvas = composite_alpha(canvas, logo_bgr, logo_alpha, 220, 280)

    # 3. Composite Dr. Yahya on Right Side with Rim Lighting
    yw = yahya_bgr.shape[1]
    canvas = composite_alpha(canvas, yahya_bgr, yahya_alpha, w - yw + 60, 20)

    # 4. Master Minimalist Typography in PIL (High-Status Intellectual Curiosity)
    pil = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil)

    font_q = get_font("segoeuib.ttf", 98)
    font_sub = get_font("tahomabd.ttf", 50)
    font_badge = get_font("tahomabd.ttf", 34)

    # Corporate Executive Tag
    draw.text((120, 90), safe_ar("حواديت بيزنس | أسرار مجالس الإدارة"), fill=(245, 158, 11), font=font_badge)
    draw.line([(120, 140), (450, 140)], fill=(245, 158, 11), width=2)

    # Provocative Boardroom Question
    q1 = safe_ar("ليه باعوا الشركة؟")
    q2 = safe_ar("رغم النمو الصاروخي!")

    draw.text((124, 664), q1, fill=(0, 0, 0), font=font_q)
    draw.text((120, 660), q1, fill=(255, 255, 255), font=font_q)

    draw.text((124, 784), q2, fill=(0, 0, 0), font=font_q)
    draw.text((120, 780), q2, fill=(245, 158, 11), font=font_q)

    # Punchy Context Ribbon: "كواليس الرعب من غزو مايكروسوفت"
    ribbon_y = 920
    draw.rounded_rectangle([120, ribbon_y, 780, ribbon_y + 70], radius=8, fill=(15, 23, 42), outline=(220, 38, 38), width=2)
    draw.text((140, ribbon_y + 12), safe_ar("كواليس الرعب من غزو مايكروسوفت"), fill=(255, 255, 255), font=font_sub)

    out = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    cv2.imwrite(str(out_file), out, [cv2.IMWRITE_JPEG_QUALITY, 98])
    return out_file


def main():
    print("=== Generating 4 Innovative YouTube Creator Concepts for Slack Episode ===")
    out_dir = Path("media/filmora_exports/thumbnails")
    out_dir.mkdir(parents=True, exist_ok=True)
    artifact_dir = Path("C:/Users/YahyaGaberTAQAHoldin/.gemini/antigravity/brain/5ff435d0-0054-45b7-a7d5-8a2265e3cd1a")

    # Load calibrated portrait
    yahya_bgr, yahya_alpha = load_calibrated_yahya(target_h=1060)

    # 1. Concept A (Al-Daheeh Visual Paradox)
    c1 = out_dir / "concept_1_daheeh_accidental_goldmine.jpg"
    print(f"Rendering Concept 1: {c1}...")
    render_concept_1_daheeh_paradox(yahya_bgr, yahya_alpha, c1)

    # 2. Concept B (Al-Mokhber Forensic Crime Scene)
    c2 = out_dir / "concept_2_mokhber_forensic_deal.jpg"
    print(f"Rendering Concept 2: {c2}...")
    render_concept_2_mokhber_forensic(yahya_bgr, yahya_alpha, c2)

    # 3. Concept C (Droos Online / Magnates Media Two-Realities Split)
    c3 = out_dir / "concept_3_split_reality_zero_vs_27b.jpg"
    print(f"Rendering Concept 3: {c3}...")
    render_concept_3_split_reality(yahya_bgr, yahya_alpha, c3)

    # 4. Concept D (Bloomberg / Thmanyah Corporate Thriller)
    c4 = out_dir / "concept_4_bloomberg_boardroom_thriller.jpg"
    print(f"Rendering Concept 4: {c4}...")
    render_concept_4_bloomberg_thriller(yahya_bgr, yahya_alpha, c4)

    # 5. Build 2x2 Master Comparison Showcase
    print("Building 2x2 Master Comparison Showcase Grid...")
    w_th, h_th = 960, 540
    i1 = Image.open(c1).resize((w_th, h_th), Image.Resampling.LANCZOS)
    i2 = Image.open(c2).resize((w_th, h_th), Image.Resampling.LANCZOS)
    i3 = Image.open(c3).resize((w_th, h_th), Image.Resampling.LANCZOS)
    i4 = Image.open(c4).resize((w_th, h_th), Image.Resampling.LANCZOS)

    grid_w = w_th * 2 + 60
    grid_h = h_th * 2 + 150
    grid = Image.new("RGB", (grid_w, grid_h), (8, 12, 18))
    draw = ImageDraw.Draw(grid)

    font_hdr = get_font("segoeuib.ttf", 36)
    font_lbl = get_font("tahomabd.ttf", 26)

    draw.text((40, 25), "Hawadeet Business | 4 New Creative Visual Concepts (Top Creator Archetypes)", fill=(255, 255, 255), font=font_hdr)

    # Row 1
    grid.paste(i1, (20, 90))
    grid.paste(i2, (w_th + 40, 90))
    draw.text((40, 90 + h_th + 10), safe_ar("المفهوم 1: مفارقة الدحيح البصرية (كنز الـ 27 مليار من لعبة فاشلة)"), fill=(245, 158, 11), font=font_lbl)
    draw.text((w_th + 60, 90 + h_th + 10), safe_ar("المفهوم 2: تحقيق المخبر الاقتصادي (تشريح صفقة القرن وخيوط الأدلة)"), fill=(220, 38, 38), font=font_lbl)

    # Row 2
    r2_y = 90 + h_th + 50
    grid.paste(i3, (20, r2_y))
    grid.paste(i4, (w_th + 40, r2_y))
    draw.text((40, r2_y + h_th + 10), safe_ar("المفهوم 3: مقارنة الواقعين - دروس أونلاين ومجنات ميديا (0$ إفلاس vs 27B$ إمبراطورية)"), fill=(34, 197, 94), font=font_lbl)
    draw.text((w_th + 60, r2_y + h_th + 10), safe_ar("المفهوم 4: غموض بلومبرغ وثمانية (سؤال مجلس الإدارة الصادم: ليه باعوا؟)"), fill=(6, 182, 212), font=font_lbl)

    grid_path = out_dir / "slack_creative_concepts_showcase_grid.jpg"
    grid.save(grid_path, quality=95)

    # Copy to artifacts
    if artifact_dir.exists():
        import shutil
        shutil.copy(c1, artifact_dir / "concept_1_daheeh_accidental_goldmine.jpg")
        shutil.copy(c2, artifact_dir / "concept_2_mokhber_forensic_deal.jpg")
        shutil.copy(c3, artifact_dir / "concept_3_split_reality_zero_vs_27b.jpg")
        shutil.copy(c4, artifact_dir / "concept_4_bloomberg_boardroom_thriller.jpg")
        shutil.copy(grid_path, artifact_dir / "slack_creative_concepts_showcase_grid.jpg")
        print("Copied all 4 creative concepts and showcase grid to artifact directory!")

    print("\n=== Generation of 4 Creative Concepts Completed Successfully ===")

if __name__ == "__main__":
    main()

