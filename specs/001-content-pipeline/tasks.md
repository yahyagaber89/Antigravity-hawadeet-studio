# Tasks: Automated Studio Content Pipeline & Data Contracts

**Input**: Design documents from `specs/001-content-pipeline/` (`spec.md`, `plan.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`) and `TASKS.docx`.  
**Prerequisites**: `spec.md` (v1.1.0 with 5 weekday shorts), `plan.md`, `research.md`, `data-model.md`, `contracts/`.  
**Organization**: Tasks are grouped by user story / workflow phase to enable independent implementation, testing, and incremental delivery.

---

## Format: `- [ ] [ID] [P?] [Story?] Description with file path`

- **[P]**: Can run in parallel (different files, no direct dependency on incomplete tasks)
- **[Story]**: Mapped user story (`[US1]` through `[US6]`)
- Every task includes an explicit, actionable file path

---

## Phase 1: Setup (Shared Infrastructure & Environment)

**Purpose**: Project initialization, dependency management, and directory scaffolding.

- [X] T001 Create core project structure per implementation plan in `studio/orchestrator/`, `studio/agents/`, `studio/contracts/`, `studio/utils/`, `tests/unit/`, `tests/contract/`, and `tests/integration/`
- [X] T002 Initialize Python environment configuration and dependencies (`pydantic>=2.0`, `jsonschema>=4.0`, `watchdog>=3.0`, `google-api-python-client>=2.0`, `pytest>=8.0`, `openai-whisper`, `matplotlib`) in `pyproject.toml`
- [X] T003 [P] Configure code formatting, typing rules, and pytest configurations in `pyproject.toml`

---

## Phase 2: Foundational (Data Contracts & Core Validation Engine)

**Purpose**: Establish data layer and schemas required across all agents and orchestrators.

**⚠️ CRITICAL**: Must be completed before agent logic or state transitions are executed.

- [X] T004 [P] Implement Pydantic v2 data models for `EpisodePitch` and `PitchCandidate` matching schema v1.1 in `studio/contracts/pitch.py`
- [X] T005 [P] Implement Pydantic v2 data models for `CaseDossier` and 5 extraction zones in `studio/contracts/dossier.py`
- [X] T006 [P] Implement Pydantic v2 data models for `ProductionScript`, `ScriptBlock`, and 11 `shorts_extraction_marker` enums in `studio/contracts/script.py`
- [X] T007 [P] Implement Pydantic v2 data models for `PipelineState` and gate approvals in `studio/contracts/state.py`
- [X] T008 Implement unified Draft-07 JSON Schema validation engine in `studio/contracts/validator.py` referencing `specs/001-content-pipeline/contracts/`
- [X] T009 Implement state manager with atomic JSON persistence for `.specify/pipeline_state.json` in `studio/orchestrator/state_manager.py`

**Checkpoint**: Foundation ready — contract models and validation engines operational.

---

## Phase 3: User Story 1 - Seasonal Pitch Ideation & Screening (Priority: P1) 🎯 MVP

**Goal**: Automatically scan trends/news and generate batches of 3–5 candidate episode pitches conforming to `episode_pitch.json` for executive approval.

**Independent Test**: Can be tested independently by running `studio/agents/ideation.py` with a sample season theme and validating that the output matches `contracts/episode-pitch.schema.json`.

### Tests for User Story 1
- [X] T010 [P] [US1] Create contract test for `EpisodePitch` validation in `tests/contract/test_pitch_contract.py`

### Implementation for User Story 1
- [X] T011 [P] [US1] Implement Google Trends and MENA financial RSS news aggregator tool with Friday 11:00 AM cron and manual CLI trigger in `studio/agents/ideation.py`
- [X] T012 [US1] Implement Ideation Agent story synthesis logic mapping case studies to academic business frameworks in `studio/agents/ideation.py`
- [X] T013 [US1] Add automated pre-save validation hook enforcing `contracts/episode-pitch.schema.json` v1.1 in `studio/agents/ideation.py`

**Checkpoint**: User Story 1 delivers an independent MVP for weekly ideation.

---

## Phase 4: User Story 2 - Deep Research & Case Dossier Assembly (Priority: P1)

**Goal**: Transform an approved `pitch_id` into an audited, SEC/EGX-grounded Case Dossier (`case_dossier.md`) with 5 designated micro-content extraction zones.

**Independent Test**: Can be tested independently by feeding an approved pitch ID to `studio/agents/research.py` and asserting the generated dossier satisfies Section 3 quantitative proofs and 5-zone extraction.

### Tests for User Story 2
- [X] T014 [P] [US2] Create contract test for `CaseDossier` structure and 5 extraction zones in `tests/contract/test_dossier_contract.py`

### Implementation for User Story 2
- [X] T015 [P] [US2] Implement SEC EDGAR / EGX corporate disclosures and investor relations scraping utility in `studio/agents/research.py`
- [X] T016 [US2] Implement research synthesis engine enforcing quantitative financial data points and zero hallucination in `studio/agents/research.py`
- [X] T017 [US2] Implement 5-zone dual-source micro-content extraction logic (3 in-episode + 2 on-set bespoke) with anti-overlap checks in `studio/agents/research.py`
- [X] T018 [US2] Implement context-grounding audit check verifying quantitative citations before finalizing dossier in `studio/agents/research.py`

**Checkpoint**: User Story 2 generates verified research dossiers ready for production.

---

## Phase 5: User Story 3 - Teleprompter Scripting & Virtual Director (Priority: P2)

**Goal**: Concurrently generate the Egyptian Arabic teleprompter script (`production_script.json` with 5 tagged shorts) and the Virtual Director physical studio blueprint (COOPIC speedlite umbrellas and JOUNIVO lapel mic).

**Independent Test**: Can be tested independently by running `scriptwriter.py` and `virtual_director.py` against a test dossier, verifying dialect purity (zero slang) and schema adherence.

### Tests for User Story 3
- [X] T019 [P] [US3] Create contract test for `ProductionScript` blocks and 5 shorts markers in `tests/contract/test_script_contract.py`
- [X] T020 [P] [US3] Create unit tests for Egyptian Arabic dialect linter in `tests/unit/test_dialect_linter.py`

### Implementation for User Story 3
- [X] T021 [P] [US3] Implement Egyptian Arabic dialect linter and street slang lexical blacklist filter in `studio/utils/dialect_linter.py`
- [X] T022 [US3] Implement Scriptwriter Agent generating 5-phase teleprompter prose (25–30 min pacing), 3 in-episode shorts tags, and 2 bespoke shoot blocks with strict anti-duplication linter in `studio/agents/scriptwriter.py`
- [X] T023 [P] [US3] Implement Virtual Director calculation engine for COOPIC umbrella angles and JOUNIVO lapel placement in `studio/agents/virtual_director.py`
- [X] T024 [US3] Implement parallel execution handler to concurrently dispatch Scriptwriter and Virtual Director agents in `studio/orchestrator/pipeline.py`

**Checkpoint**: User Story 3 provides production-ready scripts and studio call sheets.

---

## Phase 6: User Story 4 - Executive Orchestrator & State Machine (Priority: P2)

**Goal**: Orchestrate the 6-state DAG execution flow with automated state persistence and interactive human-in-the-loop approval gates.

**Independent Test**: Can be tested by executing state transitions in `studio/orchestrator/pipeline.py` and asserting that execution halts at unapproved gates.

### Tests for User Story 4
- [X] T025 [P] [US4] Create contract test for pipeline state transitions and gate enforcement in `tests/contract/test_state_contract.py`

### Implementation for User Story 4
- [X] T026 [US4] Implement Directed Acyclic Graph (DAG) state machine in `studio/orchestrator/pipeline.py` defining transitions for States 1 through 6
- [X] T027 [US4] Implement interactive CLI approval gates for Gate 1 (Pitch), Gate 2 (Dossier), and Gate 3 (Script) in `studio/orchestrator/pipeline.py`

**Checkpoint**: User Story 4 controls safe, validated state progression across the pipeline.

---

## Phase 7: User Story 5 - Asset Engine Bridge & Filmora NLE Export (Priority: P3)

**Goal**: Monitor watched directory for raw camera drops, align timestamps using Whisper, slice 5 vertical 9:16 shorts, and export a ready-to-edit Filmora XML timeline.

**Independent Test**: Can be tested independently with a sample video clip, verifying that `filmora_xml.py` outputs a valid FCPXML project file with 16:9 main track and five 9:16 sequences.

### Tests for User Story 5
- [X] T028 [P] [US5] Create unit test for Filmora XML timeline generation in `tests/unit/test_filmora_xml.py`

### Implementation for User Story 5
- [X] T029 [P] [US5] Implement FCPXML / Filmora project generator in `studio/utils/filmora_xml.py` supporting 16:9 master sequence and 5 vertical 9:16 sequences
- [X] T030 [US5] Implement dual-system audio waveform sync (camera scratch to JOUNIVO `.wav`) and Whisper `medium` transcription alignment in `studio/agents/asset_engine.py`
- [X] T031 [P] [US5] Implement file system watcher using `watchdog` to detect raw camera video files in `studio/orchestrator/watcher.py`
- [X] T032 [US5] Wire automated trigger from raw footage detection to Filmora XML timeline assembly in `studio/agents/asset_engine.py`

**Checkpoint**: User Story 5 eliminates manual timeline cutting by producing pre-assembled Filmora projects.

---

## Phase 8: User Story 6 - Automated Publishing Pipeline (Priority: P3)

**Goal**: Monitor watched directory for exported Filmora renders, package SEO payloads from the script, and publish the 30-minute episode and 5 weekday shorts via YouTube Data API v3.

**Independent Test**: Can be tested using mock upload credentials, asserting proper formation of titles, chapters, Arabic tags, and scheduling parameters.

### Implementation for User Story 6
- [X] T033 [P] [US6] Implement YouTube Data API v3 client with OAuth 2.0 authentication and resumable upload support in `studio/utils/youtube_client.py`
- [X] T034 [US6] Implement SEO metadata compiler (chapters, tags, descriptions) and thumbnail compositor (`thumbnail.jpg` + override) in `studio/agents/publishing.py`
- [X] T035 [US6] Implement publishing watcher detecting final Filmora `.mp4` export and scheduling Friday 3:00 PM long-form + 5 weekday shorts in `studio/agents/publishing.py`

**Checkpoint**: User Story 6 completes the end-to-end autonomous distribution loop.

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: System integration verification, runbook documentation, and end-to-end rehearsal.

- [X] T036 [P] Create end-to-end integration test validating multi-stage handoffs in `tests/integration/test_pipeline_flow.py`
- [X] T037 Run and verify all scenarios in `specs/001-content-pipeline/quickstart.md`
- [X] T038 [P] Create studio operational CLI documentation and runbook in `README.md`

---

## Dependencies & Execution Order

```mermaid
flowchart TD
    subgraph Setup["Phase 1: Setup"]
        T001["T001: Scaffolding"] --> T002["T002: Dependencies"]
        T002 --> T003["T003: Linting [P]"]
    end

    subgraph Foundational["Phase 2: Foundational Contracts"]
        T003 --> T004["T004: Pitch Model [P]"]
        T003 --> T005["T005: Dossier Model [P]"]
        T003 --> T006["T006: Script Model [P]"]
        T003 --> T007["T007: State Model [P]"]
        T004 & T005 & T006 & T007 --> T008["T008: Schema Validator"]
        T008 --> T009["T009: State Manager"]
    end

    subgraph US1["Phase 3: US1 Ideation (P1 - MVP)"]
        T009 --> T010["T010: Pitch Contract Test [P]"]
        T009 --> T011["T011: RSS/Trends Tool [P]"]
        T010 & T011 --> T012["T012: Ideation Agent"]
        T012 --> T013["T013: Pitch Validator Hook"]
    end

    subgraph US2["Phase 4: US2 Research (P1)"]
        T013 --> T014["T014: Dossier Contract Test [P]"]
        T013 --> T015["T015: SEC/EGX Scraper [P]"]
        T014 & T015 --> T016["T016: Research Engine"]
        T016 --> T017["T017: 5 Shorts Zones"]
        T017 --> T018["T018: Grounding Audit"]
    end

    subgraph US3["Phase 5: US3 Script & Director (P2)"]
        T018 --> T019["T019: Script Contract Test [P]"]
        T018 --> T020["T020: Dialect Test [P]"]
        T020 --> T021["T021: Dialect Linter [P]"]
        T019 & T021 --> T022["T022: Scriptwriter Agent"]
        T018 --> T023["T023: Virtual Director [P]"]
        T022 & T023 --> T024["T024: Parallel Dispatcher"]
    end

    subgraph US4["Phase 6: US4 Orchestrator (P2)"]
        T009 --> T025["T025: State Test [P]"]
        T024 & T025 --> T026["T026: DAG State Machine"]
        T026 --> T027["T027: Approval Checkpoints"]
    end

    subgraph US5["Phase 7: US5 Asset Engine (P3)"]
        T027 --> T028["T028: Filmora Test [P]"]
        T028 --> T029["T029: Filmora XML Gen [P]"]
        T027 --> T030["T030: Whisper Alignment"]
        T027 --> T031["T031: Watchdog Listener [P]"]
        T029 & T030 & T031 --> T032["T032: Assembly Bridge"]
    end

    subgraph US6["Phase 8: US6 Publishing (P3)"]
        T032 --> T033["T033: YouTube Client [P]"]
        T032 --> T034["T034: SEO Compiler"]
        T033 & T034 --> T035["T035: Publishing Watcher"]
    end

    subgraph Polish["Phase 9: Polish"]
        T035 --> T036["T036: Integration Test [P]"]
        T036 --> T037["T037: Quickstart Verify"]
        T037 --> T038["T038: Runbook Documentation [P]"]
    end
```

---

## Parallel Opportunities by Phase

```text
Phase 1 (Setup):
  - T003 (Linting) can run in parallel with T002 (Dependencies).

Phase 2 (Foundational):
  - T004, T005, T006, T007 (Pydantic models) can all be built in parallel.

Phase 3 (User Story 1):
  - T010 (Contract test) and T011 (Trends tool) can run in parallel.

Phase 4 (User Story 2):
  - T014 (Dossier test) and T015 (SEC/EGX scraper) can run in parallel.

Phase 5 (User Story 3):
  - T019 (Script test), T020 (Dialect test), T021 (Dialect linter), and T023 (Virtual Director) can all be built in parallel.

Phase 7 (User Story 5):
  - T028 (Filmora test), T029 (Filmora generator), and T031 (Watchdog listener) can run in parallel.
```

---

## Implementation Strategy (MVP & Incremental Delivery)

1. **Milestone 1: Foundation & Data Layer (Phases 1 & 2)**
   - Complete project scaffolding, Pydantic contracts, and unified JSON schema validator.
2. **Milestone 2: MVP — Weekly Ideation Loop (Phase 3)**
   - Test and deploy User Story 1. Generates 3–5 validated pitches each Sunday.
3. **Milestone 3: Empirical Research Dossiers (Phase 4)**
   - Add User Story 2. Transcribes approved pitches into audited dossiers with 5 extraction zones.
4. **Milestone 4: Scripting, Dialect Control & Studio Directives (Phases 5 & 6)**
   - Add User Stories 3 & 4. Generates Egyptian Arabic teleprompter prose with zero slang, virtual director lighting, and orchestrates human sign-off gates.
5. **Milestone 5: Post-Production & Publishing Automation (Phases 7 & 8)**
   - Add User Stories 5 & 6. Automates Whisper transcription, Filmora XML export (16:9 + 5 vertical 9:16 shorts), and YouTube syndication.

