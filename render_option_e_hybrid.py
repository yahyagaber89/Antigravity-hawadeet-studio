"""Render Option E Hybrid Masterpiece for Hawadeet Business.

Synthesizes:
1. Environment: Rainy High-Rise Skyscraper Boardroom at Twilight (spilled scotch glass, cracked Uber smartphone, Delaware Court filing, plunging redline chart).
2. Host: 4K Calibrated Dr. Yahya Gaber Cutout with Dual-Rim Lighting (Cyan Window Rim + Amber Boardroom Rim).
3. Typography: Stacked 3D Textured Forensic Folder Plates (Al-Mokhber signature) with 100% Arabic Forms-B typography.
4. Badges: 'حواديت بيزنس +' and 'تحقيق استقصائي خاص'.
"""

import os
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import arabic_reshaper
from bidi.algorithm import get_display

def safe_ar(text: str) -> str:
    if not text:
        return ""
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text

def get_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    candidates = [
        "C:\\Windows\\Fonts\\segoeuib.ttf" if bold else "C:\\Windows\\Fonts\\segoeui.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf" if bold else "C:\\Windows\\Fonts\\arial.ttf",
        "C:\\Windows\\Fonts\\tahomabd.ttf" if bold else "C:\\Windows\\Fonts\\tahoma.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()

def render_hybrid_option_e():
    w, h = 1920, 1080
    media_out = Path("media/filmora_exports/sample_hybrid_option_e.jpg")
    art_out = Path(r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\sample_hybrid_option_e.jpg")

    # 1. Base Plate: Rainy Skyscraper Boardroom with Crime Scene Table
    bg_plate_path = Path("media/filmora_exports/uber_boardroom_coup_thumbnail_plate.jpg")
    bg = Image.open(bg_plate_path).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    canvas = bg.convert("RGBA")

    # 2. Dark Atmospheric Contrast Wash on Left 58%
    # Deepens the shadows behind text while leaving the spilled glass and court docket visible
    wash = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wash_draw = ImageDraw.Draw(wash)
    for x in range(int(w * 0.58)):
        factor = 1.0 - (x / (w * 0.58))
        alpha = int(215 * (factor ** 1.25))
        wash_draw.line([(x, 0), (x, h)], fill=(8, 14, 24, alpha))
    canvas.paste(wash, (0, 0), wash)

    # 3. Composite 4K Calibrated Host Cutout on Right
    cutout_path = Path("media/filmora_exports/dr_yahya_4k_calibrated_cutout.png")
    if not cutout_path.exists():
        raise FileNotFoundError("dr_yahya_4k_calibrated_cutout.png not found")
    cutout = Image.open(cutout_path).convert("RGBA")

    target_h = int(h * 0.96)
    scale = target_h / float(cutout.height)
    new_w = int(cutout.width * scale)
    cutout_res = cutout.resize((new_w, target_h), Image.Resampling.LANCZOS)
    pos_x = w - new_w + 35
    pos_y = h - target_h

    # Dual-Rim Lighting behind host:
    # Cyan/cool blue rim on left (window rain), Warm amber rim on right (indoor lamp)
    glow_mask = Image.new("L", (w, h), 0)
    glow_mask.paste(cutout_res.split()[3], (pos_x, pos_y))
    glow_blurred = glow_mask.filter(ImageFilter.GaussianBlur(radius=26))

    dual_glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dual_draw = ImageDraw.Draw(dual_glow)
    # Left side cyan
    dual_draw.rectangle([pos_x - 40, pos_y, pos_x + new_w // 2, h], fill=(56, 189, 248, 130))
    # Right side amber
    dual_draw.rectangle([pos_x + new_w // 2, pos_y, w, h], fill=(245, 158, 11, 140))
    
    canvas.paste(dual_glow, (0, 0), glow_blurred)
    canvas.paste(cutout_res, (pos_x, pos_y), cutout_res)

    draw = ImageDraw.Draw(canvas)
    f_title = get_font(84, bold=True)
    f_sub = get_font(78, bold=True)
    f_tag = get_font(28, bold=True)
    f_badge = get_font(26, bold=True)

    # 4. Al-Mokhber Signature Stacked 3D Folder Banners
    # Folder 1: Dark olive/slate textured folder body
    f1_x0, f1_y0, f1_x1, f1_y1 = 90, 230, 850, 365
    # Heavy 3D Drop Shadow
    draw.rectangle([f1_x0 + 10, f1_y0 + 10, f1_x1 + 10, f1_y1 + 10], fill=(0, 0, 0, 220))
    # Folder fill & stroke
    draw.rectangle([f1_x0, f1_y0, f1_x1, f1_y1], fill=(32, 44, 38))
    draw.rectangle([f1_x0, f1_y0, f1_x1, f1_y1], outline=(60, 82, 70), width=4)
    # Folder tab accent (top-left tab)
    draw.rectangle([f1_x0 + 30, f1_y0 - 12, f1_x0 + 180, f1_y0], fill=(60, 82, 70))
    # Text Line 1: "إمبراطورية أوبر"
    t1 = safe_ar("إمبراطورية أوبر")
    draw.text((f1_x0 + 45, f1_y0 + 14), t1, font=f_title, fill=(255, 255, 255))

    # Folder 2: Crimson-bordered forensic docket plate
    f2_x0, f2_y0, f2_x1, f2_y1 = 110, 395, 810, 525
    draw.rectangle([f2_x0 + 10, f2_y0 + 10, f2_x1 + 10, f2_y1 + 10], fill=(0, 0, 0, 220))
    draw.rectangle([f2_x0, f2_y0, f2_x1, f2_y1], fill=(22, 28, 26))
    draw.rectangle([f2_x0, f2_y0, f2_x1, f2_y1], outline=(220, 38, 38), width=5) # Crimson border
    # Yellow accent bar on left
    draw.rectangle([f2_x0, f2_y0, f2_x0 + 16, f2_y1], fill=(250, 204, 21))
    # Text Line 2: "اللعبة القذرة؟"
    t2 = safe_ar("اللعبة القذرة؟")
    draw.text((f2_x0 + 65, f2_y0 + 14), t2, font=f_sub, fill=(250, 204, 21))

    # Evidence Pill Tag: "خسائر 10.4 مليار دولار | محكمة ديلاوير"
    tag_x0, tag_y0, tag_x1, tag_y1 = 130, 555, 680, 625
    draw.rectangle([tag_x0 + 6, tag_y0 + 6, tag_x1 + 6, tag_y1 + 6], fill=(0, 0, 0, 180))
    draw.rectangle([tag_x0, tag_y0, tag_x1, tag_y1], fill=(185, 28, 28)) # Dark crimson
    t_tag = safe_ar("خسائر 10.4 مليار دولار | محكمة ديلاوير")
    draw.text((tag_x0 + 20, tag_y0 + 14), t_tag, font=f_tag, fill=(255, 255, 255))

    # 5. Top Brand Insignia & Category Bug
    # Brand Badge (Top Left): "حواديت بيزنس +"
    draw.rectangle([90, 75, 370, 140], fill=(15, 23, 42), outline=(245, 158, 11), width=3)
    draw.text((110, 88), safe_ar("حواديت بيزنس +"), font=f_badge, fill=(245, 158, 11))

    # Special Investigation Tag: "تحقيق استقصائي خاص"
    draw.rectangle([390, 75, 680, 140], fill=(220, 38, 38))
    draw.text((410, 88), safe_ar("تحقيق استقصائي خاص"), font=f_badge, fill=(255, 255, 255))

    # Save to media and artifacts
    final_rgb = canvas.convert("RGB")
    final_rgb.save(str(media_out), quality=96)
    final_rgb.save(str(art_out), quality=96)
    print(f"Successfully generated Option E Hybrid Masterpiece at {media_out} and {art_out}")

if __name__ == "__main__":
    render_hybrid_option_e()

