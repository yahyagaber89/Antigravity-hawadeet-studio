# Tasks: Autonomous Executive C-Suite Multi-Agent Network

**Input**: Design documents from `/specs/003-executive-csuite/`  
**Prerequisites**: [plan.md](./plan.md) (required), [spec.md](./spec.md) (required for user stories), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/)

---

## Format: `- [X] [ID] [P?] [Story?] Description with file path`

- **Checkbox**: `- [X]` markdown checkbox
- **[ID]**: Sequential task identifier (`T001`, `T002`, ...)
- **[P]**: Can run in parallel (different files, no blocking dependencies)
- **[Story]**: Maps task to user story (`[US1]`, `[US2]`, `[US3]`, `[US4]`, `[US5]`, `[US6]`). Omitted for Setup, Foundational, and Polish phases.
- Exact file paths included in all task descriptions.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize directory layout, schemas, and shared workspace prerequisites for C-Suite agents.

- [X] T001 [P] Initialize C-Suite agent and test directory structure in studio/agents/ and tests/contract/
- [X] T002 [P] Verify Draft-07 JSON schemas in specs/003-executive-csuite/contracts/ against sample payloads

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core data models, schema validators, and state machine hooks required by all executive agents.

**⚠️ CRITICAL**: No user story implementation can begin until this foundational phase is complete.

- [X] T003 [P] Define Pydantic v2 data models for all 7 C-Suite contracts in studio/contracts/csuite.py
- [X] T004 [P] Extend JSON schema validation engine for C-Suite contracts in studio/contracts/validator.py
- [X] T005 Extend pipeline state machine to support C-Suite lifecycle states and HITL veto gates in studio/orchestrator/state_manager.py

**Checkpoint**: Foundational models, validators, and state machine ready. User story implementation can begin.

---

## Phase 3: User Story 1 - Executive Command, Briefing & Gatekeeping via Dida (Priority: P1) 🎯 MVP

**Goal**: Provide Yahya with an effortless mobile-first executive gateway on WhatsApp/Chat that translates natural language into structured agent commands, delivers scannable bulleted briefings with a single decision CTA, and handles 1-click approvals for HITL gates.

**Independent Test**: Pass simulated founder voice notes/texts and raw agent payloads to Dida; assert generation of valid `system_routing_command.json` payloads and clean `whatsapp_message_payload.md` briefings.

### Tests for User Story 1 ⚠️
- [X] T006 [P] [US1] Create contract test for Dida routing commands and WhatsApp briefs in tests/contract/test_dida_contract.py

### Implementation for User Story 1
- [X] T007 [P] [US1] Implement natural language parsing and routing command generator in studio/agents/dida.py
- [X] T008 [US1] Implement mobile digest formatter (whatsapp_message_payload.md) with single decision CTAs in studio/agents/dida.py
- [X] T009 [US1] Implement Human-in-the-Loop (HITL) gatekeeper and bottleneck monitoring in studio/agents/dida.py
- [X] T010 [P] [US1] Unit test Dida command parsing, mobile digests, and gate approvals in tests/unit/test_dida_agent.py

**Checkpoint**: User Story 1 (Dida) is independently functional and testable.

---

## Phase 4: User Story 2 - Strategic Intelligence, Kaizen Optimization & Data Telemetry (CSO + CDO) (Priority: P1) 🎯 MVP

**Goal**: Ingest YouTube channel analytics and competitor growth into an objective CDO telemetry scorecard, and synthesize this telemetry via the CSO into quarterly OKRs, `season_theme`, Blue Ocean positioning, and concrete `the_kaizen_directive` micro-optimizations.

**Independent Test**: Supply mock YouTube retention curves with viewer drop-offs; assert that CDO outputs `analytics_payload.json` and `executive_dashboard.md`, and that CSO consumes the payload to generate actionable Kaizen directives in `strategic_roadmap.json`.

### Tests for User Story 2 ⚠️
- [X] T011 [P] [US2] Create contract test for CDO telemetry and dashboard in tests/contract/test_cdo_contract.py
- [X] T012 [P] [US2] Create contract test for CSO strategic roadmap in tests/contract/test_cso_contract.py

### Implementation for User Story 2
- [X] T013 [P] [US2] Implement CDO Agent for retention drop-off diagnosis and scorecard generation in studio/agents/cdo.py
- [X] T014 [US2] Implement CSO Agent for roadmap generation, Kaizen directives, and OKR modeling in studio/agents/cso.py
- [X] T015 [P] [US2] Unit test CDO telemetry parsing and executive dashboard in tests/unit/test_cdo_agent.py
- [X] T016 [P] [US2] Unit test CSO Kaizen synthesis and Blue Ocean differentiation in tests/unit/test_cso_agent.py

**Checkpoint**: User Stories 1 and 2 operate together as the complete core MVP executive loop.

---

## Phase 5: User Story 3 - Institutional Quality, Legal Audit & Fair Use Firewall (The Guardian) (Priority: P2)

**Goal**: Protect brand reputation and eliminate legal risks by auditing scripts for defamation, replacing actionable claims with verified SEC/EGX regulatory disclosures, enforcing educational Fair Use (blocking commercial stock and artificial animations per Law 2), and verifying the Societal Value Test.

**Independent Test**: Pass a legally risky script with commercial image prompts into The Guardian; assert rejection (`approved: false`), factual filing rewrites, and Fair Use enforcement in `compliance_audit_report.json`.

### Tests for User Story 3 ⚠️
- [X] T017 [P] [US3] Create contract test for Guardian compliance audit report in tests/contract/test_guardian_contract.py

### Implementation for User Story 3
- [X] T018 [US3] Implement defamation detection and regulatory filing neutralization in studio/agents/guardian.py
- [X] T019 [US3] Implement Fair Use visual prompt audit (Wikimedia open-source mandate & static portrait check) in studio/agents/guardian.py
- [X] T020 [US3] Implement Societal Value Test and empirical citation validator in studio/agents/guardian.py
- [X] T021 [P] [US3] Unit test Guardian defamation neutralization, Fair Use checks, and Societal Value audit in tests/unit/test_guardian_agent.py

**Checkpoint**: The Guardian functions as an independent, uncompromising compliance and quality firewall.

---

## Phase 6: User Story 4 - Omnichannel Marketing, Content Atomization & Syndication (CMO) (Priority: P2)

**Goal**: Atomize approved masterclass scripts into a synchronized cross-platform marketing calendar across LinkedIn, X/Twitter, Facebook/Instagram, and the newsletter, tightly coordinated with the 5 weekday shorts release dates.

**Independent Test**: Feed an approved `production_script.json` to the CMO; assert output of `marketing_calendar.json` with multi-platform posts synchronized to shorts timestamps and `competitor_marketing_report.md`.

### Tests for User Story 4 ⚠️
- [X] T022 [P] [US4] Create contract test for CMO marketing calendar and syndication in tests/contract/test_cmo_contract.py

### Implementation for User Story 4
- [X] T023 [US4] Implement CMO script atomization engine (LinkedIn carousels, Twitter threads, newsletter) in studio/agents/cmo.py
- [X] T024 [US4] Implement weekday short cross-platform synchronization and packaging audit (competitor_marketing_report.md) in studio/agents/cmo.py
- [X] T025 [P] [US4] Unit test CMO atomization, short synchronization, and competitor packaging in tests/unit/test_cmo_agent.py

**Checkpoint**: CMO produces synchronized cross-platform content atomization independently.

---

## Phase 7: User Story 5 - Community Empathy, Mentor Replies & Idea Mining (Engagement Agent) (Priority: P3)

**Goal**: Cultivate an inspired intellectual community by categorizing viewer sentiment, drafting warm mentor responses in smart Egyptian Arabic (عامية راقية) sounding like Professor Yahya for 1-click approval via Dida, and mining audience debates into 3 structured ideation seeds for weekday shorts.

**Independent Test**: Ingest sample comments; assert generation of `community_pulse.json` with sentiment breakdown, drafted Egyptian Arabic replies, and 3 high-quality `ideation_seeds`.

### Tests for User Story 5 ⚠️
- [X] T026 [P] [US5] Create contract test for Engagement community pulse in tests/contract/test_engagement_contract.py

### Implementation for User Story 5
- [X] T027 [US5] Implement audience sentiment categorization and toxic comment filtering in studio/agents/engagement.py
- [X] T028 [US5] Implement smart Egyptian Arabic mentor reply generator and ideation seed mining in studio/agents/engagement.py
- [X] T029 [P] [US5] Unit test Engagement sentiment analysis, mentor replies, and ideation seed routing in tests/unit/test_engagement_agent.py

**Checkpoint**: Engagement Agent operates as an independent community empathy and ideation generator.

---

## Phase 8: User Story 6 - High-Ticket B2B Sponsorships & Consulting Pipeline (Monetization Agent) (Priority: P3)

**Goal**: Build a high-ticket B2B pipeline targeting top MENA enterprise tech/fintech brands (Paymob, Tabby, Thndr), draft outbound pitch emails embedding CDO telemetry to prove empirical ROI, create advisory consulting CTAs, and strictly reject predatory or low-tier sponsors.

**Independent Test**: Supply target sponsor categories and CDO metrics; assert output of `monetization_campaign.json` with 5 qualified leads, empirical pitch emails, consulting CTAs, and zero unethical categories.

### Tests for User Story 6 ⚠️
- [X] T030 [P] [US6] Create contract test for Monetization campaign in tests/contract/test_monetization_contract.py

### Implementation for User Story 6
- [X] T031 [US6] Implement enterprise tech/fintech sponsor CRM pipeline and predatory sponsor filter in studio/agents/monetization.py
- [X] T032 [US6] Implement empirical ROI pitch email generator embedding CDO stats and LinkedIn consulting CTAs in studio/agents/monetization.py
- [X] T033 [P] [US6] Unit test Monetization CRM pipeline, outreach email generator, and brand safety filtering in tests/unit/test_monetization_agent.py

**Checkpoint**: Monetization Agent independently drives B2B sponsorship pipelines and advisory funnels.

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: System-wide integration, end-to-end multi-agent testing, quickstart verification, and documentation.

- [X] T034 Integrate C-Suite agent hooks, Dida command gateway, and Guardian veto firewall into studio/orchestrator/pipeline.py
- [X] T035 Create end-to-end multi-agent orchestration test in tests/integration/test_csuite_orchestration.py
- [X] T036 Run and verify all 4 quickstart scenarios in specs/003-executive-csuite/quickstart.md
- [X] T037 [P] Update C-Suite CLI reference and architecture documentation in docs/csuite_architecture.md

---

## Dependencies & Execution Order

### Phase Dependencies
- **Phase 1 (Setup)**: No dependencies — can start immediately.
- **Phase 2 (Foundational)**: Depends on Phase 1 — **BLOCKS all user stories**.
- **Phase 3 (US1 - Dida)**: Depends on Phase 2 — MVP foundation.
- **Phase 4 (US2 - CSO + CDO)**: Depends on Phase 2 — MVP intelligence core. Integrates with US1 via Dida for dashboards.
- **Phase 5 (US3 - The Guardian)**: Depends on Phase 2 — Integrates with production scripts from Core Studio Pipeline.
- **Phase 6 (US4 - CMO)**: Depends on Phase 2 — Consumes approved scripts and coordinates with weekday shorts.
- **Phase 7 (US5 - Engagement)**: Depends on Phase 2 — Feeds ideation seeds to Ideation Agent and drafted replies to Dida.
- **Phase 8 (US6 - Monetization)**: Depends on Phase 2 — Consumes CDO telemetry for pitch emails.
- **Phase 9 (Polish)**: Depends on completion of all desired user story phases.

### User Story Dependencies
- **US1 (Dida)**: Independent after Foundational.
- **US2 (CSO + CDO)**: Independent after Foundational. Can run in parallel with US1.
- **US3 (The Guardian)**: Independent after Foundational.
- **US4 (CMO)**: Independent after Foundational.
- **US5 (Engagement)**: Independent after Foundational.
- **US6 (Monetization)**: Independent after Foundational (benefits from US2 CDO payload).

---

## Parallel Execution Opportunities

### Setup & Foundational (Phases 1 & 2)
```bash
# Launch schema verification and directory setup together:
Task T001: Initialize directory structure in studio/agents/ and tests/contract/
Task T002: Verify Draft-07 JSON schemas in specs/003-executive-csuite/contracts/

# Launch Pydantic models and validator extension together:
Task T003: Define Pydantic v2 data models in studio/contracts/csuite.py
Task T004: Extend JSON schema validation engine in studio/contracts/validator.py
```

### User Story 1 (Dida)
```bash
# Parallel tests and command parsing:
Task T006: Create contract test in tests/contract/test_dida_contract.py
Task T007: Implement natural language parsing in studio/agents/dida.py
```

### User Story 2 (CSO + CDO)
```bash
# Parallel contract tests and agent scaffolds:
Task T011: Contract test in tests/contract/test_cdo_contract.py
Task T012: Contract test in tests/contract/test_cso_contract.py
Task T013: Implement CDO Agent in studio/agents/cdo.py
```

### User Stories 3, 4, 5, 6 (Parallel Cross-Agent Development)
Once Phase 2 is complete, different agents can be implemented concurrently:
- Developer/Agent A: US3 (The Guardian) `studio/agents/guardian.py`
- Developer/Agent B: US4 (CMO) `studio/agents/cmo.py`
- Developer/Agent C: US5 (Engagement) `studio/agents/engagement.py`
- Developer/Agent D: US6 (Monetization) `studio/agents/monetization.py`

---

## Implementation Strategy

### MVP First (Phases 1, 2, 3, 4)
1. Complete **Phase 1: Setup** (T001–T002).
2. Complete **Phase 2: Foundational** (T003–T005) — unblocks all stories.
3. Complete **Phase 3: User Story 1 (Dida)** (T006–T010) — establishes mobile founder gateway.
4. Complete **Phase 4: User Story 2 (CSO + CDO)** (T011–T016) — establishes closed-loop data & strategy.
5. **STOP and VALIDATE**: Test Dida and CSO+CDO independently. This delivers the core operational MVP.

### Incremental Delivery (Phases 5 through 9)
1. Add **Phase 5 (US3 - The Guardian)**: Legal & defamation firewall safeguards production.
2. Add **Phase 6 (US4 - CMO)**: Omnichannel syndication expands distribution.
3. Add **Phase 7 (US5 - Engagement)**: Community empathy engine mines audience ideas.
4. Add **Phase 8 (US6 - Monetization)**: B2B sponsorship CRM drives enterprise monetization.
5. Complete **Phase 9 (Polish)**: End-to-end integration and pipeline verification.

