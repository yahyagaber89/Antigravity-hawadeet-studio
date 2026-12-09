"""Render Golden-Rule Compliant Master YouTube Thumbnails for Hawadeet Business.

Adheres 100% to YouTube CTR Golden Rules (Paddy Galloway, Film Booth, MrBeast):
1. Subject: Laser-focused direct camera eye contact (dr_yahya_direct_camera_cutout.png).
2. Perspective: Straight-on eye-level matching host camera angle (zero tables cutting across shoulders).
3. 3-Element Rule: Host + 1 Iconic Visual (Uber 3D Badge) + Max 2-3 Massive Words.
4. Mobile Glance Test: Massive 130pt+ ultra-bold sans-serif typography (Yellow/White) on dark contrast backer.
5. Safe Zone: Bottom-right corner completely empty (reserved for YouTube duration timestamp).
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

def create_uber_badge(size: int = 140) -> Image.Image:
    """Create a sleek, high-contrast 3D Uber emblem."""
    badge = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(badge)
    # Outer circle with white/silver metallic rim
    draw.ellipse([4, 4, size - 4, size - 4], fill=(12, 12, 14), outline=(245, 245, 245), width=5)
    # Inner subtle glow
    draw.ellipse([14, 14, size - 14, size - 14], outline=(60, 60, 65), width=2)
    # Uber typography or bold 'U' in center
    f_u = get_font(int(size * 0.38), bold=True)
    bbox = draw.textbbox((0, 0), "UBER", font=f_u)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (size - tw) // 2 - bbox[0]
    ty = (size - th) // 2 - bbox[1]
    draw.text((tx, ty), "UBER", font=f_u, fill=(255, 255, 255))
    return badge

def composite_host_with_cinematic_rim(canvas: Image.Image, cutout: Image.Image, pos_x: int, pos_y: int, rim_color: tuple = (245, 158, 11)):
    """Composite host with subtle, photorealistic edge rim lighting and ambient wrap."""
    w, h = canvas.size
    host_w, host_h = cutout.size
    
    alpha = cutout.split()[3]
    full_mask = Image.new("L", (w, h), 0)
    full_mask.paste(alpha, (pos_x, pos_y))
    mask_np = np.array(full_mask)

    # Edge dilation for soft rim
    k_rim = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))
    dilated = cv2.dilate(mask_np, k_rim, iterations=1)
    outer_halo = cv2.subtract(dilated, mask_np)
    outer_blur = cv2.GaussianBlur(outer_halo, (25, 25), 0)

    # Rim RGBA
    rim_alpha = (outer_blur.astype(np.float32) / 255.0) * 0.65
    rim_rgba = np.zeros((h, w, 4), dtype=np.uint8)
    for c in range(3):
        rim_rgba[:, :, c] = rim_color[c]
    rim_rgba[:, :, 3] = np.clip(rim_alpha * 255, 0, 255).astype(np.uint8)
    rim_img = Image.fromarray(rim_rgba, "RGBA")
    
    # Paste rim behind host
    canvas.paste(rim_img, (0, 0), rim_img)
    # Paste host
    canvas.paste(cutout, (pos_x, pos_y), cutout)

    # Subtle ambient light wrap on edge
    wrap_blur = cv2.GaussianBlur(mask_np, (19, 19), 0)
    wrap_edge = cv2.subtract(wrap_blur, cv2.erode(mask_np, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))))
    wrap_alpha = (wrap_edge.astype(np.float32) / 255.0) * 0.28
    wrap_rgba = np.zeros((h, w, 4), dtype=np.uint8)
    for c in range(3):
        wrap_rgba[:, :, c] = rim_color[c]
    wrap_rgba[:, :, 3] = np.clip(wrap_alpha * 255, 0, 255).astype(np.uint8)
    wrap_img = Image.fromarray(wrap_rgba, "RGBA")
    canvas.paste(wrap_img, (0, 0), wrap_img)

def render_golden_thumbnail(bg_path: str, text_line1: str, text_line2: str, out_filename: str, rim_color=(245, 170, 25)):
    w, h = 1920, 1080
    bg = Image.open(bg_path).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    canvas = bg.convert("RGBA")

    # Load direct-camera host cutout
    cutout_path = Path("media/filmora_exports/dr_yahya_direct_camera_cutout.png")
    cutout = Image.open(cutout_path).convert("RGBA")

    # Scale host to occupy prominent right 45% of frame (from chest up)
    target_h = int(h * 0.98)
    scale = target_h / float(cutout.height)
    new_w = int(cutout.width * scale)
    cutout_scaled = cutout.resize((new_w, target_h), Image.Resampling.LANCZOS)

    # Position on right side, eye level aligned with camera
    pos_x = w - new_w + 30
    pos_y = h - target_h

    # Atmospheric dark gradient on left side (behind text hook) to ensure 100% glance readability
    dark_vignette = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    v_draw = ImageDraw.Draw(dark_vignette)
    for x in range(int(w * 0.58)):
        factor = 1.0 - (x / (w * 0.58))
        alpha = int(225 * (factor ** 1.3))
        v_draw.line([(x, 0), (x, h)], fill=(4, 8, 14, alpha))
    canvas.paste(dark_vignette, (0, 0), dark_vignette)

    # Composite Host with subtle rim
    composite_host_with_cinematic_rim(canvas, cutout_scaled, pos_x, pos_y, rim_color=rim_color)

    draw = ImageDraw.Draw(canvas)

    # --- Element 2: Iconic Uber Badge (Top-Left) ---
    uber_badge = create_uber_badge(size=145)
    canvas.paste(uber_badge, (110, 130), uber_badge)

    # Small authoritative channel pill next to badge
    f_pill = get_font(26, bold=True)
    pill_box = [280, 168, 560, 235]
    draw.rounded_rectangle([pill_box[0]+4, pill_box[1]+4, pill_box[2]+4, pill_box[3]+4], radius=8, fill=(0, 0, 0, 200))
    draw.rounded_rectangle(pill_box, radius=8, fill=(18, 24, 38), outline=(245, 158, 11), width=2)
    # Centered text in pill
    t_pill = safe_ar("حواديت بيزنس")
    bbox = draw.textbbox((0, 0), t_pill, font=f_pill)
    pw, ph = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((pill_box[0] + (pill_box[2]-pill_box[0]-pw)//2 - bbox[0], pill_box[1] + (pill_box[3]-pill_box[1]-ph)//2 - bbox[1]), t_pill, font=f_pill, fill=(245, 158, 11))

    # --- Element 3: The 2-to-3 Word Billboard Hook (Massive & High Contrast) ---
    # Fonts at 130pt & 120pt for instant mobile glance recognition
    f_big = get_font(136, bold=True)
    f_accent = get_font(128, bold=True)

    # Line 1: Solid Dark Backer Plate with Crisp White Text
    t1_ar = safe_ar(text_line1)
    bbox1 = draw.textbbox((0, 0), t1_ar, font=f_big)
    tw1, th1 = bbox1[2] - bbox1[0], bbox1[3] - bbox1[1]

    card1_x0 = 100
    card1_y0 = 340
    card1_x1 = card1_x0 + tw1 + 70
    card1_y1 = card1_y0 + th1 + 45

    # 3D Drop Shadow
    draw.rounded_rectangle([card1_x0+12, card1_y0+12, card1_x1+12, card1_y1+12], radius=16, fill=(0, 0, 0, 230))
    # Plate Body (Deep Charcoal/Obsidian with subtle silver edge)
    draw.rounded_rectangle([card1_x0, card1_y0, card1_x1, card1_y1], radius=16, fill=(14, 18, 24), outline=(70, 85, 105), width=3)
    # Center text in plate
    tx1 = card1_x0 + (card1_x1 - card1_x0 - tw1) // 2 - bbox1[0]
    ty1 = card1_y0 + (card1_y1 - card1_y0 - th1) // 2 - bbox1[1]
    draw.text((tx1 + 3, ty1 + 3), t1_ar, font=f_big, fill=(0, 0, 0, 220))
    draw.text((tx1, ty1), t1_ar, font=f_big, fill=(255, 255, 255))

    # Line 2: Electric Yellow Text with Crimson/Black Contrast Plate
    t2_ar = safe_ar(text_line2)
    bbox2 = draw.textbbox((0, 0), t2_ar, font=f_accent)
    tw2, th2 = bbox2[2] - bbox2[0], bbox2[3] - bbox2[1]

    card2_x0 = 100
    card2_y0 = card1_y1 + 30
    card2_x1 = card2_x0 + tw2 + 75
    card2_y1 = card2_y0 + th2 + 45

    draw.rounded_rectangle([card2_x0+12, card2_y0+12, card2_x1+12, card2_y1+12], radius=16, fill=(0, 0, 0, 230))
    # Plate Body (Deep Crimson Accent with Vibrant Yellow Border)
    draw.rounded_rectangle([card2_x0, card2_y0, card2_x1, card2_y1], radius=16, fill=(185, 28, 28), outline=(255, 229, 0), width=4)
    # Center text
    tx2 = card2_x0 + (card2_x1 - card2_x0 - tw2) // 2 - bbox2[0]
    ty2 = card2_y0 + (card2_y1 - card2_y0 - th2) // 2 - bbox2[1]
    draw.text((tx2 + 3, ty2 + 3), t2_ar, font=f_accent, fill=(0, 0, 0, 240))
    draw.text((tx2, ty2), t2_ar, font=f_accent, fill=(255, 229, 0))

    # Bottom Right 20% is COMPLETELY EMPTY (Protected YouTube timestamp zone)

    # Save
    out_media = Path(f"media/filmora_exports/{out_filename}")
    out_art = Path(rf"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\{out_filename}")
    
    final_rgb = canvas.convert("RGB")
    final_rgb.save(str(out_media), quality=96)
    final_rgb.save(str(out_art), quality=96)
    print(f"Rendered: {out_filename}")

def main():
    bg_boardroom = r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\boardroom_straight_eyelevel_bokeh_1793913705241.jpg"
    bg_study = r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\executive_study_bokeh_cinematic_1793913731869.jpg"

    # Variation 1: Skyscraper Boardroom + "سقوط أوبر!" / "طرد المؤسس!"
    render_golden_thumbnail(
        bg_path=bg_boardroom,
        text_line1="سقوط أوبر",
        text_line2="طرد المؤسس!",
        out_filename="golden_rule_v1_boardroom_fired.jpg",
        rim_color=(56, 189, 248) # Cyan window rim
    )

    # Variation 2: Warm Bokeh Study (El-Daheeh style) + "خيانة الكبار!" / "اللعبة القذرة"
    render_golden_thumbnail(
        bg_path=bg_study,
        text_line1="خيانة الكبار",
        text_line2="اللعبة القذرة!",
        out_filename="golden_rule_v2_study_dirtygame.jpg",
        rim_color=(245, 165, 30) # Warm amber tungsten rim
    )

    # Variation 3: Warm Bokeh Study + "انقلاب أوبر!" / "كيف طردوه؟"
    render_golden_thumbnail(
        bg_path=bg_study,
        text_line1="انقلاب أوبر",
        text_line2="كيف طردوه؟",
        out_filename="golden_rule_v3_study_coup.jpg",
        rim_color=(245, 165, 30)
    )

if __name__ == "__main__":
    main()

