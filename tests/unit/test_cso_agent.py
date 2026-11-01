"""Unit tests for CSO Agent (Strategic roadmap, Kaizen directives, OKRs)."""

from pathlib import Path
from agents.cdo import CDOAgent
from agents.cso import CSOAgent


def test_cso_roadmap_generation_from_cdo():
    cdo = CDOAgent()
    cso = CSOAgent()

    cdo_payload = cdo.generate_analytics_payload(reporting_period="2026-10")
    roadmap = cso.generate_strategic_roadmap(analytics_payload=cdo_payload, quarter="Q1-2027")

    assert roadmap.quarter == "Q1-2027"
    assert roadmap.the_kaizen_directive.diagnosed_retention_issue != ""
    assert "10:15" in roadmap.the_kaizen_directive.diagnosed_retention_issue
    assert roadmap.the_differentiation_play.our_blue_ocean_advantage != ""
    assert len(roadmap.upcoming_strategic_initiatives) >= 2


def test_cso_write_roadmap_artifact(tmp_path):
    cso = CSOAgent()
    out_file = tmp_path / "strategic_roadmap.json"
    saved = cso.write_strategic_roadmap(output_path=str(out_file), quarter="Q1-2027")
    assert Path(saved).exists()
    assert Path(saved).stat().st_size > 0

