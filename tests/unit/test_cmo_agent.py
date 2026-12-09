"""Unit tests for CMO Agent (Atomization, Short synchronization, Competitor report)."""

from pathlib import Path

from agents.cmo import CMOAgent


def test_cmo_generate_marketing_calendar(tmp_path):
    cmo = CMOAgent()
    mock_script = {
        "title": "كواليس صدمة بورصة ناسداك | حواديت بيزنس",
        "blocks": [{"block_id": 1, "text": "تحليل أزمة التدفقات النقدية"}],
    }
    calendar = cmo.generate_marketing_calendar(mock_script, campaign_week="2026-W44")
    assert calendar.campaign_week == "2026-W44"
    assert len(calendar.social_campaigns) == 4

    platforms = [p.platform for p in calendar.social_campaigns]
    assert "LinkedIn" in platforms
    assert "X_Twitter" in platforms
    assert "Facebook" in platforms
    assert "Newsletter" in platforms

    # Assert shorts synchronization
    shorts_linked = [p.related_short_id for p in calendar.social_campaigns if p.related_short_id]
    assert "SHORT_2" in shorts_linked


def test_cmo_write_artifacts_and_competitor_report(tmp_path):
    cmo = CMOAgent()
    mock_script = {"title": "تحديات حوكمة الشركات في مصر"}
    out_cal = tmp_path / "marketing_calendar.json"
    out_rep = tmp_path / "competitor_marketing_report.md"

    saved_cal = cmo.write_marketing_calendar(mock_script, output_path=str(out_cal))
    assert Path(saved_cal).exists()

    report = cmo.generate_competitor_marketing_report(output_path=str(out_rep))
    assert Path(out_rep).exists()
    assert "تقرير استخبارات التسويق والتغليف التنافسي" in report
    assert "Al-Daheeh" in report


def test_cmo_year_1_marketing_plan():
    cmo = CMOAgent()
    plan = cmo.generate_year_1_marketing_plan()
    assert "CMO Year 1 Omnichannel Marketing" in plan
    assert "Dual-Track" in plan
    assert "7.5%" in plan


def test_cmo_generate_boardroom_inquiry_and_rapid_verdict():
    cmo = CMOAgent()
    inquiry = cmo.generate_boardroom_inquiry(
        trending_topic="OpenAI Governance Restructuring",
        context="Non-profit board vs for-profit conversion",
    )
    assert "معضلة مجلس الإدارة" in inquiry["dilemma_title"]
    assert "LinkedIn" in inquiry["platforms"]
    assert "X_Twitter" in inquiry["platforms"]
    assert "YouTube_Community" in inquiry["platforms"]
    assert len(inquiry["poll_options"]) == 2

    # Test rapid verdict brief
    poll_results = {"option_a_percent": 62.0, "option_b_percent": 38.0}
    top_args = [{"commenter_name": "CEO_Viewer", "argument": "M&A fails 70% of the time"}]
    brief = cmo.generate_rapid_verdict_brief(
        topic="OpenAI Governance Restructuring",
        poll_results=poll_results,
        top_arguments=top_args,
    )
    assert brief["video_format"] == "Rapid_Response_Vertical_Short"
    assert brief["duration_seconds"] == 65
    assert len(brief["script_beats"]) == 4




def test_cmo_episode_packaging_blueprint_brand_locked():
    """Verify upstream Season 0 packaging outputs 5 storytelling titles, 3 brand-locked concepts, English post & 7 English slides."""
    from agents.cmo import CMOAgent
    from core.api_handler import GeminiAPIHandler

    agent = CMOAgent(api_handler=GeminiAPIHandler(test_mode=True))
    bp = agent.generate_episode_packaging_blueprint(
        episode_topic="Honda 1959 Emergent Strategy",
        transcript_or_script="في عام 1959 دخلت شركة هوندا السوق الأمريكي برأسمال 250 ألف دولار فقط ومبيعات السوبر كاب 50cc.",
        duration_sec=1080.0,
    )

    assert len(bp["youtube_titles"]) == 5
    for title in bp["youtube_titles"]:
        assert "المفهوم الأكاديمي وراء" not in title

    concepts = bp["thumbnail_concepts"]
    assert len(concepts) == 3
    assert [c["layout_geometry"] for c in concepts] == [
        "forensic_metric_banner",
        "split_comparison_arena",
        "crisis_turnaround_banner",
    ]
    for c in concepts:
        assert c["color_palette"]["primary_bg_rgb"] == [13, 59, 42]
        assert c["color_palette"]["secondary_bg_rgb"] == [7, 18, 14]
        assert c["color_palette"]["accent_glow_rgb"] == [212, 175, 55]
        assert 1 <= len(c["hook_arabic"].split()) <= 5

    post_en = bp["linkedin_executive_post"]
    assert isinstance(post_en, str) and len(post_en) > 120
    assert any(k in post_en for k in ("Strategy", "Mintzberg", "Deliberate", "Executive"))

    slides = bp["linkedin_carousel_slides"]
    assert len(slides) == 7
    assert [s["slide_type"] for s in slides] == [
        "cover",
        "theory_clash",
        "empirical_failure",
        "theory_clash",
        "emergent_pivot",
        "boardroom_diagnostic",
        "cta_summary",
    ]

    # Also verify non-Honda topics emit the standard 7-slide Mintzberg diagram sequence
    bp_generic = agent.generate_episode_packaging_blueprint(
        episode_topic="Sony Betamax Strategy",
        transcript_or_script="تحليل استراتيجي لصراع سوني في سوق الفيديو المنزلي.",
        duration_sec=1080.0,
    )
    assert [s["slide_type"] for s in bp_generic["linkedin_carousel_slides"]] == [
        "cover",
        "theory_clash",
        "empirical_failure",
        "emergent_pivot",
        "strategy_diagram",
        "boardroom_diagnostic",
        "cta_summary",
    ]
