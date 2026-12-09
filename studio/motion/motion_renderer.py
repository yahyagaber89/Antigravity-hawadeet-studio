"""Motion Graphics Video Rendering Pipeline.

Compiles dynamic Python motion graphic frames into broadcast-ready video formats:
- Apple ProRes 4444 (MOV with full alpha transparency).
- WebM VP9 (transparency for web/streaming).
- H.264 / MP4 (composited with solid background).
"""

from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path
from typing import Callable, Optional
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent

FFMPEG = "C:\\Users\\YahyaGaberTAQAHoldin\\AppData\\Local\\uv\\cache\\archive-v0\\OemFf09d9d4GQhqZ\\Lib\\site-packages\\imageio_ffmpeg\\binaries\\ffmpeg-win-x86_64-v7.1.exe"
if not os.path.exists(FFMPEG):
    FFMPEG = "ffmpeg"


def render_motion_clip(
    frame_generator: Callable[[float], np.ndarray],
    output_path: Path,
    duration_seconds: float = 4.0,
    fps: int = 30,
    width: int = 1920,
    height: int = 1080,
    with_alpha: bool = True,
) -> Path:
    """Render a sequence of motion graphic frames to a video file using FFmpeg.
    
    If with_alpha=True, renders Apple ProRes 4444 (.mov) with transparent alpha channel.
    Otherwise renders standard high-bitrate H.264 (.mp4).
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    total_frames = int(duration_seconds * fps)
    tmp_out = str(output_path).replace(".mov", ".tmp.mov").replace(".mp4", ".tmp.mp4")

    if with_alpha:
        # Apple ProRes 4444 with alpha channel (yuva444p10le)
        cmd_out = [
            FFMPEG, "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{width}x{height}", "-r", str(fps),
            "-i", "-", "-c:v", "prores_ks", "-profile:v", "4", "-pix_fmt", "yuva444p10le",
            tmp_out
        ]
    else:
        # Standard H.264 MP4
        cmd_out = [
            FFMPEG, "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{width}x{height}", "-r", str(fps),
            "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", tmp_out
        ]

    p_out = subprocess.Popen(cmd_out, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    t0 = time.time()
    for frame_idx in range(total_frames):
        # Progress 0.0 to 1.0 during active motion (hold at 1.0 for the remaining time)
        motion_duration = min(duration_seconds, 2.5)
        current_time = frame_idx / float(fps)
        progress = min(1.0, current_time / motion_duration)

        frame_rgba = frame_generator(progress)
        p_out.stdin.write(frame_rgba.tobytes())

    p_out.stdin.close()
    p_out.wait()

    if os.path.exists(tmp_out):
        os.replace(tmp_out, str(output_path))
        print(f"Rendered motion graphic ({total_frames} frames) to {output_path}")

    return output_path

