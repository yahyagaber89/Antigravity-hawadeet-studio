# Feature Specification: Automated Studio Content Pipeline & Data Contracts

**Feature Branch**: `001-content-pipeline`  
**Created**: 2026-10-29  
**Status**: Draft  
**Input**: User description: `/speckit-specify @[.specify/production_script.json] @[.specify/episode_pitch.json] @[.specify/case_dossier.md]`

## Executive Summary

The **Automated Studio Content Pipeline** establishes the core workflow and strict data contracts for the *Hawadeet Business (حواديت بيزنس)* automated YouTube studio. This pipeline orchestrates the transition from high-level seasonal themes into validated episode pitches, audited research dossiers, and production-ready teleprompter scripts tailored for host Yahya (Business Teacher & Strategist). 

The system guarantees adherence to the project constitution: rigorous financial fact-checking (zero hallucinations), strict JSON inter-agent contracts, professional Egyptian Arabic scripting without street slang, a 25–30 minute 5-phase narrative arc, embedded 45–60s vertical shorts tagging (5 standalone weekday shorts), and human-in-the-loop executive producer sign-off gates.

---

## Clarifications

### Session 2026-10-29
- Q: When should the flagship 25–30 minute long-form episode be published each week on YouTube? → A: Friday at 3:00 PM (Cairo time / GMT+2/3), capturing peak weekend viewing in the Arab world, with the 5 vertical shorts syndicated on subsequent weekdays.
- Q: Which local Whisper model tier should the Asset Engine default to for Egyptian Arabic speech-to-text alignment in State 5? → A: Option B (`medium` model, ~1.5 GB), prioritizing maximum precision, financial terminology accuracy, and dialect nuance for Egyptian Arabic audio alignment.
- Q: Does your camera capture the JOUNIVO wireless microphone audio directly inside the video container, or do you record audio as a separate external file? → A: Option B (Dual-system audio), requiring the Asset Engine to perform automated audio waveform synchronization between camera scratch audio and the external JOUNIVO `.wav` recording prior to transcription and Filmora XML timeline assembly.
- Q: How should the thumbnail generation pipeline assemble the final YouTube thumbnail image? → A: Option A (Automated compositing with manual override), programmatically compositing the 3-word Arabic text hook and host cutout onto the generated background into `thumbnail.jpg`, while permitting a manual drop-in `thumbnail_override.jpg` replacement before publishing.
- Q: What schedule should trigger the weekly topic scan in State 1, and is mid-week execution supported? → A: Friday at 11:00 AM (Cairo time) via scheduled cron to enable Friday review/approval ahead of Saturday filming, supplemented with an on-demand manual CLI trigger for breaking mid-week trending topics.
- Q: How are the 5 weekday shorts partitioned and sourced across the production cycle? → A: Dual-source architecture (3+2): Exactly 3 shorts (The Hook & Catalyst, Catchy Dramatic Conflict, and Strategic Recommendation) are extracted directly from the main masterclass episode, while 2 shorts (Theory in Simple Language with plain metaphors, and Reflection on a Current Trend) are filmed as bespoke raw takes on set during the same session. A strict anti-duplication directive prohibits content overlap or redundant messaging across all 5 shorts.

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Seasonal Pitch Ideation & Candidate Ranking (Priority: P1)

As the Executive Producer (Yahya), I want to input an active seasonal theme and receive a structured batch of 3 to 5 rigorously evaluated episode pitches so that I can select and approve high-potential business case studies backed by validated theories and search trends before investing research resources.

**Why this priority**: Pitching is the top of the funnel. Without a structured, validated pitch contract (`episode_pitch.json`), subsequent research and scripting cannot proceed safely.

**Independent Test**: Can be tested independently by supplying a seasonal theme (e.g., "Disruptive Innovation & Legacy Downfalls") and validating that the output conforms to `episode_pitch.json` schema v1.1, providing viable case studies, theoretical frameworks, clickable 3-word Arabic hooks, and thumbnail concepts.

**Acceptance Scenarios**:
1. **Given** an active season theme and channel name, **When** the pitch generation process executes, **Then** a batch of structured pitches is produced containing unique pitch IDs, outcome classifications (Epic Success, Catastrophic Failure, Strategic Pivot, Acquisition), verified theoretical frameworks, and search trend scores (1–100).
2. **Given** a generated pitch candidate, **When** inspected by the Executive Producer, **Then** it includes a 3-part narrative arc summary (Genesis, Core Conflict, Resolution) and a thumbnail concept with a host expression cue and an Arabic text hook strictly limited to 3 words.
3. **Given** a pitch candidate with low research data availability or unverified claims, **When** evaluated against screening criteria, **Then** it is flagged as `Low` data availability and held back from automated approval.

---

### User Story 2 - Deep Research & Case Dossier Assembly (Priority: P1)

As the Research Lead / Executive Producer, I want the system to transform an approved pitch into an exhaustive, audited Case Dossier (`case_dossier.md`) grounded in SEC/EGX filings and academic models so that the scriptwriter has verified financial data points, a narrative timeline, and pre-identified micro-content zones.

**Why this priority**: Truth-grounding is non-negotiable under Constitution Principle I. Hallucinated numbers destroy credibility. The dossier provides the factual spine for the entire 30-minute episode.

**Independent Test**: Can be tested independently by submitting an approved pitch ID and verifying that a compliant Markdown dossier is generated containing verified financial peaks/troughs, a 3-phase timeline, 5 designated 60-second shorts zones, and two strategic hooks.

**Acceptance Scenarios**:
1. **Given** an approved pitch ID, **When** the research dossier workflow runs, **Then** a dossier matching `case_dossier.md` is generated featuring an Executive Summary, Key Protagonists/Antagonists, Quantitative Financial Proof, Chronological Timeline, Shorts Zones, Framework Masterclass, and Verified Source links.
2. **Given** financial claims (peak valuation, revenue drops, market share shifts), **When** compiled into Section 3, **Then** each metric is accompanied by audited filings or verified regulatory disclosures with no speculative projections.
3. **Given** the chronological timeline, **When** structuring the narrative spine, **Then** the system identifies exactly 5 high-tension micro-content zones (The Catalyst, The Terrible Decision, The Wild Card, The Financial Warning, The Core Lesson) suitable for 45–60 second vertical video extraction.
4. **Given** the Framework Application section, **When** formulating the Masterclass, **Then** the dossier provides an academic theory definition, case application breakdown, a secondary sharing hook, and an actionable takeaway for modern Arab professionals.

---

### User Story 3 - Teleprompter Scripting & Virtual Director Directives (Priority: P2)

As the Host and Virtual Director (Yahya), I want to convert an audited Case Dossier into a complete, block-by-block production script (`production_script.json`) with smart Egyptian Arabic teleprompter text, physical studio cues, graphic prompts, and shorts boundary markers so that I can record a 25–30 minute episode efficiently on set.

**Why this priority**: High production value requires seamless synchronization between the host's spoken word, camera pacing, physical studio lighting (speedlite umbrellas), and automated downstream editors.

**Independent Test**: Can be tested independently by feeding a verified `case_dossier.md` into the script generation process and validating that the resulting `production_script.json` parses cleanly, aligns with the 5 narrative phases, tags shorts boundaries, and contains zero street slang.

**Acceptance Scenarios**:
1. **Given** a verified case dossier, **When** the production script is generated, **Then** it outputs sequential script blocks spanning all 5 narrative phases (The Hook, The Genesis, The Core Arc, The Resolution, The Masterclass) calibrated for a 25–30 minute runtime.
2. **Given** teleprompter text blocks in Arabic, **When** analyzed for dialect and vocabulary, **Then** the text strictly adheres to professional, smart entrepreneurial Egyptian Arabic and contains zero heavy street slang or inappropriate colloquialisms.
3. **Given** the physical studio constraints, **When** generating the `virtual_director_setup`, **Then** the script specifies umbrella speedlite placement on tripod stands, wardrobe recommendations matching episode tone, and Yahya's vocal/delivery pacing.
4. **Given** individual script blocks, **When** performance or visual emphasis is required, **Then** the block provides delivery cues (e.g., "Lean in and lower voice", "Pause for 2 seconds") and concrete visual asset generation prompts (charts, matrices, b-roll, or on-screen text).
5. **Given** the 5 micro-content stories, **When** scripted into the teleprompter timeline, **Then** opening and closing boundary tags (`SHORT_1_START`/`END` to `SHORT_5_START`/`END`) are placed around standalone 45–60 second segments for weekday distribution.
6. **Given** the finalized script, **When** building distribution metadata, **Then** the `seo_and_publishing_payload` contains block-linked YouTube chapter timestamps and suggested discovery tags.

---

### User Story 4 - Human-in-the-Loop Gatekeeping & Stage Sign-Off (Priority: P2)

As the Executive Producer (Yahya), I want explicit approval checkpoints between each phase (Pitch $\rightarrow$ Dossier $\rightarrow$ Script) so that no unvetted content progresses to asset generation or studio recording without my direct sign-off.

**Why this priority**: Mandated by Constitution Principle VI to preserve quality, host reputation, and creative vision.

**Independent Test**: Can be tested by verifying that state progression halts at each gate until an explicit approval command or signed state transition is registered.

**Acceptance Scenarios**:
1. **Given** a generated pitch batch, **When** the Executive Producer has not signed off on a pitch ID, **Then** the dossier generation workflow cannot be triggered for that pitch.
2. **Given** a compiled Case Dossier, **When** financial facts or source links require adjustments, **Then** the producer can request revisions or amend notes before gating into script generation.
3. **Given** a generated production script, **When** teleprompter text or physical staging cues are inspected, **Then** the script remains in `Pending_Signoff` status until explicitly ratified.

---

### Edge Cases

- **Contradictory Public Sources**: When audited corporate filings (SEC/EGX) conflict with popular journalism or founder memoirs, the system MUST prioritize regulatory filings and explicitly note the divergence in the dossier.
- **Shorts Duration Boundary Violation**: If a tagged short segment within the teleprompter blocks estimates at fewer than 40 seconds or greater than 65 seconds based on Arabic speaking rate (~120-140 words per minute), the system MUST flag the block for pacing rebalance.
- **Slang & Register Detection**: If phrasing drifts into informal Egyptian slang (e.g., street expressions that compromise the authoritative educator persona), the system MUST flag the text and propose dignified entrepreneurial phrasing.
- **Missing Academic Framework**: If a proposed pitch lacks an established, recognized business framework (e.g., relying solely on generic advice), pitch validation MUST reject the candidate.
- **Micro-Content Narrative Incompleteness**: If an extracted short fails to include a self-contained hook, tension spike, and resolution within its boundary markers, the scriptwriter must revise block boundaries.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST enforce schema validation against `episode_pitch.json` schema v1.1 for all proposed episode pitches.
- **FR-002**: System MUST require each pitch candidate to include: a unique `pitch_id`, `company_or_case_study`, `outcome_type` (restricted to allowed enums), `the_hook_mystery`, `core_theory_or_framework`, `core_business_lesson`, a 3-phase narrative summary, thumbnail concept with host expression and 3-word Arabic hook, search trend score, and research data availability.
- **FR-003**: System MUST format research outputs into `case_dossier.md` adhering strictly to the 7 canonical sections: Executive Summary & Hook, Protagonists/Antagonists, Quantitative Financial Proof, Chronological Timeline, Micro-Content Extraction Zones, Framework Application (Masterclass), and Verified Sources.
- **FR-004**: System MUST validate that all metrics in Section 3 of `case_dossier.md` cite verifiable public financial filings (SEC, EGX, quarterly reports, audited disclosures) with exact years and numbers.
- **FR-005**: System MUST extract exactly five discrete micro-content zones in `case_dossier.md`: Short 1 (The Catalyst), Short 2 (The Terrible Decision), Short 3 (The Wild Card), Short 4 (The Financial Warning), and Short 5 (The Core Lesson).
- **FR-006**: System MUST generate two distinct hooks within the Framework Application section of the dossier: an initial episode watch-through hook and a secondary sharing/engagement hook.
- **FR-007**: System MUST produce production scripts conforming to `production_script.json` schema v1.0.
- **FR-008**: System MUST calibrate script duration to a target of 25 to 30 minutes, calculated from Arabic teleprompter word counts at standard delivery pacing (125 words/minute).
- **FR-009**: System MUST partition script blocks into the 5 mandatory narrative phases: `The Hook`, `The Genesis`, `The Core Arc`, `The Resolution`, and `The Masterclass`.
- **FR-010**: System MUST formulate teleprompter text exclusively in smart, professional Egyptian Arabic suitable for an authoritative business educator, strictly avoiding street slang.
- **FR-011**: System MUST include a `virtual_director_setup` object specifying lighting schematics for speedlite flash umbrellas on tripod stands, wardrobe recommendations, and host pacing notes.
- **FR-012**: System MUST attach delivery/performance cues to individual script blocks (e.g., vocal modulation, physical hand gestures, pauses).
- **FR-013**: System MUST attach visual asset prompts to script blocks, categorizing assets into `None`, `B-Roll`, `Chart`, `Framework Graphic`, or `On-Screen Text` with concrete generation or plotting instructions.
- **FR-014**: System MUST mark micro-content boundaries in script blocks using paired markers (`SHORT_1_START` / `SHORT_1_END` through `SHORT_5_START` / `SHORT_5_END`), ensuring enclosed blocks form 5 self-contained vertical video narratives of 45–60 seconds scheduled one per weekday across social platforms.
- **FR-015**: System MUST generate an `seo_and_publishing_payload` containing block-linked Arabic YouTube chapter titles, discovery tags, and scheduled publishing release configuration targeting Friday at 3:00 PM (Cairo time).
- **FR-016**: System MUST enforce sequential quality gates requiring explicit approval from Executive Producer Yahya before advancing an artifact from Pitch to Dossier, and from Dossier to Production Script.
- **FR-017**: System MUST support dual-system audio ingestion in State 5, automatically synchronizing external JOUNIVO `.wav` audio with camera video scratch audio via waveform cross-correlation before executing local Whisper transcription on the `medium` model tier.
- **FR-018**: System MUST provide an automated thumbnail compositing pipeline in State 5 that overlays the 3-word Arabic text hook and host expression cutout onto the background graphic, outputting a default `thumbnail.jpg` while supporting a manual drop-in override (`thumbnail_override.jpg`).
- **FR-019**: System MUST trigger weekly automated ideation on Friday at 11:00 AM (Cairo time) to support Saturday filming schedules, while supporting an on-demand manual CLI trigger accepting user-provided breaking trending topics.
- **FR-020**: System MUST enforce a non-duplication and anti-overlap constraint across all 5 shorts: Short 1 (Hook & Catalyst), Short 2 (Catchy Drama), and Short 3 (Strategic Recommendation) MUST be extracted from the main masterclass episode, while Short 4 (Theory in Simple Language) and Short 5 (Current Trend Reflection) MUST be scripted as distinct on-set takes with zero conceptual, verbatim, or example redundancy.

---

### Key Entities

- **Episode Pitch (`episode_pitch.json`)**: High-level candidate specification defining the company case study, narrative hook, academic framework, expected business lesson, thumbnail concept, and search interest score.
- **Case Dossier (`case_dossier.md`)**: Comprehensive, audited research document containing verified financial metrics, protagonist psychological profiles, 3-phase narrative timeline, 5 designated shorts zones, dual-hook framework analysis, and primary source links.
- **Production Script (`production_script.json`)**: Master recording asset containing virtual director hardware instructions, block-by-block Egyptian Arabic teleprompter prose, performance cues, visual prompts (charts/graphics), 5 embedded shorts markers, and publishing metadata.
- **Micro-Content Segment (Short)**: Standalone 45–60 second narrative unit extracted from the primary script, framed around a catalyst, terrible decision, wild card, financial warning, or core lesson for 9:16 vertical video weekday syndication.
- **Virtual Director Configuration**: Studio setup instructions aligning with physical speedlite flash umbrellas, dual wireless lapel microphones, and solo fixed A-cam with digital punch-in staging.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of generated pitch files validate against `episode_pitch.json` schema v1.1 with zero schema syntax or enum errors.
- **SC-002**: 100% of financial figures cited in the Case Dossier trace directly to verified corporate disclosures, audited statements, or regulatory filings documented in the Verified Sources section.
- **SC-003**: 100% of generated production scripts match `production_script.json` schema v1.0 and partition cleanly across the 5 narrative phases with an estimated total duration between 25 and 30 minutes.
- **SC-004**: Each generated production script contains exactly 5 paired, non-overlapping shorts markers (`SHORT_1` through `SHORT_5`) whose estimated spoken duration falls strictly between 45 and 60 seconds per short for weekday distribution.
- **SC-005**: 0 occurrences of flagged Egyptian street slang or inappropriate casual idioms across all generated teleprompter blocks.
- **SC-006**: 100% of stage transitions (Pitch $\rightarrow$ Dossier $\rightarrow$ Script) require logged Executive Producer confirmation prior to artifact finalization.

---

## Assumptions

- **Host Speaking Cadence**: Teleprompter duration calculations assume an average professional Arabic speaking rate of 120–135 words per minute.
- **Physical Studio Gear**: Hardware remains fixed per the Constitution: speedlite flash umbrellas on tripod light stands, dual wireless lapels, solo fixed A-camera (digital punch-ins and graphics handled in editing).
- **Target Audience**: Arabic-speaking ambitious professionals, entrepreneurs, and corporate managers seeking rigorous business insights delivered with conversational warmth and intellectual authority.
- **Human-in-the-Loop Interaction**: The Executive Producer interacts via chat/command checkpoints to approve, request revisions on, or reject generated artifacts.
- **Language Model Execution**: Language models handling research, dossier creation, and scripting possess native proficiency in Egyptian Arabic and business terminology.
