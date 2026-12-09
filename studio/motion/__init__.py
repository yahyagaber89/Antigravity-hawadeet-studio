"""Hawadeet Business Motion Graphics Suite.

Provides cinema-grade programmatic animation, kinetic typography,
2.5D forensic document camera sweeps, financial infographics,
word-level kinetic captions, and audio-reactive spectrum visualizers.
"""

from __future__ import annotations

import importlib
from typing import Any

from studio.motion.easing import (
    ease_in_cubic,
    ease_in_out_cubic,
    ease_in_out_quad,
    ease_in_quad,
    ease_out_back,
    ease_out_bounce,
    ease_out_cubic,
    ease_out_expo,
    ease_out_quad,
    interpolate,
    linear,
)

_EXPORT_MAP = {
    "render_lower_third_frame": ("studio.motion.lower_thirds", "render_lower_third_frame"),
    "render_forensic_document_frame": ("studio.motion.document_animator", "render_forensic_document_frame"),
    "render_stock_plunge_frame": ("studio.motion.chart_animator", "render_stock_plunge_frame"),
    "render_motion_clip": ("studio.motion.motion_renderer", "render_motion_clip"),
    "KineticCaptionsEngine": ("studio.motion.kinetic_captions", "KineticCaptionsEngine"),
    "AudioVisualizerEngine": ("studio.motion.audio_visualizer", "AudioVisualizerEngine"),
}

__all__ = [
    "linear",
    "ease_in_quad",
    "ease_out_quad",
    "ease_in_out_quad",
    "ease_in_cubic",
    "ease_out_cubic",
    "ease_in_out_cubic",
    "ease_out_expo",
    "ease_out_back",
    "ease_out_bounce",
    "interpolate",
    "render_lower_third_frame",
    "render_forensic_document_frame",
    "render_stock_plunge_frame",
    "render_motion_clip",
    "KineticCaptionsEngine",
    "AudioVisualizerEngine",
]


def __getattr__(name: str) -> Any:
    if name in _EXPORT_MAP:
        mod_name, attr_name = _EXPORT_MAP[name]
        module = importlib.import_module(mod_name)
        val = getattr(module, attr_name)
        globals()[name] = val
        return val
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
