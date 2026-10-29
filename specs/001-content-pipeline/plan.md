# Implementation Plan: Automated Studio Content Pipeline & Data Contracts

**Branch**: `001-content-pipeline` | **Date**: 2026-10-29 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/001-content-pipeline/spec.md`, `The Antigravity Workflow Topology.docx`, and `.specify/memory/constitution.md`.

---

## Summary

The **Automated Studio Content Pipeline** operationalizes the 6-state workflow topology for the *Hawadeet Business (حواديت بيزنس)* automated YouTube studio. The technical approach couples an event-driven Antigravity agent orchestrator with strict Pydantic v2 / JSON Schema validation across all stage transitions:
1. **Scheduled Ideation**: Weekly cron scans Google Trends & MENA financial news $\rightarrow$ outputs `episode_pitch.json` (3–5 pitches).
2. **Empirical Research**: Scraping global stock market disclosures (SEC, EGX) $\rightarrow$ compiles audited `case_dossier.md` enforcing academic DBA-level rigor (no hallucinations).
3. **Parallel Production**: Concurrently generates `production_script.json` (Egyptian Arabic teleprompter text, delivery cues, 5 tagged weekday shorts) and Virtual Director blueprints (COOPIC speedlite flash umbrellas, JOUNIVO lapel placement, fixed A-cam punch-ins).
4. **Physical Shoot**: Host Yahya shoots solo on set $\rightarrow$ drops raw video into watched directory.
5. **Automated Assembly**: Whisper audio alignment $\rightarrow$ slices 5 vertical 9:16 shorts $\rightarrow$ exports pre-assembled Wondershare Filmora XML timeline (`.xml`) for 15-minute executive review.
6. **Publishing**: Filmora export detection $\rightarrow$ packages SEO payload $\rightarrow$ automated YouTube upload (30-min episode + 5 shorts scheduled one per weekday) via YouTube Data API.

---

## Technical Context

**Language/Version**: Python 3.11+ (executed via `uv`)  
**Primary Dependencies**: `pydantic` (v2), `jsonschema`, `openai-whisper`, `google-api-python-client`, `matplotlib`, `watchdog`  
**Storage**: Local file system (JSON schemas, Markdown dossiers, FCPXML project files, raw and rendered video assets) + Git tracking  
**Testing**: `pytest`, `jsonschema` contract test suites, dialect purity linter  
**Target Platform**: Windows 11 / PowerShell 5.1+ in Antigravity Agentic IDE workspace  
**Project Type**: Multi-Agent Orchestrated Pipeline & Studio CLI  
**Performance Goals**: <5s schema validation, accurate 25–30 min teleprompter pacing calculation, 45–60s bounds per extracted short  
**Constraints**: Zero financial hallucinations (mandatory audited source citations), strict Egyptian Arabic educator register (zero street slang), exact physical hardware alignment (COOPIC umbrellas, JOUNIVO dual lapels, fixed solo A-cam)  
**Scale/Scope**: 1 weekly flagship 25–30 min masterclass episode + 5 syndicated vertical shorts per production cycle (one per weekday)  

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-checked post-Phase 1 design.*

| Principle / Rule | Compliance Mechanism | Status |
| :--- | :--- | :---: |
| **I. Truth Grounding & Zero Hallucination** | Dossier requires audited SEC/EGX citations in Section 3; automated grounding check verifies quantitative proofs before Gate 2 approval. | **PASS** |
| **II. Schema Strictness & Inter-Agent Contracts** | All stage interfaces formalized with JSON Schema Draft-07 (`contracts/episode-pitch.schema.json`, `case-dossier.schema.json`, `production-script.schema.json`, `pipeline-state.schema.json`). | **PASS** |
| **III. Narrative DNA (25–30 Min Arc)** | Script blocks partitioned across all 5 mandatory phases (Hook, Genesis, Core Arc, Resolution, Masterclass) with word-count duration calibration. | **PASS** |
| **IV. Embedded Micro-Content (Shorts Pipeline)** | Exact pairing of `SHORT_1_START` through `SHORT_5_END` tags for 5 standalone 45–60s vertical segments with 9:16 reframe & captions scheduled one per weekday. | **PASS** |
| **V. Virtual Director Studio Constraints** | Call sheet explicitly models COOPIC speedlite flash umbrellas, JOUNIVO lapel placement, and fixed A-cam digital punch-in scaling. | **PASS** |
| **VI. Human-in-the-Loop Governance** | 5 discrete gates requiring Yahya's sign-off before downstream state progression. | **PASS** |

*Result: All constitutional principles satisfied with zero violations.*

---

## Project Structure

### Documentation & Design Artifacts (this feature)

```text
specs/001-content-pipeline/
├── spec.md                  # Feature specification & requirements
├── checklists/
│   └── requirements.md      # Specification quality checklist
├── plan.md                  # Implementation plan (this file)
├── research.md              # Phase 0 technology & architecture decisions
├── data-model.md            # Phase 1 domain entities & state transition matrix
├── quickstart.md            # Phase 1 end-to-end validation guide
└── contracts/               # Phase 1 formal interface schemas
    ├── episode-pitch.schema.json
    ├── case-dossier.schema.json
    ├── production-script.schema.json
    ├── pipeline-state.schema.json
    └── filmora-timeline.contract.md
```

### Source Code Layout (Repository Implementation)

```text
studio/
├── orchestrator/            # State machine & workflow coordination
│   ├── __init__.py
│   ├── pipeline.py          # 6-state orchestrator engine
│   ├── state_manager.py     # State persistence (.specify/pipeline_state.json)
│   └── watcher.py           # Watchdog directory listener (State 4 -> 5, State 5 -> 6)
├── agents/                  # Agent logic and specialized prompts
│   ├── __init__.py
│   ├── ideation.py          # Google Trends & MENA financial news scraper (State 1)
│   ├── research.py          # SEC/EGX filing scraper & dossier compiler (State 2)
│   ├── scriptwriter.py      # Egyptian Arabic teleprompter generator (State 3)
│   ├── virtual_director.py  # COOPIC umbrella & JOUNIVO mic call sheet calculator (State 3)
│   ├── asset_engine.py      # Whisper aligner & Filmora XML exporter (State 5)
│   └── publishing.py        # YouTube Data API upload coordinator (State 6)
├── contracts/               # Pydantic v2 data models matching JSON schemas
│   ├── __init__.py
│   ├── pitch.py
│   ├── dossier.py
│   ├── script.py
│   └── state.py
└── utils/                   # Shared validation and formatting tools
    ├── __init__.py
    ├── dialect_linter.py    # Egyptian Arabic slang & tone validator
    ├── filmora_xml.py       # Apple FCPXML / Filmora project generator
    └── youtube_client.py    # Google API Client authentication & upload helper

tests/
├── unit/                    # Unit tests for linters, calculators, and parsers
├── contract/                # Schema compliance tests for all JSON contracts
└── integration/             # Multi-stage handoff and state transition tests
```

**Structure Decision**: A modular single-project layout under `studio/` separating `orchestrator/` (state flow), `agents/` (generation & tooling), `contracts/` (Pydantic validation), and `utils/` (formatting & linting).

---

## Complexity Tracking

> No constitutional violations or unwarranted complexity introduced. Standard file-backed orchestration with zero external cloud database dependencies.

| Component | Why Needed | Simpler Alternative Rejected Because |
| :--- | :--- | :--- |
| File Watchers (`watchdog`) | Automates trigger from raw footage drop to Filmora timeline assembly. | Manual CLI execution requires host to remember flags and paths after physical shoot. |
| Filmora XML Generator | Allows 15-min human review in host's native NLE without waiting for programmatic renders. | Pure automated ffmpeg rendering cannot handle nuanced color grading and host cut preference. |
| Dialect Linter | Enforces smart Egyptian Arabic and prevents street slang leaks. | Relying solely on LLM temperature cannot guarantee 100% adherence to pedagogical register. |
