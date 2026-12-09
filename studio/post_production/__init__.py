"""Post-Production Suite for Hawadeet Business.

Cinema-grade video engineering, green screen chroma keying, 3-band optical PSF deconvolution,
color science, silence cutting, multi-track Filmora FCP-7 XML timeline generation,
and automated archival B-Roll ingestion.
"""

from __future__ import annotations

import importlib
from typing import Any

_EXPORT_MAP = {
    "despill_natural": ("studio.post_production.chroma_keyer", "despill_natural"),
    "extract_alpha_matte": ("studio.post_production.chroma_keyer", "extract_alpha_matte"),
    "render_keyed_frame": ("studio.post_production.chroma_keyer", "render_keyed_frame"),
    "export_transparent_alpha_frame": ("studio.post_production.chroma_keyer", "export_transparent_alpha_frame"),
    "apply_3band_psf_deconvolution": ("studio.post_production.color_grading", "apply_3band_psf_deconvolution"),
    "apply_teal_orange_split_toning": ("studio.post_production.color_grading", "apply_teal_orange_split_toning"),
    "apply_film_scurve_contrast": ("studio.post_production.color_grading", "apply_film_scurve_contrast"),
    "apply_light_wrap": ("studio.post_production.color_grading", "apply_light_wrap"),
    "grade_frame_unified": ("studio.post_production.color_grading", "grade_frame_unified"),
    "detect_silence_segments": ("studio.post_production.cutting_engine", "detect_silence_segments"),
    "compute_active_speech_intervals": ("studio.post_production.cutting_engine", "compute_active_speech_intervals"),
    "calculate_audio_drift_and_offset": ("studio.post_production.cutting_engine", "calculate_audio_drift_and_offset"),
    "FilmoraMultiTrackTimeline": ("studio.post_production.timeline_assembler", "FilmoraMultiTrackTimeline"),
    "render_master_composite_video": ("studio.post_production.timeline_assembler", "render_master_composite_video"),
    "BRollEngine": ("studio.post_production.broll_engine", "BRollEngine"),
    "BRollClip": ("studio.post_production.broll_engine", "BRollClip"),
    "ElDaheehPostProductionPipeline": ("studio.post_production.el_daheeh_pipeline", "ElDaheehPostProductionPipeline"),
    "ElDaheehPipelineConfig": ("studio.post_production.el_daheeh_pipeline", "ElDaheehPipelineConfig"),
    "align_episode_frame": ("studio.post_production.el_daheeh_pipeline", "align_episode_frame"),
    "build_calibrated_sensor_lut": ("studio.post_production.el_daheeh_pipeline", "build_calibrated_sensor_lut"),
}

__all__ = list(_EXPORT_MAP.keys())


def __getattr__(name: str) -> Any:
    if name in _EXPORT_MAP:
        mod_name, attr_name = _EXPORT_MAP[name]
        module = importlib.import_module(mod_name)
        val = getattr(module, attr_name)
        globals()[name] = val
        return val
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
