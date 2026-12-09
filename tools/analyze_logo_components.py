"""Analyze the transparent logo components (Calligraphy vs BUSINESS vs Arrow)."""

from pathlib import Path
from PIL import Image
import numpy as np
import cv2

def analyze_components():
    p = Path("media/branding/Final Logo - No background.png")
    im = Image.open(p).convert("RGBA")
    arr = np.array(im)
    alpha = arr[:, :, 3]
    h, w = alpha.shape

    # Find total bounding box
    pts = cv2.findNonZero(alpha)
    x, y, bw, bh = cv2.boundingRect(pts)
    print(f"Total Logo Bounding Box: x={x}, y={y}, w={bw}, h={bh} inside {w}x{h}")

    # Inspect horizontal profile to find split between "حواديت" and "BUSINESS"
    row_counts = np.sum(alpha > 30, axis=1)
    # Print rows around middle
    mid = y + bh // 2
    print(f"Midpoint around y={mid}")

    # Let's save a crop of the logo cropped tightly to its bounds
    tight_logo = im.crop((x, y, x + bw, y + bh))
    out_tight = Path("media/branding/logo_tight_crop.png")
    tight_logo.save(out_tight)
    print(f"Saved tight crop: {tight_logo.size} to {out_tight}")

if __name__ == "__main__":
    analyze_components()

