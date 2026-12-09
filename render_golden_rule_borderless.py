"""Render Borderless Kinetic Typography variations for maximum visual breathing room."""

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
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()

def create_uber_badge(size: int = 145) -> Image.Image:
    badge = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(badge)
    draw.ellipse([4, 4, size - 4, size - 4], fill=(10, 10, 14), outline=(255, 255, 255), width=5)
    f_u = get_font(int(size * 0.38), bold=True)
    bbox = draw.textbbox((0, 0), "UBER", font=f_u)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((size - tw) // 2 - bbox[0], (size - th) // 2 - bbox[1]), "UBER", font=f_u, fill=(255, 255, 255))
    return badge

def render_borderless(bg_path: str, text_line1: str, text_line2: str, out_filename: str, rim_color=(56, 189, 248)):
    w, h = 1920, 1080
    bg = Image.open(bg_path).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    canvas = bg.convert("RGBA")

    # Load host
    cutout = Image.open("media/filmora_exports/dr_yahya_direct_camera_cutout.png").convert("RGBA")
    target_h = int(h * 0.98)
    scale = target_h / float(cutout.height)
    new_w = int(cutout.width * scale)
    cutout_scaled = cutout.resize((new_w, target_h), Image.Resampling.LANCZOS)

    pos_x = w - new_w + 30
    pos_y = h - target_h

    # Deep contrast wash on left 60%
    dark_vignette = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    v_draw = ImageDraw.Draw(dark_vignette)
    for x in range(int(w * 0.62)):
        factor = 1.0 - (x / (w * 0.62))
        alpha = int(235 * (factor ** 1.35))
        v_draw.line([(x, 0), (x, h)], fill=(4, 6, 12, alpha))
    canvas.paste(dark_vignette, (0, 0), dark_vignette)

    # Rim light
    alpha = cutout_scaled.split()[3]
    full_mask = Image.new("L", (w, h), 0)
    full_mask.paste(alpha, (pos_x, pos_y))
    mask_np = np.array(full_mask)
    k_rim = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))
    dilated = cv2.dilate(mask_np, k_rim, iterations=1)
    outer_halo = cv2.subtract(dilated, mask_np)
    outer_blur = cv2.GaussianBlur(outer_halo, (25, 25), 0)
    rim_alpha = (outer_blur.astype(np.float32) / 255.0) * 0.65
    rim_rgba = np.zeros((h, w, 4), dtype=np.uint8)
    for c in range(3):
        rim_rgba[:, :, c] = rim_color[c]
    rim_rgba[:, :, 3] = np.clip(rim_alpha * 255, 0, 255).astype(np.uint8)
    rim_img = Image.fromarray(rim_rgba, "RGBA")
    canvas.paste(rim_img, (0, 0), rim_img)
    canvas.paste(cutout_scaled, (pos_x, pos_y), cutout_scaled)

    # Uber Badge
    uber_badge = create_uber_badge(size=145)
    canvas.paste(uber_badge, (110, 130), uber_badge)

    # Pill
    draw = ImageDraw.Draw(canvas)
    f_pill = get_font(26, bold=True)
    pill_box = [280, 168, 560, 235]
    draw.rounded_rectangle([pill_box[0]+4, pill_box[1]+4, pill_box[2]+4, pill_box[3]+4], radius=8, fill=(0, 0, 0, 200))
    draw.rounded_rectangle(pill_box, radius=8, fill=(18, 24, 38), outline=(245, 158, 11), width=2)
    t_pill = safe_ar("حواديت بيزنس")
    bbox = draw.textbbox((0, 0), t_pill, font=f_pill)
    pw, ph = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((pill_box[0] + (pill_box[2]-pill_box[0]-pw)//2 - bbox[0], pill_box[1] + (pill_box[3]-pill_box[1]-ph)//2 - bbox[1]), t_pill, font=f_pill, fill=(245, 158, 11))

    # Borderless Massive Typography with Deep Multi-Layer Drop Shadows & 3D Extrusion
    f_line1 = get_font(150, bold=True)
    f_line2 = get_font(142, bold=True)

    t1 = safe_ar(text_line1)
    t2 = safe_ar(text_line2)

    # Render Line 1 (Pure White with heavy black glow / 3D extrusion)
    l1_x, l1_y = 110, 360
    # Shadow layer
    for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4), (5, 5), (8, 8), (11, 11), (14, 14)]:
        draw.text((l1_x + dx, l1_y + dy), t1, font=f_line1, fill=(0, 0, 0, 255))
    draw.text((l1_x, l1_y), t1, font=f_line1, fill=(255, 255, 255))

    # Render Line 2 (Electric Yellow #FFE500 with heavy black extrusion)
    l2_x, l2_y = 110, 560
    for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4), (5, 5), (8, 8), (11, 11), (14, 14)]:
        draw.text((l2_x + dx, l2_y + dy), t2, font=f_line2, fill=(0, 0, 0, 255))
    draw.text((l2_x, l2_y), t2, font=f_line2, fill=(255, 229, 0))

    # Save
    out_media = Path(f"media/filmora_exports/{out_filename}")
    out_art = Path(rf"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\{out_filename}")
    final_rgb = canvas.convert("RGB")
    final_rgb.save(str(out_media), quality=96)
    final_rgb.save(str(out_art), quality=96)
    print(f"Rendered borderless: {out_filename}")

def main():
    bg_boardroom = r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\boardroom_straight_eyelevel_bokeh_1793913705241.jpg"
    bg_study = r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\executive_study_bokeh_cinematic_1793913731869.jpg"

    render_borderless(
        bg_boardroom,
        text_line1="سقوط أوبر",
        text_line2="طرد المؤسس!",
        out_filename="golden_rule_v4_borderless_boardroom.jpg",
        rim_color=(56, 189, 248)
    )

    render_borderless(
        bg_study,
        text_line1="انقلاب أوبر",
        text_line2="كيف طردوه؟",
        out_filename="golden_rule_v5_borderless_study.jpg",
        rim_color=(245, 165, 30)
    )

if __name__ == "__main__":
    main()

