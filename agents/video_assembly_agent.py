"""Video Assembly Agent for Hawadeet Business vertical Shorts and timeline assembly.

Exposes ``VideoAssemblyAgent`` (inheriting ``PostProductionAgent``) with
sentence-boundary silence snapping (``snap_short_boundaries_to_silence``) and
vertical 9:16 Short rendering (``render_vertical_shorts_from_episode``).
"""

from __future__ import annotations

from agents.post_production import PostProductionAgent


class VideoAssemblyAgent(PostProductionAgent):
    """Master video assembly agent with sentence/silence-boundary trim guards."""

    pass
