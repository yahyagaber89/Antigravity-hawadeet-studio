"""Precision Cutout Generator for Dr. Yahya Gaber (Pointing Pose 162857).

Extracts the 100% complete upper body:
- Head, face, ears, glasses, and natural skin tone.
- Raised pointing right hand & index finger.
- Full broad shoulders, right elbow/forearm, and left upper arm.
- Base of black torso down to the frame limit.
- Eliminates studio background (dartboard, cyan LED, mic boom, warm lamp, bookcases)
  WITHOUT amputating any body parts.
"""

import cv2
import numpy as np
from pathlib import Path

def generate_perfect_cutout():
    raw_path = "media/Yahya Photos/Screenshot 2026-11-10 162857.png"
    img = cv2.imread(raw_path)
    if img is None:
        raise FileNotFoundError(f"Cannot load raw photo: {raw_path}")

    h, w = img.shape[:2]
    print(f"Raw image size: {w}x{h}")

    # Crop full envelope around Yahya: x: 440..1440 (1000px wide), y: 180..1064 (884px high)
    crop_x0, crop_x1 = 440, 1440
    crop_y0, crop_y1 = 180, 1064
    crop = img[crop_y0:crop_y1, crop_x0:crop_x1].copy()
    ch, cw = crop.shape[:2]

    # Initialize GrabCut mask
    # GC_BGD = 0 (Definitive background)
    # GC_FGD = 1 (Definitive foreground)
    # GC_PR_BGD = 2 (Probable background)
    # GC_PR_FGD = 3 (Probable foreground)
    mask = np.full((ch, cw), cv2.GC_PR_BGD, dtype=np.uint8)

    # 1. DEFINITIVE BACKGROUND (Strictly outside Yahya's body boundaries)
    # Top margin above head (head starts at y ~ 35 in crop)
    mask[:25, :] = cv2.GC_BGD

    # Extreme outer borders
    mask[:, :15] = cv2.GC_BGD
    mask[:500, 950:] = cv2.GC_BGD  # Bookcase above left shoulder

    # Cyan LED bar at top
    mask[:55, 200:500] = cv2.GC_BGD

    # Dartboard on viewer's left (STRICTLY x < 350 so it never touches Dr. Yahya's right cheek/temple at x ~ 390)
    # In crop: Dartboard is at x: 190..345, y: 120..360
    mask[120:340, 15:345] = cv2.GC_BGD

    # Microphone boom arm and Edison lamp on viewer's right (behind Yahya's left shoulder)
    # Yahya's head right edge is at x ~ 610. Mic boom starts at x ~ 680, y ~ 240..500
    mask[220:480, 700:cw] = cv2.GC_BGD

    # Wall area above Dr. Yahya's head
    mask[:35, 350:650] = cv2.GC_BGD

    # 2. DEFINITIVE FOREGROUND (Core body anchors that MUST be preserved)
    # A. Head core (ellipse centered at x=500, y=185)
    cv2.ellipse(mask, (500, 185), (90, 135), 0, 0, 360, cv2.GC_FGD, -1)

    # B. Torso core (chest, stomach, lower body)
    cv2.rectangle(mask, (310, 420), (740, ch - 5), cv2.GC_FGD, -1)

    # C. Full Right Shoulder & Arm (extends down to bottom left):
    # Yahya's right shoulder/arm in crop extends from x: 40 to 320, y: 550 to ch
    pts_right_arm = np.array([
        [40, ch - 5],
        [40, 700],
        [150, 560],
        [310, 430],
        [370, ch - 5]
    ], dtype=np.int32)
    cv2.fillPoly(mask, [pts_right_arm], cv2.GC_FGD)

    # D. Full Left Shoulder & Arm (extends down to bottom right):
    # Yahya's left shoulder extends from x: 700 to 950, y: 480 to ch
    pts_left_arm = np.array([
        [680, 430],
        [940, 580],
        [940, ch - 5],
        [720, ch - 5]
    ], dtype=np.int32)
    cv2.fillPoly(mask, [pts_left_arm], cv2.GC_FGD)

    # E. Pointing Hand and Index Finger:
    # Finger extends from y: 350 up to fingertip at x: 350..370, y: 350
    # Hand palm sits at x: 280..380, y: 420..650
    cv2.rectangle(mask, (290, 370), (385, 680), cv2.GC_FGD, -1)
    # Exact finger core
    cv2.rectangle(mask, (330, 350), (370, 450), cv2.GC_FGD, -1)

    # 3. PROBABLE FOREGROUND ENVELOPE (Guides GrabCut around the fine contours)
    # Head & ears outer boundary
    cv2.ellipse(mask, (500, 185), (130, 175), 0, 0, 360, cv2.GC_PR_FGD, 20)

    # Run GrabCut with 8 iterations for smooth convergence
    print("Running GrabCut segmentation...")
    bgdModel = np.zeros((1, 65), np.float64)
    fgdModel = np.zeros((1, 65), np.float64)
    cv2.grabCut(crop, mask, None, bgdModel, fgdModel, 8, cv2.GC_INIT_WITH_MASK)

    # Extract binary matte
    alpha_bin = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)

    # Clean small holes inside the black t-shirt
    kernel_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    alpha_filled = cv2.morphologyEx(alpha_bin, cv2.MORPH_CLOSE, kernel_close)

    # Remove any small stray disconnected specks in the background
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(alpha_filled)
    alpha_clean = np.zeros_like(alpha_filled)
    # Find the main body component (largest area)
    largest_label = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    alpha_clean[labels == largest_label] = 255

    # Sub-pixel smooth edge (smooth anti-aliasing without eroding boundaries)
    alpha_float = alpha_clean.astype(np.float32) / 255.0
    alpha_smooth = cv2.GaussianBlur(alpha_float, (5, 5), 1.2)

    # Save test composite on neutral studio gray
    gray_bg = np.full((ch, cw, 3), 45, dtype=np.uint8)
    test_comp = (crop * alpha_smooth[:, :, None] + gray_bg * (1.0 - alpha_smooth[:, :, None])).astype(np.uint8)
    cv2.imwrite("media/filmora_exports/test_yahya_perfect_on_gray.jpg", test_comp)

    # Save RGBA cutout
    b, g, r = cv2.split(crop)
    alpha_u8 = (np.clip(alpha_smooth, 0.0, 1.0) * 255).astype(np.uint8)
    rgba = cv2.merge([b, g, r, alpha_u8])
    out_cutout = "media/filmora_exports/dr_yahya_162857_fullbody_clean.png"
    cv2.imwrite(out_cutout, rgba)

    print(f"Pristine cutout saved to: {out_cutout} ({cw}x{ch})")
    print(f"Test composite saved to: media/filmora_exports/test_yahya_perfect_on_gray.jpg")

if __name__ == "__main__":
    generate_perfect_cutout()
