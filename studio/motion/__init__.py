"""Hawadeet Business Motion Graphics Suite.

Provides cinema-grade programmatic animation, kinetic typography,
2.5D forensic document camera sweeps, financial infographics,
word-level kinetic captions, and audio-reactive spectrum visualizers.
"""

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
from studio.motion.lower_thirds import render_lower_third_frame
from studio.motion.document_animator import render_forensic_document_frame
from studio.motion.chart_animator import render_stock_plunge_frame
from studio.motion.motion_renderer import render_motion_clip
from studio.motion.kinetic_captions import KineticCaptionsEngine
from studio.motion.audio_visualizer import AudioVisualizerEngine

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
