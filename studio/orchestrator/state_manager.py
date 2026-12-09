"""State Manager managing persistent pipeline state machine transitions and gate approvals."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional
from studio.contracts.state import PipelineStateModel, PipelineStage, GateApprovals, ArtifactManifest


class StateManager:
    def __init__(self, state_file: Optional[Path] = None):
        if state_file is None:
            repo_root = Path(__file__).resolve().parent.parent.parent
            self.state_file = repo_root / ".specify" / "pipeline_state.json"
        else:
            self.state_file = Path(state_file)
        self.state_file.parent.mkdir(parents=True, exist_ok=True)

    def load_state(self) -> Optional[PipelineStateModel]:
        if not self.state_file.exists():
            return None
        with open(self.state_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            return PipelineStateModel.model_validate(data)

    def save_state(self, state: PipelineStateModel) -> None:
        state.last_updated = datetime.utcnow().isoformat() + "Z"
        temp_file = self.state_file.with_suffix(".tmp")
        with open(temp_file, "w", encoding="utf-8") as f:
            f.write(state.model_dump_json(indent=2))
        temp_file.replace(self.state_file)

    def initialize_episode(
        self,
        episode_id: str,
        initial_stage: PipelineStage = PipelineStage.STATE_1_PACKAGING_FIRST,
    ) -> PipelineStateModel:
        state = PipelineStateModel(episode_id=episode_id, current_state=initial_stage)
        self.save_state(state)
        return state

    def transition_stage(self, stage: PipelineStage) -> PipelineStateModel:
        state = self.load_state()
        if not state:
            state = self.initialize_episode("EP-AUTO", initial_stage=stage)
            return state
        state.current_state = stage
        self.save_state(state)
        return state

    def register_artifact(self, field_name: str, path_value: str) -> PipelineStateModel:
        state = self.load_state()
        if not state:
            state = self.initialize_episode("EP-AUTO")
        if hasattr(state.artifacts, field_name):
            setattr(state.artifacts, field_name, path_value)
            self.save_state(state)
        return state

    def approve_gate(self, gate_number: int) -> PipelineStateModel:
        state = self.load_state()
        if not state:
            raise ValueError("No active pipeline state found")

        if gate_number == 1:
            state.gate_approvals.gate_1_pitch_approved = True
            state.current_state = PipelineStage.STATE_2_FORENSIC_RESEARCH_AND_VOICE_DNA
        elif gate_number == 2:
            state.gate_approvals.gate_2_dossier_approved = True
            state.current_state = PipelineStage.STATE_3_SCRIPT_GUARDIAN_AND_DIRECTOR
        elif gate_number == 3:
            state.gate_approvals.gate_3_script_approved = True
            state.current_state = PipelineStage.STATE_4_UNIFIED_POST_AND_CREATIVE_AGENCY
        elif gate_number == 4:
            state.gate_approvals.gate_4_assembly_approved = True
            state.current_state = PipelineStage.STATE_5_OMNICHANNEL_LAUNCH
        elif gate_number == 5:
            state.gate_approvals.gate_5_publish_approved = True
            state.current_state = PipelineStage.COMPLETED
        else:
            raise ValueError(f"Invalid gate number: {gate_number}")

        self.save_state(state)
        return state

    def reject_gate(self, gate_number: int, reason: str = "") -> PipelineStateModel:
        """Enforces Founder's HITL Veto (Constitution Law 5). Halts pipeline for revisions."""
        state = self.load_state()
        if not state:
            raise ValueError("No active pipeline state found")

        if gate_number == 1:
            state.gate_approvals.gate_1_pitch_approved = False
            state.current_state = PipelineStage.STATE_1_PACKAGING_FIRST
        elif gate_number == 2:
            state.gate_approvals.gate_2_dossier_approved = False
            state.current_state = PipelineStage.STATE_2_FORENSIC_RESEARCH_AND_VOICE_DNA
        elif gate_number == 3:
            state.gate_approvals.gate_3_script_approved = False
            state.current_state = PipelineStage.STATE_3_SCRIPT_GUARDIAN_AND_DIRECTOR
        elif gate_number == 4:
            state.gate_approvals.gate_4_assembly_approved = False
            state.current_state = PipelineStage.STATE_4_UNIFIED_POST_AND_CREATIVE_AGENCY
        elif gate_number == 5:
            state.gate_approvals.gate_5_publish_approved = False
            state.current_state = PipelineStage.STATE_5_OMNICHANNEL_LAUNCH
        else:
            raise ValueError(f"Invalid gate number: {gate_number}")

        self.save_state(state)
        return state
