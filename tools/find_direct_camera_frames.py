"""Scan video and extract candidate frames where Dr. Yahya is looking directly at the camera."""

import os
from pathlib import Path
import cv2
import numpy as np

def scan_for_direct_looks():
    video_path = "media/raw_footage/E5 - Uber - Power.MOV"
    out_dir = Path("media/raw_footage/direct_camera_candidates")
    out_dir.mkdir(parents=True, exist_ok=True)
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error opening {video_path}")
        return
        
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration_sec = total_frames / fps
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f"Video Info: {w}x{h} @ {fps:.2f}fps, {duration_sec:.1f}s ({total_frames} frames)")

    # Sample candidate timestamps across the video (e.g. every 5 seconds for the first 300s, where intro hooks are delivered)
    # The intro hook (first 60 seconds) usually has the most intense eye contact and expressive delivery!
    sample_timestamps = [
        3.0, 5.0, 7.5, 10.0, 12.5, 15.0, 18.0, 22.0, 25.0, 28.0, 32.0, 35.0, 40.0, 45.0, 50.0, 55.0, 60.0,
        75.0, 90.0, 105.0, 120.0, 140.0, 160.0, 180.0, 210.0, 240.0, 270.0, 300.0
    ]

    extracted = []
    for ts in sample_timestamps:
        frame_idx = int(ts * fps)
        if frame_idx >= total_frames:
            break
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if not ret or frame is None:
            continue
        
        # Save individual candidate
        out_name = f"cand_t{int(ts):03d}s.jpg"
        out_path = out_dir / out_name
        # Save at 1920x1080 or full resolution
        cv2.imwrite(str(out_path), frame, [cv2.IMWRITE_JPEG_QUALITY, 92])
        extracted.append((ts, out_path, frame))

    cap.release()
    print(f"Extracted {len(extracted)} candidate frames into {out_dir}")

    # Build a contact sheet / montage (e.g. 4 columns x 7 rows) of thumbnails to inspect quickly
    thumb_w, thumb_h = 320, 180
    cols = 4
    rows = (len(extracted) + cols - 1) // cols
    montage = np.zeros((rows * thumb_h, cols * thumb_w, 3), dtype=np.uint8)

    for i, (ts, _, f) in enumerate(extracted):
        r = i // cols
        c = i % cols
        small = cv2.resize(f, (thumb_w, thumb_h), interpolation=cv2.INTER_AREA)
        # Put timestamp label
        cv2.putText(small, f"{ts:.1f}s", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        montage[r*thumb_h:(r+1)*thumb_h, c*thumb_w:(c+1)*thumb_w] = small

    montage_path = Path(r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\candidate_camera_montage.jpg")
    cv2.imwrite(str(montage_path), montage, [cv2.IMWRITE_JPEG_QUALITY, 90])
    print(f"Saved contact sheet montage to {montage_path}")

if __name__ == "__main__":
    scan_for_direct_looks()

