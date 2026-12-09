"""Analyze all benchmark intro video files provided by Dr. Yahya."""

import os
from pathlib import Path
import cv2
import numpy as np

def analyze_benchmarks():
    benchmark_dir = Path("media/benchmarks")
    out_dir = Path(r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\benchmarks_analysis")
    out_dir.mkdir(parents=True, exist_ok=True)

    videos = list(benchmark_dir.glob("*.mp4"))
    print(f"Found {len(videos)} benchmark video files.")

    results = []

    for v in videos:
        cap = cv2.VideoCapture(str(v))
        if not cap.isOpened():
            print(f"Failed to open {v.name}")
            continue

        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        dur_sec = frame_count / fps if fps > 0 else 0
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        print(f"\n--- {v.name} ---")
        print(f"Resolution: {w}x{h}, FPS: {fps:.2f}, Frames: {frame_count}, Duration: {dur_sec:.2f}s")

        # Extract 6 evenly spaced keyframes across the intro
        keyframe_indices = [int(frame_count * p) for p in [0.05, 0.20, 0.40, 0.60, 0.80, 0.95]]
        frames = []
        for idx in keyframe_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, min(idx, frame_count - 1))
            ret, frame = cap.read()
            if ret and frame is not None:
                frames.append(frame)

        cap.release()

        # Build contact sheet for this benchmark (2 rows x 3 cols)
        if len(frames) == 6:
            tw, th = 480, 270
            montage = np.zeros((th * 2, tw * 3, 3), dtype=np.uint8)
            for i, f in enumerate(frames):
                r = i // 3
                c = i % 3
                small = cv2.resize(f, (tw, th), interpolation=cv2.INTER_AREA)
                # Add timestamp label
                t_label = f"t={keyframe_indices[i]/fps:.2f}s"
                cv2.putText(small, t_label, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                montage[r*th:(r+1)*th, c*tw:(c+1)*tw] = small
            
            # Add header
            header = np.zeros((60, tw * 3, 3), dtype=np.uint8)
            cv2.putText(header, f"{v.stem} (Duration: {dur_sec:.2f}s | {w}x{h})", (30, 42), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
            final_montage = np.vstack([header, montage])

            out_montage_path = out_dir / f"{v.stem}_analysis.jpg"
            cv2.imwrite(str(out_montage_path), final_montage, [cv2.IMWRITE_JPEG_QUALITY, 92])
            print(f"Saved analysis montage to {out_montage_path}")

        results.append({
            "name": v.name,
            "stem": v.stem,
            "duration": dur_sec,
            "w": w,
            "h": h,
            "fps": fps
        })

    # Build master summary contact sheet (1 thumbnail per benchmark)
    cols = 3
    rows = (len(results) + cols - 1) // cols
    mw, mh = 640, 360
    master_comp = np.zeros((rows * mh + 70, cols * mw, 3), dtype=np.uint8)
    cv2.putText(master_comp, "BENCHMARK INTROS PORTFOLIO FROM DR. YAHYA", (40, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (212, 175, 55), 2)

    for i, res in enumerate(results):
        r = i // cols
        c = i % cols
        v_path = benchmark_dir / res["name"]
        cap = cv2.VideoCapture(str(v_path))
        # grab middle frame
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(cap.get(cv2.CAP_PROP_FRAME_COUNT) * 0.65))
        ret, frame = cap.read()
        cap.release()
        if ret and frame is not None:
            thumb = cv2.resize(frame, (mw, mh), interpolation=cv2.INTER_AREA)
            # overlay label
            cv2.rectangle(thumb, (0, mh - 60), (mw, mh), (0, 0, 0), -1)
            cv2.putText(thumb, f"{res['stem']} ({res['duration']:.1f}s)", (20, mh - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
            y0 = 70 + r * mh
            master_comp[y0:y0+mh, c*mw:(c+1)*mw] = thumb

    master_path = out_dir / "master_benchmarks_overview.jpg"
    cv2.imwrite(str(master_path), master_comp, [cv2.IMWRITE_JPEG_QUALITY, 94])
    print(f"\nSaved master overview to {master_path}")

if __name__ == "__main__":
    analyze_benchmarks()

