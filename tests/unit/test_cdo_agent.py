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

