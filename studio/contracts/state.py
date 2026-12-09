"""Pydantic v2 model definitions for PipelineState and gate transitions."""

from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class PipelineStage(str, Enum):
    # Hawadeet OS v5 Re-Sequenced 5-State Machine (+ STATE_0 Telemetry)
    STATE_0_TELEMETRY = "STATE_0_TELEMETRY"
    STATE_1_PACKAGING_FIRST = "STATE_1_PACKAGING_FIRST"
    STATE_2_FORENSIC_RESEARCH_AND_VOICE_DNA = "STATE_2_FORENSIC_RESEARCH_AND_VOICE_DNA"
    STATE_3_SCRIPT_GUARDIAN_AND_DIRECTOR = "STATE_3_SCRIPT_GUARDIAN_AND_DIRECTOR"
    STATE_4_UNIFIED_POST_AND_CREATIVE_AGENCY = "STATE_4_UNIFIED_POST_AND_CREATIVE_AGENCY"
    STATE_5_OMNICHANNEL_LAUNCH = "STATE_5_OMNICHANNEL_LAUNCH"
    # Legacy aliases preserved for backwards compatibility
    STATE_1_IDEATION = "STATE_1_IDEATION"
    STATE_2_RESEARCH = "STATE_2_RESEARCH"
    STATE_3_PRODUCTION = "STATE_3_PRODUCTION"
    STATE_4_SHOOT = "STATE_4_SHOOT"
    STATE_5_ASSEMBLY = "STATE_5_ASSEMBLY"
    STATE_6_PUBLISHING = "STATE_6_PUBLISHING"
    COMPLETED = "COMPLETED"


class GateApprovals(BaseModel):
    gate_1_pitch_approved: bool = False
    gate_2_dossier_approved: bool = False
    gate_3_script_approved: bool = False
    gate_4_assembly_approved: bool = False
    gate_5_publish_approved: bool = False


class ArtifactManifest(BaseModel):
    pitch_file: Optional[str] = None
    approved_packaging_file: Optional[str] = None
    kaizen_directives_file: Optional[str] = None
    community_pulse_file: Optional[str] = None
    dossier_file: Optional[str] = None
    voice_dna_file: Optional[str] = None
    script_file: Optional[str] = None
    director_cues_file: Optional[str] = None
    raw_video_file: Optional[str] = None
    filmora_xml_file: Optional[str] = None
    launch_kit_file: Optional[str] = None
    final_render_file: Optional[str] = None
    thumbnail_file: Optional[str] = None
    youtube_video_id: Optional[str] = None


class PipelineStateModel(BaseModel):
    episode_id: str
    current_state: PipelineStage = PipelineStage.STATE_1_IDEATION
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    last_updated: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    gate_approvals: GateApprovals = Field(default_factory=GateApprovals)
    artifacts: ArtifactManifest = Field(default_factory=ArtifactManifest)
