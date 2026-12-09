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

from studio.creative_agency.arabic_typographer import ArabicTypographerAgent
from studio.creative_agency.art_critic import AgencyArtCriticAgent
from studio.creative_agency.creative_director import CreativeDirectorAgent
from studio.creative_agency.frame_harvester import FrameHarvesterAgent
from studio.creative_agency.optical_compositor import OpticalCompositorAgent
from studio.creative_agency.portrait_stylizer import PortraitStylizerAgent
from studio.creative_agency.scene_painter import ScenePainterAgent

__all__ = [
    "CreativeDirectorAgent",
    "FrameHarvesterAgent",
    "PortraitStylizerAgent",
    "ScenePainterAgent",
    "OpticalCompositorAgent",
    "ArabicTypographerAgent",
    "AgencyArtCriticAgent",
]
