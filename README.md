# 🎬 Antigravity-hawadeet-studio — حواديت بيزنس (Hawadeet Business)

An autonomous, cloud-native, data-contract-driven content & executive studio built for **حواديت بيزنس (Hawadeet Business)**, hosted by **Dr. Yahya Gaber** (Business Teacher & Corporate Strategist). 

The studio transforms market intelligence into high-caliber, empirical 25–30 minute business documentary masterclasses paired with a **3+2 dual-source micro-content distribution engine** (5 weekday shorts with zero content overlap).

---

## 🏛️ Studio Governance & Purity Rules

All agents and pipelines operate under strict constitutional governance ratified in [`.specify/memory/constitution.md`](.specify/memory/constitution.md) (`v1.2.0`):

1. **Linguistic Purity**: All teleprompter prose is written in smart, entrepreneurial Egyptian Arabic (**عامية المثقفين ورجال الأعمال**). Street slang (e.g., *يا أسطى*, *طحن*, *روش*, *هبد*, *سرسجي*) is strictly filtered and forbidden.
2. **Empirical Fact Grounding**: 100% zero hallucination. Financial numbers, valuations, burn rates, and margin shifts are audited against regulatory filings (**SEC EDGAR Form 10-K/20-F**, **EGX disclosures**, or audited investor reports).
3. **Physical Hardware Blueprint**:
   - **Lighting**: COOPIC speedlite flash umbrellas on tripod stands (45° key bounce + soft fill at 2:1 ratio).
   - **Audio**: JOUNIVO dual-channel wireless lapels (clipped 18cm below chin, recorded as pristine external `.wav` at unity gain).
   - **Camera**: Solo fixed 4K camera with post-production digital punch-ins (1.0x master to 1.15x dramatic focus).
4. **3+2 Micro-Content Protocol**:
   - **Group A (3 In-Episode Extractions)**: Sliced directly from the 25–30 minute masterclass:
     - `SHORT_1`: The Hook & Catalyst (Opening paradox or shocking metric)
     - `SHORT_2`: The Catchy Dramatic Conflict (Boardroom fight, blunder, or cash burn crisis)
     - `SHORT_3`: The Strategic Recommendation (Distilled managerial takeaway)
   - **Group B (2 On-Set Bespoke Standalone Takes)**: Filmed on set immediately following the main episode:
     - `SHORT_4`: Theory in Simple Language (Framework explained via everyday metaphor)
     - `SHORT_5`: Reflection on a Current Trend (Connecting theory to active market events)
   - **Strict Anti-Overlap**: Zero verbatim repetition, duplicated arguments, or shared examples across all 5 shorts.

---

## 🔄 The 6-State Directed Acyclic Graph (DAG) Pipeline

```mermaid
flowchart LR
    State1["State 1: Ideation<br/>(Friday 11 AM)"] --> Gate1{Gate 1:<br/>Pitch Approval}
    Gate1 --> State2["State 2: Research<br/>(SEC/EGX Dossier)"]
    State2 --> Gate2{Gate 2:<br/>Dossier Audit}
    Gate2 --> State3["State 3: Parallel Prep<br/>(Script + Call Sheet)"]
    State3 --> Gate3{Gate 3:<br/>Script Sign-Off}
    Gate3 --> State4["State 4: Saturday Shoot<br/>(Drop in /raw_footage)"]
    State4 --> State5["State 5: Asset Engine<br/>(Whisper + Filmora XML)"]
    State5 --> Gate4{Gate 4:<br/>15m Edit Review}
    Gate4 --> State6["State 6: Publishing<br/>(Friday 3 PM + 5 Shorts)"]
```

| State | Role & Artifact | Human-in-the-Loop (HITL) Gate |
| :--- | :--- | :--- |
| **State 1: Scheduled Ideation** | Google Trends & MENA financial RSS scanner $\rightarrow$ `.specify/episode_pitch.json` | **Gate 1**: Yahya selects 1 of 3–5 pitches |
| **State 2: Empirical Research** | SEC EDGAR & EGX disclosure scraper $\rightarrow$ `.specify/case_dossier.md` & `.json` | **Gate 2**: Yahya audits financial proofs |
| **State 3: Parallel Production** | Scriptwriter & Virtual Director concurrent dispatch $\rightarrow$ `.specify/production_script.json` | **Gate 3**: Yahya signs off on teleprompter prose |
| **State 4: Physical Studio Shoot** | Yahya films Saturday shoot; drops raw `.mp4` into `media/raw_footage/` (or Google Drive) | Folder watcher triggers State 5 |
| **State 5: Automated Assembly** | Dual-system audio sync, Whisper speech alignment, 5 shorts slicing $\rightarrow$ Filmora XML | **Gate 4**: Yahya spends ~15 mins in Filmora |
| **State 6: Publishing** | YouTube Data API v3: Friday 3:00 PM long-form upload + 5 weekday shorts | **Gate 5**: Autonomous syndication & completion |

---

## ☁️ Antigravity Cloud & Local Quickstart

### 1. Cloud Environment Setup (Linux / Antigravity VM)
Antigravity Cloud automatically executes [`.agents/environment.json`](.agents/environment.json) (`bash scripts/cloud_setup.sh`) on VM startup:
```bash
# Bootstrap fonts, directories, ffmpeg, and Python dependencies
bash scripts/cloud_setup.sh

# Run test suite
python3 -m pytest tests/
```

### 2. Local Workstation Setup (Windows PowerShell)
```powershell
uv venv --python 3.11
uv pip install -e ".[dev,audio,ai]"
$env:PYTHONPATH="." ; $env:PYTHONIOENCODING="utf-8"
.venv\Scripts\pytest tests/
```

---

## 💻 Studio Operational CLI Runbook

### Full Pipeline Orchestration (States 1–3 & C-Suite)
```bash
# Interactive run with human approval gates (Linux Cloud):
python3 -m studio.orchestrator.pipeline

# On-demand topic execution:
python3 -m studio.orchestrator.pipeline --topic "Swvl"

# Automated continuous run (auto-approves gates for testing):
python3 -m studio.orchestrator.pipeline --auto-approve --topic "Swvl"

# Launch Mission Control Web Dashboard (port 8085):
python3 tools/mission_control.py
```

### Running Individual Agents

#### 1. Ideation Agent (`studio/agents/ideation.py`)
Scans Google Trends (geo='EG') and regional business news (Zawya, Enterprise) to generate 3–5 pitches:
```powershell
.venv\Scripts\python -m studio.agents.ideation --topic "Fawry" --theme "Schools of Strategic Management"
```

#### 2. Research Agent (`studio/agents/research.py`)
Pulls regulatory filings and compiles the audited 7-section dossier:
```powershell
.venv\Scripts\python -m studio.agents.research --pitch-id "PITCH-2026-SWVL"
```

#### 3. Scriptwriter & Virtual Director Agents
Generates 25-minute Egyptian Arabic teleprompter prose with dialect linting and studio lighting call sheets:
```powershell
.venv\Scripts\python -m studio.agents.scriptwriter --duration 25
.venv\Scripts\python -m studio.agents.virtual_director --pitch-id "PITCH-2026-SWVL"
```

#### 4. Asset Engine Bridge (`studio/agents/asset_engine.py`)
Synchronizes dual-system audio, aligns Whisper speech segments, slices 5 shorts, and exports a Filmora project:
```powershell
.venv\Scripts\python -m studio.agents.asset_engine --video media/raw_footage/take_1.mp4 --audio media/raw_footage/lapel.wav
```
*Outputs: `media/filmora_exports/hawadeet_business_timeline.xml`.*

#### 5. Publishing Pipeline (`studio/agents/publishing.py`)
Compiles SEO tags, chapters, composites 1280x720 thumbnail (or loads `media/thumbnail_override.jpg`), and syndicates to YouTube:
```powershell
.venv\Scripts\python -m studio.agents.publishing --main-video media/filmora_exports/main_episode.mp4
```

---

## 📁 Repository Directory Structure

```text
Automated Video Production Studio/
├── .specify/                          # Spec Kit governance & live project state
│   ├── memory/constitution.md         # Ratified Studio Constitution (v1.2.0)
│   ├── episode_pitch.json             # State 1 pitch candidate manifest
│   ├── case_dossier.md                # State 2 audited empirical research dossier
│   ├── case_dossier.json              # State 2 companion structured data
│   ├── production_script.json         # State 3 teleprompter script & 5 shorts tags
│   └── pipeline_state.json            # State machine progress & gate approvals
├── specs/001-content-pipeline/        # Feature specification & contracts
│   ├── spec.md                        # Functional requirements (FR-001 to FR-020)
│   ├── plan.md                        # Architecture & topological design
│   ├── quickstart.md                  # Verification scenarios
│   ├── tasks.md                       # Complete task execution tracking
│   └── contracts/                     # Draft-07 JSON Schemas
├── studio/                            # Production Studio Source Code
│   ├── orchestrator/                  # Pipeline engine, state manager & folder watcher
│   │   ├── pipeline.py                # 6-state DAG dispatcher & HITL gates
│   │   ├── state_manager.py           # Atomic JSON state persistence
│   │   └── watcher.py                 # Watchdog filesystem monitor
│   ├── agents/                        # Autonomous Studio Agents
│   │   ├── ideation.py                # State 1: Trends & RSS news aggregator
│   │   ├── research.py                # State 2: SEC/EGX audited dossier compiler
│   │   ├── scriptwriter.py            # State 3: Egyptian Arabic teleprompter prose
│   │   ├── virtual_director.py        # State 3: COOPIC & JOUNIVO studio call sheet
│   │   ├── asset_engine.py            # State 5: Whisper aligner & shorts extractor
│   │   └── publishing.py              # State 6: SEO compiler & YouTube scheduler
│   ├── contracts/                     # Pydantic v2 data models & validation engine
│   │   ├── pitch.py                   # EpisodePitch & PitchCandidate models
│   │   ├── dossier.py                 # CaseDossier & 5 extraction zones models
│   │   ├── script.py                  # ProductionScript & 11 marker enums
│   │   ├── state.py                   # PipelineState & GateApprovals models
│   │   └── validator.py               # Draft-07 Schema validation engine
│   └── utils/                         # Helper engines
│       ├── dialect_linter.py          # Egyptian Arabic slang & dialect linter
│       ├── filmora_xml.py             # FCPXML / Filmora timeline generator
│       └── youtube_client.py          # YouTube Data API v3 resumable client
├── media/                             # Local studio media (git-ignored)
│   ├── raw_footage/                   # Watched folder for Saturday camera drops
│   └── filmora_exports/               # Watched folder for Filmora .mp4 exports
├── tests/                             # Automated test suites
│   ├── contract/                      # Schema adherence tests
│   ├── unit/                          # Dialect linter & Filmora XML unit tests
│   └── integration/                   # Full 6-state pipeline integration test
└── pyproject.toml                     # Python dependencies & tooling config
```

---

## 📅 Standard Production Week Calendar

| Day & Time | Phase | Operational Activity |
| :--- | :--- | :--- |
| **Friday 11:00 AM** | State 1 | Automated ideation cron scans Google Trends & news $\rightarrow$ 3–5 pitches generated. |
| **Friday 11:30 AM** | Gate 1 & State 2 | Yahya selects pitch; Research Agent scrapes SEC/EGX filings $\rightarrow$ dossier compiled. |
| **Friday 12:30 PM** | Gate 2 & State 3 | Yahya signs off on dossier; Scriptwriter & Virtual Director generate script + call sheet. |
| **Saturday Morning** | State 4 | Yahya records masterclass + 2 bespoke bonus takes on set; drops raw video into `/raw_footage`. |
| **Saturday Mid-day** | State 5 & Gate 4 | Asset Engine syncs audio, slices 5 shorts, and exports Filmora XML; Yahya conducts 15m edit. |
| **Friday 3:00 PM** | State 6 | Publishing Agent uploads 30-min masterclass to YouTube; schedules 5 weekday shorts. |

---

## 🛡️ License & Trademarks

Proprietary studio software engineered for **حواديت بيزنس (Hawadeet Business)**. All rights reserved.
