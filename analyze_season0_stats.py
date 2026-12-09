"""Analyze color statistics of Season 0 Episode 5 Gold Standard."""

import cv2
import numpy as np

def analyze():
    s0 = cv2.imread(r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\season0_sample_ep5.jpg")
    # Face skin ROI around [250:450, 850:1080]
    face = s0[260:420, 880:1040]
    shirt = s0[650:850, 800:1100]
    bg_dark = s0[100:300, 100:300]

    print("Season 0 Gold Standard Face Skin (BGR):")
    print("  Mean:", np.mean(face, axis=(0, 1)))
    print("  Median:", np.median(face, axis=(0, 1)))
    print("  p20:", np.percentile(face, 20, axis=(0, 1)))
    print("  p50:", np.percentile(face, 50, axis=(0, 1)))
    print("  p85:", np.percentile(face, 85, axis=(0, 1)))

    print("\nSeason 0 Shirt (BGR):")
    print("  Median:", np.median(shirt, axis=(0, 1)))

    print("\nSeason 0 Background Dark ROI (BGR):")
    print("  Median:", np.median(bg_dark, axis=(0, 1)))

if __name__ == "__main__":
    analyze()

