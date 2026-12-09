"""Test Natural Grade and Benchmark Depth Integration for Dr. Yahya.
"""

import cv2
import numpy as np

def test_grade_and_shadow():
    # 1. Load pristine cutout
    cutout = cv2.imread("media/filmora_exports/dr_yahya_162857_fullbody_clean.png", cv2.IMREAD_UNCHANGED)
    bgr = cutout[:, :, :3]
    alpha = cutout[:, :, 3].astype(np.float32) / 255.0

    # 2. Natural Skin Tone Color Grading (NO YELLOW BOOST)
    # Convert to LAB
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[:, :, 0] / 255.0
    
    # Filmic S-curve on Luminance (gentle contrast lift without blowing out highlights)
    L_curved = L + 0.04 * np.sin(2.0 * np.pi * L)
    lab[:, :, 0] = np.clip(L_curved * 255.0, 0, 255)
    
    # DO NOT BOOST B CHANNEL (B channel is Yellow-Blue). Keep it neutral!
    # Slightly tone down yellow if present in skin highlights
    b_chan = lab[:, :, 2] - 128.0
    # Subtle neutralization of extreme yellow
    lab[:, :, 2] = np.clip(128.0 + b_chan * 0.95, 0, 255)

    bgr_natural = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32) / 255.0

    # 3. High-Pass Crisp Micro-Contrast (Eyes, glasses, stubble, texture)
    blur = cv2.GaussianBlur(bgr_natural, (0, 0), 1.2)
    hp = bgr_natural - blur
    bgr_sharp = np.clip(bgr_natural + hp * 0.85, 0.0, 1.0)
    sharp_u8 = (bgr_sharp * 255).astype(np.uint8)

    # 4. Catchlights in pupils (subtle pinpoint sparkle)
    # Head x~485, y~195 in cutout coords
    # Left eye: x~440, y~230. Right eye: x~550, y~228
    cv2.circle(sharp_u8, (440, 230), 2, (255, 255, 250), -1, cv2.LINE_AA)
    cv2.circle(sharp_u8, (550, 228), 2, (255, 255, 250), -1, cv2.LINE_AA)

    # 5. Scale to target height = 1060
    target_h = 1060
    orig_h, orig_w = sharp_u8.shape[:2]
    scale = target_h / float(orig_h)
    target_w = int(orig_w * scale)
    scaled_bgr = cv2.resize(sharp_u8, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
    scaled_alpha = cv2.resize(alpha, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)

    # 6. Test on Slack NYSE Background
    w, h = 1920, 1080
    slack_path = "C:/Users/YahyaGaberTAQAHoldin/.gemini/antigravity/brain/5ff435d0-0054-45b7-a7d5-8a2265e3cd1a/.user_uploaded/media_1794342361268_dd75ec31.jpg"
    slack_raw = cv2.imread(slack_path)
    sh, sw = slack_raw.shape[:2]
    scaled_sh = int(sh * w / float(sw))
    slack_scaled = cv2.resize(slack_raw, (w, scaled_sh), interpolation=cv2.INTER_LANCZOS4)
    bg = slack_scaled[:h, :w].copy()

    # Soft optical depth of field
    bg_blur = cv2.GaussianBlur(bg, (15, 15), 6.0)

    # Brand Forest Emerald Mask
    emerald_overlay = np.zeros((h, w, 3), dtype=np.uint8)
    # Left: #0B2C1E, Center: transparent, Right: #0E1411
    BGR_EMERALD_DARK = (30, 44, 11)
    BGR_INK_BLACK = (17, 20, 14)
    for x in range(w):
        u = x / float(w)
        b_c = int(BGR_EMERALD_DARK[0] * (1.0 - u * 0.4) + BGR_INK_BLACK[0] * (u * 0.4))
        g_c = int(BGR_EMERALD_DARK[1] * (1.0 - u * 0.4) + BGR_INK_BLACK[1] * (u * 0.4))
        r_c = int(BGR_EMERALD_DARK[2] * (1.0 - u * 0.4) + BGR_INK_BLACK[2] * (u * 0.4))
        emerald_overlay[:, x] = (b_c, g_c, r_c)

    canvas = cv2.addWeighted(bg_blur, 0.38, emerald_overlay, 0.62, 0)

    # 7. Directional Ambient Drop Shadow (Benchmark 2 Atheer style)
    # Place at pos_x = -120, pos_y = 20
    pos_x = -120
    pos_y = 20

    # Create shadow canvas
    shadow_layer = np.zeros((h, w), dtype=np.float32)
    # Shadow offset (dx = +35, dy = +20)
    sx0 = max(0, pos_x + 35)
    sy0 = max(0, pos_y + 20)
    sx1 = min(w, pos_x + 35 + target_w)
    sy1 = min(h, pos_y + 20 + target_h)

    psx0 = sx0 - (pos_x + 35)
    psy0 = sy0 - (pos_y + 20)
    psx1 = psx0 + (sx1 - sx0)
    psy1 = psy0 + (sy1 - sy0)

    shadow_layer[sy0:sy1, sx0:sx1] = scaled_alpha[psy0:psy1, psx0:psx1] * 0.60
    # Blur the shadow for natural ambient diffusion
    shadow_smooth = cv2.GaussianBlur(shadow_layer, (65, 65), 25.0)

    # Apply shadow to canvas: darken canvas where shadow is present
    canvas_f = canvas.astype(np.float32)
    canvas_f = canvas_f * (1.0 - shadow_smooth[:, :, None] * 0.75)
    canvas = np.clip(canvas_f, 0, 255).astype(np.uint8)

    # 8. Composite Dr. Yahya on top
    x0 = max(0, pos_x)
    y0 = max(0, pos_y)
    x1 = min(w, pos_x + target_w)
    y1 = min(h, pos_y + target_h)

    px0 = x0 - pos_x
    py0 = y0 - pos_y
    px1 = px0 + (x1 - x0)
    py1 = py0 + (y1 - y0)

    roi = canvas[y0:y1, x0:x1].astype(np.float32)
    p_roi = scaled_bgr[py0:py1, px0:px1].astype(np.float32)
    a_roi = scaled_alpha[py0:py1, px0:px1, None]

    blended = p_roi * a_roi + roi * (1.0 - a_roi)
    canvas[y0:y1, x0:x1] = np.clip(blended, 0, 255).astype(np.uint8)

    out_test = "media/filmora_exports/test_yahya_natural_shadow_comp.jpg"
    cv2.imwrite(out_test, canvas)
    print(f"Saved test composite: {out_test}")

if __name__ == "__main__":
    test_grade_and_shadow()
