# Data Model: Automated Studio Content Pipeline & Contracts

**Feature Branch**: `001-content-pipeline`  
**Date**: 2026-10-29  
**Status**: Completed  
**Source**: `spec.md`, `research.md`, and `.specify/` contracts.

---

## 1. Domain Entities & Relationships

```mermaid
erDiagram
    SEASON_THEME ||--o{ EPISODE_PITCH : "spawns"
    EPISODE_PITCH ||--o| CASE_DOSSIER : "expands into"
    CASE_DOSSIER ||--|| PRODUCTION_SCRIPT : "translates to"
    PRODUCTION_SCRIPT ||--|{ SCRIPT_BLOCK : "contains"
    PRODUCTION_SCRIPT ||--|| VIRTUAL_DIRECTOR_SETUP : "configures"
    PRODUCTION_SCRIPT ||--|| SEO_PUBLISHING_PAYLOAD : "packages"
    SCRIPT_BLOCK ||--o| VISUAL_ASSET_PROMPT : "specifies"
    SCRIPT_BLOCK ||--o| SHORTS_EXTRACTION_MARKER : "demarcates"
    PRODUCTION_SCRIPT ||--|{ MICRO_CONTENT_SEGMENT : "yields"
    PIPELINE_STATE ||--|| EPISODE_PITCH : "tracks"
```

---

## 2. Entity Definitions

### 2.1 SeasonTheme
Represents the overarching curatorial topic that guides pitch research to prevent repetitive story formats.
- **`theme_id`** (`string`, UUID or slug): Unique identifier.
- **`name`** (`string`): e.g., "Strategic Schools", "Disruptive Innovation", "Behavioral Economics".
- **`description`** (`string`): Core academic rationale and focal topics for the season.
- **`active_status`** (`boolean`): Whether pitches are currently being generated for this theme.

### 2.2 EpisodePitch
Candidate story proposal generated in State 1 and validated against `episode-pitch.schema.json`.
- **`pitch_id`** (`string`): Unique alphanumeric slug (e.g., `PITCH-2026-NOKIA-01`).
- **`channel`** (`string`): Always `"Hawadeet Business"`.
- **`season_theme`** (`string`): Associated theme name.
- **`company_or_case_study`** (`string`): Subject company, startup, or market entity.
- **`outcome_type`** (`enum`): `["Epic Success", "Catastrophic Failure", "Strategic Pivot", "Acquisition"]`.
- **`the_hook_mystery`** (`string`): Paradoxical mystery opening question.
- **`core_theory_or_framework`** (`string`): Target academic framework (e.g., Christensen's Innovator's Dilemma, Porter's Five Forces).
- **`core_business_lesson`** (`string`): Key strategic takeaway.
- **`narrative_arc_summary`** (`object`):
  - `genesis` (`string`): 1 sentence founder context.
  - `core_conflict` (`string`): 1 sentence blind spot or scaling friction.
  - `resolution` (`string`): 1 sentence ultimate outcome.
- **`thumbnail_concept`** (`object`):
  - `background_visual_prompt` (`string`): AI image generator brief.
  - `host_expression_required` (`string`): Expression cue for Yahya (e.g., "Analytical", "Shocked", "Pensive").
  - `arabic_text_hook` (`string`): Strict maximum 3 words, clickable and professional.
- **`search_trend_score`** (`integer`, 1–100): Audience interest index.
- **`research_data_availability`** (`enum`): `["High", "Medium", "Low"]`.
- **`approval_status`** (`enum`): `["Pending", "Approved", "Rejected"]`.

### 2.3 CaseDossier
Audited, empirical research document compiled in State 2 and validated against `case-dossier.schema.json`.
- **`pitch_id`** (`string`): Foreign key to approved `EpisodePitch`.
- **`core_theory_or_framework`** (`string`): Verified academic model.
- **`executive_summary`** (`object`):
  - `paradox_mystery` (`string`): 2-3 sentence counter-intuitive hook.
  - `thesis` (`string`): Clear statement of how case illustrates the framework.
- **`protagonists_and_antagonists`** (`list[object]`):
  - `name` (`string`): Key executive, founder, or competitor.
  - `role` (`string`): Official title.
  - `profile_and_biases` (`string`): Leadership psychology and behavioral dynamics.
- **`quantitative_financial_proof`** (`object`):
  - `peak_valuation_revenue` (`string`): Exact number + year.
  - `trough_valuation_revenue` (`string`): Exact number + year.
  - `key_metric_shift` (`string`): Quantified market shift (e.g., market share, margin).
  - `filing_references` (`list[string]`): SEC/EGX/quarterly disclosure citations.
- **`chronological_timeline`** (`object`):
  - `phase_1_genesis` (`list[string]`): Bulleted early facts.
  - `phase_2_core_arc` (`list[string]`): Strategic decisions, blind spots, theoretical links.
  - `phase_3_resolution` (`list[string]`): Fallout, pivot, bankruptcy, or acquisition facts.
- **`micro_content_extraction_zones`** (`object`):
  - `short_1_hook_catalyst` (`string`): In-episode: opening paradox, high-tension mystery, or shocking financial stat.
  - `short_2_catchy_conflict` (`string`): In-episode: boardroom fight, disastrous strategic blunder, or friction point.
  - `short_3_strategic_recommendation` (`string`): In-episode: actionable managerial takeaway distilled from the Masterclass.
  - `short_4_theory_simplified` (`string`): Bespoke on-set take: academic framework translated into plain Arabic via an everyday metaphor.
  - `short_5_trend_reflection` (`string`): Bespoke on-set take: modern reflection connecting the framework to an active business trend.
  - *Non-Duplication Guard*: Zero verbatim, conceptual, or example redundancy permitted across the 5 shorts.
- **`framework_masterclass`** (`object`):
  - `primary_hook` (`string`): High-retention episode open teaser.
  - `theory_breakdown` (`string`): Formal academic theory definition.
  - `case_application` (`string`): Precise causal mapping between theory and case.
  - `second_hook` (`string`): Mid-episode viral engagement/sharing hook.
  - `actionable_takeaway` (`string`): Tactical strategic guidance for modern Arab executives.
- **`verified_sources`** (`list[object]`): Primary source titles and canonical URLs.

### 2.4 ProductionScript
Full recording teleprompter script and studio orchestration asset conforming to `production_script.json` (v1.0).
- **`schema_version`** (`string`): `"1.0"`.
- **`channel`** (`string`): `"Hawadeet Business"`.
- **`episode_metadata`** (`object`):
  - `pitch_id` (`string`): Reference to parent pitch.
  - `working_title_arabic` (`string`): Episode title in Egyptian Arabic.
  - `target_duration_minutes` (`integer`): 25 to 30.
- **`virtual_director_setup`** (`object`):
  - `lighting_schematic` (`string`): Specific placement/bounce for COOPIC speedlite umbrellas on tripod stands.
  - `wardrobe_suggestion` (`string`): Color/style advice matching episode mood.
  - `global_pacing_notes` (`string`): Overarching energy, cadence, and pause directives for Yahya.
- **`script_blocks`** (`list[ScriptBlock]`): Sequential narrative units.
- **`seo_and_publishing_payload`** (`object`):
  - `youtube_chapters` (`list[object]`): Mappings of `timestamp_marker` to `chapter_title_arabic`.
  - `suggested_video_tags` (`list[string]`): Discovery search tags.

### 2.5 ScriptBlock
Atomic block of spoken teleprompter text and synchronized director cues.
- **`block_id`** (`integer`, sequential 1 to N): Unique block index.
- **`narrative_phase`** (`enum`): `["The Hook", "The Genesis", "The Core Arc", "The Resolution", "The Masterclass"]`.
- **`teleprompter_text_arabic`** (`string`): Spoken Egyptian Arabic (strict street slang prohibition).
- **`performance_cue`** (`string`): Physical gesture, vocal modulation, or pause instruction.
- **`visual_asset_prompt`** (`object`):
  - `asset_type` (`enum`): `["None", "B-Roll", "Chart", "Framework Graphic", "On-Screen Text"]`.
  - `generation_instruction` (`string`): AI generation prompt or matplotlib plotting specification.
- **`shorts_extraction_marker`** (`enum`): `["None", "SHORT_1_START", "SHORT_1_END", "SHORT_2_START", "SHORT_2_END", "SHORT_3_START", "SHORT_3_END", "SHORT_4_START", "SHORT_4_END", "SHORT_5_START", "SHORT_5_END"]`.

### 2.6 PipelineState
State machine tracker persisted in `.specify/pipeline_state.json`.
- **`current_episode_id`** (`string`): Active pitch/episode ID.
- **`current_state`** (`enum`): `["STATE_1_IDEATION", "STATE_2_RESEARCH", "STATE_3_PRODUCTION", "STATE_4_SHOOT", "STATE_5_ASSEMBLY", "STATE_6_PUBLISHING", "COMPLETED"]`.
- **`gate_approvals`** (`object`):
  - `gate_1_pitch_approved` (`boolean`, default `false`)
  - `gate_2_dossier_approved` (`boolean`, default `false`)
  - `gate_3_script_approved` (`boolean`, default `false`)
  - `gate_4_assembly_approved` (`boolean`, default `false`)
  - `gate_5_publish_approved` (`boolean`, default `false`)
- **`artifact_manifest`** (`object`): File paths to generated artifacts for the active episode.

---

## 3. State Transition Matrix

```mermaid
stateDiagram-v2
    [*] --> STATE_1_IDEATION : Sunday 08:00 AM Cron
    STATE_1_IDEATION --> GATE_1_PITCH_REVIEW : Pitch Batch Generated
    GATE_1_PITCH_REVIEW --> STATE_2_RESEARCH : Yahya Approves Pitch ID
    GATE_1_PITCH_REVIEW --> STATE_1_IDEATION : Pitches Rejected / Rescan

    STATE_2_RESEARCH --> GATE_2_DOSSIER_REVIEW : Case Dossier Compiled (SEC Verified)
    GATE_2_DOSSIER_REVIEW --> STATE_3_PRODUCTION : Yahya Approves Dossier
    GATE_2_DOSSIER_REVIEW --> STATE_2_RESEARCH : Additional Evidence Requested

    STATE_3_PRODUCTION --> GATE_3_SCRIPT_REVIEW : Script + Director Blueprint Ready
    GATE_3_SCRIPT_REVIEW --> STATE_4_PHYSICAL_SHOOT : Yahya Signs Off on Script
    GATE_3_SCRIPT_REVIEW --> STATE_3_PRODUCTION : Teleprompter Revision Requested

    STATE_4_PHYSICAL_SHOOT --> STATE_5_ASSEMBLY : Raw Video Dropped in Folder
    STATE_5_ASSEMBLY --> GATE_4_FILMORA_REVIEW : Filmora XML Timeline Generated
    GATE_4_FILMORA_REVIEW --> STATE_6_PUBLISHING : Yahya Exports Final Render (.mp4)
    GATE_4_FILMORA_REVIEW --> STATE_5_ASSEMBLY : Re-align or Adjust Assets

    STATE_6_PUBLISHING --> [*] : Upload Complete (Long-form + Shorts)
```

