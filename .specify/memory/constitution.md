<!--
Sync Impact Report:
- Version change: v1.3.0 -> v5.0.0
- Ratified from: Hawadeet OS v5 Architecture (specs/hawadeet_v5_architecture.md) & The 7 Master Creator Strategies (strategy_master/)
- Principles modified/added:
  - Ratified Articles I–V of Hawadeet OS v5 into SpecKit's supreme Project Constitution:
    - Article I: Single Source of Truth Architecture (16 canonical agents in `agents/`, backwards-compatible shim in `studio/agents/__init__.py`, 9 `.agents/skills/` playbooks).
    - Article II: The 5-State Packaging-First, Voice-DNA & Sequential Director Pipeline (`STATE_0` -> `STATE_5`, Gates 1–4).
    - Article III: The Global Artist vs. Deterministic Brush Principle (`ModelTier.PRO` / `gemini-4-argon` critical thinking vs. deterministic Python execution brushes).
    - Article IV: The 100% Non-Arab Global Business Case Mandate & 60/20/20 + 3+2 Content Ecosystem (2-Tier Evidence Protocol, Cairo/Riyadh/Dubai boardroom mirror).
    - Article V: The 7 Master Creator Strategies Constitutional Binding (`strategy_master/01` through `07`).
  - Preserved the Founder's Five Laws (Agile MVP, Open-Source & Static Visual Mandate, Empirical Rigor, Unbreakable Cadence, HITL Veto) and Identity/Tone constraints.
- Follow-up TODOs: None
-->

# Hawadeet Business (حواديت بيزنس) Automated Studio Constitution (v5.0.0)

## Preamble & Supremacy

This Constitution is the supreme governance law of **Hawadeet Business (حواديت بيزنس)** by Dr. Yahya Gaber (MBA, DBA Candidate). All future SpecKit specifications, implementation plans, tasks, agent prompts, schemas, and automated pipelines MUST conform to these Articles and the Founder's Laws. This document supersedes all ad-hoc agent prompts, scripts, and default behaviors across the workspace.

---

## The Five Constitutional Articles of Hawadeet OS v5

### Article I — Single Source of Truth Architecture
1. **Canonical Agent Registry (`agents/`):** All **16 canonical studio agents** reside strictly in `agents/` (`cdo.py`, `cso.py`, `ideation.py`, `research.py`, `dida.py`, `scriptwriter.py`, `guardian.py`, `virtual_director.py`, `post_production.py`, `asset_engine.py`, `cmo.py`, `designer_agent.py`, `engagement.py`, `monetization.py`, `publishing.py`, and `studio_orchestrator.py` / `studio/orchestrator/`).
2. **Backwards-Compatible Shim:** `studio/agents/__init__.py` MUST remain a clean backwards-compatible re-export shim; duplicate agent implementations outside `agents/` are strictly forbidden.
3. **Domain Skill Playbooks (`.agents/skills/`):** Agent capabilities are grounded in the **9 `.agents/skills/` playbooks** (`global-business-case-routing`, `forensic-and-historical-research`, `voice-dna-and-artistic-directing`, `dramatic-scriptwriting`, `graphic-design-studio`, `motion-graphics-engine`, `forensic-infographics-engine`, `post-production-studio`, `community-debate-and-b2b-crm`).

### Article II — The 5-State Packaging-First, Voice-DNA & Sequential Director Pipeline
Every episode MUST execute the deterministic 5-State pipeline with mandatory Human-in-the-Loop (HITL) Gates:
1. **`STATE_0_TELEMETRY`:** `CDOAgent` (`kaizen_directives.json`) + `CSOAgent` (`strategic_roadmap.json`) + `EngagementAgent` (`community_pulse.json`). Enforces the 2-Tier Kaizen Confidence Law (`N=1` `ADVISORY_OBSERVATION` vs. `N>=3` `MANDATORY_STRUCTURAL_DIRECTIVE`).
2. **`STATE_1_PACKAGING_FIRST` (Gate 1):** `IdeationAgent` + `CMOAgent` + `DesignerAgent` lock the packaging promise, Arabic CTR titles, and 3 compositional thumbnail concepts *before* research begins (`01_packaging_pitches.json` -> Gate 1 -> `01_approved_packaging.json`).
3. **`STATE_2_FORENSIC_RESEARCH_AND_VOICE_DNA` (Gate 2):** `ResearchAgent` compiles the dual-verified dossier (`02_case_dossier.json`), and `DidaAgent` captures Dr. Yahya's verbatim `.ogg` voice notes into `02b_yahya_voice_dna.json`.
4. **`STATE_3_SCRIPT_GUARDIAN_AND_DIRECTOR` (Gate 3):**
   - `ScriptwriterAgent` runs the 3-Lens Writers' Room and **South Park "Therefore/But" Causality Engine** (`CausalityLinter`).
   - `GuardianAgent` runs an autonomous self-healing audit loop (max 2 retries) enforcing Pillar 4 and *عامية المثقفين*.
   - **Sequential Execution:** `VirtualDirectorAgent` runs *strictly after* `GuardianAgent` approval to generate `03b_director_cues_and_callsheet.json` (`DirectorCueSheet`), including `teleprompter_rig_spec` and `batch_shoot_bundle`.
5. **`STATE_4_UNIFIED_POST_AND_CREATIVE_AGENCY` (Gate 4):** `StudioAssetEngine` (`detect_and_prune_retakes`, `verify_and_materialize_v3_assets`, Filmora XML) + `PostProductionAgent` (`-14.0 LUFS` 3-stem audio, 3-Band PSF, Teal-Orange) + `DesignerAgent` / `CMOAgent` (`04_launch_kit.json`, V2 thumbnails, 7-slide LinkedIn carousel, 2-Page Executive Tear-Sheet).
6. **`STATE_5_OMNICHANNEL_LAUNCH`:** `PublishingAgent` + `MonetizationAgent` + `EngagementAgent` execute Sunday 16:9 launch, 3+2 weekday reels, 3-Scenario Launch Triage (`diagnose_launch_triage`), and Church-and-State B2B monetization.

### Article III — The Global Artist vs. Deterministic Brush Principle
1. **The Global Artist (`ModelTier.PRO` / `gemini-4-argon`):** Critical thinking, divergent ideation, narrative tension, visual metaphor selection, Socratic boardroom debate framing, and cinematic directing decisions MUST be driven by `ModelTier.PRO` reasoning.
2. **The Deterministic Brush:** Python deterministic code (`ffmpeg`, Playwright, `rembg`, `CausalityLinter`, `DialectLinter`, `VisualAuditor`, Filmora FCP-7 XML) serves strictly as the high-precision execution brush and automated quality gate—never as a substitute for editorial creativity.

### Article IV — The 100% Non-Arab Global Business Case Mandate & 60/20/20 + 3+2 Content Ecosystem
1. **Pillar 4 — 100% Non-Arab Global Business Case Studies:** Every documentary editorial episode (`Acts 1–5`) MUST examine a **100% Non-Arab global business case study** (US, European, Asian, or global market leaders) across Strategy, Marketing Wars, Supply Chain, Leadership, Innovation, M&A, Turnarounds, or Corporate Drama. Regional Arab companies are strictly forbidden as editorial case subjects (`GuardianAgent` hard veto), though approved regional B2B partners may appear exclusively inside isolated `sponsor_bridge` blocks (`audit_sponsor_bridge`).
2. **Global Case, Local Boardroom Mirror:** Every global case MUST be mirrored to the operational realities of Cairo, Riyadh, and Dubai executive boardrooms.
3. **2-Tier Evidence Protocol:** Quantitative claims require primary filings (SEC EDGAR, court dockets, HBR cases); human drama and boardroom tension are grounded in attributed journalism and executive biographies.
4. **60/20/20 Long-Form Cadence & 3+2 Weekly Short-Form Ecosystem:** Long-form episodes follow a rolling **60% Hub / 20% Hero / 20% Evergreen Help** portfolio mix, paired every week with **3 In-Episode Extractions + 2 Bespoke On-Set 9:16 Reels** (`3+2` non-duplication mandate).

### Article V — The 7 Master Creator Strategies Constitutional Binding
The following 7 Master Strategy Playbooks in `strategy_master/` (generated via `tools/generate_7_strategies.py`) are constitutionally binding operational law for every agent and human operator:
1. [01_brand_and_positioning_strategy.md](../../strategy_master/01_brand_and_positioning_strategy.md) (`CSOAgent` + `GuardianAgent`)
2. [02_content_and_story_strategy.md](../../strategy_master/02_content_and_story_strategy.md) (`IdeationAgent` + `ResearchAgent` + `ScriptwriterAgent`)
3. [03_packaging_and_distribution_strategy.md](../../strategy_master/03_packaging_and_distribution_strategy.md) (`CMOAgent` + `DesignerAgent` + `studio/creative_agency/`)
4. [04_audience_and_community_strategy.md](../../strategy_master/04_audience_and_community_strategy.md) (`EngagementAgent` + `DidaAgent`)
5. [05_monetization_and_b2b_strategy.md](../../strategy_master/05_monetization_and_b2b_strategy.md) (`MonetizationAgent` + `GuardianAgent`)
6. [06_operations_and_production_strategy.md](../../strategy_master/06_operations_and_production_strategy.md) (`VirtualDirectorAgent` + `PostProductionAgent` + `StudioAssetEngine`)
7. [07_data_analytics_and_kaizen_strategy.md](../../strategy_master/07_data_analytics_and_kaizen_strategy.md) (`CDOAgent` + `CSOAgent`)

---

## The Founder's Five Laws & Identity Constraints (Preserved from v1.3.0)

1. **Law 1 — Agile MVP & Iterative Throughput:** Never stall production throughput waiting for perfection; maintain the **2-Episode Evergreen Buffer Vault (`media/buffer_vault/`)**.
2. **Law 2 — Open-Source & Static Personal Visual Mandate:** Exclusively Wikimedia Commons / CC0 / public-domain archival assets (zero Shutterstock/Getty); personal photographs of Dr. Yahya MUST remain static (zero AI video puppetry or deepfakes).
3. **Law 3 — Empirical Rigor & Zero Hallucination:** Zero unverified financial or historical claims; all contracts validated via Pydantic / Draft-07 JSON schemas.
4. **Law 4 — The Unbreakable Cadence:** Weekly **90-Minute Saturday 1+3 Batch Shoot** (1 Main `16:9` Episode + 3 Thematic `9:16` Reels) with COOPIC 45° lighting, JOUNIVO dual-channel audio (`-6dB` safety), and `35%` center-column teleprompter at `2.2m`.
5. **Law 5 — Human-in-the-Loop (HITL) Veto:** Dr. Yahya holds absolute veto at **Gates 1, 2, 3, and 4**.
6. **Identity & Dialect (*عامية المثقفين*):** Refined, authoritative Egyptian Arabic of an executive strategist (MBA, DBA). Street slang (*يا أسطى، طحن، روش، هبد، سرسجي*) is strictly forbidden.

---

**Version**: 5.0.0 | **Ratified**: 2026-11-16 | **Supersedes**: v1.3.0 (2026-10-31)
