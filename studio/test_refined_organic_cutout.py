"""Test refined organic cutout with precise collar/arm background isolation.
"""

import cv2
import numpy as np

def run():
    raw_path = "media/Yahya Photos/Screenshot 2026-11-10 162857.png"
    img = cv2.imread(raw_path)
    
    # Crop Yahya with generous breathing room on all sides:
    # x: 420..1440 (1020px wide), y: 170..1064 (894px high)
    crop = img[170:1064, 420:1440].copy()
    ch, cw = crop.shape[:2]

    # Initialize mask: default to PR_BGD (Probable Background)
    mask = np.full((ch, cw), cv2.GC_PR_BGD, dtype=np.uint8)

    # 1. Definitive Background
    # Ceiling & cyan LED (safe buffer above head: head cranium top is at y ~ 55 in crop)
    mask[:40, :] = cv2.GC_BGD
    # Far left posters & frame
    mask[:520, :140] = cv2.GC_BGD
    # Dartboard on left (x: 180..340, y: 70..360)
    mask[70:360, 140:345] = cv2.GC_BGD

    # Wood panel & green wall above right trapezius (safe buffer above shoulder seam at y=510)
    pts_bg_trap_right = np.array([
        [100, 490],
        [340, 440],
        [340, 360],
        [100, 360]
    ], dtype=np.int32)
    cv2.fillPoly(mask, [pts_bg_trap_right], cv2.GC_BGD)

    # Desk post & coiled cable on far left (sleeve is at x >= 75)
    mask[550:, :70] = cv2.GC_BGD

    # Mic boom & Edison lamp on right (x: 640..cw, y: 100..480)
    mask[100:480, 640:] = cv2.GC_BGD

    # Wood panel & lamp above left trapezius (safe buffer above shoulder seam at y=520)
    pts_bg_trap_left = np.array([
        [615, 440],
        [780, 510],
        [810, 360],
        [615, 360]
    ], dtype=np.int32)
    cv2.fillPoly(mask, [pts_bg_trap_left], cv2.GC_BGD)

    # Bookshelves on right (sleeve ends at x <= 855)
    mask[500:, 860:] = cv2.GC_BGD

    # 2. Definitive Foreground (Body core anchors)
    # Head core (ellipse centered at x=500, y=210)
    cv2.ellipse(mask, (500, 210), (80, 110), 0, 0, 360, cv2.GC_FGD, -1)
    # Neck core:
    cv2.rectangle(mask, (450, 320), (550, 440), cv2.GC_FGD, -1)
    # Mouth / smile area (explicitly keep teeth and lips 100% foreground!)
    cv2.rectangle(mask, (460, 280), (540, 340), cv2.GC_FGD, -1)

    # Torso core:
    cv2.rectangle(mask, (350, 470), (650, ch - 5), cv2.GC_FGD, -1)
    # Right arm core:
    pts_right_arm = np.array([[120, 580], [180, 520], [310, 480], [310, ch - 5], [100, ch - 5]], dtype=np.int32)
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

    # Fill internal holes (e.g. inside glasses or t-shirt)
    kernel_fill = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    alpha_filled = cv2.morphologyEx(alpha_clean, cv2.MORPH_CLOSE, kernel_fill)

    # Paint out any hand knuckle peek at the very bottom edge (y > 840, x: 420..560)
    crop_clean = crop.copy()
    crop_clean[840:, 400:580] = np.array([16, 18, 14], dtype=np.uint8)

    # Smooth the tiny dental shadow in the left mouth corner (x: 480..495, y: 300..312)
    # in crop coords:
    # Blend the dark corner with neighboring tooth enamel color
    patch_tooth = crop_clean[300:312, 480:492]
    enamel_color = np.array([195, 215, 230], dtype=np.uint8)
    # Only replace pixels that are very dark in the mouth corner
    dark_tooth_mask = (patch_tooth[:, :, 0] < 45) & (patch_tooth[:, :, 1] < 45) & (patch_tooth[:, :, 2] < 45)
    patch_tooth[dark_tooth_mask] = enamel_color
    crop_clean[300:312, 480:492] = patch_tooth

    # Subpixel anti-aliasing (smooth 3x3 Gaussian on alpha)
    alpha_f = alpha_filled.astype(np.float32) / 255.0
    alpha_smooth = cv2.GaussianBlur(alpha_f, (3, 3), 0.8)

    # Composite on neutral studio dark gray background for visual verification
    gray_bg = np.full((ch, cw, 3), 42, dtype=np.uint8)
    comp = (crop_clean * alpha_smooth[:, :, None] + gray_bg * (1.0 - alpha_smooth[:, :, None])).astype(np.uint8)
    cv2.imwrite("media/filmora_exports/test_refined_organic_gray.jpg", comp)

    # Also save clean cutout RGBA
    b, g, r = cv2.split(crop_clean)
    rgba = cv2.merge([b, g, r, (alpha_smooth * 255).astype(np.uint8)])
    cv2.imwrite("media/filmora_exports/dr_yahya_162857_pure_cutout.png", rgba)

    print("Refined organic cutout saved to media/filmora_exports/dr_yahya_162857_pure_cutout.png")

if __name__ == "__main__":
    run()
