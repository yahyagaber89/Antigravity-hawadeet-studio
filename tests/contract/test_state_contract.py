"""Contract tests for PipelineState schema compliance and state transitions."""

from studio.contracts.state import PipelineStateModel, PipelineStage, GateApprovals, ArtifactManifest
from studio.contracts.validator import SchemaValidator
from studio.orchestrator.state_manager import StateManager


def test_valid_pipeline_state_against_json_schema(tmp_path):
    validator = SchemaValidator()
    valid_state = {
        "episode_id": "PITCH-2026-NOKIA-01",
        "current_state": "STATE_1_IDEATION",
        "created_at": "2026-10-29T10:00:00Z",
        "last_updated": "2026-10-29T10:05:00Z",
        "gate_approvals": {
            "gate_1_pitch_approved": False,
            "gate_2_dossier_approved": False,
            "gate_3_script_approved": False,
            "gate_4_assembly_approved": False,
            "gate_5_publish_approved": False
        },
        "artifacts": {
            "pitch_file": ".specify/episode_pitch.json",
            "dossier_file": ".specify/case_dossier.md",
            "script_file": ".specify/production_script.json"
        }
    }
    is_valid, msg = validator.validate_state(valid_state)
    assert is_valid, f"Expected valid state, got error: {msg}"


def test_state_manager_gate_approvals(tmp_path):
    state_file = tmp_path / "pipeline_state.json"
    mgr = StateManager(state_file=state_file)
    state = mgr.initialize_episode("EPISODE-TEST-01")
    assert state.current_state == PipelineStage.STATE_1_PACKAGING_FIRST
    assert not state.gate_approvals.gate_1_pitch_approved

    # Approve Gate 1
    updated = mgr.approve_gate(1)
    assert updated.gate_approvals.gate_1_pitch_approved
    assert updated.current_state == PipelineStage.STATE_2_FORENSIC_RESEARCH_AND_VOICE_DNA

    # Approve Gate 2
    updated = mgr.approve_gate(2)
    assert updated.gate_approvals.gate_2_dossier_approved
    assert updated.current_state == PipelineStage.STATE_3_SCRIPT_GUARDIAN_AND_DIRECTOR
