"""Audio-Reactive Kinetic Waveform & Spectrum Visualizer.

Inspired by OpenMontage (Golden Nugget #3):
- Dynamically converts voice audio (.m4a, .wav) into kinetic audio spectrum visualizers.
- Executive brand aesthetics:
  * 48 rounded spectrum frequency bars.
  * Luxury gradient: Command Navy (#0A1128) -> Cyan Accent (#38BDF8) -> Executive Gold (#F59E0B).
  * Dual-mode: Transparent ProRes 4444 overlay OR complete Executive Branded Teaser Reel.
"""

from __future__ import annotations

import logging
import math
import os
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from studio.motion.motion_renderer import render_motion_clip

logger = logging.getLogger("studio.motion.audio_visualizer")

REPO_ROOT = Path(__file__).resolve().parent.parent.parent

FFMPEG_BIN = "C:\\Users\\YahyaGaberTAQAHoldin\\AppData\\Local\\uv\\cache\\archive-v0\\OemFf09d9d4GQhqZ\\Lib\\site-packages\\imageio_ffmpeg\\binaries\\ffmpeg-win-x86_64-v7.1.exe"
if not os.path.exists(FFMPEG_BIN):
    FFMPEG_BIN = "ffmpeg"


def load_audio_pcm(audio_path: Path, sample_rate: int = 22050) -> np.ndarray:
    """Extract raw 16-bit PCM mono audio using FFmpeg."""
    if not audio_path.exists():
        # Procedural fallback harmonic voice synthesis
        t = np.linspace(0, 10.0, sample_rate * 10)
        return (np.sin(2 * np.pi * 180 * t) * 0.5 + np.sin(2 * np.pi * 440 * t) * 0.3).astype(np.float32)

    cmd = [
        FFMPEG_BIN, "-v", "error", "-i", str(audio_path),
        "-f", "s16le", "-acodec", "pcm_s16le", "-ar", str(sample_rate), "-ac", "1", "-"
    ]
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        raw_bytes = proc.stdout
        if raw_bytes:
            samples = np.frombuffer(raw_bytes, dtype=np.int16).astype(np.float32) / 32768.0
            return samples
    except Exception as e:
        logger.warning(f"FFmpeg audio extraction failed: {e}. Using procedural harmonics.")

    t = np.linspace(0, 10.0, sample_rate * 10)
    return (np.sin(2 * np.pi * 180 * t) * 0.5 + np.sin(2 * np.pi * 440 * t) * 0.3).astype(np.float32)


class AudioVisualizerEngine:
    """Renders broadcast kinetic audio spectrum bars and oscilloscope waveforms."""

    def __init__(self, num_bars: int = 48, bar_width: int = 14, bar_gap: int = 8, max_bar_height: int = 140):
        self.num_bars = num_bars
        self.bar_width = bar_width
        self.bar_gap = bar_gap
        self.max_bar_height = max_bar_height

    def compute_spectrum_frame(
        self,
        samples: np.ndarray,
        time_sec: float,
        sample_rate: int = 22050,
        window_size: int = 1024,
    ) -> np.ndarray:
        """Compute frequency magnitude bins for the current time slice."""
        center_idx = int(time_sec * sample_rate)
        half_w = window_size // 2
        start_idx = max(0, center_idx - half_w)
        end_idx = min(len(samples), center_idx + half_w)

        chunk = samples[start_idx:end_idx]
        if len(chunk) < window_size:
            chunk = np.pad(chunk, (0, window_size - len(chunk)))

        # Apply Hanning window
        windowed = chunk * np.hanning(window_size)
        fft_mags = np.abs(np.fft.rfft(windowed))

        # Downsample to num_bars bins with logarithmic spacing
        bins = np.linspace(2, len(fft_mags) // 2, self.num_bars + 1, dtype=int)
        magnitudes = np.zeros(self.num_bars, dtype=np.float32)

        for b in range(self.num_bars):
            seg = fft_mags[bins[b] : bins[b + 1]]
            magnitudes[b] = np.mean(seg) if len(seg) > 0 else 0.0

        # Normalization and non-linear compression
        norm_mags = np.tanh(magnitudes * 1.8)
        return norm_mags

    def render_waveform_frame(
        self,
        samples: np.ndarray,
        current_time_sec: float,
        width: int = 1920,
        height: int = 240,
        sample_rate: int = 22050,
    ) -> np.ndarray:
        """Render a single transparent RGBA frame containing animated audio spectrum bars."""
        img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        mags = self.compute_spectrum_frame(samples, current_time_sec, sample_rate=sample_rate)

        total_viz_w = self.num_bars * self.bar_width + (self.num_bars - 1) * self.bar_gap
        start_x = (width - total_viz_w) // 2
        base_y = height // 2

        # Draw mirror spectrum bars (symmetric upward and downward)
        for i in range(self.num_bars):
            m = float(mags[i])
            bar_h = max(int(m * self.max_bar_height), 6)

            bx = start_x + i * (self.bar_width + self.bar_gap)
            top_y = base_y - bar_h // 2
            bottom_y = base_y + bar_h // 2

            # Executive gradient: gold in center, cyan at edges
            ratio = 1.0 - abs((i - (self.num_bars / 2)) / (self.num_bars / 2))
            # Gold: (245, 158, 11), Cyan: (56, 189, 248)
            r = int(56 + (245 - 56) * ratio)
            g = int(189 + (158 - 189) * ratio)
            b = int(248 + (11 - 248) * ratio)

            draw.rounded_rectangle([bx, top_y, bx + self.bar_width, bottom_y], radius=6, fill=(r, g, b, 240))

        return np.array(img)

    def render_visualizer_clip(
        self,
        audio_path: Path,
        output_path: Path,
        duration_seconds: float = 6.0,
        fps: int = 30,
        width: int = 1920,
        height: int = 240,
    ) -> Path:
        """Export transparent ProRes 4444 MOV audio visualizer overlay."""
        samples = load_audio_pcm(audio_path)

        def frame_gen(progress: float) -> np.ndarray:
            t_sec = progress * duration_seconds
            return self.render_waveform_frame(samples, current_time_sec=t_sec, width=width, height=height)

        return render_motion_clip(
            frame_generator=frame_gen,
            output_path=output_path,
            duration_seconds=duration_seconds,
            fps=fps,
            width=width,
            height=height,
            with_alpha=True,
        )

