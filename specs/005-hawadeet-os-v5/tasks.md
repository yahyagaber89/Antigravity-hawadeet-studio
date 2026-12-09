# Tasks: Hawadeet OS v5 Architecture Consolidation & Pipeline Refactor

**Input**: [`specs/hawadeet_v5_architecture.md`](../hawadeet_v5_architecture.md) & [`specs/005-hawadeet-os-v5/spec.md`](spec.md)  
**Status**: Ready for Phase 1 Execution

## Phase 1: Directory & Agent Consolidation (Single Source of Truth) [US1]

- [x] T001 Merge `studio/agents/ideation.py` standalone pipeline logic into `agents/ideation.py`
- [x] T002 Merge `studio/agents/research.py` standalone pipeline logic into `agents/research.py`
- [x] T003 Merge `studio/agents/scriptwriter.py` standalone pipeline logic into `agents/scriptwriter.py`
- [x] T004 [P] Migrate `studio/agents/virtual_director.py` into `agents/virtual_director.py`
- [x] T005 [P] Migrate `studio/agents/asset_engine.py` into `agents/asset_engine.py`
- [x] T006 [P] Migrate `studio/agents/publishing.py` into `agents/publishing.py`
- [x] T007 Update `agents/__init__.py` to export all 16 canonical agent classes (`VirtualDirectorAgent`, `StudioAssetEngine`, `PublishingAgent`, plus existing 13 agents)
- [x] T008 Replace all individual `.py` files in `studio/agents/` with a single backwards-compatible `studio/agents/__init__.py` re-exporting everything from `agents/`
- [x] T009 [P] Sync `.agents/agents/scriptwriter/agent.md`, `.agents/agents/graphic-designer/agent.md`, and `.agents/agents/post-production/agent.md` to reference canonical Python classes in `agents/` instead of duplicating prompt rules
- [x] T010 Verify legacy imports across `tools/` and `tests/` resolve cleanly via `studio/agents/__init__.py`

**Checkpoint**: Phase 1 complete when all agents live exclusively in `agents/` and existing tests pass with zero import breakage.

---

## Phase 2: Re-Sequenced 5-State Pipeline & Contracts [US2]

- [x] T011 Update `studio/contracts/state.py` (`PipelineStage`, `GateApprovals`, `ArtifactManifest`) to model `STATE_0_TELEMETRY` through `STATE_5_OMNICHANNEL_LAUNCH` and Gate 1–4 artifacts (`01_approved_packaging.json`, `02_case_dossier.json`, `02b_yahya_voice_dna.json`)
- [x] T012 Update `studio/orchestrator/state_manager.py` to persist and transition the new 5-state machine and 4 HITL gates
- [x] T013 Implement `STATE_0_TELEMETRY` in `studio/orchestrator/pipeline.py` (`CDOAgent` + `CSOAgent` + `EngagementAgent` $\rightarrow$ `kaizen_directives.json` & `community_pulse.json`)
- [x] T014 Implement `STATE_1_PACKAGING_FIRST` in `studio/orchestrator/pipeline.py` (`IdeationAgent` + `CMOAgent` + `CreativeDirectorAgent` in text/concept mode only $\rightarrow$ 3 packaged pitches $\rightarrow$ Gate 1 Dida approval $\rightarrow$ `01_approved_packaging.json`)
- [x] T015 Implement `STATE_2_FORENSIC_RESEARCH_AND_VOICE_DNA` in `studio/orchestrator/pipeline.py` & `agents/dida.py` (`ResearchAgent` $\rightarrow$ `02_case_dossier.json` $\rightarrow$ Dida 5-bullet Arabic summary + 2–3 min `.ogg` voice-note extraction $\rightarrow$ `02b_yahya_voice_dna.json`)
- [x] T016 Implement `STATE_3_SCRIPT_GUARDIAN_AND_DIRECTOR` in `studio/orchestrator/pipeline.py` (`ScriptwriterAgent` anchored on `01_approved_packaging.json` + `02b_yahya_voice_dna.json` $\rightarrow$ `causality_linter.py` + `GuardianAgent` autonomous self-healing loop max 2 retries + Dida escalation $\rightarrow$ sequential `VirtualDirectorAgent` injecting `1.0x`/`1.15x` punch-in cues & 2.5D tear-sheet triggers $\rightarrow$ Gate 3 Shoot Sign-off)

**Checkpoint**: Phase 2 complete when States 0–3 execute in exact sequence with Gate 1–3 contracts validated.

---

## Phase 3: Unified Post-Production, Creative Agency & Omnichannel Launch [US2]

- [x] T017 Implement `STATE_4_UNIFIED_POST_AND_CREATIVE_AGENCY` in `studio/orchestrator/pipeline.py` & `studio/orchestrator/watcher.py` uniting `media/raw_footage/` shoot triggers and `tools/package_season0_episode.py` (`PostProductionAgent` + `StudioAssetEngine` + `DesignerAgent` / `studio/creative_agency/` using real episode frames or `custom_plates/` $\rightarrow$ Gate 4 Launch Sign-off)
- [x] T018 Implement `STATE_5_OMNICHANNEL_LAUNCH` in `studio/orchestrator/pipeline.py` (`PublishingAgent` + `CMOAgent` + `MonetizationAgent`)

---

## Phase 4: The 7 Creator Strategies Artifact Suite [US3]

- [x] T019 Create `tools/generate_7_strategies.py` orchestrating studio agents (`CSOAgent`, `IdeationAgent`, `CMOAgent`, `ScriptwriterAgent`, `DesignerAgent`, `PostProductionAgent`, `EngagementAgent`, `MonetizationAgent`, `CDOAgent`) with both live LLM and deterministic offline modes
- [x] T020 Generate initial locked suite `strategy_master/01_brand_and_positioning.md` through `strategy_master/07_data_and_iteration.md`

---

## Phase 5: Verification & Regression Suite

- [x] T021 Add unit & contract tests covering `studio.agents` shim imports, 5-state pipeline transitions, Voice DNA schema extraction, max-2 Guardian self-healing loop, sequential `VirtualDirectorAgent`, and `tools/generate_7_strategies.py`
- [x] T022 Run full `pytest` suite across `tests/` and confirm 100% pass rate with zero broken imports
