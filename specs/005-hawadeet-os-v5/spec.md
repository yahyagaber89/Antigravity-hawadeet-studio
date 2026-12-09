# Feature Specification: Hawadeet OS v5 Architecture Consolidation & Pipeline Refactor

**Feature Branch**: `005-hawadeet-os-v5`  
**Created**: 2026-11-16  
**Status**: Locked  
**Master Architecture Spec**: [`specs/hawadeet_v5_architecture.md`](../hawadeet_v5_architecture.md)

## User Scenarios & Testing

### User Story 1 - Single-Source-of-Truth Agent Consolidation (Priority: P1)
As the Studio Founder and developer, I want all active Python agents consolidated inside `agents/` with a single backwards-compatible `studio/agents/__init__.py` re-export shim and synced `.agents/agents/` personas so there are no split implementations or stale duplicate prompts.

**Independent Test**: Remove/shim `studio/agents/*.py`, import all agents from both `agents` and `studio.agents`, and run all existing tests without import errors.

### User Story 2 - Packaging-First & Voice-DNA 5-State Pipeline (Priority: P1)
As the Studio Founder, I want `studio/orchestrator/pipeline.py` re-sequenced into `STATE_0_TELEMETRY` through `STATE_5_OMNICHANNEL_LAUNCH` so episode packaging is locked before research, my 2–3 minute `.ogg` voice note injects authentic Egyptian metaphors (`02b_yahya_voice_dna.json`), `ScriptwriterAgent` self-heals with `GuardianAgent` (max 2 retries), and `VirtualDirectorAgent` runs sequentially only after Guardian approval.

**Independent Test**: Execute `StudioPipelineOrchestrator` in offline/mocked mode verifying state order, `01_approved_packaging.json` creation prior to research, `02b_yahya_voice_dna.json` injection, max-2 Guardian retry escalation, and sequential `VirtualDirectorAgent` execution.

### User Story 3 - 7 Creator Strategies Artifact Suite (Priority: P2)
As the Studio Founder, I want `tools/generate_7_strategies.py` to orchestrate studio agents to generate and maintain `strategy_master/01_brand_and_positioning.md` through `07_data_and_iteration.md` so all creator strategy playbooks stay synchronized with studio capabilities.

**Independent Test**: Run `tools/generate_7_strategies.py --offline` and verify all 7 Markdown files are created cleanly in `strategy_master/`.

## Requirements & Success Criteria

See [`specs/hawadeet_v5_architecture.md`](../hawadeet_v5_architecture.md) for the complete locked specification (`FR-001` through `FR-013`, `SC-001` through `SC-004`).
