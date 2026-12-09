"""Pure Organic Segmentation for Dr. Yahya Gaber from raw screenshot (162857).

Key principles:
1. ZERO artificial polygons or rectangular cuts on body, shoulders, or arms.
2. Background seeds placed ONLY in true ambient background (dartboard, posters, bookcases, lamp).
3. Foreground seeds placed DEEP inside body core (head center, chest center, finger center).
4. All arm and shoulder boundaries left 100% UNCONSTRAINED for GrabCut's Graph Cut to find
   the organic, natural edge along the true image gradients.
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

    # 1. Definitive Background (True ambient background areas well clear of Yahya's body)
    # Ceiling & cyan LED
    mask[:60, :] = cv2.GC_BGD
    # Far left posters & frame
    mask[:520, :180] = cv2.GC_BGD
    # Dartboard (in crop coords: x: 220..335, y: 80..350)
    # Note: Yahya's right ear/cheek starts at x ~ 380, so x <= 340 has 40px safe buffer
    mask[80:350, 180:340] = cv2.GC_BGD

    # Far right bookcase & wall above shoulder
    # Mic boom & Edison lamp (x: 640..cw, y: 120..480)
    # Yahya's left ear is at x ~ 610, so x >= 640 is safe
    mask[120:480, 640:] = cv2.GC_BGD
    # Bookshelves on right (x: 880..cw, y: 480..ch)
    mask[480:, 890:] = cv2.GC_BGD
    # Desk corner on extreme left
    mask[550:, :35] = cv2.GC_BGD

    # 2. Definitive Foreground (Anchors placed well inside Yahya's core)
    # Head core:
    cv2.circle(mask, (500, 200), 75, cv2.GC_FGD, -1)
    # Neck core:
    cv2.rectangle(mask, (460, 310), (550, 420), cv2.GC_FGD, -1)
    # Chest/torso core:
    cv2.rectangle(mask, (380, 480), (640, ch - 10), cv2.GC_FGD, -1)
    # Right arm core (inside black sleeve):
    cv2.line(mask, (150, 600), (90, ch - 10), cv2.GC_FGD, thickness=40)
    # Left arm core (inside black sleeve):
    cv2.line(mask, (740, 580), (820, ch - 10), cv2.GC_FGD, thickness=40)
    # Pointing finger core:
    cv2.line(mask, (350, 535), (350, 610), cv2.GC_FGD, thickness=12)
    # Hand palm core:
    cv2.circle(mask, (340, 670), 30, cv2.GC_FGD, -1)

    # Notice: NO BACKGROUND MASKS PLACED ON HIS SHOULDERS, ARMS, SLEEVES, OR FINGER!
    # The entire boundary is free to settle along the true image edges!

    print("Running GrabCut with 8 iterations...")
    bgdModel = np.zeros((1, 65), np.float64)
    fgdModel = np.zeros((1, 65), np.float64)
    cv2.grabCut(crop, mask, None, bgdModel, fgdModel, 8, cv2.GC_INIT_WITH_MASK)

    # Extract binary mask
    alpha_bin = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)

    # Keep only the largest connected component
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(alpha_bin)
    largest_label = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    alpha_clean = np.zeros_like(alpha_bin)
    alpha_clean[labels == largest_label] = 255

    # Fill internal holes (e.g. inside glasses or t-shirt)
    kernel_fill = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    alpha_filled = cv2.morphologyEx(alpha_clean, cv2.MORPH_CLOSE, kernel_fill)

    # Save visualization of alpha
    cv2.imwrite("media/filmora_exports/test_organic_alpha.png", alpha_filled)

    # Composite on gray background
    alpha_f = alpha_filled.astype(np.float32) / 255.0
    gray_bg = np.full((ch, cw, 3), 45, dtype=np.uint8)
    comp = (crop * alpha_f[:, :, None] + gray_bg * (1.0 - alpha_f[:, :, None])).astype(np.uint8)
    cv2.imwrite("media/filmora_exports/test_organic_comp.jpg", comp)
    print("Done! Saved test_organic_alpha.png and test_organic_comp.jpg")

if __name__ == "__main__":
    run()
