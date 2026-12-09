"""Unit tests for CSO Agent (Strategic roadmap, Kaizen directives, OKRs, Vector Memory, Executive Skills)."""

from pathlib import Path
from agents.cdo import CDOAgent
from agents.cso import CSOAgent, CSO_SYSTEM_PROMPT


def test_cso_roadmap_generation_from_cdo():
    cdo = CDOAgent()
    cso = CSOAgent()

    cdo_payload = cdo.generate_analytics_payload(reporting_period="2026-10")
    roadmap = cso.generate_strategic_roadmap(analytics_payload=cdo_payload, quarter="Q1-2027")

    assert roadmap.quarter == "Q1-2027"
    assert roadmap.the_kaizen_directive.diagnosed_retention_issue != ""
    assert "10:15" in roadmap.the_kaizen_directive.diagnosed_retention_issue
    assert roadmap.the_differentiation_play.our_blue_ocean_advantage != ""
    assert 2 <= len(roadmap.upcoming_strategic_initiatives) <= 3
    assert roadmap.quarterly_okrs_and_revenue_targets.annual_revenue_target_usd > 0


def test_cso_write_roadmap_artifact(tmp_path):
    cso = CSOAgent()
    out_file = tmp_path / "strategic_roadmap.json"
    saved = cso.write_strategic_roadmap(output_path=str(out_file), quarter="Q1-2027")
    assert Path(saved).exists()
    assert Path(saved).stat().st_size > 0


def test_cso_executive_skills_binding():
    cso = CSOAgent()

    # 1. Fetch Global Media Trends
    trends = cso.fetch_global_media_trends()
    assert isinstance(trends, list)
    assert len(trends) > 0
    assert "macro_format_shift" in trends[0]

    # 2. Query Academic Frameworks
    frameworks = cso.query_academic_frameworks("Blue Ocean and Capital Allocation")
    assert isinstance(frameworks, list)
    assert len(frameworks) > 0
    assert "framework_name" in frameworks[0]

    # 3. Fetch MENA Startup Funding
    leads = cso.fetch_mena_startup_funding()
    assert isinstance(leads, list)
    assert len(leads) > 0
    assert "company_name" in leads[0]
    assert "monetization_pitch_angle" in leads[0]

    # 4. Run Growth Forecast
    forecast = cso.run_growth_forecast()
    assert "model_type" in forecast
    assert "forecast_milestones" in forecast
    assert forecast["projected_year_1_revenue_usd"] > 0


def test_cso_vector_memory_and_system_prompt():
    cso = CSOAgent()

    # Check system prompt mandate
    assert "vector database" in cso.system_prompt
    assert "Blue Ocean" in cso.system_prompt
    assert "Behavioral Finance" in cso.system_prompt

    # Check vector store
    assert cso.vector_store is not None
    results = cso.vector_store.query_frameworks("Kotter change management", top_k=2)
    assert len(results) > 0
    assert "framework_content" in results[0]
    assert "source" in results[0]
    assert "relevance_score" in results[0]
