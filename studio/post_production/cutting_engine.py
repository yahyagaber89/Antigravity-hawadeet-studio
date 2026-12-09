"""Algorithmic Video Cutting, Silence Trimming, and Pacing Engine.

Inspired by open-source industry tools (Auto-Editor, Jumpcutter):
- RMS Decibel Energy Envelope Analysis.
- Sub-second silence threshold detection (e.g., -32 dB).
- Padded speech preservation (lead-in & lead-out margins to prevent consonant clipping).
- Teleprompter-aligned speech segment boundary calculation.
"""

from __future__ import annotations

import logging
import os
import re
import subprocess
from pathlib import Path
from typing import List, Optional, Tuple
import numpy as np

logger = logging.getLogger("studio.post_production.cutting_engine")

FFMPEG_BIN = "C:\\Users\\YahyaGaberTAQAHoldin\\AppData\\Local\\uv\\cache\\archive-v0\\OemFf09d9d4GQhqZ\\Lib\\site-packages\\imageio_ffmpeg\\binaries\\ffmpeg-win-x86_64-v7.1.exe"
if not os.path.exists(FFMPEG_BIN):
    FFMPEG_BIN = "ffmpeg"


def detect_silence_segments(
    audio_path: str,
    min_silence_duration: float = 0.5,
    silence_threshold_db: float = -32.0,
    lead_in: float = 0.15,
    lead_out: float = 0.20,
) -> List[Tuple[float, float]]:
    """Detect intervals of silence in an audio/video file using FFmpeg silencedetect.
    
    Args:
        audio_path: Path to audio or video file.
        min_silence_duration: Minimum seconds of silence to qualify as a cut candidate.
        silence_threshold_db: Decibel threshold below which audio is classified as silence.
        lead_in: Safety margin in seconds before speech starts (keeps consonant attack).
        lead_out: Safety margin in seconds after speech ends (preserves natural vocal breath).
        
    Returns:
        List of (start_sec, end_sec) tuples marking silence intervals suitable for trimming.
    """
    if not os.path.exists(audio_path):
        logger.warning(f"Audio file not found: {audio_path}")
        return []

    cmd = [
        FFMPEG_BIN,
        "-i", audio_path,
        "-af", f"silencedetect=noise={silence_threshold_db}dB:d={min_silence_duration}",
        "-f", "null", "-",
    ]

    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False)
        output = proc.stderr
    except Exception as e:
        logger.error(f"FFmpeg silencedetect execution failed: {e}")
        return []

    silence_starts: List[float] = []
    silence_ends: List[float] = []

    for line in output.splitlines():
        if "silence_start:" in line:
            m = re.search(r"silence_start:\s*([\d\.]+)", line)
            if m:
                silence_starts.append(float(m.group(1)))
        elif "silence_end:" in line:
            m = re.search(r"silence_end:\s*([\d\.]+)", line)
            if m:
                silence_ends.append(float(m.group(1)))

    raw_intervals: List[Tuple[float, float]] = []
    for s, e in zip(silence_starts, silence_ends):
        # Apply safety padding: don't cut immediately on speech boundary
        padded_start = s + lead_out
        padded_end = e - lead_in
        if padded_end > padded_start:
            raw_intervals.append((round(padded_start, 3), round(padded_end, 3)))

    return raw_intervals


def compute_active_speech_intervals(
    total_duration: float,
    silence_segments: List[Tuple[float, float]],
) -> List[Tuple[float, float]]:
    """Convert silence segments into contiguous speech/action intervals.
    
    Args:
        total_duration: Total video/audio duration in seconds.
        silence_segments: List of (silence_start, silence_end).
        
    Returns:
        List of (speech_start, speech_end) segments to keep in the final cut.
    """
    if not silence_segments:
        return [(0.0, total_duration)]

    speech_intervals: List[Tuple[float, float]] = []
    current_time = 0.0

    for s_start, s_end in sorted(silence_segments, key=lambda x: x[0]):
        if s_start > current_time:
            speech_intervals.append((round(current_time, 3), round(s_start, 3)))
        current_time = max(current_time, s_end)

    if current_time < total_duration:
        speech_intervals.append((round(current_time, 3), round(total_duration, 3)))

    return speech_intervals


def calculate_audio_drift_and_offset(video_duration: float, audio_duration: float) -> float:
    """Calculate the sync offset between external recording and camera take."""
    if video_duration > audio_duration:
        # Camera was rolling before external recorder started
        return round(video_duration - audio_duration, 4)
    return 0.0


def analyze_rms_envelope(
    samples: np.ndarray,
    sample_rate: int = 44100,
    window_ms: int = 50,
    threshold_db: float = -32.0,
) -> List[Tuple[float, float]]:
    """Pure-Python RMS envelope analysis for raw PCM audio arrays."""
    if samples is None or len(samples) == 0:
        return []

    samples = samples.astype(np.float32)
    max_val = np.max(np.abs(samples))
    if max_val > 0:
        samples = samples / max_val

    window_size = int((window_ms / 1000.0) * sample_rate)
    num_windows = len(samples) // window_size
    silence_runs: List[Tuple[float, float]] = []

    in_silence = False
    run_start = 0.0

    for w in range(num_windows):
        chunk = samples[w * window_size : (w + 1) * window_size]
        rms = np.sqrt(np.mean(chunk**2) + 1e-12)
        db = 20.0 * np.log10(rms)

        time_sec = (w * window_size) / sample_rate

        if db < threshold_db:
            if not in_silence:
                in_silence = True
                run_start = time_sec
        else:
            if in_silence:
                in_silence = False
                silence_runs.append((round(run_start, 3), round(time_sec, 3)))

    if in_silence:
        total_time = len(samples) / sample_rate
        silence_runs.append((round(run_start, 3), round(total_time, 3)))

    return silence_runs

