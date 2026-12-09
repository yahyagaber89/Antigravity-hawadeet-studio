"""Find the exact circular seal in Cover photo.png."""

from pathlib import Path
from PIL import Image
import numpy as np
import cv2

def locate_seal():
    p = Path("media/branding/Cover photo.png")
    im = Image.open(p).convert("RGB")
    arr = np.array(im)
    h, w, _ = arr.shape
    print(f"Cover image shape: {w}x{h}")

    # Convert to grayscale and find bright circular region near center
    gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    
    # Save a thumbnail of the whole cover to see coordinates
    small = cv2.resize(arr, (960, int(960 * h / w)))
    cv2.imwrite("media/branding/cover_preview_grid.jpg", cv2.cvtColor(small, cv2.COLOR_RGB2BGR))

    # The circle in Cover photo.png is very bright (ivory white).
    # Let's threshold high values in center third
    center_roi = gray[:, int(w*0.3):int(w*0.7)]
    bright_mask = (center_roi > 220).astype(np.uint8)
    contours, _ = cv2.findContours(bright_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    for c in contours:
        area = cv2.contourArea(c)
        if area > 100000: # large contour
            x, y, bw, bh = cv2.boundingRect(c)
            real_x = x + int(w * 0.3)
            print(f"Found seal bounding box: x={real_x}, y={y}, w={bw}, h={bh}, aspect={bw/bh:.2f}")
            # Crop it
            crop = im.crop((real_x, y, real_x + bw, y + bh))
            crop.save("media/branding/extracted_seal_circle.png")
            print("Saved extracted_seal_circle.png")
            break

if __name__ == "__main__":
    locate_seal()

