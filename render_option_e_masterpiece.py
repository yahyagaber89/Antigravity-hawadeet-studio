"""Render Option E Hybrid Masterpiece (Refined Cinema Edition) for Hawadeet Business.

Synthesizes:
1. Environment: Rainy Skyscraper Boardroom with Crime Scene Table (spilled scotch glass, cracked Uber smartphone, Delaware Court filing).
2. Lighting: Smooth Dual-Rim Light (Window Cyan Rim Left + Indoor Amber Rim Right + Atmospheric Ambient Wrap).
3. Foreground Clarity: Preserved high-contrast reflections on table artifacts (scotch puddle, cracked screen).
4. Typography: Al-Mokhber Stacked 3D Dossier Folders with rounded corners, realistic drop shadows, and forensic stamps.
5. Badges: 'حواديت بيزنس +' (Midnight Navy & Gold) and 'تحقيق استقصائي خاص' (Crimson Red).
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

def draw_centered_text(draw: ImageDraw.ImageDraw, box: tuple, text: str, font: ImageFont.FreeTypeFont, fill: tuple, shadow_color: tuple = None, shadow_offset: tuple = (2, 2)):
    x0, y0, x1, y1 = box
    box_w = x1 - x0
    box_h = y1 - y0
    
    # Calculate bounding box
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    
    # Center coordinates adjusted for textbbox offset
    tx = x0 + (box_w - text_w) // 2 - bbox[0]
    ty = y0 + (box_h - text_h) // 2 - bbox[1]
    
    if shadow_color:
        draw.text((tx + shadow_offset[0], ty + shadow_offset[1]), text, font=font, fill=shadow_color)
    draw.text((tx, ty), text, font=font, fill=fill)

def render_option_e_masterpiece():
    w, h = 1920, 1080
    media_out = Path("media/filmora_exports/sample_hybrid_option_e.jpg")
    art_out = Path(r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\sample_hybrid_option_e.jpg")

    # 1. Base Plate: Rainy Skyscraper Boardroom with Crime Scene Table
    bg_plate_path = Path("media/filmora_exports/uber_boardroom_coup_thumbnail_plate.jpg")
    bg = Image.open(bg_plate_path).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    canvas = bg.convert("RGBA")

    # 2. Targeted Soft Contrast Vignette (Cradling text, leaving table artifacts crisp)
    text_shade = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shade_draw = ImageDraw.Draw(text_shade)
    # Radial/elliptical dark shade behind the folders
    # Center around (420, 380) with rx=500, ry=320
    for r in range(120, 0, -1):
        alpha = int(220 * ((120 - r) / 120.0) ** 1.3)
        rx = int(580 * (r / 120.0))
        ry = int(360 * (r / 120.0))
        shade_draw.ellipse([420 - rx, 360 - ry, 420 + rx, 360 + ry], fill=(6, 11, 20, alpha))
    # Soft linear falloff on top-left
    for x in range(350):
        factor = 1.0 - (x / 350.0)
        alpha = int(90 * factor)
        shade_draw.line([(x, 0), (x, 300)], fill=(6, 11, 20, alpha))

    canvas.paste(text_shade, (0, 0), text_shade)

    # 3. Composite 4K Calibrated Host Cutout on Right with Smooth Dual-Rim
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

    # Extract Host Alpha
    host_alpha = cutout_res.split()[3]

    # Create Full-Frame Alpha Mask
    full_mask = Image.new("L", (w, h), 0)
    full_mask.paste(host_alpha, (pos_x, pos_y))

    # --- Smooth Dual Rim Light Construction ---
    # Convert mask to numpy for morphological ops
    mask_np = np.array(full_mask)
    kernel_rim = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
    dilated_mask = cv2.dilate(mask_np, kernel_rim, iterations=1)
    
    # Outer rim halo = dilated minus original
    outer_halo = cv2.subtract(dilated_mask, mask_np)
    outer_halo_blur = cv2.GaussianBlur(outer_halo, (35, 35), 0)

    # Create smooth horizontal color ramp across host width
    # Left edge (window side): Cool Electric Cyan (56, 189, 248) -> BGR: (248, 189, 56)
    # Right edge (indoor side): Warm Tungsten Amber (245, 158, 11) -> BGR: (11, 158, 245)
    color_ramp = np.zeros((h, w, 3), dtype=np.float32)
    x_coords = np.arange(w)
    # Transition across host bbox (pos_x to pos_x + new_w)
    trans_factor = np.clip((x_coords - (pos_x - 50)) / float(new_w + 100), 0.0, 1.0)
    
    cyan_rgb = np.array([56, 189, 248], dtype=np.float32)
    amber_rgb = np.array([245, 158, 11], dtype=np.float32)

    for c in range(3):
        color_ramp[:, :, c] = cyan_rgb[c] * (1.0 - trans_factor) + amber_rgb[c] * trans_factor

    # Modulate color ramp with outer halo
    rim_alpha = (outer_halo_blur.astype(np.float32) / 255.0) * 0.78
    rim_rgba = np.zeros((h, w, 4), dtype=np.uint8)
    for c in range(3):
        rim_rgba[:, :, c] = np.clip(color_ramp[:, :, c], 0, 255).astype(np.uint8)
    rim_rgba[:, :, 3] = np.clip(rim_alpha * 255, 0, 255).astype(np.uint8)

    rim_image = Image.fromarray(rim_rgba, "RGBA")
    canvas.paste(rim_image, (0, 0), rim_image)

    # Composite Host Cutout
    canvas.paste(cutout_res, (pos_x, pos_y), cutout_res)

    # Ambient Light Wrap onto Host Edges (Photorealistic Blending)
    wrap_blur = cv2.GaussianBlur(mask_np, (25, 25), 0)
    wrap_edge = cv2.subtract(wrap_blur, cv2.erode(mask_np, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))))
    wrap_alpha = (wrap_edge.astype(np.float32) / 255.0) * 0.35
    wrap_rgba = np.zeros((h, w, 4), dtype=np.uint8)
    for c in range(3):
        wrap_rgba[:, :, c] = np.clip(color_ramp[:, :, c], 0, 255).astype(np.uint8)
    wrap_rgba[:, :, 3] = np.clip(wrap_alpha * 255, 0, 255).astype(np.uint8)
    wrap_image = Image.fromarray(wrap_rgba, "RGBA")
    canvas.paste(wrap_image, (0, 0), wrap_image)

    # 4. Draw Graphic Packaging Elements
    draw = ImageDraw.Draw(canvas)

    f_brand = get_font(26, bold=True)
    f_title = get_font(80, bold=True)
    f_sub = get_font(74, bold=True)
    f_tag = get_font(27, bold=True)
    f_stamp = get_font(22, bold=True)

    # --- Top Badges ---
    # Brand Badge 1 (Midnight Navy with Gold Border): "حواديت بيزنس +"
    b1_box = (90, 75, 360, 138)
    # Drop shadow
    draw.rounded_rectangle([b1_box[0]+4, b1_box[1]+4, b1_box[2]+4, b1_box[3]+4], radius=8, fill=(0, 0, 0, 180))
    draw.rounded_rectangle(b1_box, radius=8, fill=(15, 23, 42), outline=(245, 158, 11), width=3)
    draw_centered_text(draw, b1_box, safe_ar("حواديت بيزنس +"), f_brand, fill=(245, 158, 11))

    # Format Badge 2 (Crimson Red): "تحقيق استقصائي خاص"
    b2_box = (380, 75, 680, 138)
    draw.rounded_rectangle([b2_box[0]+4, b2_box[1]+4, b2_box[2]+4, b2_box[3]+4], radius=8, fill=(0, 0, 0, 180))
    draw.rounded_rectangle(b2_box, radius=8, fill=(220, 38, 38), outline=(239, 68, 68), width=2)
    draw_centered_text(draw, b2_box, safe_ar("تحقيق استقصائي خاص"), f_brand, fill=(255, 255, 255))

    # --- Folder 1: Dark Olive/Slate Dossier ---
    f1_x0, f1_y0, f1_x1, f1_y1 = 90, 220, 860, 360
    # Dossier Tab
    tab_box = (f1_x0 + 40, f1_y0 - 20, f1_x0 + 260, f1_y0 + 2)
    draw.rounded_rectangle(tab_box, radius=6, fill=(50, 70, 60))
    draw_centered_text(draw, tab_box, safe_ar("ملف قضية رقم 05"), get_font(20, bold=True), fill=(160, 200, 180))
    
    # Folder Body Shadow
    draw.rounded_rectangle([f1_x0+12, f1_y0+12, f1_x1+12, f1_y1+12], radius=12, fill=(0, 0, 0, 230))
    # Folder Body
    draw.rounded_rectangle([f1_x0, f1_y0, f1_x1, f1_y1], radius=12, fill=(28, 40, 35), outline=(58, 82, 72), width=4)
    # Subtle interior dossier border
    draw.rounded_rectangle([f1_x0+8, f1_y0+8, f1_x1-8, f1_y1-8], radius=8, outline=(42, 60, 52), width=2)
    
    # Forensic Stamp Watermark: "CONFIDENTIAL"
    stamp_text = "CONFIDENTIAL / سري"
    draw_centered_text(draw, (f1_x1 - 250, f1_y0 + 10, f1_x1 - 10, f1_y0 + 45), safe_ar(stamp_text), f_stamp, fill=(220, 38, 38, 120))

    # Main Title 1: "إمبراطورية أوبر"
    draw_centered_text(draw, (f1_x0, f1_y0, f1_x1, f1_y1), safe_ar("إمبراطورية أوبر"), f_title, fill=(255, 255, 255), shadow_color=(0, 0, 0, 200), shadow_offset=(3, 3))

    # --- Folder 2: Crimson-Bordered Forensic Docket Plate ---
    f2_x0, f2_y0, f2_x1, f2_y1 = 110, 385, 830, 520
    # Shadow
    draw.rounded_rectangle([f2_x0+12, f2_y0+12, f2_x1+12, f2_y1+12], radius=12, fill=(0, 0, 0, 230))
    # Plate Body
    draw.rounded_rectangle([f2_x0, f2_y0, f2_x1, f2_y1], radius=12, fill=(18, 24, 22), outline=(220, 38, 38), width=5)
    # Yellow warning stripe on the right (Arabic leading side)
    draw.rounded_rectangle([f2_x1 - 20, f2_y0 + 6, f2_x1 - 6, f2_y1 - 6], radius=4, fill=(250, 204, 21))
    # Yellow warning stripe on the left (symmetric balance)
    draw.rounded_rectangle([f2_x0 + 6, f2_y0 + 6, f2_x0 + 20, f2_y1 - 6], radius=4, fill=(250, 204, 21))

    # Main Question 2: "اللعبة القذرة؟"
    draw_centered_text(draw, (f2_x0, f2_y0, f2_x1, f2_y1), safe_ar("اللعبة القذرة؟"), f_sub, fill=(250, 204, 21), shadow_color=(0, 0, 0, 220), shadow_offset=(3, 3))

    # --- Evidence Pill Tag: Losses & Court Docket ---
    tag_box = (130, 545, 730, 615)
    draw.rounded_rectangle([tag_box[0]+6, tag_box[1]+6, tag_box[2]+6, tag_box[3]+6], radius=10, fill=(0, 0, 0, 190))
    draw.rounded_rectangle(tag_box, radius=10, fill=(185, 28, 28), outline=(239, 68, 68), width=2)
    draw_centered_text(draw, tag_box, safe_ar("خسائر 10.4 مليار دولار | محكمة ديلاوير"), f_tag, fill=(255, 255, 255), shadow_color=(0, 0, 0, 180), shadow_offset=(2, 2))

    # 5. Save Outputs
    final_rgb = canvas.convert("RGB")
    final_rgb.save(str(media_out), quality=96)
    final_rgb.save(str(art_out), quality=96)
    print(f"Option E Refined Masterpiece successfully rendered to {media_out} and {art_out}")

if __name__ == "__main__":
    render_option_e_masterpiece()

