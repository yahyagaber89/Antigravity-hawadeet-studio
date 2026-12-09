# Architecture Specification: Hawadeet OS v5

**Spec ID**: `005-hawadeet-os-v5`  
**Canonical Spec Path**: `specs/hawadeet_v5_architecture.md`  
**SpecKit Feature Directory**: `specs/005-hawadeet-os-v5/`  
**Created**: 2026-11-16  
**Status**: Locked  

---

## Executive Summary

**Hawadeet OS v5** refactors the Automated Video Production Studio from a split `agents/` + `studio/agents/` structure and linear research-first flow into a **Single-Source-of-Truth Agent Architecture**, a **Packaging-First & Voice-DNA-Injected 5-State Pipeline**, and an automated **7 Creator Strategies Artifact Suite** (`strategy_master/`).

---

## 1. Directory & Agent Consolidation (Single Source of Truth)

### 1.1 Architectural Mandate
- **FR-001 (Single Agent Home)**: All active Python agents MUST live exclusively in `agents/`.
- **FR-002 (Legacy Module Merge)**: Standalone pipeline implementations currently residing in `studio/agents/` MUST be merged into `agents/`:
  - `studio/agents/ideation.py` $\rightarrow$ `agents/ideation.py`
  - `studio/agents/research.py` $\rightarrow$ `agents/research.py`
  - `studio/agents/scriptwriter.py` $\rightarrow$ `agents/scriptwriter.py`
  - `studio/agents/virtual_director.py` $\rightarrow$ `agents/virtual_director.py` *(new file in `agents/`)*
  - `studio/agents/asset_engine.py` $\rightarrow$ `agents/asset_engine.py` *(new file in `agents/`)*
  - `studio/agents/publishing.py` $\rightarrow$ `agents/publishing.py` *(new file in `agents/`)*
- **FR-003 (Canonical Package Exports)**: `agents/__init__.py` MUST export all canonical agent classes (`DidaAgent`, `CSOAgent`, `CDOAgent`, `GuardianAgent`, `IdeationAgent`, `ResearchAgent`, `ScriptwriterAgent`, `VirtualDirectorAgent`, `DesignerAgent`, `GraphicDesignAgent`, `PostProductionAgent`, `StudioAssetEngine`, `PublishingAgent`, `CMOAgent`, `EngagementAgent`, `MonetizationAgent`).
- **FR-004 (Backwards-Compatible Shim)**: All individual `.py` files inside `studio/agents/` MUST be removed and replaced with a **single** `studio/agents/__init__.py` that re-exports all canonical classes from `agents/` so legacy imports in `tools/` and existing tests continue working without modification.
- **FR-005 (IDE Subagent Synchronization)**: `.agents/agents/scriptwriter/agent.md`, `.agents/agents/graphic-designer/agent.md`, and `.agents/agents/post-production/agent.md` MUST reference the canonical Python classes in `agents/` (`agents.scriptwriter.ScriptwriterAgent`, `agents.designer_agent.DesignerAgent` / `agents.graphic_designer.GraphicDesignAgent`, `agents.post_production.PostProductionAgent`) as their authoritative prompt and behavior source instead of duplicating system prompt rules.

### 1.2 Target Directory Layout
```text
agents/
├── __init__.py
├── asset_engine.py       # Merged from studio/agents/asset_engine.py
├── cdo.py
├── cmo.py
├── cso.py
├── designer_agent.py
├── dida.py
├── engagement.py
├── graphic_designer.py
├── guardian.py
├── ideation.py           # Merged with studio/agents/ideation.py
├── monetization.py
├── post_production.py
├── publishing.py         # Merged from studio/agents/publishing.py
├── research.py           # Merged with studio/agents/research.py
├── scriptwriter.py       # Merged with studio/agents/scriptwriter.py
└── virtual_director.py   # Merged from studio/agents/virtual_director.py

studio/agents/
└── __init__.py           # Sole backwards-compatibility re-export shim from agents/
```

---

## 2. Re-Sequenced 5-State Pipeline (`studio/orchestrator/pipeline.py`)

### 2.1 Pipeline Stages, Agents, Artifacts & HITL Gates

| State | Active Agents / Modules | Required Outputs / Artifacts | Gate / Transition |
| :--- | :--- | :--- | :--- |
| **`STATE_0_TELEMETRY`** | `CDOAgent` + `CSOAgent` + `EngagementAgent` | `kaizen_directives.json`, `community_pulse.json` | Feeds `STATE_1_PACKAGING_FIRST` |
| **`STATE_1_PACKAGING_FIRST`** | `IdeationAgent` + `CMOAgent` + `CreativeDirectorAgent` *(text/concept mode only — no image rendering)* | 3 fully packaged pitches (`Paradox Title` + `3 Thumbnail Concepts` + `First-30s Hook`) **before** research | **Gate 1 (Dida Mobile Approval)** $\rightarrow$ locks `01_approved_packaging.json` |
| **`STATE_2_FORENSIC_RESEARCH_AND_VOICE_DNA`** | `ResearchAgent` + `DidaAgent` | `02_case_dossier.json` $\rightarrow$ 5-bullet Arabic summary sent to Yahya $\rightarrow$ ingests 2–3 min `.ogg` voice note $\rightarrow$ extracts `02b_yahya_voice_dna.json` *(verbatim Egyptian metaphor, emotional trigger, verbatim punchlines)* | **Gate 2 (Dida Mobile Voice-Note Injection)** |
| **`STATE_3_SCRIPT_GUARDIAN_AND_DIRECTOR`** | `ScriptwriterAgent` $\rightarrow$ `causality_linter.py` + `GuardianAgent` *(autonomous self-healing loop, max 2 retries)* $\rightarrow$ `VirtualDirectorAgent` *(sequential on locked script)* | 5-Act Arabic script anchored on `01_approved_packaging.json` (First 30s payoff) & `02b_yahya_voice_dna.json`; Guardian `approved=True`; call sheet with `1.0x`/`1.15x` punch-in cues & 2.5D tear-sheet triggers | **Gate 3 (Shoot Sign-off)** *(escalates to Dida if Guardian rejects after 2 retries)* |
| **`STATE_4_UNIFIED_POST_AND_CREATIVE_AGENCY`** | `PostProductionAgent` + `StudioAssetEngine` + `DesignerAgent` (`studio/creative_agency/` 7 micro-agents) | Triggered via Saturday Shoot (`media/raw_footage/`) OR `tools/package_season0_episode.py`; processes real episode frames (`FrameHarvesterAgent`) or `custom_plates/` into Filmora XML + V1/V2 thumbnails + carousel + launch kit | **Gate 4 (Launch Sign-off)** |
| **`STATE_5_OMNICHANNEL_LAUNCH`** | `PublishingAgent` + `CMOAgent` + `MonetizationAgent` | Scheduled YouTube episode & shorts, 7-day social distribution, B2B sponsor outreach | Episode cycle complete $\rightarrow$ telemetry feeds next `STATE_0_TELEMETRY` |

### 2.2 Pipeline Control Rules & Contracts
- **FR-006 (State Enum & Persistence)**: `studio/contracts/state.py` and `studio/orchestrator/state_manager.py` MUST define `STATE_0_TELEMETRY` through `STATE_5_OMNICHANNEL_LAUNCH` and track Gate 1–4 approvals and artifact paths (`01_approved_packaging.json`, `02_case_dossier.json`, `02b_yahya_voice_dna.json`, etc.).
- **FR-007 (Packaging-First Concept Mode)**: `CreativeDirectorAgent` in `STATE_1_PACKAGING_FIRST` MUST run in text/concept mode only without triggering image generation or `rembg`/`ffmpeg`.
- **FR-008 (Voice DNA Extraction)**: `DidaAgent` at Gate 2 MUST send a concise 5-bullet Arabic summary of `02_case_dossier.json` and parse Yahya's 2–3 minute `.ogg` voice note into structured `02b_yahya_voice_dna.json` (`verbatim_egyptian_metaphor`, `emotional_trigger`, `verbatim_punchlines`).
- **FR-009 (Autonomous Self-Healing Script Loop)**: `STATE_3_SCRIPT_GUARDIAN_AND_DIRECTOR` MUST run `ScriptwriterAgent` $\rightarrow$ `causality_linter.py` + `GuardianAgent` in an autonomous retry loop capped at `max_retries = 2` (passing Guardian `mandatory_edits` back into `ScriptwriterAgent` revision). If still unapproved after 2 retries, halt and escalate to `DidaAgent`.
- **FR-010 (Sequential Virtual Director)**: `VirtualDirectorAgent` MUST NOT run concurrently with `ScriptwriterAgent`; it MUST run strictly **after** `GuardianAgent` returns `approved=True` on the locked Arabic script.
- **FR-011 (Unified Post & Creative Agency)**: `STATE_4_UNIFIED_POST_AND_CREATIVE_AGENCY` MUST unify `media/raw_footage/` watcher triggers and `tools/package_season0_episode.py` Season 0 triggers, supporting both automated `FrameHarvesterAgent` pose extraction and `custom_plates/` typography-only rendering.

---

## 3. The 7 Creator Strategies Artifact Suite (`strategy_master/`)

- **FR-012 (Master Strategy Generator CLI)**: Create `tools/generate_7_strategies.py` orchestrating the studio agents (`CSOAgent`, `IdeationAgent`, `CMOAgent`, `ScriptwriterAgent`, `DesignerAgent`, `PostProductionAgent`, `EngagementAgent`, `MonetizationAgent`, `CDOAgent`) to author and update 7 formal strategy documents inside `strategy_master/`:
  1. `strategy_master/01_brand_and_positioning.md` *(CSOAgent + GuardianAgent)*
  2. `strategy_master/02_content_and_packaging.md` *(IdeationAgent + CMOAgent + CreativeDirectorAgent)*
  3. `strategy_master/03_scriptwriting_and_storytelling.md` *(ScriptwriterAgent + storytelling engines)*
  4. `strategy_master/04_visual_and_post_production.md` *(DesignerAgent + PostProductionAgent + studio/creative_agency)*
  5. `strategy_master/05_audience_and_distribution.md` *(CMOAgent + EngagementAgent + PublishingAgent)*
  6. `strategy_master/06_monetization_and_partnerships.md` *(MonetizationAgent + CSOAgent)*
  7. `strategy_master/07_data_and_iteration.md` *(CDOAgent + CSOAgent Kaizen loop)*
- **FR-013 (Deterministic Offline / Test Support)**: `tools/generate_7_strategies.py` MUST support both live Gemini generation and deterministic offline synthesis for unit testing without external API calls.

---

## 4. Measurable Success Criteria

- **SC-001 (Zero Broken Imports)**: 100% of legacy `studio.agents.*` imports across `tools/` and `tests/` resolve cleanly via `studio/agents/__init__.py` while zero duplicate agent `.py` files remain in `studio/agents/`.
- **SC-002 (Pipeline Ordering Verification)**: Automated tests verify `STATE_0` $\rightarrow$ `STATE_1` (before research) $\rightarrow$ `STATE_2` (`.ogg` Voice DNA) $\rightarrow$ `STATE_3` (max-2 Guardian retry loop + sequential `VirtualDirectorAgent` post-approval) $\rightarrow$ `STATE_4` $\rightarrow$ `STATE_5`.
- **SC-003 (Strategy Suite Completeness)**: Running `tools/generate_7_strategies.py` produces all 7 non-empty Markdown documents `strategy_master/01_*.md` through `07_*.md`.
- **SC-004 (Full Regression Pass)**: All existing and newly added unit/contract tests pass with 0 failures after refactoring.

---

## 5. Phased Implementation Checklist Summary

Full task breakdown is tracked in [`specs/005-hawadeet-os-v5/tasks.md`](005-hawadeet-os-v5/tasks.md):
- **Phase 1**: Agent & Directory Consolidation (`agents/`, `studio/agents/__init__.py` shim, `.agents/agents/` sync)
- **Phase 2**: State Contracts & 5-State Pipeline Re-Sequencing (`studio/contracts/state.py`, `state_manager.py`, `pipeline.py`, `DidaAgent` Voice DNA, Guardian retry loop, sequential `VirtualDirectorAgent`)
- **Phase 3**: Unified Post-Production & Creative Agency Bridge (`STATE_4` + `package_season0_episode.py` + `watcher.py`)
- **Phase 4**: The 7 Creator Strategies Suite (`tools/generate_7_strategies.py` + `strategy_master/01..07.md`)
- **Phase 5**: Unit/Contract Tests & Full Regression Verification
