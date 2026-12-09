"""Test final organic matting and cinema skin color grading.
"""

import cv2
import numpy as np

def run():
    raw_path = "media/Yahya Photos/Screenshot 2026-11-10 162857.png"
    img = cv2.imread(raw_path)
    
    # Crop Yahya: x: 420..1440 (1020px wide), y: 170..1064 (894px high)
    crop = img[170:1064, 420:1440].copy()
    ch, cw = crop.shape[:2]

    # Initialize mask: default to PR_BGD
    mask = np.full((ch, cw), cv2.GC_PR_BGD, dtype=np.uint8)

    # 1. Definitive Background
    # Ceiling & cyan LED (head cranium top is at y ~ 55)
    mask[:40, :] = cv2.GC_BGD
    # Far left posters & frame
    mask[:520, :140] = cv2.GC_BGD
    # Dartboard on left (x: 140..340, y: 70..360)
    mask[70:360, 140:345] = cv2.GC_BGD

    # Wood panel & green wall above right trapezius (shoulder seam is at y=510)
    pts_bg_trap_right = np.array([
        [100, 490],
        [340, 440],
        [340, 360],
        [100, 360]
    ], dtype=np.int32)
    cv2.fillPoly(mask, [pts_bg_trap_right], cv2.GC_BGD)

    # Chair post, knob, and coiled cable on far left (sleeve is at x >= 90 at y=640..720)
    mask[550:, :70] = cv2.GC_BGD
    mask[610:720, :85] = cv2.GC_BGD

    # Mic boom & Edison lamp on right (x: 640..cw, y: 100..480)
    mask[100:480, 640:] = cv2.GC_BGD

    # Wood panel & lamp above left trapezius (shoulder seam is at y=520)
    pts_bg_trap_left = np.array([
        [615, 440],
        [780, 510],
        [810, 360],
        [615, 360]
    ], dtype=np.int32)
    cv2.fillPoly(mask, [pts_bg_trap_left], cv2.GC_BGD)

    # Bookshelves on right (sleeve ends at x <= 855)
    mask[500:, 858:] = cv2.GC_BGD

    # 2. Definitive Foreground (Body core anchors)
    cv2.ellipse(mask, (500, 210), (80, 110), 0, 0, 360, cv2.GC_FGD, -1)
    cv2.rectangle(mask, (450, 320), (550, 440), cv2.GC_FGD, -1)
    # Mouth / smile area
    cv2.rectangle(mask, (460, 280), (540, 340), cv2.GC_FGD, -1)

    # Torso core:
    cv2.rectangle(mask, (350, 470), (650, ch - 5), cv2.GC_FGD, -1)
    # Right arm core:
    pts_right_arm = np.array([[120, 580], [180, 520], [310, 480], [310, ch - 5], [110, ch - 5]], dtype=np.int32)
    cv2.fillPoly(mask, [pts_right_arm], cv2.GC_FGD)
    # Left arm core:
    pts_left_arm = np.array([[680, 480], [780, 530], [830, ch - 5], [660, ch - 5]], dtype=np.int32)
    cv2.fillPoly(mask, [pts_left_arm], cv2.GC_FGD)

    # Pointing finger core:
    cv2.line(mask, (350, 530), (350, 615), cv2.GC_FGD, thickness=14)
    # Palm core:
    cv2.circle(mask, (340, 670), 35, cv2.GC_FGD, -1)

    print("Running GrabCut segmentation...")
    bgdModel = np.zeros((1, 65), np.float64)
    fgdModel = np.zeros((1, 65), np.float64)
    cv2.grabCut(crop, mask, None, bgdModel, fgdModel, 8, cv2.GC_INIT_WITH_MASK)

    # Extract binary mask
    alpha_bin = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)

    # Keep largest connected component
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(alpha_bin)
    largest_label = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    alpha_clean = np.zeros_like(alpha_bin)
    alpha_clean[labels == largest_label] = 255

    # Fill internal holes
    kernel_fill = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    alpha_filled = cv2.morphologyEx(alpha_clean, cv2.MORPH_CLOSE, kernel_fill)

    # Seamlessly blend bottom hand knuckle peek (y > 840, x: 420..560) using actual shirt color around y=820
    crop_clean = crop.copy()
    shirt_sample = crop_clean[810:830, 420:560]
    avg_shirt_color = shirt_sample.mean(axis=(0, 1)).astype(np.uint8)
    # Only replace skin-colored pixels at the bottom
    for y in range(840, ch):
        for x in range(400, 580):
            b, g, r = crop_clean[y, x]
            if r > 50 and g > 35: # Skin pixel
                crop_clean[y, x] = avg_shirt_color

    # Smooth the tiny dental shadow in the left mouth corner
    patch_tooth = crop_clean[300:312, 480:492]
    enamel_color = np.array([195, 215, 230], dtype=np.uint8)
    dark_tooth_mask = (patch_tooth[:, :, 0] < 45) & (patch_tooth[:, :, 1] < 45) & (patch_tooth[:, :, 2] < 45)
    patch_tooth[dark_tooth_mask] = enamel_color
    crop_clean[300:312, 480:492] = patch_tooth

    # Subpixel anti-aliasing (smooth 3x3 Gaussian on alpha)
    alpha_f = alpha_filled.astype(np.float32) / 255.0
    alpha_smooth = cv2.GaussianBlur(alpha_f, (3, 3), 0.8)

    # 3. Cinema Color Grading (Atheer / Omar El Shenety Standard)
    # A. Tone down green wall bounce on skin in LAB space
    lab = cv2.cvtColor(crop_clean, cv2.COLOR_BGR2LAB).astype(np.float32)
    # Move A channel gently toward magenta (+3.5) to neutralize green tint on skin
    lab[:, :, 1] = np.clip(lab[:, :, 1] + 3.5, 0, 255)
    # Keep B channel neutral / warm (+1.0)
    lab[:, :, 2] = np.clip(lab[:, :, 2] + 1.0, 0, 255)

    # B. Gentle tone curve: elevate deep shadows so black t-shirt has rich cloth texture
    L = lab[:, :, 0] / 255.0
    # Gentle contrast curve with shadow toe elevation
    L_toe = L * 0.80 + (1.0 - np.exp(-L * 15.0)) * 0.02
    L_linear = (L - 0.45) * 1.08 + 0.45
    L_curved = np.clip(np.maximum(L_linear, L_toe), 0.0, 1.0) * 255.0
    lab[:, :, 0] = L_curved

    bgr_graded = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR)

    # C. Bilateral Edge Guidance for natural facial smoothness without digital ringing
    bgr_f = bgr_graded.astype(np.float32) / 255.0
    # Bilateral filter smooths sensor noise on skin while keeping sharp edges on glasses and eyes
    smoothed = cv2.bilateralFilter(bgr_graded, d=5, sigmaColor=15.0, sigmaSpace=3.0).astype(np.float32) / 255.0
    # Subtle micro-detail recovery (only 25% fine detail, zero halo ringing)
    detail = bgr_f - smoothed
    bgr_final = np.clip(smoothed + detail * 0.35, 0.0, 1.0)
    bgr_final_u8 = (bgr_final * 255).astype(np.uint8)

    # Composite on studio dark gray background for visual verification
    gray_bg = np.full((ch, cw, 3), 42, dtype=np.uint8)
    comp = (bgr_final_u8 * alpha_smooth[:, :, None] + gray_bg * (1.0 - alpha_smooth[:, :, None])).astype(np.uint8)
    cv2.imwrite("media/filmora_exports/test_final_organic_gray.jpg", comp)

    # Save RGBA
    b, g, r = cv2.split(bgr_final_u8)
    rgba = cv2.merge([b, g, r, (alpha_smooth * 255).astype(np.uint8)])
    cv2.imwrite("media/filmora_exports/dr_yahya_162857_master_cutout.png", rgba)

    print("Master cutout and grade saved successfully!")

if __name__ == "__main__":
    run()
