"""
Clean-Slate Multi-Agent Creative Agency (`studio/creative_agency/`)
=================================================================
Divides thumbnail production across 7 specialized micro-agents:
1. CreativeDirectorAgent : 100% Autonomous 3-stage narrative art direction & studio retouch directives.
2. FrameHarvesterAgent   : Video frame harvesting, quality filtering & rembg portrait extraction.
3. PortraitStylizerAgent : Frequency-separation HDR polish, eye catchlights & 3D chiaroscuro relighting.
4. ScenePainterAgent     : Full-bleed Left-52% drama / Right-45% #050D0A plate acquisition & QC.
5. OpticalCompositorAgent: Left/right atmospheric bloom bridge & optical host blend.
6. ArabicTypographerAgent: Optically-justified Z3 Arabic hook lockups (Playwright HTML5/CSS) + crest.
7. AgencyArtCriticAgent  : Multimodal vision comparison + 168x94 mobile downscale squint test.
"""

from __future__ import annotations

import importlib
from typing import Any

_EXPORT_MAP = {
    "ArabicTypographerAgent": ("studio.creative_agency.arabic_typographer", "ArabicTypographerAgent"),
    "AgencyArtCriticAgent": ("studio.creative_agency.art_critic", "AgencyArtCriticAgent"),
    "CreativeDirectorAgent": ("studio.creative_agency.creative_director", "CreativeDirectorAgent"),
    "FrameHarvesterAgent": ("studio.creative_agency.frame_harvester", "FrameHarvesterAgent"),
    "OpticalCompositorAgent": ("studio.creative_agency.optical_compositor", "OpticalCompositorAgent"),
    "PortraitStylizerAgent": ("studio.creative_agency.portrait_stylizer", "PortraitStylizerAgent"),
    "ScenePainterAgent": ("studio.creative_agency.scene_painter", "ScenePainterAgent"),
}

__all__ = [
    "CreativeDirectorAgent",
    "FrameHarvesterAgent",
    "PortraitStylizerAgent",
    "ScenePainterAgent",
    "OpticalCompositorAgent",
    "ArabicTypographerAgent",
    "AgencyArtCriticAgent",
]


def __getattr__(name: str) -> Any:
    if name in _EXPORT_MAP:
        mod_name, attr_name = _EXPORT_MAP[name]
        module = importlib.import_module(mod_name)
        val = getattr(module, attr_name)
        globals()[name] = val
        return val
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
