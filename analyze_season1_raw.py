"""Analyze raw frame stats from Season 1 E5 - Uber - Power.MOV."""

import cv2
import numpy as np
from studio.post_production.chroma_keyer import despill_natural, extract_alpha_matte
from studio.post_production.el_daheeh_pipeline import align_episode_frame

def analyze_raw():
    cap = cv2.VideoCapture("media/raw_footage/E5 - Uber - Power.MOV")
    cap.set(cv2.CAP_PROP_POS_MSEC, 30000.0)
    ret, fr = cap.read()
    cap.release()

    fr_aligned = align_episode_frame(fr, 5)
    desp = despill_natural(fr_aligned)
    alpha = extract_alpha_matte(fr_aligned)

    # Face region in E5 raw aligned
    face_raw = desp[250:450, 850:1080]
    # Filter skin
    b, g, r = face_raw[:, :, 0], face_raw[:, :, 1], face_raw[:, :, 2]
    skin = (r > g + 10) & (g > b) & (r > 90)

    print("Season 1 Raw Despilled Face Skin (BGR):")
    print("  Mean:", np.mean(face_raw[skin], axis=0))
    print("  Median:", np.median(face_raw[skin], axis=0))
    print("  p20:", np.percentile(face_raw[skin], 20, axis=0))
    print("  p50:", np.percentile(face_raw[skin], 50, axis=0))
    print("  p85:", np.percentile(face_raw[skin], 85, axis=0))

if __name__ == "__main__":
    analyze_raw()

