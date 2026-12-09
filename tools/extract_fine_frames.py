"""Extract fine sub-second frames around top candidate timestamps to select the ultimate eye-contact frame."""

from pathlib import Path
import cv2

def extract_fine_candidates():
    video_path = "media/raw_footage/E5 - Uber - Power.MOV"
    out_dir = Path("media/raw_footage/fine_candidates")
    out_dir.mkdir(parents=True, exist_ok=True)
    
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)

    # Key intervals to sample at 0.25s intervals:
    # 31.5s to 33.5s
    # 49.5s to 51.5s
    # 74.0s to 76.5s
    # 89.0s to 91.5s
    timestamps = []
    for base in [32.0, 50.0, 75.0, 90.0]:
        for offset in [-0.6, -0.3, 0.0, 0.3, 0.6]:
            timestamps.append(base + offset)

    extracted = []
    for ts in timestamps:
        frame_idx = int(ts * fps)
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if ret and frame is not None:
            name = f"frame_{ts:.2f}s.jpg"
            p = out_dir / name
            cv2.imwrite(str(p), frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
            extracted.append((ts, p, frame))
            
    cap.release()
    print(f"Extracted {len(extracted)} fine frames.")

    # Montage
    cols = 5
    rows = (len(extracted) + cols - 1) // cols
    tw, th = 380, 214
    montage = np.zeros((rows * th, cols * tw, 3), dtype=np.uint8)
    for i, (ts, _, f) in enumerate(extracted):
        r = i // cols
        c = i % cols
        small = cv2.resize(f, (tw, th), interpolation=cv2.INTER_AREA)
        cv2.putText(small, f"{ts:.2f}s", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        montage[r*th:(r+1)*th, c*tw:(c+1)*tw] = small
        
    art_path = Path(r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\fine_candidates_montage.jpg")
    cv2.imwrite(str(art_path), montage, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(f"Saved fine montage to {art_path}")

if __name__ == "__main__":
    import numpy as np
    extract_fine_candidates()

