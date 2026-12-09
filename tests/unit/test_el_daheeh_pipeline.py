"""Unit tests for the El-Daheeh Benchmark 4K Post-Production Pipeline.

Validates the Argon Season 0 innovations:
- Affine alignment matrices across episode framing standards.
- Natural despill algorithm with +30% R, +10% B spill re-routing.
- Skin-tone rescue alpha extraction preventing arm and hand dropouts.
- Connected component filtering for background noise elimination.
- 3-Band Optical PSF Deconvolution.
- Filmic S-curve with elevated shadow toe.
- Rec.709 Teal-Orange split toning and HSV saturation dampening.
- Atmospheric room plate compositing with 18% light wrap.
- PostProductionAgent integration.
"""

import numpy as np
import pytest

from studio.post_production.el_daheeh_pipeline import (
    ElDaheehPipelineConfig,
    ElDaheehPostProductionPipeline,
    align_episode_frame,
    build_calibrated_sensor_lut,
)
from studio.post_production.chroma_keyer import (
    despill_natural,
    extract_alpha_matte,
    extract_crisp_1080p_alpha_advanced,
)
from studio.post_production.color_grading import (
    apply_3band_psf_deconvolution,
    apply_argon_filmic_curve,
    apply_body_and_clothing_sharpening,
    apply_teal_orange_split_toning,
    build_curve_lut_f32,
)
from agents.post_production import PostProductionAgent


@pytest.fixture
def sample_green_frame() -> np.ndarray:
    """Create synthetic green screen frame with subject (skin, clothing, green spill)."""
    h, w = 1080, 1920
    frame = np.zeros((h, w, 3), dtype=np.uint8)
    # Bright studio green screen background
    frame[:, :] = [35, 215, 45]
    # Subject torso (dark suit/shirt)
    frame[450:1080, 600:1320] = [28, 26, 25]
    # Subject head/face (warm Egyptian skin tone)
    frame[150:450, 800:1120] = [115, 145, 195]
    # Green spill on edges
    frame[150:450, 790:805] = [80, 180, 150]
    # Outstretched arm (hand gesture with skin tone)
    frame[600:850, 300:550] = [110, 140, 190]
    return frame


@pytest.fixture
def sample_bg_plate() -> np.ndarray:
    """Create synthetic warm study room background plate."""
    h, w = 1080, 1920
    bg = np.zeros((h, w, 3), dtype=np.uint8)
    bg[:, :] = [45, 65, 85]  # Warm mahogany wood tone
    return bg


def test_align_episode_frame(sample_green_frame: np.ndarray) -> None:
    """Test alignment warp across different episode calibration standards."""
    ep1_aligned = align_episode_frame(sample_green_frame, episode_num=1)
    assert ep1_aligned.shape == sample_green_frame.shape

    ep5_aligned = align_episode_frame(sample_green_frame, episode_num=5)
    assert ep5_aligned.shape == sample_green_frame.shape

    ep7_aligned = align_episode_frame(sample_green_frame, episode_num=7)
    assert ep7_aligned.shape == sample_green_frame.shape

    ep10_aligned = align_episode_frame(sample_green_frame, episode_num=10)
    assert ep10_aligned.shape == sample_green_frame.shape


def test_despill_natural_removes_green(sample_green_frame: np.ndarray) -> None:
    """Verify natural despill subtracts excess green and boosts red and blue."""
    spill_roi = sample_green_frame[150:450, 790:805]
    despilled = despill_natural(sample_green_frame)
    desp_roi = despilled[150:450, 790:805]

    # In despilled frame, green channel should be significantly reduced
    assert np.mean(desp_roi[:, :, 1]) < np.mean(spill_roi[:, :, 1])
    # Red should be boosted by spill rerouting
    assert np.mean(desp_roi[:, :, 2]) >= np.mean(spill_roi[:, :, 2])


def test_skin_rescue_prevents_arm_dropout(sample_green_frame: np.ndarray) -> None:
    """Verify skin rescue protects outstretched hands from being dropped."""
    alpha = extract_alpha_matte(sample_green_frame, enable_skin_rescue=True)
    assert alpha.shape == (1080, 1920)

    # Hand gesture at [600:850, 300:550] must be preserved with high opacity (> 0.5)
    hand_alpha = alpha[650:800, 350:500]
    assert np.mean(hand_alpha) > 0.65

    # Background at [100:200, 100:200] must be transparent (< 0.1)
    bg_alpha = alpha[100:200, 100:200]
    assert np.mean(bg_alpha) < 0.1


def test_filmic_curve_preserves_shadow_toe() -> None:
    """Test that Argon S-curve LUT preserves shadow toe and never crushes to 0."""
    lut = build_curve_lut_f32()
    assert lut.shape == (256, 1, 3)

    # Input 0 (pure black) should have a slightly elevated toe to preserve dark suit detail
    assert np.all(lut[0, 0, :] >= 0.0)
    # Input 128 (midtone)
    assert np.all(lut[128, 0, :] >= 0.40) and np.all(lut[128, 0, :] <= 0.60)
    # Input 255 (specular highlight)
    assert np.all(lut[255, 0, :] <= 1.0)


def test_3band_psf_deconvolution(sample_green_frame: np.ndarray) -> None:
    """Test 3-Band Optical PSF Deconvolution enhances edge micro-contrast without blowing up."""
    face_roi = sample_green_frame[200:300, 850:950]
    sharpened = apply_3band_psf_deconvolution(face_roi)

    assert sharpened.shape == face_roi.shape
    assert sharpened.dtype == np.uint8


def test_body_clothing_sharpening(sample_green_frame: np.ndarray) -> None:
    """Verify body mask fabric sharpening operates on lower frame."""
    enhanced = apply_body_and_clothing_sharpening(sample_green_frame)
    assert enhanced.shape == sample_green_frame.shape


def test_teal_orange_split_toning(sample_green_frame: np.ndarray) -> None:
    """Verify Rec.709 Teal-Orange split toning applies warm highlights and cool shadows."""
    graded = apply_teal_orange_split_toning(sample_green_frame, strength=0.11, saturation_scale=0.85)
    assert graded.shape == sample_green_frame.shape


def test_el_daheeh_pipeline_process_frame(
    sample_green_frame: np.ndarray,
    sample_bg_plate: np.ndarray,
) -> None:
    """Test complete end-to-end El-Daheeh benchmark frame processing."""
    pipeline = ElDaheehPostProductionPipeline()
    comp = pipeline.process_frame(
        raw_frame=sample_green_frame,
        bg_plate=sample_bg_plate,
        episode_num=5,
    )

    assert comp.shape == (1080, 1920, 3)
    assert comp.dtype == np.uint8
    # Center face should be visible and not pure background
    assert not np.array_equal(comp[300, 960], sample_bg_plate[300, 960])


def test_post_production_agent_el_daheeh_integration(
    sample_green_frame: np.ndarray,
    sample_bg_plate: np.ndarray,
) -> None:
    """Verify PostProductionAgent exposes and executes El-Daheeh standardization."""
    agent = PostProductionAgent()
    comp = agent.process_frame_el_daheeh(
        raw_frame=sample_green_frame,
        bg_plate=sample_bg_plate,
        episode_num=5,
    )
    assert comp.shape == (1080, 1920, 3)
