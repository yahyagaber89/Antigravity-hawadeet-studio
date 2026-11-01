"""Integration tests for autonomous C-Suite multi-agent orchestration."""

from pathlib import Path
import pytest
from studio.orchestrator.pipeline import StudioPipelineOrchestrator
from studio.orchestrator.state_manager import StateManager


@pytest.fixture
def orchestrator(tmp_path):
    state_file = tmp_path / "pipeline_state.json"
    orch = StudioPipelineOrchestrator(auto_approve=True, state_file=state_file)
    return orch


def test_dida_command_dispatch_integration(orchestrator):
    # Test Dida natural language gate approval
    res = orchestrator.dispatch_dida_command("اعتمد بوابة 1 للموضوع الجديد")
    assert res["success"] is True
    assert "بوابة رقم 1" in res["message"]

    # Test Dida routing to CMO
    res_cmo = orchestrator.dispatch_dida_command("يا ديدا خلي الـ CMO يركز على لينكد إن وتويتر الأسبوع ده")
    assert res_cmo["success"] is True
    assert res_cmo["routing_command"]["target_agent"] == "CMO"


def test_csuite_autonomous_leadership_cycle(orchestrator, tmp_path):
    results = orchestrator.run_csuite_growth_cycle()
    assert results["status"] == "CSUITE_CYCLE_COMPLETE"
    assert results["cmo_campaigns_count"] >= 4
    assert results["engagement_seeds_count"] == 3
    assert results["monetization_leads_count"] >= 3

    # Verify generated artifacts
    assert Path(".specify/analytics_payload.json").exists()
    assert Path(".specify/strategic_roadmap.json").exists()
    assert Path(".specify/marketing_calendar.json").exists()
    assert Path(".specify/community_pulse.json").exists()
    assert Path(".specify/monetization_campaign.json").exists()
    assert Path(".specify/whatsapp_message_payload.md").exists()
    assert Path(".specify/executive_dashboard.md").exists()
    assert Path(".specify/competitor_marketing_report.md").exists()


def test_guardian_veto_halts_pipeline_on_defamation(orchestrator, tmp_path):
    risky_script = {
        "blocks": [
            {
                "block_id": 1,
                "text": "الرئيس التنفيذي سرق واختلس أموال الصندوق",
                "visual_prompt": "Wikimedia Commons archive photo",
            }
        ]
    }
    script_path = tmp_path / "risky_script.json"
    with open(script_path, "w", encoding="utf-8") as f:
        import json
        json.dump(risky_script, f)

    with open(script_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    report = orchestrator.guardian.audit_production_script(data, script_id="SCRIPT-TEST-RISK")
    assert report.approved is False
    assert len(report.defamation_flags) >= 1

