"""Post-Production Suite for Hawadeet Business.

Cinema-grade video engineering, green screen chroma keying, 3-band optical PSF deconvolution,
color science, silence cutting, multi-track Filmora FCP-7 XML timeline generation,
and automated archival B-Roll ingestion.
"""

from studio.post_production.chroma_keyer import (
    despill_natural,
    extract_alpha_matte,
    render_keyed_frame,
    export_transparent_alpha_frame,
)
from studio.post_production.color_grading import (
    apply_3band_psf_deconvolution,
    apply_teal_orange_split_toning,
    apply_film_scurve_contrast,
    apply_light_wrap,
    grade_frame_unified,
)
from studio.post_production.cutting_engine import (
    detect_silence_segments,
    compute_active_speech_intervals,
    calculate_audio_drift_and_offset,
)
from studio.post_production.timeline_assembler import (
    FilmoraMultiTrackTimeline,
    render_master_composite_video,
)
from studio.post_production.broll_engine import (
    BRollEngine,
    BRollClip,
)
from studio.post_production.el_daheeh_pipeline import (
    ElDaheehPostProductionPipeline,
    ElDaheehPipelineConfig,
    align_episode_frame,
    build_calibrated_sensor_lut,
)

__all__ = [
    "despill_natural",
    "extract_alpha_matte",
    "render_keyed_frame",
    "export_transparent_alpha_frame",
    "apply_3band_psf_deconvolution",
    "apply_teal_orange_split_toning",
    "apply_film_scurve_contrast",
    "apply_light_wrap",
    "grade_frame_unified",
    "detect_silence_segments",
    "compute_active_speech_intervals",
    "calculate_audio_drift_and_offset",
    "FilmoraMultiTrackTimeline",
    "render_master_composite_video",
    "BRollEngine",
    "BRollClip",
    "ElDaheehPostProductionPipeline",
    "ElDaheehPipelineConfig",
    "align_episode_frame",
    "build_calibrated_sensor_lut",
]
