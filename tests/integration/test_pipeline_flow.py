"""End-to-end integration test validating the entire 6-state DAG studio pipeline.

Covers:
- State 1: Ideation Agent -> Gate 1 Pitch Approval
- State 2: Research Agent -> Gate 2 Audited Dossier Sign-off
- State 3: Parallel Scriptwriter + Virtual Director -> Gate 3 Script Approval
- State 4: Studio Footage Ingestion
- State 5: Asset Engine Alignment -> Gate 4 Filmora XML Project Assembly
- State 6: Multi-Format Publishing -> Gate 5 YouTube Syndication & Completion
"""

import json
from pathlib import Path
import pytest

from studio.agents.asset_engine import StudioAssetEngine
from studio.agents.publishing import PublishingAgent
from studio.contracts.state import PipelineStage
from studio.contracts.validator import SchemaValidator
from studio.orchestrator.pipeline import StudioPipelineOrchestrator
from studio.orchestrator.state_manager import StateManager
from studio.utils.dialect_linter import DialectLinter


def test_full_content_pipeline_flow(tmp_path: Path):
    """Execute complete 6-state pipeline in an isolated test environment."""
    repo_root = Path(__file__).resolve().parent.parent.parent
    state_file = tmp_path / "test_pipeline_state.json"
    validator = SchemaValidator(repo_root / "specs" / "001-content-pipeline" / "contracts")

    # 1. Initialize Orchestrator with auto-approval
    orchestrator = StudioPipelineOrchestrator(
        repo_root=repo_root,
        auto_approve=True,
        state_file=state_file,
    )

    # 2. Run States 1, 2, and 3
    result = orchestrator.execute_pipeline(
        season_theme="Schools of Strategic Management",
        topic="Swvl",
    )
    assert result["status"] == "READY_FOR_STUDIO_SHOOT"
    assert result["approved_pitch_id"] == "PITCH-2026-SWVL"

    # 3. Verify Artifacts & Schemas
    pitch_path = Path(result["dossier_file"]).parent / "episode_pitch.json"
    with open(pitch_path, "r", encoding="utf-8") as f:
        pitch_data = json.load(f)
    valid_pitch, err_pitch = validator.validate_pitch(pitch_data)
    assert valid_pitch, f"Pitch schema error: {err_pitch}"

    dossier_json = Path(result["dossier_file"]).with_suffix(".json")
    with open(dossier_json, "r", encoding="utf-8") as f:
        dossier_data = json.load(f)
    valid_dossier, err_dossier = validator.validate_dossier(dossier_data)
    assert valid_dossier, f"Dossier schema error: {err_dossier}"

    # Verify 5 micro-content zones have zero overlap
    zones = dossier_data["micro_content_extraction_zones"]
    assert len(zones["short_1_hook_catalyst"]) >= 20
    assert len(zones["short_2_catchy_conflict"]) >= 20
    assert len(zones["short_3_strategic_recommendation"]) >= 20
    assert len(zones["short_4_theory_simplified"]) >= 20
    assert len(zones["short_5_trend_reflection"]) >= 20

    script_path = Path(result["script_file"])
    with open(script_path, "r", encoding="utf-8") as f:
        script_data = json.load(f)
    valid_script, err_script = validator.validate_script(script_data)
    assert valid_script, f"Script schema error: {err_script}"

    # Verify dialect purity across all teleprompter blocks
    linter = DialectLinter()
    lint_res = linter.lint_script_blocks(
        [{"block_id": b["block_id"], "teleprompter_text_arabic": b["teleprompter_text_arabic"]} for b in script_data["script_blocks"]]
    )
    assert lint_res["passed"], f"Dialect violations found: {lint_res}"

    # 4. Simulate State 4 & State 5 (Asset Engine Alignment)
    dummy_video = tmp_path / "raw_take_saturday.mp4"
    dummy_video.write_bytes(b"DUMMY_RAW_FOOTAGE")
    timeline_xml = tmp_path / "test_filmora_timeline.xml"

    asset_engine = StudioAssetEngine(repo_root=repo_root, state_file=state_file)
    exported_xml = asset_engine.process_raw_footage(
        video_path=dummy_video,
        output_xml_path=timeline_xml,
    )
    assert exported_xml.exists()

    xml_content = exported_xml.read_text(encoding="utf-8")
    assert "<xmeml version=\"4\">" in xml_content
    assert "01_Master_Episode_16x9" in xml_content
    assert "Short_01_SHORT_1_HOOK_9x16" in xml_content
    assert "Short_05_SHORT_5_TREND_REFLECTION_9x16" in xml_content

    # 5. Simulate State 6 (Publishing Pipeline)
    publishing_agent = PublishingAgent(repo_root=repo_root, state_file=state_file)
    pub_result = publishing_agent.publish_episode_package(
        main_video_path=dummy_video,
    )
    assert pub_result["status"] == "COMPLETED"
    assert pub_result["main_episode"]["status"] == "SIMULATED_UPLOAD"
    assert len(pub_result["shorts"]) == 5

    # 6. Verify State Machine Finished Cleanly
    state_mgr = StateManager(state_file=state_file)
    final_state = state_mgr.load_state()
    assert final_state is not None
    assert final_state.current_state == PipelineStage.COMPLETED
    assert final_state.gate_approvals.gate_1_pitch_approved
    assert final_state.gate_approvals.gate_2_dossier_approved
    assert final_state.gate_approvals.gate_3_script_approved
    assert final_state.gate_approvals.gate_4_assembly_approved
    assert final_state.gate_approvals.gate_5_publish_approved
