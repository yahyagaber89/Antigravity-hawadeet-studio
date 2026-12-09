"""Generate 4 Distinct Benchmark YouTube Thumbnail Samples for Hawadeet Business.

Uses:
- Real 4K Calibrated Cutout of Dr. Yahya Gaber (`dr_yahya_4k_calibrated_cutout.png`).
- 100% Complete Unicode Arabic rendering via Segoe UI Bold / Arial Bold (Zero Tofu Boxes).
- 4 YouTube Benchmark Archetypes:
  1. Sample 1: The 'Al-Mokhber Al-Iqtisadi' Forensic Power Dossier.
  2. Sample 2: The 'Al-Araby / Bloomberg' Corporate Crisis & Breaking News.
  3. Sample 3: The 'Droos Online / El-Daheeh' Curiosity & Floating 3D Depth.
  4. Sample 4: The 'Prestige Docuseries / Sheikh Amjad Samir' Masterclass.
"""

import os
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import arabic_reshaper
from bidi.algorithm import get_display

def safe_ar(text: str) -> str:
    """Format Arabic text with reshaping and bidi reordering for flawless RTL display."""
    if not text:
        return ""
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text

def get_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    """Prioritizes Segoe UI Bold and Arial Bold for 100% Arabic Forms-B coverage."""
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

def get_4k_host_cutout(width: int = 1920, height: int = 1080) -> Image.Image:
    """Load the newly generated 4K calibrated transparent host cutout."""
    cutout_path = Path("media/filmora_exports/dr_yahya_4k_calibrated_cutout.png")
    if cutout_path.exists():
        return Image.open(cutout_path).convert("RGBA")
    
    # Fallback to portrait cutout
    fallback = Path("media/filmora_exports/dr_yahya_portrait_cutout.png")
    if fallback.exists():
        im = Image.open(fallback).convert("RGBA")
        np_im = np.array(im)
        is_white = (np_im[:, :, 0] > 240) & (np_im[:, :, 1] > 240) & (np_im[:, :, 2] > 240)
        np_im[is_white, 3] = 0
        return Image.fromarray(np_im)
        
    return Image.new("RGBA", (int(width * 0.45), int(height * 0.9)), (20, 25, 35, 255))

# ==============================================================================
# SAMPLE 1: The Al-Mokhber Al-Iqtisadi Archetype (Forensic Power Dossier)
# ==============================================================================
def render_sample1_mokhber(output_path: Path):
    w, h = 1920, 1080
    bg_path = Path("media/backgrounds/room_corner_3_zoom10.jpg")
    bg = Image.open(bg_path).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    
    # Darken background to create moody investigative ambiance
    bg_np = np.array(bg).astype(np.float32) / 255.0
    bg_dark = np.power(bg_np, 1.35) * 0.68
    canvas = Image.fromarray((bg_dark * 255).astype(np.uint8)).convert("RGBA")

    # Dark vignette on left for typography readability
    wash = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wash_draw = ImageDraw.Draw(wash)
    for x in range(int(w * 0.65)):
        alpha = int(220 * (1.0 - (x / (w * 0.65))) ** 1.2)
        wash_draw.line([(x, 0), (x, h)], fill=(10, 15, 22, alpha))
    canvas.paste(wash, (0, 0), wash)

    # Host Cutout on Right
    cutout = get_4k_host_cutout(w, h)
    target_h = int(h * 0.96)
    scale = target_h / float(cutout.height)
    new_w = int(cutout.width * scale)
    cutout_res = cutout.resize((new_w, target_h), Image.Resampling.LANCZOS)
    
    pos_x = w - new_w + 30
    pos_y = h - target_h

    # Amber rim light behind host
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    alpha_mask = Image.new("L", (w, h), 0)
    alpha_mask.paste(cutout_res.split()[3], (pos_x, pos_y))
    alpha_blurred = alpha_mask.filter(ImageFilter.GaussianBlur(radius=30))
    amber_fill = Image.new("RGBA", (w, h), (245, 158, 11, 150))
    glow.paste(amber_fill, (0, 0), alpha_blurred)
    canvas.paste(glow, (0, 0), glow)
    canvas.paste(cutout_res, (pos_x, pos_y), cutout_res)

    draw = ImageDraw.Draw(canvas)
    f_title = get_font(88, bold=True)
    f_sub = get_font(80, bold=True)
    f_badge = get_font(28, bold=True)

    # Stacked Folder / Docket Plates (Al-Mokhber Signature)
    # Box 1: Dark olive/khaki textured dossier plate
    b1_x0, b1_y0, b1_x1, b1_y1 = 120, 240, 880, 380
    draw.rectangle([b1_x0 + 12, b1_y0 + 12, b1_x1 + 12, b1_y1 + 12], fill=(0, 0, 0, 200)) # shadow
    draw.rectangle([b1_x0, b1_y0, b1_x1, b1_y1], fill=(36, 48, 40)) # Olive drab folder
    draw.rectangle([b1_x0, b1_y0, b1_x1, b1_y1], outline=(68, 88, 74), width=4)
    t1 = safe_ar("إمبراطورية أوبر")
    draw.text((b1_x0 + 50, b1_y0 + 14), t1, font=f_title, fill=(255, 255, 255))

    # Box 2: Crimson red stacked plate
    b2_x0, b2_y0, b2_x1, b2_y1 = 140, 410, 840, 540
    draw.rectangle([b2_x0 + 12, b2_y0 + 12, b2_x1 + 12, b2_y1 + 12], fill=(0, 0, 0, 200))
    draw.rectangle([b2_x0, b2_y0, b2_x1, b2_y1], fill=(24, 32, 28))
    draw.rectangle([b2_x0, b2_y0, b2_x1, b2_y1], outline=(220, 38, 38), width=5)
    t2 = safe_ar("اللعبة القذرة؟")
    draw.text((b2_x0 + 80, b2_y0 + 14), t2, font=f_sub, fill=(250, 204, 21)) # Yellow punch

    # Bottom Tag: Red Confidential Stamp
    s_x0, s_y0, s_x1, s_y1 = 160, 580, 640, 650
    draw.rectangle([s_x0, s_y0, s_x1, s_y1], fill=(185, 28, 28))
    t_stamp = safe_ar("ملفات محكمة ديلاوير 2017")
    draw.text((s_x0 + 25, s_y0 + 14), t_stamp, font=f_badge, fill=(255, 255, 255))

    # Channel Badge (Top Left): "حواديت بيزنس +"
    draw.rectangle([80, 70, 360, 135], fill=(15, 23, 42), outline=(245, 158, 11), width=3)
    draw.text((100, 82), safe_ar("حواديت بيزنس +"), font=f_badge, fill=(245, 158, 11))

    canvas.convert("RGB").save(str(output_path), quality=95)
    print(f"Saved Sample 1 (Al-Mokhber) to {output_path}")

# ==============================================================================
# SAMPLE 2: The Al-Araby / Bloomberg Archetype (Breaking Corporate Meltdown)
# ==============================================================================
def render_sample2_bloomberg(output_path: Path):
    w, h = 1920, 1080
    bg_path = Path("media/filmora_exports/uber_boardroom_coup_thumbnail_plate.jpg")
    bg = Image.open(bg_path).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    canvas = bg.convert("RGBA")

    # Dark gradient wash on left
    wash = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wash_draw = ImageDraw.Draw(wash)
    for x in range(int(w * 0.60)):
        alpha = int(210 * (1.0 - (x / (w * 0.60))) ** 1.3)
        wash_draw.line([(x, 0), (x, h)], fill=(12, 18, 28, alpha))
    canvas.paste(wash, (0, 0), wash)

    # Host Cutout on Right
    cutout = get_4k_host_cutout(w, h)
    target_h = int(h * 0.96)
    scale = target_h / float(cutout.height)
    new_w = int(cutout.width * scale)
    cutout_res = cutout.resize((new_w, target_h), Image.Resampling.LANCZOS)
    pos_x = w - new_w + 30
    pos_y = h - target_h

    # Cool cyan/amber rim light
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    alpha_mask = Image.new("L", (w, h), 0)
    alpha_mask.paste(cutout_res.split()[3], (pos_x, pos_y))
    alpha_blurred = alpha_mask.filter(ImageFilter.GaussianBlur(radius=28))
    rim_fill = Image.new("RGBA", (w, h), (56, 189, 248, 140))
    glow.paste(rim_fill, (0, 0), alpha_blurred)
    canvas.paste(glow, (0, 0), glow)
    canvas.paste(cutout_res, (pos_x, pos_y), cutout_res)

    draw = ImageDraw.Draw(canvas)
    f_tier1 = get_font(60, bold=True)
    f_tier2 = get_font(80, bold=True)
    f_tag = get_font(26, bold=True)

    # 2-Tier Broadcast Breaking News Strap (Al-Araby TV Signature)
    # Tier 1: White pill
    t1_x0, t1_y0, t1_x1, t1_y1 = 100, 260, 780, 360
    draw.rectangle([t1_x0, t1_y0, t1_x1, t1_y1], fill=(255, 255, 255))
    draw.text((t1_x0 + 40, t1_y0 + 14), safe_ar("انقلاب مجلس الإدارة:"), font=f_tier1, fill=(15, 23, 42))

    # Tier 2: Crimson Red Block with yellow accent bar
    t2_x0, t2_y0, t2_x1, t2_y1 = 100, 375, 960, 500
    draw.rectangle([t2_x0, t2_y0, t2_x1, t2_y1], fill=(220, 38, 38))
    draw.rectangle([t2_x0, t2_y0, t2_x0 + 20, t2_y1], fill=(250, 204, 21)) # Gold accent
    draw.text((t2_x0 + 45, t2_y0 + 16), safe_ar("طرد إمبراطور أوبر!"), font=f_tier2, fill=(255, 255, 255))

    # Sub-headline tag: Loss metric
    draw.rectangle([100, 520, 560, 580], fill=(15, 23, 42), outline=(220, 38, 38), width=2)
    draw.text((120, 534), safe_ar("خسارة 10.4 مليار دولار"), font=f_tag, fill=(250, 204, 21))

    # Top Institutional Logo Bug: "وثائقيات | حواديت بيزنس"
    draw.rectangle([100, 80, 420, 140], fill=(220, 38, 38))
    draw.text((120, 94), safe_ar("وثائقيات | حواديت بيزنس"), font=f_tag, fill=(255, 255, 255))

    canvas.convert("RGB").save(str(output_path), quality=95)
    print(f"Saved Sample 2 (Bloomberg/Al-Araby) to {output_path}")

# ==============================================================================
# SAMPLE 3: The Droos Online / El-Daheeh Archetype (Curiosity & Floating 3D Props)
# ==============================================================================
def render_sample3_droos_online(output_path: Path):
    w, h = 1920, 1080
    bg_path = Path("media/backgrounds/room_corner_3_zoom10.jpg")
    bg = Image.open(bg_path).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    
    bg_np = np.array(bg).astype(np.float32) / 255.0
    bg_warm = np.power(bg_np, 1.25) * 0.72
    canvas = Image.fromarray((bg_warm * 255).astype(np.uint8)).convert("RGBA")

    # Host Cutout in Center-Right
    cutout = get_4k_host_cutout(w, h)
    target_h = int(h * 0.96)
    scale = target_h / float(cutout.height)
    new_w = int(cutout.width * scale)
    cutout_res = cutout.resize((new_w, target_h), Image.Resampling.LANCZOS)
    pos_x = int(w * 0.44)
    pos_y = h - target_h

    # Vibrant Dual-Rim Lighting (Warm Gold on left, Cyan on right)
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    alpha_mask = Image.new("L", (w, h), 0)
    alpha_mask.paste(cutout_res.split()[3], (pos_x, pos_y))
    alpha_blurred = alpha_mask.filter(ImageFilter.GaussianBlur(radius=30))
    glow_gold = Image.new("RGBA", (w, h), (245, 158, 11, 150))
    glow.paste(glow_gold, (0, 0), alpha_blurred)
    canvas.paste(glow, (0, 0), glow)
    canvas.paste(cutout_res, (pos_x, pos_y), cutout_res)

    # Left-hand Dark Contrast Backing
    wash = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    w_draw = ImageDraw.Draw(wash)
    for x in range(int(w * 0.52)):
        alpha = int(210 * (1.0 - (x / (w * 0.52))) ** 1.3)
        w_draw.line([(x, 0), (x, h)], fill=(10, 15, 30, alpha))
    canvas.paste(wash, (0, 0), wash)

    # 3D Depth-of-Field Accents
    for cx, cy, r_size, blur_r, alpha_val in [
        (180, 220, 80, 8, 160),
        (260, 840, 120, 4, 200),
        (820, 180, 100, 12, 140),
    ]:
        circle_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        c_draw = ImageDraw.Draw(circle_layer)
        c_draw.ellipse([cx - r_size, cy - r_size, cx + r_size, cy + r_size], fill=(245, 158, 11, alpha_val))
        circle_layer = circle_layer.filter(ImageFilter.GaussianBlur(blur_r))
        canvas.paste(circle_layer, (0, 0), circle_layer)

    draw = ImageDraw.Draw(canvas)
    f_main = get_font(98, bold=True)
    f_sub = get_font(88, bold=True)
    f_badge = get_font(28, bold=True)

    tx, ty = 100, 360
    t1 = safe_ar("سر خوارزمية")
    t2 = safe_ar("أوبر القاتلة!")

    # Multi-layer heavy drop shadow
    for dx, dy in [(6, 6), (8, 8), (10, 10)]:
        draw.text((tx + dx, ty + dy), t1, font=f_main, fill=(0, 0, 0, 255))
        draw.text((tx + dx, ty + 120 + dy), t2, font=f_sub, fill=(0, 0, 0, 255))

    # White and Yellow Fill
    draw.text((tx, ty), t1, font=f_main, fill=(255, 255, 255))
    draw.text((tx, ty + 120), t2, font=f_sub, fill=(250, 204, 21))

    # Curiosity Pill: "كيف تلاعب بالجميع؟"
    draw.rectangle([tx, ty + 250, tx + 420, ty + 315], fill=(220, 38, 38))
    draw.text((tx + 25, ty + 264), safe_ar("كيف تلاعب بالجميع؟"), font=f_badge, fill=(255, 255, 255))

    canvas.convert("RGB").save(str(output_path), quality=95)
    print(f"Saved Sample 3 (Droos Online) to {output_path}")

# ==============================================================================
# SAMPLE 4: The Prestige Docuseries Archetype (Sheikh Amjad Samir / Vox)
# ==============================================================================
def render_sample4_prestige(output_path: Path):
    w, h = 1920, 1080
    bg_path = Path("media/backgrounds/room_corner_3_zoom10.jpg")
    bg = Image.open(bg_path).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    
    # Ultra-deep dark chiaroscuro room
    bg_np = np.array(bg).astype(np.float32) / 255.0
    bg_deep = np.power(bg_np, 1.45) * 0.65
    canvas = Image.fromarray((bg_deep * 255).astype(np.uint8)).convert("RGBA")

    # Host Cutout on Right
    cutout = get_4k_host_cutout(w, h)
    target_h = int(h * 0.94)
    scale = target_h / float(cutout.height)
    new_w = int(cutout.width * scale)
    cutout_res = cutout.resize((new_w, target_h), Image.Resampling.LANCZOS)
    pos_x = w - new_w + 50
    pos_y = h - target_h

    # Subtle atmospheric tungsten rim
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    alpha_mask = Image.new("L", (w, h), 0)
    alpha_mask.paste(cutout_res.split()[3], (pos_x, pos_y))
    alpha_blurred = alpha_mask.filter(ImageFilter.GaussianBlur(radius=24))
    amber_fill = Image.new("RGBA", (w, h), (217, 119, 6, 120))
    glow.paste(amber_fill, (0, 0), alpha_blurred)
    canvas.paste(glow, (0, 0), glow)
    canvas.paste(cutout_res, (pos_x, pos_y), cutout_res)

    draw = ImageDraw.Draw(canvas)
    f_title = get_font(74, bold=True)
    f_sub = get_font(44, bold=True)
    f_num = get_font(98, bold=True)
    f_badge = get_font(26, bold=True)

    # Elegant Geometric Framing (Sheikh Amjad Samir Signature)
    box_x0, box_y0, box_x1, box_y1 = 120, 280, 840, 580
    draw.rectangle([box_x0, box_y0, box_x1, box_y1], outline=(245, 158, 11, 200), width=3)
    draw.rectangle([box_x0 - 8, box_y0 - 8, box_x1 + 8, box_y1 + 8], outline=(245, 158, 11, 100), width=1)

    # Title: "ملف أوبر السري"
    t1 = safe_ar("ملف أوبر السري")
    draw.text((box_x0 + 60, box_y0 + 44), t1, font=f_title, fill=(255, 255, 255))

    # Subtitle: "خوارزمية الخداع"
    t2 = safe_ar("« خوارزمية الخداع »")
    draw.text((box_x0 + 120, box_y0 + 150), t2, font=f_sub, fill=(245, 158, 11))

    # Chapter Numeral (Episode 05): "٠٥"
    draw.text((box_x0 + 80, box_y1 + 35), safe_ar("٠٥"), font=f_num, fill=(255, 255, 255))
    
    # Pill label beneath numeral: "سلسلة حروب الشركات"
    draw.rectangle([box_x0 + 220, box_y1 + 65, box_x0 + 580, box_y1 + 120], fill=(15, 23, 42), outline=(245, 158, 11), width=2)
    draw.text((box_x0 + 240, box_y1 + 76), safe_ar("سلسلة حروب الشركات"), font=f_badge, fill=(245, 158, 11))

    # Top Brand Emblem
    draw.text((120, 100), safe_ar("وثائقيات حواديت بيزنس"), font=f_badge, fill=(148, 163, 184))

    canvas.convert("RGB").save(str(output_path), quality=95)
    print(f"Saved Sample 4 (Prestige Masterclass) to {output_path}")

def main():
    artifact_dir = Path(r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a")
    media_dir = Path("media/filmora_exports")
    
    samples = [
        ("sample1_al_mokhber_archetype.jpg", render_sample1_mokhber),
        ("sample2_bloomberg_crisis_archetype.jpg", render_sample2_bloomberg),
        ("sample3_droos_online_archetype.jpg", render_sample3_droos_online),
        ("sample4_prestige_masterclass_archetype.jpg", render_sample4_prestige),
    ]

    for fname, func in samples:
        art_path = artifact_dir / fname
        med_path = media_dir / fname
        func(med_path)
        import shutil
        shutil.copy2(med_path, art_path)

    print("All 4 upgraded benchmark thumbnail samples generated successfully!")

if __name__ == "__main__":
    main()
