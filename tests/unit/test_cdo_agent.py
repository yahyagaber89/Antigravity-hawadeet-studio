"""Unit tests for CDO Agent (Telemetry ingestion & executive dashboard)."""

from pathlib import Path
from agents.cdo import CDOAgent


def test_cdo_generate_analytics_payload(tmp_path):
    cdo = CDOAgent()
    payload = cdo.generate_analytics_payload(reporting_period="2026-10")
    assert payload.reporting_period == "2026-10"
    assert payload.channel_kpis.click_through_rate_percent > 0
    assert len(payload.retention_drop_off_diagnostics) >= 1
    assert len(payload.macro_competitor_benchmarks) >= 2


def test_cdo_write_and_format_dashboard(tmp_path):
    cdo = CDOAgent()
    out_json = tmp_path / "analytics_payload.json"
    out_md = tmp_path / "executive_dashboard.md"

    saved_path = cdo.write_analytics_payload(output_path=str(out_json))
    assert Path(saved_path).exists()

    payload = cdo.generate_analytics_payload()
    dashboard = cdo.format_executive_dashboard(payload, output_path=str(out_md))
    assert Path(out_md).exists()
    assert "لوحة القيادة الرقمية والأداء التحليلي" in dashboard
    assert "Al-Daheeh" in dashboard


def test_cdo_diagnose_retention_and_kaizen_memo():
    cdo = CDOAgent()
    retention_points = [
        {"timestamp": "01:00", "phase": "The Hook", "retention_percent": 68.0},  # Under 72
        {"timestamp": "04:30", "phase": "The Genesis", "retention_percent": 65.0},  # OK (target 64)
        {"timestamp": "10:15", "phase": "The Core Arc", "retention_percent": 46.0},  # Under 52
    ]
    diagnosis = cdo.diagnose_retention_curve(retention_points)
    assert diagnosis["total_audit_points"] == 3
    assert diagnosis["underperforming_points"] == 2
    assert diagnosis["overall_health"] == "KAIZEN_REQUIRED"

    memo = cdo.generate_kaizen_feedback_memo("VID-LEGO-01", retention_points)
    assert "VID-LEGO-01" in memo
    assert "KAIZEN_REQUIRED" in memo
    assert "The Core Arc" in memo


def test_cdo_year_1_data_plan():
    cdo = CDOAgent()
    plan = cdo.generate_year_1_data_plan()
    assert "CDO Year 1 Operational Telemetry" in plan
    assert "Kaizen" in plan
    assert "7.5%" in plan

