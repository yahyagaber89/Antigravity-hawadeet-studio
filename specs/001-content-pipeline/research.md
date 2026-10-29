# Phase 0 Research & Technology Decisions: Automated Studio Content Pipeline

**Feature Branch**: `001-content-pipeline`  
**Date**: 2026-10-29  
**Status**: Completed  
**Context**: Derived from `spec.md`, `The Antigravity Workflow Topology.docx`, and `.specify/memory/constitution.md`.

---

## 1. Pipeline Topology & State Machine Architecture

### Decision
Implement a 6-state event-driven orchestration pipeline managed by the Antigravity Executive Manager with persistent state tracking in `.specify/pipeline_state.json` and strict validation gates.

| State | Name | Trigger | Active Agent(s) | Primary Input | Primary Output | Gate / Human Checkpoint |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **State 1** | Scheduled Ideation | Cron Job (Sunday 08:00 AM) | Ideation Agent | Google Trends & MENA financial news | `episode_pitch.json` (3-5 ranked pitches) | **Gate 1**: Executive Producer (Yahya) reviews and selects single `pitch_id`. |
| **State 2** | Empirical Research | Pitch Approval Event | Research Agent | Approved `pitch_id` | `case_dossier.md` (audited quantitative proof) | **Gate 2**: Automated grounding check (SEC/EGX proof) + Producer review. |
| **State 3** | Parallel Production | Dossier Completion Event | Scriptwriter & Virtual Director (Parallel) | Approved `case_dossier.md` | `production_script.json` + Studio Call Sheet | **Gate 3**: Teleprompter register audit (no slang) + Yahya script approval. |
| **State 4** | Physical Shoot | Producer Initiated / Studio Call | Host (Yahya) | Script + Call Sheet | Raw Video (`.mp4`/`.mov`) in watched folder | N/A (Physical execution on set). |
| **State 5** | Automated Assembly | File System Watcher (Raw video detected) | Asset Engine & Whisper Aligner | Raw Video + `production_script.json` | Wondershare Filmora XML Timeline (`.xml`) + Generated Assets | **Gate 4**: Yahya conducts 15-minute editorial review in Filmora. |
| **State 6** | Publishing | File Watcher (Exported Filmora render detected) | Publishing Agent | Exported `.mp4` + SEO metadata | Published YouTube Long-Form + Vertical Shorts | **Gate 5**: Final publish authorization via YouTube Data API. |

### Rationale
- Directly implements *The Antigravity Workflow Topology* ratified in the project documentation.
- Decouples long-running asynchronous agent tasks from immediate interactive requirements.
- Strictly enforces human-in-the-loop checkpoints at critical creative and editorial boundaries (Constitution Principle VI).

### Alternatives Considered
- *Fully autonomous end-to-end publishing without human review*: Rejected because host credibility and educational authority in Egyptian Arabic require human approval of teleprompter nuance and final render.
- *Single monolithic agent script*: Rejected because research scraping, teleprompter creative writing, lighting math, and audio-video timeline assembly require specialized prompts, tools, and error isolation.

---

## 2. Inter-Agent Contracts & Data Validation

### Decision
Enforce **Pydantic v2 / JSON Schema Draft-07** validation on all inter-agent boundaries. Every agent output is written to a canonical JSON/Markdown path and validated prior to triggering downstream state transitions.

### Technical Choices
- **Validation Library**: Python `pydantic` (v2.x) and `jsonschema`.
- **Primary Schema Definitions**:
  - `contracts/episode-pitch.schema.json`: Formalization of `.specify/episode_pitch.json` (v1.1).
  - `contracts/case-dossier.schema.json` & Markdown AST parser: Enforcing 7 canonical sections and quantitative financial tables from `.specify/case_dossier.md`.
  - `contracts/production-script.schema.json`: Formalization of `.specify/production_script.json` (v1.0), validating narrative phases, teleprompter blocks, performance cues, visual prompts, and shorts boundary markers.
  - `contracts/pipeline-state.schema.json`: Tracking active episode state, step transitions, and gate approvals.

### Rationale
- Satisfies Constitution Principle II (*Schema Strictness & Contract-First Inter-Agent Architecture*).
- Prevents cascade failures where a malformed prompt or LLM JSON artifact breaks video editing or teleprompter loading.

---

## 3. Egyptian Arabic Register & Tone Enforcement

### Decision
Implement a two-stage quality enforcement pattern for teleprompter script generation:
1. **System Prompt Persona Injection**: Injects Yahya's persona as a respected business strategist and academic teacher, with strict guidelines for smart, entrepreneurial Egyptian Arabic (العامية المصرية الراقية والذكية).
2. **Deterministic Slang Linter**: Post-generation lexical scan comparing script tokens against a curated blacklist of heavy street slang and overly casual idioms (e.g., words undermining pedagogical authority). If detected, automated regeneration of the offending block is triggered.

### Rationale
- Satisfies Constitution Principle III and Section 1 (*Core Identity & Tone of Voice*).
- Arabic language models occasionally default to either stiff Modern Standard Arabic (Fusha) or hyper-informal street dialect; the dual-stage pattern anchors the tone in the intended sweet spot.

---

## 4. Virtual Director Staging & Hardware Algorithms

### Decision
Encode physical studio hardware constraints directly into the Virtual Director rules engine:
- **Lighting**: COOPIC speedlite flash umbrellas on tripod stands. The engine calculates key umbrella distance, height (approx. 45 degrees relative to subject), and fill bounce angle based on episode mood (e.g., high key for optimistic turnaround stories, dramatic split lighting for catastrophic collapses).
- **Audio**: JOUNIVO wireless dual-microphone system. The engine dictates lapel mic placement (sternum level, 15-20 cm below mouth, centered, pointing upward) and gain staging guidelines.
- **Framing**: Solo host on fixed A-camera. The engine schedules digital punch-ins (1.0x $\rightarrow$ 1.15x $\rightarrow$ 1.25x cuts) synchronized with teleprompter block performance cues and visual overlay triggers.

### Rationale
- Aligns perfectly with the physical studio gear specified in *The Antigravity Workflow Topology* and *Project Constitution*.

---

## 5. Automated Assembly & Filmora Timeline Export

### Decision
The Asset Engine will process raw video footage using:
1. **OpenAI Whisper (Local or API)**: Produces word-level timestamped transcripts (`.srt` / `.json`).
2. **Text Alignment Algorithm**: Matches the spoken words to the `block_id` sequence in `production_script.json`.
3. **Shorts Slicer**: Extracts the 5 designated micro-content segments identified by `SHORT_1_START` ... `SHORT_5_END`, crops/reframes to 9:16 vertical ratio, and generates burned-in dynamic captions.
4. **Wondershare Filmora XML Project Generator**: Translates script blocks, B-roll cues, punch-in cuts, and graphics into a standard Apple Final Cut Pro XML (`FCPXML` / `xmeml`) timeline readable natively by Wondershare Filmora.

### Rationale
- Bypasses slow, opaque programmatic video rendering by handing off a 90% pre-assembled project to Wondershare Filmora, allowing Yahya to perform a fast 15-minute editorial touch-up before exporting.

---

## 6. Publishing Automation & YouTube Integration

### Decision
Automate distribution via the official **Google API Client for Python (YouTube Data API v3)**:
- Compiles title, Arabic description, YouTube chapters, and discovery tags directly from the script's `seo_and_publishing_payload`.
- Uploads the primary 30-minute episode in 16:9 4K/1080p.
- Uploads the 5 extracted 9:16 shorts as YouTube Shorts (scheduled one per weekday) with relevant hashtags.

### Rationale
- Eliminates manual metadata copy-pasting and ensures chapters and descriptions match the recorded script with 100% fidelity.

