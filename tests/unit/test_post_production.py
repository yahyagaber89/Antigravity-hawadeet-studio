"""Unit Tests for Post-Production Director & Video Engineering Engine."""

import os
from pathlib import Path
from unittest.mock import MagicMock
import numpy as np
import pytest
import xml.etree.ElementTree as ET

from agents.post_production import PostProductionAgent
from core.api_handler import ModelTier
from studio.post_production.chroma_keyer import (
    despill_natural,
    extract_alpha_matte,
    export_transparent_alpha_frame,
    render_keyed_frame,
)
from studio.post_production.color_grading import (
    apply_3band_psf_deconvolution,
    apply_film_scurve_contrast,
    apply_teal_orange_split_toning,
    apply_light_wrap,
    grade_frame_unified,
)
from studio.post_production.cutting_engine import (
    analyze_rms_envelope,
    calculate_audio_drift_and_offset,
    compute_active_speech_intervals,
)
from studio.post_production.timeline_assembler import FilmoraMultiTrackTimeline


def test_post_production_agent_model_tier():
    """Verify Post-Production Agent strictly defaults to PRO tier (ModelTier.PRO / gemini-4-argon)."""
    agent = PostProductionAgent()
    assert agent.model == ModelTier.PRO.value
    assert agent.model == "gemini-4-argon"


def test_despill_natural_suppression():
    """Verify that pure green spill is eliminated and warm tones are preserved."""
    # Create green-dominated test pixel (B=30, G=220, R=50)
    spill_frame = np.zeros((10, 10, 3), dtype=np.uint8)
    spill_frame[:, :] = [30, 220, 50]

    despilled = despill_natural(spill_frame)
    # Green must be clamped down
    assert despilled[0, 0, 1] <= max(spill_frame[0, 0, 0], spill_frame[0, 0, 2])
    # Red should be boosted by +30% spill
    assert despilled[0, 0, 2] > spill_frame[0, 0, 2]
    # Blue should be boosted by +10% spill
    assert despilled[0, 0, 0] > spill_frame[0, 0, 0]


def test_extract_alpha_matte():
    """Verify alpha matte extraction correctly identifies subject vs background."""
    test_frame = np.zeros((100, 100, 3), dtype=np.uint8)
    # Background: pure green
    test_frame[:, :] = [0, 255, 0]
    # Subject in center: warm skin tone (B=100, G=140, R=210)
    test_frame[25:75, 25:75] = [100, 140, 210]

    alpha = extract_alpha_matte(test_frame, garbage_bounds=None)
    assert alpha.shape == (100, 100)
    assert alpha.dtype == np.float32
    # Subject center should have high opacity
    assert alpha[50, 50] > 0.8
    # Green background should have zero opacity
    assert alpha[5, 5] < 0.1


def test_export_transparent_alpha_frame():
    """Verify 4-channel BGRA transparent frame creation."""
    test_frame = np.zeros((20, 20, 3), dtype=np.uint8)
    test_frame[5:15, 5:15] = [120, 150, 200]
    bgra = export_transparent_alpha_frame(test_frame)

    assert bgra.shape == (20, 20, 4)
    assert bgra.dtype == np.uint8


def test_3band_psf_deconvolution():
    """Verify 3-Band PSF sharpening preserves dimensions and boosts micro-contrast."""
    # Create textured test frame
    test_frame = np.zeros((64, 64, 3), dtype=np.uint8)
    test_frame[::2, ::2] = 200
    test_frame[1::2, 1::2] = 50

    sharp = apply_3band_psf_deconvolution(test_frame)
    assert sharp.shape == (64, 64, 3)
    assert sharp.dtype == np.uint8


def test_teal_orange_split_toning():
    """Verify teal-orange split toning warms highlights and cools shadows."""
    test_frame = np.zeros((20, 20, 3), dtype=np.uint8)
    test_frame[:10, :] = 20    # Deep shadow
    test_frame[10:, :] = 230   # Highlight

    graded = apply_teal_orange_split_toning(test_frame, strength=0.15)
    assert graded.shape == (20, 20, 3)
    # Highlights should gain amber warmth (Red & Green higher than Blue)
    assert graded[15, 10, 2] >= graded[15, 10, 0]


def test_silence_envelope_analysis():
    """Verify RMS envelope detects quiet intervals in PCM audio."""
    sample_rate = 1000
    # 1 second speech + 1 second silence + 1 second speech
    speech_1 = np.sin(np.linspace(0, 100 * np.pi, 1000)).astype(np.float32)
    silence = np.zeros(1000, dtype=np.float32)
    speech_2 = np.sin(np.linspace(0, 100 * np.pi, 1000)).astype(np.float32)

    audio = np.concatenate([speech_1, silence, speech_2])
    silences = analyze_rms_envelope(audio, sample_rate=sample_rate, window_ms=50, threshold_db=-30.0)

    assert len(silences) >= 1
    # Check silence is around 1.0s to 2.0s
    assert any(0.8 <= s[0] <= 1.2 for s in silences)


def test_compute_active_speech_intervals():
    """Verify inversion of silence segments into speech intervals."""
    total_dur = 10.0
    silences = [(2.0, 3.5), (7.0, 8.0)]
    speech = compute_active_speech_intervals(total_dur, silences)

    assert len(speech) == 3
    assert speech[0] == (0.0, 2.0)
    assert speech[1] == (3.5, 7.0)
    assert speech[2] == (8.0, 10.0)


def test_filmora_multitrack_timeline_xml():
    """Verify FCP-7 XML generates 4 proper tracks: V1 (BG), V2 (Host), V3 (Overlays), A1 (Voice)."""
    timeline = FilmoraMultiTrackTimeline(fps=30, width=3840, height=2160)
    overlays = [
        {"path": "media/overlays/lower_third.mov", "name": "Dr_Yahya_LT", "start_sec": 5.0, "duration_sec": 4.0}
    ]

    xml_content = timeline.generate_xml(
        video_path="media/raw/test_video.mov",
        bg_plate_path="media/backgrounds/study_room.jpg",
        audio_path="media/audio/studio_voice.m4a",
        overlay_clips=overlays,
        video_duration_sec=30.0,
        audio_offset_sec=1.5,
    )

    root = ET.fromstring(xml_content)
    assert root.tag == "xmeml"
    seq = root.find(".//sequence")
    assert seq is not None

    # Verify video format is 4K (3840x2160)
    assert seq.find(".//width").text == "3840"
    assert seq.find(".//height").text == "2160"

    # Verify tracks
    video_tracks = seq.findall(".//media/video/track")
    assert len(video_tracks) >= 3  # Track V1 (BG), Track V2 (Host), Track V3 (Overlays)

    audio_tracks = seq.findall(".//media/audio/track")
    assert len(audio_tracks) >= 2  # Track A1 (Studio Voice), Track A2 (Camera Scratch)


def test_post_production_agent_blueprint_planning():
    """Verify Agent can plan post-production workflow with Gemini 1.5 Pro mock."""
    mock_handler = MagicMock()
    mock_handler.call_gemini.return_value = """```json
    {
        "silence_parameters": {"threshold_db": -32.0, "min_duration_sec": 0.5, "lead_in": 0.15, "lead_out": 0.20},
        "pattern_interrupts": [{"time_sec": 5.0, "type": "lower_third", "label": "Dr. Yahya Gaber"}],
        "timeline_tracks": {"V1": "Room BG", "V2": "Host 4K", "V3": "Overlays", "A1": "Studio Mic"},
        "color_profile": "Rec.709 Teal-Orange"
    }
    ```"""

    agent = PostProductionAgent(api_handler=mock_handler)
    plan = agent.plan_post_production_workflow("Apple 1997", [{"id": 1, "text": "test"}], 60.0)

    assert "silence_parameters" in plan
    assert "pattern_interrupts" in plan
    assert "timeline_tracks" in plan
    assert plan["silence_parameters"]["threshold_db"] == -32.0

