"""Render sample El-Daheeh benchmark frame from Season 1 raw footage."""

import cv2
import numpy as np
from pathlib import Path

from studio.post_production.el_daheeh_pipeline import (
    ElDaheehPostProductionPipeline,
    ElDaheehPipelineConfig,
)

def render_sample():
    raw_path = Path("media/raw_footage/E5 - Uber - Power.MOV")
    bg_path = Path("media/backgrounds/room_corner_3_zoom10.jpg")
    artifact_dir = Path(r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a")
    artifact_out = artifact_dir / "el_daheeh_benchmark_master_frame.jpg"
    media_out = Path("media/filmora_exports/el_daheeh_master_sample.jpg")

    cap = cv2.VideoCapture(str(raw_path))
    cap.set(cv2.CAP_PROP_POS_MSEC, 30000.0)  # 30.0 seconds
    ret, raw_fr = cap.read()
    cap.release()

    if not ret or raw_fr is None:
        raise RuntimeError("Failed to read frame from raw video.")

    bg = cv2.imread(str(bg_path))
    if bg is None:
        raise RuntimeError("Failed to read background plate.")

    pipeline = ElDaheehPostProductionPipeline()
    comp = pipeline.process_frame(raw_fr, bg, episode_num=5)

    media_out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(media_out), comp)
    cv2.imwrite(str(artifact_out), comp)
    print(f"Successfully rendered El-Daheeh benchmark frame to {media_out} and {artifact_out}")

if __name__ == "__main__":
    render_sample()

