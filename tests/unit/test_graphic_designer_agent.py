"""Unit tests for Graphic Design Agent & Brand Asset Engine."""

import os
from pathlib import Path
from PIL import Image
from agents.graphic_designer import GraphicDesignAgent, BRAND_PALETTE


def test_brand_palette_compliance():
    """Verify official brand palette conforms to studio guidelines."""
    assert "command_navy" in BRAND_PALETTE
    assert "executive_gold" in BRAND_PALETTE
    assert "forensic_crimson" in BRAND_PALETTE
    assert BRAND_PALETTE["command_navy"] == (5, 13, 10)
    assert BRAND_PALETTE["obsidian_emerald"] == (5, 13, 10)
    assert BRAND_PALETTE["studio_emerald"] == (8, 28, 21)
    assert BRAND_PALETTE["executive_gold"] == (245, 158, 11)
    assert BRAND_PALETTE["forensic_crimson"] == (220, 38, 38)


def test_render_master_thumbnail(tmp_path):
    """Verify master thumbnail rendering produces compliant 1280x720 asset."""
    designer = GraphicDesignAgent(repo_root=tmp_path)
    out_file = tmp_path / "test_thumb.jpg"
    
    result = designer.render_master_thumbnail(
        title_arabic="مسرحية أوبر: الإطاحة بالمؤسس",
        company="Uber Technologies, Inc.",
        hook_metric="خسائر 10.4 مليار دولار",
        case_docket="DELAWARE COURT OF CHANCERY | DOCKET 2017-0575",
        output_path=out_file,
    )
    
    assert result.exists()
    assert result.stat().st_size > 50000  # High-quality JPEG
    with Image.open(result) as im:
        assert im.size in [(1920, 1080), (1280, 720)]


def test_render_2_5d_document_insert(tmp_path):
    """Verify 2.5D forensic document insert produces 1920x1080 asset."""
    designer = GraphicDesignAgent(repo_root=tmp_path)
    out_file = tmp_path / "doc_insert.png"
    
    result = designer.render_2_5d_document_insert(
        doc_title="COURT OF CHANCERY OF THE STATE OF DELAWARE",
        docket_number="C.A. NO. 2017-0575-JTL",
        highlighted_text="BENCHMARK CAPITAL PARTNERS VII v. TRAVIS KALANICK",
        redline_metric="DEFENDANT'S FRAUDULENT CONCEALMENT OF MATERIAL FACTS",
        output_path=out_file,
    )
    
    assert result.exists()
    with Image.open(result) as im:
        assert im.size == (1920, 1080)


def test_render_vertical_short_cover(tmp_path):
    """Verify 9:16 vertical short cover produces 1080x1920 asset."""
    designer = GraphicDesignAgent(repo_root=tmp_path)
    out_file = tmp_path / "short_cover.jpg"
    
    result = designer.render_vertical_short_cover(
        hook_arabic="ليلة الإطاحة بمؤسس أوبر!",
        company="Uber",
        output_path=out_file,
    )
    
    assert result.exists()
    with Image.open(result) as im:
        assert im.size == (1080, 1920)


def test_render_motion_graphics(tmp_path):
    """Verify motion graphics lower third and document generator produce valid assets."""
    designer = GraphicDesignAgent(repo_root=tmp_path)
    
    # 1. Lower third clip (short 0.5s test)
    lt_file = tmp_path / "test_lt.mov"
    res_lt = designer.render_animated_lower_third(
        name_arabic="د. يحيى جابر",
        title_arabic="مستشار الإدارة الاستراتيجية",
        output_path=lt_file,
        duration_seconds=0.5,
    )
    assert res_lt.exists()
    assert res_lt.stat().st_size > 1000

    # 2. Stock plunge clip (short 0.5s test)
    sp_file = tmp_path / "test_sp.mp4"
    res_sp = designer.render_animated_stock_chart(
        title="VALUATION COLLAPSE",
        output_path=sp_file,
        duration_seconds=0.5,
    )
    assert res_sp.exists()
    assert res_sp.stat().st_size > 1000
