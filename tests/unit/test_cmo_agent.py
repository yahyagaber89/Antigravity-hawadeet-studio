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

