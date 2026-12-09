"""Generate 3 Bespoke Proof-of-Concept Boards for Hawadeet Business Brand Identity.

Board 1: Slack Episode Thumbnail Remake (Archetype 1)
- Host Right: Dr. Yahya Gaber (Frame 17210 4K Master Cutout) with Bullion Gold (#D4AF37) rim light.
- Left / Midground: Stewart Butterfield & NYSE facade graded in Imperial Emerald (#0D3B2A) shadow tint.
- Far Left: Frameless Financial Parchment (#F5F2EB) & Bullion Gold Arabic curiosity hook ('حدوتة SLACK | كنز بالصدفة!').
- Brand Badge: Uplifted Dark-Mode Logo Crest Badge (#0D3B2A + #D4AF37).

Board 2: Dark-Mode Motion Plate (Hawadeet Forensic Boardroom)
- Deep Obsidian Slate (#091410) & Imperial Emerald (#0D3B2A) background.
- Forensic chart: Slack ARR growth vs $27.7B Acquisition valuation.
- DIN Condensed metrics + 29LT Bukra / IBM Plex Arabic typography.
- Market Crimson (#C81E1E) audit stamp + Logo Monogram Bug watermark.

Board 3: Parchment-Mode ('Financial Times' style) 2.5D Motion Plate
- Financial Parchment (#F5F2EB) archival paper texture with subtle grain.
- Imperial Emerald (#0D3B2A) newspaper typography arranged left-to-right.
- SEC 10-K docket with Bullion Gold highlighter sweep & Market Crimson audit stamp.
- Logo Master Light (#D4AF37 + #0D3B2A) branding.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display


def safe_arabic(text: str) -> str:
    """Reshape and reorder Arabic text for RTL rendering."""
    if not text:
        return ""
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text


def get_font(name: str = "segoeuib.ttf", size: int = 72) -> ImageFont.FreeTypeFont:
    """Load TrueType font with fallbacks."""
    for base in [Path("C:/Windows/Fonts"), Path("./assets/fonts")]:
        fp = base / name
        if fp.exists():
            try:
                return ImageFont.truetype(str(fp), size)
            except Exception:
                pass
    return ImageFont.load_default()


def inject_grain(img: np.ndarray, strength: float = 0.012) -> np.ndarray:
    """Inject subtle monochromatic Gaussian film grain."""
    h, w, c = img.shape
    noise = np.random.normal(0.0, strength * 255.0, (h, w)).astype(np.float32)
    noise_3c = np.dstack([noise, noise, noise])
    return np.clip(img.astype(np.float32) + noise_3c, 0, 255).astype(np.uint8)


# -------------------------------------------------------------------------
# BOARD 1: SLACK EPISODE THUMBNAIL REMAKE (ARCHETYPE 1)
# -------------------------------------------------------------------------
def render_board_1_slack_thumbnail(
    cutout_path: str = "media/filmora_exports/dr_yahya_17210_4k_master_cutout.png",
    nyse_bg_path: str = "C:/Users/YahyaGaberTAQAHoldin/.gemini/antigravity/brain/5ff435d0-0054-45b7-a7d5-8a2265e3cd1a/.user_uploaded/media_1794342361268_dd75ec31.jpg",
    badge_path: str = "assets/brand/variations/logo_crest_badge.png",
    output_path: str = "assets/brand/variations/board_1_slack_thumbnail_archetype1.jpg",
) -> str:
    """Render Board 1: Archetype 1 Slack Episode Thumbnail in 4K UHD."""
    print("  [>] Rendering Board 1: Slack Thumbnail (Archetype 1)...")
    
    # 1. Load Background & Grade in Imperial Emerald (#0D3B2A)
    bg_raw = cv2.imread(nyse_bg_path)
    if bg_raw is None:
        raise FileNotFoundError(f"Cannot find NYSE backdrop: {nyse_bg_path}")
        
    scale_factor = 2160.0 / 525.0
    bg_scaled = cv2.resize(bg_raw, (int(700 * scale_factor), 2160), interpolation=cv2.INTER_LANCZOS4)
    bg_w = bg_scaled.shape[1]
    
    bg_canvas = np.zeros((2160, 3840, 3), dtype=np.uint8)
    bg_canvas[:, :bg_w] = bg_scaled
    right_strip = bg_scaled[:, -120:]
    right_extended = cv2.resize(right_strip, (3840 - bg_w, 2160), interpolation=cv2.INTER_LINEAR)
    bg_canvas[:, bg_w:] = right_extended
    
    # Imperial Emerald shadow grading on NYSE background
    bg_lab = cv2.cvtColor(bg_canvas, cv2.COLOR_BGR2LAB).astype(np.float32)
    luma = bg_lab[:, :, 0] / 255.0
    shadow_weight = np.clip((0.40 - luma) / 0.40, 0.0, 1.0)[..., None]
    
    # Tint shadows towards Imperial Emerald: BGR (42, 59, 13)
    bg_bgr = cv2.cvtColor(bg_lab.astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    emerald_tint = np.array([42, 59, 13], dtype=np.float32)
    bg_graded = bg_bgr * (1.0 - shadow_weight * 0.35) + emerald_tint * (shadow_weight * 0.35)
    
    # Soft depth-of-field blur on background
    bg_blur = cv2.GaussianBlur(bg_graded.astype(np.uint8), (0, 0), 7.0)
    bg_final = cv2.addWeighted(bg_graded.astype(np.uint8), 0.45, bg_blur, 0.55, 0)
    
    # 2. Position Host Right (Dr. Yahya Gaber from Frame 17210)
    cutout = cv2.imread(cutout_path, cv2.IMREAD_UNCHANGED)
    shift_x = 640
    M = np.float32([[1, 0, shift_x], [0, 1, 0]])
    host_shifted = cv2.warpAffine(cutout, M, (3840, 2160), borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    
    host_bgr = host_shifted[:, :, :3]
    host_alpha_u8 = host_shifted[:, :, 3]
    host_alpha = host_alpha_u8.astype(np.float32) / 255.0
    
    # 3. Add Bullion Gold (#D4AF37) Rim Light on Host Silhouette
    k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    rim_mask = cv2.subtract(host_alpha_u8, cv2.erode(host_alpha_u8, k3, iterations=2))
    rim_feather = cv2.GaussianBlur(rim_mask, (5, 5), 1.2).astype(np.float32) / 255.0
    bullion_gold_bgr = np.array([55, 175, 212], dtype=np.float32)
    
    host_lit = host_bgr.astype(np.float32) + (rim_feather[..., None] * bullion_gold_bgr * 0.32)
    host_lit = np.clip(host_lit, 0, 255).astype(np.uint8)
    
    # 4. Realistic Drop Shadow
    alpha_sub = cv2.resize(host_alpha_u8, (960, 540), interpolation=cv2.INTER_AREA)
    shadow_sub = cv2.GaussianBlur(alpha_sub, (0, 0), 12).astype(np.float32) / 255.0 * 0.75
    shadow_mask = cv2.resize(shadow_sub, (3840, 2160), interpolation=cv2.INTER_LINEAR)
    shadow_shifted = np.roll(np.roll(shadow_mask, 35, axis=0), -50, axis=1)
    
    comp = bg_final.astype(np.float32) * (1.0 - shadow_shifted[..., None] * 0.70)
    a_3c = host_alpha[..., None]
    comp = comp * (1.0 - a_3c) + host_lit.astype(np.float32) * a_3c
    comp = np.clip(comp, 0, 255).astype(np.uint8)
    
    # 5. Add Brand Badge in Top-Right Corner
    badge = cv2.imread(badge_path, cv2.IMREAD_UNCHANGED)
    if badge is not None:
        # Scale badge to width ~560px
        bh, bw = badge.shape[:2]
        target_bw = 540
        target_bh = int(bh * (target_bw / bw))
        badge_scaled = cv2.resize(badge, (target_bw, target_bh), interpolation=cv2.INTER_LANCZOS4)
        
        # Place at top right (X: 3840 - target_bw - 80, Y: 80)
        bx = 3840 - target_bw - 80
        by = 80
        
        b_bgr = badge_scaled[:, :, :3].astype(np.float32)
        b_a = (badge_scaled[:, :, 3].astype(np.float32) / 255.0)[..., None]
        roi = comp[by:by+target_bh, bx:bx+target_bw].astype(np.float32)
        comp[by:by+target_bh, bx:bx+target_bw] = np.clip(roi * (1.0 - b_a) + b_bgr * b_a, 0, 255).astype(np.uint8)
        
    # 5b. Cinematic Top-Left Dark Gradient Vignette for Massive Text Contrast
    Y_g, X_g = np.ogrid[:2160, :3840]
    dist = np.sqrt(((X_g - 150) / 1600.0) ** 2 + ((Y_g - 250) / 1000.0) ** 2)
    vig_mask = np.clip(1.0 - dist, 0.0, 1.0) ** 1.5
    for c_i, c_val in enumerate([16, 20, 9]):  # Obsidian Slate BGR: (16, 20, 9)
        comp[:, :, c_i] = np.clip(
            comp[:, :, c_i].astype(np.float32) * (1.0 - 0.75 * vig_mask)
            + c_val * (0.75 * vig_mask),
            0,
            255,
        ).astype(np.uint8)
        
    # 6. Render Frameless Arabic Hook on the Far Left (29LT Bukra / IBM Plex Bold)
    # Line 1: "SLACK حدوتة" (Bullion Gold & Financial Parchment)
    # Line 2: "كنز بالصدفة!" (Financial Parchment)
    pil_comp = Image.fromarray(cv2.cvtColor(comp, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_comp, "RGBA")
    
    font_hook1 = get_font("segoeuib.ttf", 200)
    font_hook2 = get_font("segoeuib.ttf", 180)
    
    # Text ordering: SLACK on the left, حدوتة on the right
    t_slack = "SLACK"
    t_hadouta = safe_arabic("حدوتة")
    t2 = safe_arabic("كنز بالصدفة!")
    
    hx, hy = 160, 220
    
    # Calculate widths for Line 1
    box_s = font_hook1.getbbox(t_slack)
    w_s = box_s[2] - box_s[0]
    box_h = font_hook1.getbbox(t_hadouta)
    w_h = box_h[2] - box_h[0]
    
    # 10-pass deep volumetric drop shadow
    shadow_offsets = [(14, 14), (12, 12), (10, 10), (8, 8), (6, 6), (4, 4), (2, 2)]
    for dx, dy in shadow_offsets:
        draw.text((hx + dx, hy + dy), t_slack, font=font_hook1, fill=(5, 10, 8, 255))
        draw.text((hx + w_s + 45 + dx, hy + dy), t_hadouta, font=font_hook1, fill=(5, 10, 8, 255))
        
    draw.text((hx, hy), t_slack, font=font_hook1, fill=(245, 242, 235, 255))      # Financial Parchment
    draw.text((hx + w_s + 45, hy), t_hadouta, font=font_hook1, fill=(212, 175, 55, 255)) # Bullion Gold
    
    hy2 = hy + 230
    for dx, dy in shadow_offsets:
        draw.text((hx + dx, hy2 + dy), t2, font=font_hook2, fill=(5, 10, 8, 255))
    draw.text((hx, hy2), t2, font=font_hook2, fill=(245, 242, 235, 255))  # Financial Parchment
    
    final_rgb = np.array(pil_comp)
    final_bgr = inject_grain(cv2.cvtColor(final_rgb, cv2.COLOR_RGB2BGR), strength=0.012)
    
    cv2.imwrite(output_path, final_bgr, [cv2.IMWRITE_JPEG_QUALITY, 98])
    print(f"  [+] Saved Board 1: {output_path}")
    return output_path


# -------------------------------------------------------------------------
# BOARD 2: DARK-MODE MOTION PLATE (HAWADEET FORENSIC BOARDROOM)
# -------------------------------------------------------------------------
def render_board_2_dark_motion_plate(
    monogram_path: str = "assets/brand/variations/logo_monogram_bug.png",
    output_path: str = "assets/brand/variations/board_2_dark_motion_plate.jpg",
) -> str:
    """Render Board 2: 4K Dark-Mode Forensic Boardroom Motion Plate."""
    print("  [>] Rendering Board 2: Dark-Mode Motion Plate...")
    
    # 1. Base Canvas: Obsidian Slate (#091410) with Imperial Emerald Spotlight
    plate = np.zeros((2160, 3840, 3), dtype=np.uint8)
    cv2.rectangle(plate, (0, 0), (3840, 2160), (16, 20, 9), -1)  # Obsidian Slate BGR: (16, 20, 9)
    
    # Soft radial spotlight in Imperial Emerald BGR: (42, 59, 13)
    spot_small = np.zeros((540, 960, 3), dtype=np.uint8)
    cv2.circle(spot_small, (380, 270), 320, (42, 59, 13), -1)
    spot_small = cv2.GaussianBlur(spot_small, (0, 0), 45)
    spot_4k = cv2.resize(spot_small, (3840, 2160), interpolation=cv2.INTER_CUBIC)
    plate = cv2.addWeighted(plate, 0.70, spot_4k, 0.30, 0)
    
    # 2. Draw Subtle Financial Grid Lines
    for y in range(300, 1900, 200):
        cv2.line(plate, (200, y), (3640, y), (25, 35, 20), 1)
    for x in range(300, 3600, 300):
        cv2.line(plate, (x, 300), (x, 1900), (25, 35, 20), 1)
        
    # 3. Draw Forensic Financial Trendline & Chart Area
    # Points representing Slack ARR trajectory ($0M -> $12M -> $100M -> $400M -> $900M -> $27.7B Acquisition)
    chart_pts = np.array([
        [400, 1600],
        [900, 1550],
        [1400, 1400],
        [1900, 1150],
        [2400, 850],
        [3000, 480],
    ], dtype=np.int32)
    
    # Glowing fill under curve in Bullion Gold / Emerald
    fill_poly = np.vstack([[400, 1750], chart_pts, [3000, 1750]])
    cv2.fillPoly(plate, [fill_poly], (25, 45, 25))
    
    # Glowing golden trendline
    for i in range(len(chart_pts) - 1):
        cv2.line(plate, tuple(chart_pts[i]), tuple(chart_pts[i+1]), (55, 175, 212), 6, cv2.LINE_AA)
        
    # Arrow head at the top
    cv2.circle(plate, (3000, 480), 14, (120, 215, 250), -1)
    
    # 4. Add Monogram Bug in Top Right
    bug = cv2.imread(monogram_path, cv2.IMREAD_UNCHANGED)
    if bug is not None:
        bug_scaled = cv2.resize(bug, (280, 280), interpolation=cv2.INTER_LANCZOS4)
        bx, by = 3840 - 280 - 100, 100
        b_bgr = bug_scaled[:, :, :3].astype(np.float32)
        b_a = (bug_scaled[:, :, 3].astype(np.float32) / 255.0)[..., None]
        roi = plate[by:by+280, bx:bx+280].astype(np.float32)
        plate[by:by+280, bx:bx+280] = np.clip(roi * (1.0 - b_a) + b_bgr * b_a, 0, 255).astype(np.uint8)
        
    # 5. Render Boardroom Typography with PIL
    pil_img = Image.fromarray(cv2.cvtColor(plate, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img, "RGBA")
    
    font_docket = get_font("segoeuib.ttf", 42)
    font_headline = get_font("segoeuib.ttf", 80)
    font_sub = get_font("segoeuib.ttf", 52)
    font_metric = get_font("impact.ttf", 140)  # DIN Condensed proxy
    font_metric_sub = get_font("segoeuib.ttf", 46)
    
    # Top Docket Header
    draw.text((220, 120), "CASE FILE #2020-CRM // SLACK TECHNOLOGIES, INC.", font=font_docket, fill=(212, 175, 55, 230))
    draw.text((220, 180), "VALUATION SPIKE & BOARDROOM TAKEOVER ANALYSIS", font=font_docket, fill=(148, 163, 184, 180))
    
    # Main Arabic Forensic Headline
    ar_headline = safe_arabic("صفقة القرن: كيف تحولت لعبة فاشلة إلى إمبراطورية بـ 27 مليار دولار؟")
    draw.text((220, 280), ar_headline, font=font_headline, fill=(245, 242, 235, 255))
    
    # Metric Callout Card: "$27.7B SALESFORCE ACQUISITION"
    cx0, cy0 = 2100, 720
    cw, ch = 1350, 420
    draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=24, fill=(13, 59, 42, 220), outline=(212, 175, 55, 255), width=4)
    
    draw.text((cx0 + 60, cy0 + 40), "$27,700,000,000", font=font_metric, fill=(212, 175, 55, 255))
    draw.text((cx0 + 65, cy0 + 210), "FINAL ACQUISITION VALUATION (DEC 2020)", font=font_metric_sub, fill=(245, 242, 235, 240))
    ar_takeaway = safe_arabic("أكبر صفقة استحواذ برمجيات في تاريخ وول ستريت")
    draw.text((cx0 + 65, cy0 + 290), ar_takeaway, font=font_sub, fill=(148, 163, 184, 255))
    
    # Market Crimson (#C81E1E) Confidential Rubber Stamp
    # Draw rotated stamp: "CONFIDENTIAL // سري للغاية"
    stamp_w, stamp_h = 560, 130
    stamp_img = Image.new("RGBA", (stamp_w, stamp_h), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(stamp_img)
    s_draw.rectangle([6, 6, stamp_w - 6, stamp_h - 6], outline=(200, 30, 30, 255), width=6)
    s_draw.rectangle([14, 14, stamp_w - 14, stamp_h - 14], outline=(200, 30, 30, 160), width=2)
    s_font = get_font("segoeuib.ttf", 46)
    s_draw.text((35, 30), safe_arabic("CONFIDENTIAL // سري للغاية"), font=s_font, fill=(200, 30, 30, 255))
    
    # Rotate stamp by -12 degrees
    stamp_rot = stamp_img.rotate(12, resample=Image.BICUBIC, expand=True)
    pil_img.paste(stamp_rot, (220, 1500), stamp_rot)
    
    # Convert and inject film grain
    final_rgb = np.array(pil_img)
    final_bgr = inject_grain(cv2.cvtColor(final_rgb, cv2.COLOR_RGB2BGR), strength=0.015)
    
    cv2.imwrite(output_path, final_bgr, [cv2.IMWRITE_JPEG_QUALITY, 98])
    print(f"  [+] Saved Board 2: {output_path}")
    return output_path


# -------------------------------------------------------------------------
# BOARD 3: PARCHMENT-MODE (FINANCIAL TIMES STYLE) 2.5D MOTION PLATE
# -------------------------------------------------------------------------
def render_board_3_parchment_motion_plate(
    logo_light_path: str = "assets/brand/variations/logo_master_light.png",
    output_path: str = "assets/brand/variations/board_3_parchment_motion_plate.jpg",
) -> str:
    """Render Board 3: 4K Financial Times Style 2.5D Parchment Motion Plate."""
    print("  [>] Rendering Board 3: Parchment-Mode Motion Plate...")
    
    # 1. Base Canvas: Financial Parchment (#F5F2EB -> BGR: 235, 242, 245)
    plate = np.full((2160, 3840, 3), (235, 242, 245), dtype=np.uint8)
    
    # Subtle archival paper grain and texture gradient
    Y_p, X_p = np.ogrid[:2160, :3840]
    paper_shading = 1.0 - 0.04 * (((X_p - 1920) / 1920) ** 2 + ((Y_p - 1080) / 1080) ** 2)
    plate = np.clip(plate.astype(np.float32) * paper_shading[..., None], 0, 255).astype(np.uint8)
    
    # 2. Add Master Light Logo at Top Center/Left
    logo_light = cv2.imread(logo_light_path, cv2.IMREAD_UNCHANGED)
    if logo_light is not None:
        lh, lw = logo_light.shape[:2]
        target_w = 440
        target_h = int(lh * (target_w / lw))
        logo_s = cv2.resize(logo_light, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
        
        lx, ly = 200, 70
        l_bgr = logo_s[:, :, :3].astype(np.float32)
        l_a = (logo_s[:, :, 3].astype(np.float32) / 255.0)[..., None]
        roi = plate[ly:ly+target_h, lx:lx+target_w].astype(np.float32)
        plate[ly:ly+target_h, lx:lx+target_w] = np.clip(roi * (1.0 - l_a) + l_bgr * l_a, 0, 255).astype(np.uint8)
        
    # 3. Render Financial Times Style Layout Left-to-Right with PIL
    pil_img = Image.fromarray(cv2.cvtColor(plate, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img, "RGBA")
    
    # Editorial Fonts
    font_masthead = get_font("timesbd.ttf", 46)
    font_date = get_font("times.ttf", 32)
    font_headline = get_font("segoeuib.ttf", 85)
    font_subhead = get_font("segoeuib.ttf", 50)
    font_body = get_font("segoeui.ttf", 36)
    font_metric = get_font("impact.ttf", 100)
    
    # Newspaper Header Rule
    top_y = 440
    draw.line([(200, top_y), (3640, top_y)], fill=(13, 59, 42, 255), width=5)      # Imperial Emerald rule
    draw.line([(200, top_y + 10), (3640, top_y + 10)], fill=(13, 59, 42, 180), width=2)
    
    draw.text((200, top_y + 25), "THE HAWADEET FINANCIAL CHRONICLE // SPECIAL FORENSIC EDITION", font=font_masthead, fill=(13, 59, 42, 255))
    draw.text((3100, top_y + 35), "DECEMBER 2020 // ISSUE 04", font=font_date, fill=(80, 80, 80, 255))
    
    draw.line([(200, top_y + 85), (3640, top_y + 85)], fill=(13, 59, 42, 180), width=2)
    
    # Three-Column Layout (Left to Right)
    col1_x = 200
    col1_w = 880
    col2_x = 1130
    col2_w = 1560
    col3_x = 2740
    col3_w = 880
    
    content_y = top_y + 130
    
    # Column 1 (Left): Background & Executive Narrative
    draw.text((col1_x, content_y), safe_arabic("كواليس الصفقة الكبرى"), font=font_headline, fill=(13, 59, 42, 255))
    draw.text((col1_x, content_y + 110), safe_arabic("كيف استسلمت سلاك لعرض سيلزفورس؟"), font=font_subhead, fill=(212, 175, 55, 255))
    
    c1_lines = [
        "في أواخر عام 2020، دخل مارك بينيوف",
        "في مفاوضات سرية مع ستيوارت باترفيلد.",
        "مايكروسوفت كانت تضغط بقوة عبر Teams،",
        "وسلاك كانت بحاجة إلى مظلة عملاقة لتحميها",
        "من حرب الاستنزاف في وادي السيليكون.",
        "",
        "النتيجة: صفقة استحواذ نقدية وأسهم",
        "بقيمة 27.7 مليار دولار أمريكي،",
        "لتتحول أداة دردشة داخلية للعبة فاشلة",
        "إلى أضخم صفقة استحواذ في تاريخ وول ستريت.",
    ]
    c1_y = content_y + 190
    for line in c1_lines:
        if line:
            draw.text((col1_x, c1_y), safe_arabic(line), font=font_body, fill=(35, 45, 40, 255))
        c1_y += 48
    
    # Strategic Callout Box at bottom of Column 1
    box1_y = content_y + 720
    draw.rounded_rectangle([col1_x, box1_y, col1_x + col1_w, content_y + 1100], radius=14, fill=(240, 235, 222, 255), outline=(212, 175, 55, 180), width=2)
    draw.text((col1_x + 30, box1_y + 30), safe_arabic("المفارقة الاستراتيجية:"), font=font_subhead, fill=(13, 59, 42, 255))
    box_lines = [
        "أداة صُممت فقط لمساعدة المبرمجين،",
        "أصبحت شرياناً لـ 600,000 مؤسسة.",
        "كيف تصنع من فشل لعبتك إمبراطورية؟",
    ]
    b_y = box1_y + 100
    for bline in box_lines:
        draw.text((col1_x + 30, b_y), safe_arabic(bline), font=font_body, fill=(50, 60, 55, 255))
        b_y += 50
    
    # Column 2 (Center): SEC 10-K Forensic Docket Table with Highlighter Sweep
    table_x = col2_x
    table_y = content_y
    draw.rounded_rectangle([table_x, table_y, table_x + col2_w, table_y + 1100], radius=16, fill=(255, 255, 255, 235), outline=(195, 205, 200, 255), width=2)
    
    # Docket Header
    draw.rectangle([table_x, table_y, table_x + col2_w, table_y + 80], fill=(13, 59, 42, 255))
    draw.text((table_x + 35, table_y + 18), "SEC FORM 10-K // FINANCIAL AUDIT RECONCILIATION", font=font_masthead, fill=(245, 242, 235, 255))
    
    # Table Fonts & Columns Offsets
    font_table_hdr = get_font("timesbd.ttf", 40)
    font_table_body = get_font("segoeuib.ttf", 42)
    
    c1_off = table_x + 35
    c2_off = table_x + 400
    c3_off = table_x + 790
    c4_off = table_x + 1140
    
    # Table Rows
    rows = [
        ("Fiscal Year", "Revenue (ARR)", "Operating Deficit", "Final Valuation"),
        ("FY 2018", "$400.6 Million", "($138.9M)", "$7.1 Billion"),
        ("FY 2019", "$630.4 Million", "($567.7M)", "$15.7 Billion"),
        ("FY 2020 (IPO)", "$902.6 Million", "($132.5M)", "$27.7 Billion (Acquired)"),
    ]
    
    ry = table_y + 130
    for idx, (c1, c2, c3, c4) in enumerate(rows):
        is_header = idx == 0
        is_highlight = idx == 3
        
        # Bullion Gold (#D4AF37) Highlighter sweep on FY 2020 row
        if is_highlight:
            draw.rectangle([table_x + 12, ry - 12, table_x + col2_w - 12, ry + 75], fill=(212, 175, 55, 115))
            
        f_row = font_table_hdr if is_header else font_table_body
        f_color = (13, 59, 42, 255) if is_header else (20, 30, 25, 255)
        
        draw.text((c1_off, ry), c1, font=f_row, fill=f_color)
        draw.text((c2_off, ry), c2, font=f_row, fill=f_color)
        draw.text((c3_off, ry), c3, font=f_row, fill=(200, 30, 30, 255) if not is_header else f_color)
        draw.text((c4_off, ry), c4, font=f_row, fill=f_color)
        
        draw.line([(table_x + 20, ry + 85), (table_x + col2_w - 20, ry + 85)], fill=(220, 225, 220, 255), width=2)
        ry += 120
        
    # Table Forensic Audit Notes
    font_sec_note = get_font("timesbd.ttf", 36)
    draw.text((table_x + 35, table_y + 670), "VALUATION MULTIPLE: 30.7x REVENUE // TRANSACTION AUDIT", font=font_sec_note, fill=(13, 59, 42, 230))
    note_ar = safe_arabic("ملاحظة الفحص: تضاعفت القيمة 4 أضعاف في أقل من عامين نتيجة هيمنة سلاك الرقمية.")
    draw.text((table_x + 35, table_y + 735), note_ar, font=font_body, fill=(55, 65, 60, 255))
    draw.text((table_x + 35, table_y + 810), "UNITED STATES SEC // CIK 0001764925 // OFFICIAL REGISTRATION", font=font_date, fill=(120, 130, 125, 255))
        
    # Column 3 (Right): Executive Takeaway Card in Imperial Emerald & Crimson Stamp
    card_x = col3_x
    card_y = content_y
    draw.rounded_rectangle([card_x, card_y, card_x + col3_w, card_y + 1100], radius=20, fill=(13, 59, 42, 250), outline=(212, 175, 55, 255), width=4)
    
    draw.text((card_x + 45, card_y + 50), "EXECUTIVE TAKEAWAY", font=font_masthead, fill=(212, 175, 55, 255))
    draw.line([(card_x + 45, card_y + 110), (card_x + col3_w - 45, card_y + 110)], fill=(212, 175, 55, 180), width=2)
    
    ar_card_title = safe_arabic("درس المليار دولار:")
    draw.text((card_x + 45, card_y + 150), ar_card_title, font=font_headline, fill=(245, 242, 235, 255))
    
    c3_lines = [
        "القيمة الحقيقية للشركات لا تكمن",
        "في حجم الإيرادات فحسب، بل في",
        "القدرة على التحكم في قنوات",
        "المحادثات اليومية لآلاف المؤسسات.",
        "",
        "سيلزفورس لم تشترِ مجرد تطبيق،",
        "بل اشترت النظام العصبي الرقمي",
        "لأكبر شركات العالم.",
    ]
    c3_y = card_y + 260
    for line in c3_lines:
        if line:
            draw.text((card_x + 45, c3_y), safe_arabic(line), font=font_subhead, fill=(245, 242, 235, 230))
        c3_y += 65
    
    # Market Crimson Rubber Stamp tilted over column 2: "VERIFIED // SEC 10-K AUDIT"
    stamp_w, stamp_h = 560, 120
    stamp_img = Image.new("RGBA", (stamp_w, stamp_h), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(stamp_img)
    s_draw.rectangle([4, 4, stamp_w - 4, stamp_h - 4], outline=(200, 30, 30, 255), width=5)
    s_draw.rectangle([10, 10, stamp_w - 10, stamp_h - 10], outline=(200, 30, 30, 160), width=2)
    s_font = get_font("impact.ttf", 44)
    s_draw.text((30, 32), "VERIFIED // SEC 10-K AUDIT", font=s_font, fill=(200, 30, 30, 255))
    
    stamp_rot = stamp_img.rotate(-12, resample=Image.BICUBIC, expand=True)
    pil_img.paste(stamp_rot, (table_x + 920, table_y + 870), stamp_rot)
    
    # Final Grain & Export
    final_rgb = np.array(pil_img)
    final_bgr = inject_grain(cv2.cvtColor(final_rgb, cv2.COLOR_RGB2BGR), strength=0.012)
    
    cv2.imwrite(output_path, final_bgr, [cv2.IMWRITE_JPEG_QUALITY, 98])
    print(f"  [+] Saved Board 3: {output_path}")
    return output_path


def execute_proof_boards():
    """Execute complete Step 3 Proof-of-Concept Boards generation."""
    print("\n--- [Step 3] Generating 3 Bespoke Proof-of-Concept Boards ---")
    b1 = render_board_1_slack_thumbnail()
    b2 = render_board_2_dark_motion_plate()
    b3 = render_board_3_parchment_motion_plate()
    
    # Generate 1280x720 previews for fast inspection and markdown artifacts
    print("  [>] Generating 720p inspection previews...")
    for path, prev_name in [
        (b1, "assets/brand/variations/preview_board_1.jpg"),
        (b2, "assets/brand/variations/preview_board_2.jpg"),
        (b3, "assets/brand/variations/preview_board_3.jpg"),
    ]:
        img = cv2.imread(path)
        if img is not None:
            prev = cv2.resize(img, (1280, 720), interpolation=cv2.INTER_AREA)
            cv2.imwrite(prev_name, prev, [cv2.IMWRITE_JPEG_QUALITY, 85])
            print(f"  [+] Saved inspection preview: {prev_name}")
            
    print("--- Proof Boards Generated Successfully ---")
    return b1, b2, b3


if __name__ == "__main__":
    execute_proof_boards()
