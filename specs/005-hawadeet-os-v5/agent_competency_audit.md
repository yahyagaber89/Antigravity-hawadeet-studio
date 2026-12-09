# Hawadeet OS v5 — Agent Competency & Capability Audit

**Date**: 2026-11-16  
**Spec Context**: `specs/005-hawadeet-os-v5` (Read-Only Pre-Phase 2 Audit)  
**Scope**: `agents/` (16 consolidated agents), `studio/creative_agency/` (7 micro-agents + V2 typographer), `studio/storytelling/` (3 modules), and `.agents/skills/` (5 domain skills).

---

## Phase 1 Completion Status (`T001`–`T010`)
- **Status**: **Complete (`10/10` tasks `[x]` in `specs/005-hawadeet-os-v5/tasks.md`)**.
- All active Python agents now live exclusively in `agents/` (`ideation.py`, `research.py`, `scriptwriter.py` merged; `virtual_director.py`, `asset_engine.py`, `publishing.py` migrated; `agents/__init__.py` exports all 16 classes / 18 symbols).
- `studio/agents/` contains **only** the backwards-compatible `studio/agents/__init__.py` re-export & `sys.modules` shim.
- `.agents/agents/{scriptwriter,graphic-designer,post-production}/agent.md` point to canonical `agents/` classes.
- Verified with `ALL_IMPORTS_OK: 18 exports` and `12 passed` across `test_pipeline_flow.py`, `test_dramatic_scriptwriter.py`, and `test_cmo_agent.py`.

---

## 1. Consolidated Agents (`agents/`)

### 1. `DidaAgent` — `agents/dida.py` (293 lines)
- **Model Tier**: `ModelTier.FLASH` (`gemini-3.5-flash`) for command routing & `api_handler.transcribe_audio_ogg()` multimodal audio transcription.
- **System Prompt & Persona Depth**: Short inline routing prompt inside `parse_natural_language_command` (allowed `target_agent` & `action` rules, gate approval/rejection patterns). Deep Egyptian Arabic executive persona (`DIDA_SYSTEM_PROMPT`) lives in `tools/dida_bot_daemon.py`, not inside `agents/dida.py`.
- **Hard Tools, Memory & Integrations**:
  - **Real**: Gemini multimodal `.ogg` audio transcription (`transcribe_audio_ogg`), `StateManager` HITL gate approval/veto updates, live Telegram Bot API (`send_telegram_briefing` via `requests`), Markdown artifact generation (`whatsapp_message_payload.md`).
  - **Fallback/Stub**: Keyword-based structural regex intent parser when offline; WhatsApp delivery outputs a Markdown artifact rather than calling a live WhatsApp Business API.
- **Input/Output Contract & Validation**: Enforces Pydantic `SystemRoutingCommand` + `SchemaValidator` on parsed routing commands.
- **Current Gaps / Weaknesses**:
  1. No dedicated **Voice DNA extraction** method (`02b_yahya_voice_dna.json`: verbatim Egyptian metaphor, emotional trigger, verbatim punchlines) — needed for **Phase 2 Gate 2**.
  2. `DIDA_SYSTEM_PROMPT` is separated in `tools/dida_bot_daemon.py` rather than unified inside `agents/dida.py`.

---

### 2. `CSOAgent` — `agents/cso.py` (495 lines)
- **Model Tier**: `ModelTier.ARGON` / `ModelTier.PRO` (`gemini-4-argon`).
- **System Prompt & Persona Depth**: Concise `CSO_SYSTEM_PROMPT` instructing the agent to query its vector database for academic frameworks (Blue Ocean, Behavioral Finance, Kotter's 8 Steps, Disney Synergy Map) before generating quarterly roadmaps.
- **Hard Tools, Memory & Integrations**:
  - **Real**: `CSOLibraryVectorStore` (ChromaDB/academic PDF memory), `ExemplarLoader`, `CSOExecutiveSkills` + `skills.fetch_global_media_trends`, `skills.fetch_mena_startup_funding`, `skills.query_academic_frameworks`, `skills.run_growth_forecast`.
- **Input/Output Contract & Validation**: Strict Pydantic `StrategicRoadmap` + `SchemaValidator` (`strategic_roadmap.json`).
- **Current Gaps / Weaknesses**:
  1. `CSO_SYSTEM_PROMPT` is brief compared to `CDO_SYSTEM_PROMPT` or `GUARDIAN_SYSTEM_PROMPT`.
  2. Does not yet emit a standalone `kaizen_directives.json` contract for `STATE_0_TELEMETRY`.

---

### 3. `CDOAgent` — `agents/cdo.py` (407 lines)
- **Model Tier**: `ModelTier.ARGON` / `ModelTier.PRO` (`gemini-4-argon`).
- **System Prompt & Persona Depth**: Deep `CDO_SYSTEM_PROMPT` enforcing 6 quantitative principles: Radical Empirical Objectivity, Separation of Powers, Algorithmic Symbiosis (`Impressions × CTR × (APV × Session Multiplier)`), Closed-Loop Kaizen Feedback, 100% Non-Arab Case Telemetry, and Boardroom Debate tracking.
- **Hard Tools, Memory & Integrations**:
  - **Real**: `skills.fetch_youtube_metrics` (YouTube Data API v3 / public RSS / `telemetry_store.json`), `skills.scrape_competitor_stats`, Markdown executive dashboard generation (`executive_dashboard.md`).
- **Input/Output Contract & Validation**: Strict Pydantic `AnalyticsPayload` + `SchemaValidator` (`analytics_payload.json`).
- **Current Gaps / Weaknesses**:
  1. Relies on `telemetry_store.json` / RSS fallback when YouTube Analytics OAuth retention-curve credentials are absent.
  2. Needs explicit `kaizen_directives.json` emission for `STATE_0_TELEMETRY`.

---

### 4. `GuardianAgent` — `agents/guardian.py` (302 lines)
- **Model Tier**: `ModelTier.ARGON` / `ModelTier.PRO` (`gemini-4-argon`).
- **System Prompt & Persona Depth**: Deep `GUARDIAN_SYSTEM_PROMPT` with 6 hard governance mandates: Absolute Veto Authority, Pillar 4 Jurisdictional Defense (100% non-Arab global companies), SEC Safe Harbor & Defamation Defense, Law 2 Transformative Fair Use (no Shutterstock/Getty, no AI face manipulation), Law 1 Societal Value Test, and *عامية راقية* dialect integrity.
- **Hard Tools, Memory & Integrations**:
  - **Real**: `DialectLinter` (`studio/utils/dialect_linter.py`), `skills.verify_factual_claim`, JSON report writer (`compliance_audit_report.json`).
- **Input/Output Contract & Validation**: Strict Pydantic `ComplianceAuditReport`, `DefamationFlag`, `FairUseAudit` + `SchemaValidator`.
- **Current Gaps / Weaknesses**:
  1. `skills.verify_factual_claim` uses deterministic/local heuristics rather than live external legal/SEC cross-checking unless live HTTP snippets succeed.

---

### 5. `IdeationAgent` — `agents/ideation.py` (780 lines)
- **Model Tier**: `ModelTier.FLASH` (`gemini-3.5-flash`) for discovery & hook generation, with `ModelTier.PRO` (`gemini-4-argon`) option.
- **Linked Modules**: `.agents/skills/dramatic-scriptwriting/SKILL.md` principles (banned textbook clichés in `BANNED_TEXTBOOK_HOOK_PHRASES`).
- **System Prompt & Persona Depth**: Uses inline task prompts inside `discover_candidate_topics` and `generate_thumbnail_hooks` plus `ExemplarLoader` few-shot examples; no top-level `IDEATION_SYSTEM_PROMPT`.
- **Hard Tools, Memory & Integrations**:
  - **Real**: `skills.fetch_google_trends` (`pytrends`), `skills.read_rss_feeds` (`feedparser`), `ExemplarLoader`, `CURATED_OFFLINE_CATALYSTS` fallback.
- **Input/Output Contract & Validation**: Enforces `EpisodePitchManifest` + `SchemaValidator` (`episode_pitch.json`) in `execute_and_save`; `discover_candidate_topics` and `generate_thumbnail_hooks` return raw `List[Dict]`.
- **Current Gaps / Weaknesses**:
  1. Missing a unified top-level `IDEATION_SYSTEM_PROMPT`.
  2. `CURATED_OFFLINE_CATALYSTS` still contains regional/Egyptian companies (Swvl, Fawry, B.TECH, Capiter) which conflicts with Guardian Pillar 4 (100% non-Arab global case studies) when fallback triggers.
  3. Does not yet co-ideate full **Packaging-First** pitches (Paradox Title + 3 Thumbnail Concepts + First-30s Hook) with `CMOAgent` and `CreativeDirectorAgent` for `STATE_1_PACKAGING_FIRST`.

---

### 6. `ResearchAgent` — `agents/research.py` (492 lines)
- **Model Tier**: `ModelTier.PRO` (`gemini-4-argon`).
- **System Prompt & Persona Depth**: Inline investigative financial historian prompt inside `compile_case_dossier`; no top-level `RESEARCH_SYSTEM_PROMPT`.
- **Hard Tools, Memory & Integrations**:
  - **Real**: `skills.scrape_sec_edgar` (live SEC EDGAR submissions API), `skills.fetch_stock_history` (`yfinance`), `skills.parse_pdf_report` (`PyPDF2`/`pypdf`), `skills.web_search`, `FINANCIAL_KNOWLEDGE_BASE` fallback, Jaccard anti-duplication check (`verify_micro_content_anti_duplication`).
- **Input/Output Contract & Validation**: `build_dossier_model` / `compile_and_save` enforce Pydantic `CaseDossierModel` + `SchemaValidator` (`case_dossier.json` / `.md`); `compile_case_dossier` returns raw `Dict[str, Any]` without Pydantic validation.
- **Current Gaps / Weaknesses**:
  1. Two separate output shapes (`compile_case_dossier` dict vs `compile_and_save` `CaseDossierModel`) — Phase 2 (`02_case_dossier.json`) should unify on a single validated contract.
  2. `FINANCIAL_KNOWLEDGE_BASE` fallback only covers `SWVL` and `FAWRY` (regional), plus a generic synthetic template.

---

### 7. `ScriptwriterAgent` — `agents/scriptwriter.py` (626 lines)
- **Model Tier**: `ModelTier.PRO` (`gemini-4-argon`).
- **Linked Modules**: `studio/storytelling/{causality_linter.py, narrative_architect.py, plot_twist_engine.py}`, `.agents/skills/dramatic-scriptwriting/SKILL.md`, `.agents/agents/scriptwriter/agent.md`.
- **System Prompt & Persona Depth**: Strong `SCRIPTWRITER_SYSTEM_PROMPT` enforcing Paradox Hook (first 30s), South Park *Therefore/But* causality rule, Plot Twist climax, Open-Loop Information Gaps, *عامية المثقفين* tone, and Trojan Horse Masterclass.
- **Hard Tools, Memory & Integrations**:
  - **Real**: `PlotTwistEngine`, `NarrativeArchitect`, `CausalityLinter`, `DialectLinter`, `ExemplarLoader`, `skills.query_channel_memory` (ChromaDB/JSON vector memory), inline `GuardianAgent` 2-turn reflexion loop, `VirtualDirectorAgent` call sheet in `generate_production_script_model`.
- **Input/Output Contract & Validation**: `generate_production_script_model` / `compile_and_save` enforce Pydantic `ProductionScriptModel` + `SchemaValidator`; `generate_script(dossier=...)` returns an unvalidated `Dict[str, Any]`.
- **Current Gaps / Weaknesses**:
  1. Currently invokes `VirtualDirectorAgent` *inside* `generate_production_script_model` and only runs Guardian reflexion inside the `Dict` path (`generate_script(dossier=...)`), whereas Phase 2 requires `ScriptwriterAgent` $\rightarrow$ `CausalityLinter` + `GuardianAgent` (max 2 retries) $\rightarrow$ sequential `VirtualDirectorAgent` on the locked Arabic script.
  2. No `01_approved_packaging.json` (First-30s payoff) or `02b_yahya_voice_dna.json` injection parameters yet.

---

### 8. `VirtualDirectorAgent` — `agents/virtual_director.py` (103 lines)
- **Model Tier**: Purely deterministic Python (no LLM calls).
- **System Prompt & Persona Depth**: None (`__init__` takes no `api_handler` or prompt).
- **Hard Tools, Memory & Integrations**: Deterministic templates for COOPIC flash umbrella angles, JOUNIVO dual-channel lapel mic placement, 4K 25fps camera framing, wardrobe rules, and `generate_call_sheet()`.
- **Input/Output Contract & Validation**: Returns raw `Dict[str, Any]` (`VirtualDirectorSetup` subset); no `SchemaValidator`.
- **Current Gaps / Weaknesses**:
  1. Static hardcoded call sheet regardless of script beats — does **not** yet read the locked Arabic script to inject per-block `1.0x`/`1.15x` digital punch-in cues or 2.5D forensic tear-sheet triggers required in Phase 2 `STATE_3`.

---

### 9. `DesignerAgent` — `agents/designer_agent.py` (2,369 lines)
- **Model Tier**: `ModelTier.PRO` (`gemini-4-argon`) + `gemini-3-pro-image` (Nano Banana Pro).
- **Linked Modules**: Orchestrates all 7 micro-agents in `studio/creative_agency/`, plus `tools/creative_studio/*`, `tools/design_studio.py`, `tools/thumbnail_archetypes.py`, `.agents/skills/{graphic-design-studio,motion-graphics-engine,forensic-infographics-engine}/SKILL.md`, and `.agents/agents/graphic-designer/agent.md`.
- **System Prompt & Persona Depth**: Strong `DESIGNER_SYSTEM_PROMPT` enforcing Category Design, the 3-Element Thumbnail Rule, palette discipline, and 12 Thumbnail Archetypes.
- **Hard Tools, Memory & Integrations**:
  - **Real**: Full `studio/creative_agency/` 7-agent pipeline, Playwright/Chromium HTML5 Arabic typography (V1 & V2), OpenCV/PIL compositing, `AssetHunter` (Wikimedia), `MotionGraphicsEngine`, `VectorLogoEngine`, `VisualAuditor`.
- **Input/Output Contract & Validation**: No Pydantic `SchemaValidator`; relies on dict blueprints and `AgencyArtCriticAgent` numeric/vision audit gates (`PASS`/`FAIL`).
- **Current Gaps / Weaknesses**:
  1. Large monolithic file (`2,369` lines) mixing legacy PIL/NanoBanana v1 paths alongside the newer `studio/creative_agency/` 7-agent pipeline.

---

### 10. `GraphicDesignAgent` — `agents/graphic_designer.py` (308 lines)
- **Model Tier**: `ModelTier.ARGON` (`gemini-4-argon`).
- **System Prompt & Persona Depth**: `SYSTEM_PROMPT` enforcing corporate espionage aesthetic, 3-Element Thumbnail Rule, and Navy/Slate/Gold/Crimson palette.
- **Hard Tools, Memory & Integrations**: Pure PIL + `arabic_reshaper` + `python-bidi` (`render_master_thumbnail`, forensic cards). Used by `PublishingAgent`.
- **Input/Output Contract & Validation**: Returns `Path` objects; no schema validation.
- **Current Gaps / Weaknesses**:
  1. Superseded in quality by `DesignerAgent` + `studio/creative_agency/` (Playwright `Cairo-Black` V1/V2 + OpenCV compositing), yet `PublishingAgent` still calls `GraphicDesignAgent` directly.

---

### 11. `PostProductionAgent` — `agents/post_production.py` (333 lines)
- **Model Tier**: `ModelTier.PRO` (`gemini-4-argon`).
- **Linked Modules**: `studio/post_production/{chroma_keyer.py, color_grading.py, cutting_engine.py, timeline_assembler.py, broll_engine.py, el_daheeh_pipeline.py}`, `studio/motion/{kinetic_captions.py, audio_visualizer.py}`, `.agents/skills/post-production-studio/SKILL.md`, `.agents/agents/post-production/agent.md`.
- **System Prompt & Persona Depth**: Deep `POST_PRODUCTION_SYSTEM_PROMPT` enforcing Al-Mokhber/Droos/El-Daheeh/Bloomberg benchmarks, zero synthetic AI faces, 4-track timeline architecture (`V1`–`V3`, `A1`), Rec.709 teal-orange grading, and 15–25s pattern interrupts.
- **Hard Tools, Memory & Integrations**:
  - **Real**: Full DSP/CV stack (`despill_natural`, `apply_3band_psf_deconvolution`, `apply_teal_orange_split_toning`, `apply_light_wrap`, `detect_silence_segments`, `FilmoraMultiTrackTimeline`, `render_master_composite_video`, `ElDaheehPostProductionPipeline`).
- **Input/Output Contract & Validation**: Returns structured Python dicts / XML paths; no `SchemaValidator`.
- **Current Gaps / Weaknesses**:
  1. `plan_post_production_workflow` and `STATE_4` are not yet connected end-to-end with `StudioAssetEngine` inside `pipeline.py`.

---

### 12. `StudioAssetEngine` — `agents/asset_engine.py` (226 lines)
- **Model Tier**: Purely deterministic Python (+ optional local Whisper ML model).
- **System Prompt & Persona Depth**: None.
- **Hard Tools, Memory & Integrations**:
  - **Real**: `FilmoraXMLGenerator`, `get_media_duration_seconds`, `StateManager`, optional `whisper` Arabic transcription.
  - **Fallback**: Simulated script-block timing alignment when `whisper` is absent; hardcoded fallback `punch_in_blocks=[1, 2, 8, 15]` and default shorts timestamps if fuzzy matching misses.
- **Input/Output Contract & Validation**: Reads `.specify/production_script.json` and writes FCPXML; no `SchemaValidator`.
- **Current Gaps / Weaknesses**:
  1. Hardcoded `punch_in_blocks=[1, 2, 8, 15]` instead of consuming `VirtualDirectorAgent` cues from the locked script.
  2. Duplicate/overlapping responsibility with `tools/asset_engine.py` (which holds Season 0 `scan_ready_for_upload` & FFmpeg/Gemini transcript extraction).

---

### 13. `PublishingAgent` — `agents/publishing.py` (204 lines)
- **Model Tier**: Purely deterministic Python (no LLM calls).
- **System Prompt & Persona Depth**: None.
- **Hard Tools, Memory & Integrations**:
  - **Real**: `YouTubeClient` (live OAuth 2.0 resumable upload when `client_secret.json`/`token.json` exist; simulated mode otherwise), `StateManager`.
- **Input/Output Contract & Validation**: Reads `production_script.json`, writes dummy `.mp4` placeholders if video files don't exist yet, returns status `Dict`.
- **Current Gaps / Weaknesses**:
  1. `publish_episode_package` has **hardcoded Uber placeholder values** (`"مسرحية أوبر: الإطاحة بالمؤسس"`, `"Uber Technologies, Inc."`, `"خسائر 10.4 مليار دولار"`) passed to `composite_thumbnail()`.
  2. Uses legacy `GraphicDesignAgent` instead of `DesignerAgent` / `creative_agency` V2 thumbnails, and assumes fixed 5-minute chapter spacing.

---

### 14. `CMOAgent` — `agents/cmo.py` (1,779 lines)
- **Model Tier**: `ModelTier.ARGON` / `ModelTier.PRO` (`gemini-4-argon`).
- **System Prompt & Persona Depth**: Deep `CMO_SYSTEM_PROMPT` covering Category Design (*Forensic Executive Edutainment*), Dual-Track Funnel (Young Builders + C-Suite Leaders), Phased Monetization, Anti-Generic Social Policy, and Boardroom Debate & Rapid Verdict Engine.
- **Hard Tools, Memory & Integrations**:
  - **Real**: `ExemplarLoader`, `skills.scrape_competitor_stats`, `generate_episode_packaging_blueprint` (full Arabic hooks, titles, LinkedIn 7-slide carousel data, X threads, Shorts timestamps), `generate_marketing_calendar`.
  - **Stubbed Skills**: `skills.post_to_linkedin`, `skills.post_to_twitter`, `skills.generate_image_assets` return local `"queued"`/`"posted"` dicts (no live social posting APIs).
- **Input/Output Contract & Validation**: `MarketingCalendar` + `SchemaValidator` for calendars; episode packaging blueprints return structured dicts with hardcoded Season 0 episode hook overrides (`ep1_honda`–`ep4_slack`).
- **Current Gaps / Weaknesses**:
  1. Social publishing (`post_to_linkedin`, `post_to_twitter`) is stubbed.
  2. Contains large episode-specific hardcoded hook blocks (`ep1`–`ep4`) inside `cmo.py`.

---

### 15. `EngagementAgent` — `agents/engagement.py` (395 lines)
- **Model Tier**: `ModelTier.ARGON` / `ModelTier.PRO` (`gemini-4-argon`).
- **System Prompt & Persona Depth**: Deep `ENGAGEMENT_SYSTEM_PROMPT` covering Dual-Track Community Nurturing, *عامية راقية* tone, Closed-Loop Co-Creation, Wednesday-to-Friday Boardroom Debate Mining, and Zero-Tolerance Trolling Defense.
- **Hard Tools, Memory & Integrations**:
  - **Real**: `skills.fetch_youtube_comments` (YouTube Data API v3 / public RSS / `telemetry_store.json`), `community_pulse.json` writer.
  - **Stubbed**: `skills.post_youtube_reply` returns a local `"posted"` dict without calling YouTube OAuth write APIs.
- **Input/Output Contract & Validation**: Strict Pydantic `CommunityPulse`, `DraftedReply`, `IdeationSeed`, `SentimentOverview` + `SchemaValidator`.
- **Current Gaps / Weaknesses**:
  1. Live reply publishing (`post_youtube_reply`) is stubbed.

---

### 16. `MonetizationAgent` — `agents/monetization.py` (307 lines)
- **Model Tier**: `ModelTier.ARGON` / `ModelTier.PRO` (`gemini-4-argon`).
- **System Prompt & Persona Depth**: Deep `MONETIZATION_SYSTEM_PROMPT` enforcing Phase 1 `$0 selling` (Months 1–6) vs Phase 2 selective B2B alliances, Advisory Elevation, Brand Protection (disqualifying gambling/unregulated crypto/drop-shipping), and Data-Backed Enterprise Sales (`$5,000–$7,500` target).
- **Hard Tools, Memory & Integrations**:
  - **Real**: `skills.fetch_youtube_metrics`, `monetization_campaign.json` writer.
  - **Stubbed**: `skills.search_linkedin_b2b_leads`, `skills.send_gmail_pitch`, `skills.update_crm_pipeline` return local simulated dicts (no live Gmail/Notion/LinkedIn API calls).
- **Input/Output Contract & Validation**: Strict Pydantic `MonetizationCampaign`, `TargetLead`, `OutreachEmail`, `ConsultingCTA` + `SchemaValidator`.
- **Current Gaps / Weaknesses**:
  1. B2B lead search, Gmail outreach, and Notion CRM updates are local stubs.

---

## 2. Creative Agency Micro-Agents (`studio/creative_agency/`)

| Micro-Agent | File | Model Tier | Prompt / Role Depth | Real Tools & Integrations | Validation & Gaps |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CreativeDirectorAgent** | `creative_director.py` (563L) | `gemini-3-pro` (default) | 3-stage narrative brainstorm (Paradox $\rightarrow$ Left-52%/Right-45% `#050D0A` visual metaphors $\rightarrow$ retouch directive) | Gemini API + dynamic offline linguistic synthesis; `_FORBIDDEN_PROMPT_PHRASES` filter | Dict output; no Pydantic schema yet for `STATE_1` text/concept mode |
| **FrameHarvesterAgent** | `frame_harvester.py` (999L) | Deterministic Python/CV | Automated video pose harvester | `ffmpeg`, OpenCV `FaceDetectorYN` (YuNet ONNX), `rembg` (`bria-rmbg`), banner/insert & non-talking/open-eye/gaze filters, green despill | File/metrics dict; `ffmpeg` dense 4fps sweep not yet default inside `harvest_top_poses` |
| **PortraitStylizerAgent** | `portrait_stylizer.py` (753L) | Deterministic Python/CV | Studio HDR retoucher & 3D relighter | OpenCV bilateral frequency separation, CLAHE eye catchlights, 3D chiaroscuro rim, optional GFPGAN/super-res | RGBA PNG output; degrades gracefully if GFPGAN absent |
| **ScenePainterAgent** | `scene_painter.py` (995L) | `ModelTier.NANO_BANANA_PRO` | Full-bleed `1920x1080` documentary plate painter | `custom_plates/` loader, Nano Banana Pro generation, `AssetHunter` Wikimedia collage, OpenCV quality gate | Plate `Path`; skips generation cleanly in `typography_only` mode |
| **OpticalCompositorAgent** | `optical_compositor.py` (351L) | Deterministic Python/CV | Cinema-grade plate + host optical blender | OpenCV/NumPy emerald-obsidian gradient mask, bottom vignette, face/glasses rim match | JPEG output; bypassed cleanly when `custom_plates/` already unified |
| **ArabicTypographerAgent** | `arabic_typographer.py` (847L) & `arabic_typographer_v2.py` (1,134L) | Deterministic Python + Chromium | V1 classic & V2 diversified RTL broadcast typography (`Cairo-Black`) | Playwright/Chromium HTML5 rendering, Pillow/HarfBuzz optical row splitting, equal optical padding, 9-preset V2 rotation + dark-window placement | Pixel/JSON geometry metadata; requires local Chromium & `Cairo-Black.ttf` |
| **AgencyArtCriticAgent** | `art_critic.py` (576L) | `ModelTier.PRO` (`gemini-4-argon`) | Multimodal competitor benchmark & mobile squint critic | Local WCAG contrast, left-clipping & right-safezone leak audit + Gemini Vision side-by-side comparison vs `media/benchmarks/` | Numeric `PASS`/`FAIL` report dict; falls back to local pixel audit offline |

---

## 3. Storytelling Modules (`studio/storytelling/`) & IDE Skills (`.agents/skills/`)

- **`CausalityLinter`** (`studio/storytelling/causality_linter.py`, 114L): Deterministic regex linter scoring *Therefore* (`وبالتالي`) and *But* (`لكن`) transitions against weak linear connectors (`وبعدين`, `وبعد كدة`, `ثم بعد ذلك`). Target `causality_score >= 0.75` and `weak_count <= 2`.
- **`NarrativeArchitect`** (`studio/storytelling/narrative_architect.py`, 175L): Deterministic 5-Act docuseries beat-sheet builder (*Paradox Hook $\rightarrow$ Genesis $\rightarrow$ Conflict & False Peak $\rightarrow$ Reversal/Plot Twist $\rightarrow$ Masterclass & Verdict*).
- **`PlotTwistEngine`** (`studio/storytelling/plot_twist_engine.py`, 113L): Deterministic selector across 6 business reversal archetypes (`arch_rival_bailout`, `self_inflicted_wound`, `footnote_fraud`, `boardroom_coup`, `trojan_horse_pivot`, `cannibalization_gambit`).
- **Domain Skills (`.agents/skills/`)**:
  - `dramatic-scriptwriting`: 7 storytelling laws (Paradox Hook, Therefore/But, Information Gap, Egyptian Arabic *عامية المثقفين*).
  - `graphic-design-studio`: 3-Element Thumbnail Rule, Chiaroscuro lighting, `Cairo-Black`/RTL specs.
  - `post-production-studio`: `-30` to `-35 dB` silence trim, `despill_natural`, 3-Band PSF deconvolution, Rec.709 grading.
  - `motion-graphics-engine`: Programmatic `studio.motion` easing curves + Apple ProRes 4444 (`yuva444p10le`) alpha overlays.
  - `forensic-infographics-engine`: 2.5D `cv2.warpPerspective` SEC/court cards, yellow highlighter sweeps, crimson stamp bounce.

---

## 4. Top Priority Fixes Before / During Phase 2
1. **Unify `DidaAgent` Voice DNA (`STATE_2` / Gate 2)**: Add `extract_voice_dna(ogg_bytes, dossier_summary)` returning `02b_yahya_voice_dna.json`.
2. **Enforce Packaging-First & Clean Fallback (`STATE_1`)**: Add `CreativeDirectorAgent` text/concept mode into `STATE_1` and replace regional fallback companies in `CURATED_OFFLINE_CATALYSTS` / `FINANCIAL_KNOWLEDGE_BASE` with 100% non-Arab global cases aligned to Guardian Pillar 4.
3. **Decouple `ScriptwriterAgent` $\rightarrow$ `GuardianAgent` $\rightarrow$ Sequential `VirtualDirectorAgent` (`STATE_3`)**: Remove `VirtualDirectorAgent` call from inside `ScriptwriterAgent`, run `CausalityLinter` + `GuardianAgent` (max 2 autonomous retries), and upgrade `VirtualDirectorAgent` to inject `1.0x`/`1.15x` punch-in cues & 2.5D tear-sheet triggers directly from the locked script.
4. **Fix `PublishingAgent` Hardcoded Uber Strings (`STATE_5`)**: Replace hardcoded Uber thumbnail args with dynamic metadata from the episode's script/blueprint and wire `DesignerAgent` V2 thumbnails.
5. **Document/Implement Live OAuth Connectors (`tools/skills.py`)**: LinkedIn, X/Twitter, Gmail, Notion CRM, and YouTube comment replies are currently local queued/posted stubs.
