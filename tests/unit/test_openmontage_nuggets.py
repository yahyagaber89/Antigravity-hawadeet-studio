"""Unit tests for the 3 Golden Nuggets assimilated from OpenMontage:
1. Automated B-Roll Ingestion & Ken Burns Motion (BRollEngine)
2. Word-Level Kinetic Captions for 9:16 Shorts (KineticCaptionsEngine)
3. Audio-Reactive Frequency Spectrum Visualizers (AudioVisualizerEngine)
"""

import os
from pathlib import Path
import numpy as np
import pytest

from agents.post_production import PostProductionAgent
from studio.post_production.broll_engine import BRollEngine, BRollClip
from studio.motion.kinetic_captions import KineticCaptionsEngine
from studio.motion.audio_visualizer import AudioVisualizerEngine, load_audio_pcm


def test_broll_keyword_extraction():
    """Verify B-Roll engine identifies financial and narrative visual entities."""
    engine = BRollEngine()
    script_text = "في عام 1997 كانت شركة أبل على حافة الإفلاس وكانت هناك تحقيقات من هيئة الأوراق المالية SEC في وول ستريت."
    keywords = engine._extract_keywords_from_text(script_text)

    assert "Apple Inc Corporate" in keywords
    assert "Wall Street Stock Exchange" in keywords
    assert "SEC Legal Investigation" in keywords


def test_broll_cutaway_schedule_planning():
    """Verify B-roll schedule generates timed cutaways for video editing."""
    engine = BRollEngine()
    blocks = [
        {"block_id": 1, "duration_seconds": 12.0, "teleprompter_text_arabic": "شركة أبل واستثمار البنوك في أسهم وول ستريت"},
        {"block_id": 2, "duration_seconds": 15.0, "teleprompter_text_arabic": "مجلس إدارة أوبر وتحقيقات هيئة الأوراق المالية"},
    ]
    clips = engine.plan_broll_cutaway_schedule(blocks, total_video_duration=30.0)

    assert len(clips) >= 2
    assert isinstance(clips[0], BRollClip)
    assert clips[0].start_time_sec >= 1.0
    assert clips[0].duration_sec <= 5.0


def test_broll_ken_burns_motion(tmp_path: Path):
    """Verify Ken Burns pan/zoom video generation from static image."""
    engine = BRollEngine()
    test_img = tmp_path / "test_archival.jpg"
    out_video = tmp_path / "ken_burns.mp4"

    # Create dummy image
    img_data = np.zeros((720, 1280, 3), dtype=np.uint8)
    img_data[:] = [50, 100, 150]
    import cv2
    cv2.imwrite(str(test_img), img_data)

    res = engine.apply_ken_burns_motion(
        image_path=test_img,
        output_video_path=out_video,
        duration_sec=1.0,
        fps=10,
        target_resolution=(640, 360),
    )

    assert res.exists()
    assert res.stat().st_size > 0


def test_kinetic_captions_chunking():
    """Verify script text correctly groups into bite-sized 3-5 word chunks."""
    engine = KineticCaptionsEngine()
    text = "قرار الـ 45 مليار لإنقاذ شركة أبل قبل إعلان الإفلاس الرسمي"
    chunks = engine.parse_transcript_into_chunks(text, words_per_chunk=4, total_duration=8.0)

    assert len(chunks) >= 2
    # Check timestamps are increasing and non-overlapping
    assert chunks[0][0].start_sec == 0.0
    assert chunks[0][-1].end_sec <= chunks[1][0].start_sec + 0.1


def test_kinetic_captions_frame_rendering():
    """Verify 9:16 vertical short RGBA caption frame rendering."""
    engine = KineticCaptionsEngine()
    text = "قرار الـ 45 مليار لإنقاذ شركة أبل"
    chunks = engine.parse_transcript_into_chunks(text, words_per_chunk=4, total_duration=4.0)

    frame = engine.render_caption_frame(chunks, current_time_sec=1.0, width=1080, height=1920)
    assert frame.shape == (1920, 1080, 4)
    assert frame.dtype == np.uint8

    # Ensure non-empty alpha where caption pill is drawn
    assert np.any(frame[:, :, 3] > 0)


def test_audio_visualizer_spectrum_computation():
    """Verify frequency magnitude analysis generates correct number of bins."""
    engine = AudioVisualizerEngine(num_bars=32)
    # 1-second sine wave
    sr = 22050
    t = np.linspace(0, 1.0, sr)
    samples = np.sin(2 * np.pi * 440 * t).astype(np.float32)

    mags = engine.compute_spectrum_frame(samples, time_sec=0.5, sample_rate=sr)
    assert len(mags) == 32
    assert np.all(mags >= 0.0)


def test_audio_visualizer_frame_rendering():
    """Verify transparent RGBA waveform frame rendering."""
    engine = AudioVisualizerEngine(num_bars=24)
    sr = 22050
    t = np.linspace(0, 1.0, sr)
    samples = (np.sin(2 * np.pi * 300 * t) * 0.8).astype(np.float32)

    frame = engine.render_waveform_frame(samples, current_time_sec=0.5, width=1280, height=200, sample_rate=sr)
    assert frame.shape == (200, 1280, 4)
    assert frame.dtype == np.uint8
    # Must have non-zero alpha pixels for spectrum bars
    assert np.any(frame[:, :, 3] > 0)


def test_post_production_agent_nugget_integration():
    """Verify PostProductionAgent exposes all 3 golden nugget workflows."""
    agent = PostProductionAgent()
    assert hasattr(agent, "plan_broll_cutaways")
    assert hasattr(agent, "render_ken_burns_broll")
    assert hasattr(agent, "render_kinetic_captions")
    assert hasattr(agent, "render_audio_waveform")

    blocks = [{"block_id": 1, "duration_seconds": 10.0, "teleprompter_text_arabic": "شركة أبل والبورصة"}]
    clips = agent.plan_broll_cutaways(blocks, total_video_duration=20.0)
    assert len(clips) >= 1

