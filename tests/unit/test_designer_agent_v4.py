"""Unit Test Suite for Designer Agent v4 (Autonomous A-to-Z Creative Director & Motion Studio)."""

import os
from pathlib import Path
import pytest
import numpy as np
import cv2

from tools.creative_studio.vector_engine import (
    VectorLogoEngine,
    convert_raster_to_svg,
    COLOR_BULLION_GOLD,
    COLOR_IMPERIAL_EMERALD,
    COLOR_FINANCIAL_PARCHMENT,
)
from tools.creative_studio.asset_hunter import AssetHunter
from tools.creative_studio.motion_engine import MotionGraphicsEngine
from tools.creative_studio.visual_auditor import VisualAuditor, LayoutBox
from agents.designer_agent import DesignerAgent


def test_vector_logo_engine_generation(tmp_path):
    """Verify VectorLogoEngine converts raster seed into valid SVGs and renders PNGs."""
    engine = VectorLogoEngine(output_dir=str(tmp_path))
    assets = engine.vectorize_master_seed()

    assert "logo_master" in assets
    assert "logo_dark" in assets
    assert "logo_crest" in assets
    assert "logo_arrow" in assets

    for k, p in assets.items():
        assert Path(p).exists()
        content = Path(p).read_text(encoding="utf-8")
        assert "<svg" in content
        assert "</svg>" in content

    # Test pure rasterization
    png_path = engine.render_to_png("logo_arrow", width=256)
    assert png_path.exists()
    img = cv2.imread(str(png_path), cv2.IMREAD_UNCHANGED)
    assert img is not None
    assert img.shape[2] == 4  # RGBA


def test_asset_hunter_retrieval(tmp_path):
    """Verify AssetHunter retrieves/synthesizes archival assets and vector icons."""
    hunter = AssetHunter(archival_dir=str(tmp_path / "archival"), icons_dir=str(tmp_path / "icons"))
    
    # Archival search (online or fallback)
    results = hunter.fetch_wikimedia_assets("Slack Technologies", max_results=2)
    assert len(results) >= 1
    assert Path(results[0]["local_path"]).exists()

    # Vector icon retrieval / synthesis
    icon = hunter.fetch_vector_icons("growth")
    assert icon is not None
    assert Path(icon).exists()
    assert "<svg" in Path(icon).read_text(encoding="utf-8")


def test_motion_engine_60fps_synthesis(tmp_path):
    """Verify MotionGraphicsEngine generates 60fps MP4 video clips."""
    engine = MotionGraphicsEngine(output_dir=str(tmp_path))

    # Test short trendline clip (0.5s = 30 frames)
    trendline_clip = engine.render_financial_trendline_clip(
        duration_sec=0.5,
        output_filename="test_trendline.mp4",
    )
    assert trendline_clip.exists()
    assert trendline_clip.stat().st_size > 5000

    # Test short number ticker clip (0.5s = 30 frames)
    ticker_clip = engine.render_number_ticker_clip(
        target_value=1000000.0,
        duration_sec=0.5,
        output_filename="test_ticker.mp4",
    )
    assert ticker_clip.exists()
    assert ticker_clip.stat().st_size > 5000


def test_visual_auditor_dom_collision_and_overflow():
    """Verify VisualAuditor detects collisions and auto-fixes overlapping elements."""
    auditor = VisualAuditor(canvas_width=1920, canvas_height=1080)

    # Intentionally overlapping elements
    boxes = [
        LayoutBox(id="title", x=100, y=100, width=500, height=150, text="Title"),
        LayoutBox(id="colliding_sub", x=200, y=150, width=400, height=100, text="Subtitle"),
        LayoutBox(id="overflowing_box", x=1800, y=200, width=300, height=100, text="Overflow"),
    ]

    passed, adjusted, recs, *_ = auditor.audit_dom_layout(boxes, auto_fix=True)
    assert passed is False  # Original had collisions
    assert len(recs) >= 2

    # Verify auto-fix separated the colliding elements
    b_title = [b for b in adjusted if b.id == "title"][0]
    b_sub = [b for b in adjusted if b.id == "colliding_sub"][0]
    b_over = [b for b in adjusted if b.id == "overflowing_box"][0]

    # Colliding sub was pushed down or right
    assert b_sub.x >= (b_title.x + b_title.width) or b_sub.y >= (b_title.y + b_title.height)
    # Overflowing box width/font was scaled to fit within canvas
    assert b_over.x + b_over.width <= 1920


def test_visual_auditor_saliency():
    """Verify Spectral Residual Saliency map calculation on synthetic thumbnail canvas."""
    auditor = VisualAuditor(canvas_width=800, canvas_height=450)
    canvas = np.zeros((450, 800, 3), dtype=np.uint8)

    # Add bright host on right and bright title on left
    cv2.circle(canvas, (650, 250), 100, (255, 255, 255), -1)
    cv2.rectangle(canvas, (50, 50), (350, 180), (255, 255, 255), -1)

    passed, h_share, t_share, bg_share, sal_map = auditor.audit_visual_saliency(canvas)
    assert h_share > 0.15
    assert t_share > 0.15
    assert sal_map.shape == (450, 800)


def test_designer_agent_amendment_handling():
    """Verify DesignerAgent parses natural language diff amendments from CEO/Telegram."""
    agent = DesignerAgent()
    
    # 1. Left alignment
    res1 = agent.handle_dida_amendment("حرك اللوجو للشمال وخلي الخط دهبي")
    assert res1["diffs_applied"]["logo_align"] == "left"
    assert res1["diffs_applied"]["headline_color"] == COLOR_BULLION_GOLD
    assert agent.state_params["logo_x"] == 120

    # 2. Bigger font and darker background
    res2 = agent.handle_dida_amendment("make the text bigger and darker background")
    assert res2["diffs_applied"]["font_scale"] > 1.0
    assert res2["diffs_applied"]["vignette_strength"] > 0.75

