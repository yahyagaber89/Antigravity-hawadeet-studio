"""Motion Graphics Video Rendering Pipeline.

Compiles dynamic Python motion graphic frames into broadcast-ready video formats:
- Apple ProRes 4444 (MOV with full alpha transparency).
- WebM VP9 (transparency for web/streaming).
- H.264 / MP4 (composited with solid background).

Supports both external FFmpeg binaries and in-process PyAV (`av`) encoding on Cloud Linux VMs.
"""

from __future__ import annotations

import logging
import os
import subprocess
from pathlib import Path
from typing import Any, Callable

try:
    import numpy as np
except ImportError:
    np = None  # type: ignore[assignment]

from core.cloud_env import find_ffmpeg_executable

logger = logging.getLogger("studio.motion.motion_renderer")
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
FFMPEG = find_ffmpeg_executable(require_broadcast_codecs=True) or "ffmpeg"


def _render_with_pyav(
    frame_generator: Callable[[float], Any],
    output_path: Path,
    total_frames: int,
    motion_duration: float,
    fps: int,
    width: int,
    height: bool | int,
    with_alpha: bool,
) -> Path:
    """In-process broadcast ProRes 4444 / H.264 fallback encoder using PyAV (`av`)."""
    import av
    from PIL import Image

    codec_name = "prores_ks" if with_alpha else "libx264"
    pix_fmt = "yuva444p10le" if with_alpha else "yuv420p"
    container = av.open(str(output_path), mode="w")
    try:
        stream = container.add_stream(codec_name, rate=fps)
        stream.width = int(width)
        stream.height = int(height)
        stream.pix_fmt = pix_fmt
        if with_alpha:
            stream.options = {"profile": "4"}
        else:
            stream.options = {"crf": "14", "preset": "fast"}

        for frame_idx in range(total_frames):
            current_time = frame_idx / float(fps)
            progress = min(1.0, current_time / motion_duration) if motion_duration > 0 else 1.0
            frame_rgba = frame_generator(progress)
            if isinstance(frame_rgba, Image.Image):
                pil_im = frame_rgba.convert("RGBA" if with_alpha else "RGB")
                av_frame = av.VideoFrame.from_image(pil_im)
            else:
                av_frame = av.VideoFrame.from_ndarray(frame_rgba, format="rgba")
            for packet in stream.encode(av_frame):
                container.mux(packet)
        for packet in stream.encode():
            container.mux(packet)
    finally:
        container.close()
    return output_path


def render_motion_clip(
    frame_generator: Callable[[float], Any],
    output_path: Path,
    duration_seconds: float = 4.0,
    fps: int = 30,
    width: int = 1920,
    height: int = 1080,
    with_alpha: bool = True,
) -> Path:
    """Render a sequence of motion graphic frames to a video file using FFmpeg or PyAV.

    If with_alpha=True, renders Apple ProRes 4444 (.mov) with transparent alpha channel.
    Otherwise renders standard high-bitrate H.264 (.mp4).
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    total_frames = max(1, int(duration_seconds * fps))
    motion_duration = min(duration_seconds, 2.5)

    ffmpeg_exe = find_ffmpeg_executable(require_broadcast_codecs=True)
    if ffmpeg_exe is None:
        return _render_with_pyav(
            frame_generator=frame_generator,
            output_path=output_path,
            total_frames=total_frames,
            motion_duration=motion_duration,
            fps=fps,
            width=width,
            height=height,
            with_alpha=with_alpha,
        )

    tmp_out = str(output_path).replace(".mov", ".tmp.mov").replace(".mp4", ".tmp.mp4")
    if with_alpha:
        cmd_out = [
            ffmpeg_exe, "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{width}x{height}", "-r", str(fps),
            "-i", "-", "-c:v", "prores_ks", "-profile:v", "4", "-pix_fmt", "yuva444p10le",
            tmp_out,
        ]
    else:
        cmd_out = [
            ffmpeg_exe, "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{width}x{height}", "-r", str(fps),
            "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", tmp_out,
        ]

    p_out = subprocess.Popen(cmd_out, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    assert p_out.stdin is not None
    for frame_idx in range(total_frames):
        current_time = frame_idx / float(fps)
        progress = min(1.0, current_time / motion_duration) if motion_duration > 0 else 1.0
        frame_rgba = frame_generator(progress)
        p_out.stdin.write(frame_rgba.tobytes())

    p_out.stdin.close()
    p_out.wait()

    if os.path.exists(tmp_out):
        os.replace(tmp_out, str(output_path))
        logger.info("Rendered motion graphic (%d frames) to %s", total_frames, output_path)

    return output_path
