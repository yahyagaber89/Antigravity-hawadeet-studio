"""Pristine Matting for Dr. Yahya (Screenshot 2026-11-10 162857.png) using exact polygonal geometric constraints.
"""

import cv2
import numpy as np

def run_precision_cutout():
    raw_path = "media/Yahya Photos/Screenshot 2026-11-10 162857.png"
    img = cv2.imread(raw_path)
    
    # Full crop: x: 440..1440 (1000px wide), y: 180..1064 (884px high)
    crop = img[180:1064, 440:1440].copy()
    ch, cw = crop.shape[:2]

    # Initialize GrabCut mask
    mask = np.full((ch, cw), cv2.GC_PR_BGD, dtype=np.uint8)

    # -------------------------------------------------------------
    # 1. DEFINITIVE BACKGROUND (cv2.GC_BGD)
    # -------------------------------------------------------------
    # Top banner & cyan LED
    mask[:40, :] = cv2.GC_BGD
    mask[:70, :350] = cv2.GC_BGD
    mask[:70, 620:] = cv2.GC_BGD

    # Left frame & posters
    mask[:500, :100] = cv2.GC_BGD

    # Far left edge (desk post, cable loop)
    mask[:, :55] = cv2.GC_BGD
    mask[:560, :95] = cv2.GC_BGD
    mask[560:640, :65] = cv2.GC_BGD
    mask[640:, :60] = cv2.GC_BGD

    # Dartboard on left (viewer's left)
    mask[70:370, 100:345] = cv2.GC_BGD

    # Wood panel above right trapezius (between neck and right shoulder)
    pts_bg_right_trap = np.array([
        [45, 500],
        [140, 500],
        [350, 445],
        [350, 370],
        [45, 370]
    ], dtype=np.int32)
    cv2.fillPoly(mask, [pts_bg_right_trap], cv2.GC_BGD)

    # Mic boom, warm lamp, and wood panel above left trapezius (viewer's right)
    pts_bg_left_trap = np.array([
        [610, 445],
        [775, 520],
        [830, 520],
        [830, 150],
        [610, 150]
    ], dtype=np.int32)
    cv2.fillPoly(mask, [pts_bg_left_trap], cv2.GC_BGD)

    # Collar wood wedge behind neck on right
    pts_collar_wood = np.array([
        [575, 410],
        [615, 460],
        [640, 460],
        [640, 410]
    ], dtype=np.int32)
    cv2.fillPoly(mask, [pts_collar_wood], cv2.GC_BGD)

    # Orange wood corner behind left ear
    mask[298:332, 600:625] = cv2.GC_BGD

    # Bookshelves and figurines on right side
    # Above shoulder line (y < 550, x > 810)
    mask[:550, 810:] = cv2.GC_BGD
    # Along sleeve outer edge (x > 855, y: 640..884)
    mask[640:, 855:] = cv2.GC_BGD
    # Upper sleeve outer edge (x > 840, y: 550..640)
    mask[550:640, 840:] = cv2.GC_BGD

    # -------------------------------------------------------------
    # 2. DEFINITIVE FOREGROUND (cv2.GC_FGD)
    # -------------------------------------------------------------
    # A. Head core
    cv2.ellipse(mask, (485, 195), (80, 125), 0, 0, 360, cv2.GC_FGD, -1)
    # Neck core
    cv2.rectangle(mask, (430, 320), (550, 440), cv2.GC_FGD, -1)

    # B. Torso core (chest, stomach, base)
    cv2.rectangle(mask, (370, 450), (650, ch - 5), cv2.GC_FGD, -1)

    # C. Full Right Shoulder & Arm
    pts_fg_right_arm = np.array([
        [70, ch - 5],
        [65, 680],
        [110, 570],
        [180, 520],
        [360, 460],
        [360, ch - 5]
    ], dtype=np.int32)
    cv2.fillPoly(mask, [pts_fg_right_arm], cv2.GC_FGD)

    # D. Full Left Shoulder & Arm
    pts_fg_left_arm = np.array([
        [630, 460],
        [760, 530],
        [820, 600],
        [845, ch - 5],
        [650, ch - 5]
    ], dtype=np.int32)
    cv2.fillPoly(mask, [pts_fg_left_arm], cv2.GC_FGD)

    # E. Right Hand & Pointing Finger
    # Finger core: x: 335..365, y: 525..620
    cv2.rectangle(mask, (335, 525), (365, 620), cv2.GC_FGD, -1)
    # Palm core: x: 300..385, y: 620..740
    cv2.rectangle(mask, (300, 620), (385, 740), cv2.GC_FGD, -1)

    # -------------------------------------------------------------
    # 3. PROBABLE FOREGROUND ENVELOPE (cv2.GC_PR_FGD)
    # -------------------------------------------------------------
    # Around head & ears
    cv2.ellipse(mask, (485, 195), (120, 165), 0, 0, 360, cv2.GC_PR_FGD, 18)
    # Around finger
    cv2.rectangle(mask, (320, 510), (380, 640), cv2.GC_PR_FGD, -1)

    # Run GrabCut
    print("Running GrabCut with 8 iterations...")
    bgdModel = np.zeros((1, 65), np.float64)
    fgdModel = np.zeros((1, 65), np.float64)
    cv2.grabCut(crop, mask, None, bgdModel, fgdModel, 8, cv2.GC_INIT_WITH_MASK)

    # Create binary matte
    alpha_bin = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)

    # Morphological close to ensure solid torso fill
    kernel_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    alpha_filled = cv2.morphologyEx(alpha_bin, cv2.MORPH_CLOSE, kernel_close)

    # Keep only the single largest connected component (Dr. Yahya's body)
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(alpha_filled)
    alpha_clean = np.zeros_like(alpha_filled)
    largest_label = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    alpha_clean[labels == largest_label] = 255

    # Edge anti-aliasing
    alpha_float = alpha_clean.astype(np.float32) / 255.0
    alpha_smooth = cv2.GaussianBlur(alpha_float, (5, 5), 1.0)

    # Composite on neutral studio dark gray background for inspection
    gray_bg = np.full((ch, cw, 3), 40, dtype=np.uint8)
    comp = (crop * alpha_smooth[:, :, None] + gray_bg * (1.0 - alpha_smooth[:, :, None])).astype(np.uint8)
    cv2.imwrite("media/filmora_exports/test_yahya_precision_gray3.jpg", comp)

    # Save clean RGBA
    b, g, r = cv2.split(crop)
    alpha_u8 = (np.clip(alpha_smooth, 0.0, 1.0) * 255).astype(np.uint8)
    rgba = cv2.merge([b, g, r, alpha_u8])
    out_path = "media/filmora_exports/dr_yahya_162857_fullbody_clean.png"
    cv2.imwrite(out_path, rgba)
    print(f"Pristine fullbody clean cutout saved to {out_path}!")

if __name__ == "__main__":
    run_precision_cutout()
