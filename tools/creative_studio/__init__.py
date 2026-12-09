"""Creative Studio v4 Package for Hawadeet Business.

Equipped with:
1. True Vector Logo Engine (vector_engine.py)
2. Autonomous Open-Source Asset Hunter (asset_hunter.py)
3. Programmatic 60fps Motion Graphics Engine (motion_engine.py)
4. Mathematical Layout & Eye-Tracking Auditor (visual_auditor.py)
"""

from tools.creative_studio.vector_engine import (
    VectorLogoEngine,
    convert_raster_to_svg,
    render_vector_assets,
)
from tools.creative_studio.asset_hunter import (
    AssetHunter,
    fetch_wikimedia_assets,
    fetch_vector_icons,
)
from tools.creative_studio.motion_engine import (
    MotionGraphicsEngine,
    render_financial_trendline_clip,
    render_number_ticker_clip,
    render_parallax_documentary_card,
)
from tools.creative_studio.visual_auditor import (
    VisualAuditor,
    audit_layout_dom,
    audit_visual_saliency,
)

__all__ = [
    "VectorLogoEngine",
    "convert_raster_to_svg",
    "render_vector_assets",
    "AssetHunter",
    "fetch_wikimedia_assets",
    "fetch_vector_icons",
    "MotionGraphicsEngine",
    "render_financial_trendline_clip",
    "render_number_ticker_clip",
    "render_parallax_documentary_card",
    "VisualAuditor",
    "audit_layout_dom",
    "audit_visual_saliency",
]

