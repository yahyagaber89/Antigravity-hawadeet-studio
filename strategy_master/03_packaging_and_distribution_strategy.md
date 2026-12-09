# 03. Packaging & Distribution Strategy — Hawadeet Business (حواديت بيزنس)

**Co-Authored By:** `CMOAgent` (`agents/cmo.py`) + `DesignerAgent` (`agents/designer_agent.py`) + `studio/creative_agency/`  
**Architecture Baseline:** Hawadeet OS v5 (`specs/hawadeet_v5_architecture.md`)

---

## 1. The "Packaging-First" Law (`STATE_1_PACKAGING_FIRST`)

In Hawadeet OS v5, **no deep forensic research or 25-minute scripting begins until Packaging is validated**.
1. `IdeationAgent.synthesize_pitches()` generates 3 global non-Arab case study pitches (`HUB` / `HERO` / `EVERGREEN_HELP`) paired with 3 thematic weekly reel seeds each.
2. `CMOAgent.build_upstream_packaging_brief(pitch)` locks the **5 Mandatory Title Archetypes**, **Thumbnail Hook** (`<= 5` words), **First-15s Silent Autoplay-on-Hover Visual Hook**, and **First-30s Spoken Payoff**, auditing complementarity via `skills.check_title_thumbnail_complementarity()` (`overlap_ratio <= 0.20`).
3. `DesignerAgent.draft_pre_shoot_concepts(pitch, cmo_hook)` collaborates with `CreativeDirectorAgent` in text/concept mode to stage 3 divergent compositional archetypes.
4. `DidaAgent` presents the packaged pitches at **Gate 1** -> Founder approval locks `01_approved_packaging.json`.

---

## 2. The 3 Compositional Thumbnail Archetypes & Refined Key-Art Rules (`studio/creative_agency/`)

To eliminate subscriber banner blindness, Variants A, B, and C rotate across **3 Distinct Compositional Archetypes** rather than locking Dr. Yahya into a single static corner:

| Variant | Compositional Archetype | Visual Staging & Negative Space | Protagonist / Human Rule (`AgencyArtCriticAgent`) |
| :---: | :--- | :--- | :--- |
| **A** | **The Forensic Split (Asymmetric 52/45)** | Dr. Yahya on Right-45% (or flipped Left-45%) + symbolic forensic scene/artifact | Clean studio portrait + zero random background crowd clutter |
| **B** | **The Titan Duel / Confrontation** | High-contrast documentary clash between 2 warring titans/CEOs/brands | **1–2 primary historical protagonists/rivals permitted** + zero random AI crowd |
| **C** | **The Macro Anomaly / Evidence Canvas** | Visual paradox, forensic tear-sheet, or scale shock dominates `70%` of frame | Pure documentary key-art or archival portrait card for cold-audience curiosity |

### 7-Agent Creative Agency Pipeline
- **`CreativeDirectorAgent`** (`studio/creative_agency/creative_director.py`): `ModelTier.PRO` (`gemini-4-argon`) bespoke visual metaphor ideation (`brainstorm_bespoke_visual_metaphors`), treating `cinematic_glow`, `crimson_trapezoid`, and `archival_newspaper` as flexible foundations.
- **`FrameHarvesterAgent` -> `PortraitStylizerAgent` -> `ScenePainterAgent` -> `OpticalCompositorAgent` -> `ArabicTypographerAgent` (V1/V2)**: Executes 4K compositing or `<5s` `--typography-only` renders on `custom_plates/`.
- **`AgencyArtCriticAgent`** (`studio/creative_agency/art_critic.py`): `ModelTier.PRO` vision critic auditing `168×94` mobile squint contrast (`>= 8.5:1`), zero random background crowd clutter, **plus** `artistic_originality_score`, `emotional_intrigue_score`, and `visual_storytelling_score`.

---

## 3. The 4-Element Packaging Law & 5 Mandatory Arabic Viral Title Archetypes

YouTube Packaging consists of **4 synchronized elements**:
1. **Thumbnail Hook (`<= 5` words, ideal `2–4` words):** Zero echoed core nouns/verbs from the title (`overlap_ratio <= 0.20` via `skills.check_title_thumbnail_complementarity`).
2. **5 Mandatory Arabic Viral Title Archetypes (`CMOAgent.build_upstream_packaging_brief`):**

| # | Archetype Code | Arabic Label | Psychological Trigger |
| :-: | :--- | :--- | :--- |
| **1** | `PARADOX` | *مفارقة النجاح والفشل* | Shatters conventional wisdom in 1 contradiction |
| **2** | `TITAN_DUEL` | *صراع العمالقة* | High-stakes human/corporate rivalry |
| **3** | `FORENSIC_NUMBER` | *الرقم السري / التشريح المالي* | Quantified shock grounded in SEC/market filings |
| **4** | `EXECUTIVE_MIRROR` | *مرآة مجلس الإدارة* | Mirrors Monday-morning boardroom dilemmas |
| **5** | `EVERGREEN_BLUEPRINT` | *الدرس الاستراتيجي للبحث* | High-intent perennial search & MBA framework |

3. **First-15-Second Silent Autoplay-on-Hover Visual Hook (`silent_hover_visual_hook_15s`):** Block 1 (`0:00–0:15`) triggers immediate `V3` 2.5D visual evidence motion + `1.15x` punch-in so muted feed scrollers tap the video.
4. **First-30-Second Spoken Payoff (`first_30s_payoff`):** `ScriptwriterAgent` pays off the thumbnail & title promise within `<= 65` words.

---

## 4. Bilingual Executive Authority (AR/EN) & 3+2 Short-Form Funnel

- **Bilingual Executive LinkedIn Carousels (AR/EN):** Upgraded from English-only to **Bilingual Executive Authority**—pairing high-status Egyptian/Arabic executive storytelling headlines with English MBA/Strategic framework terms so MENA C-Suite readers transition seamlessly into the Arabic YouTube masterclass.
- **3+2 Short-Form Funnel Rule:** Every Short/Reel follows **80% Micro-Resolution / 20% Cliffhanger Bridge + Native YouTube `Related Video` Link** (`native_related_video_link: True`), driving long-form watch time without cannibalizing Sunday's episode.

| Day | Channel / Format | Generator / Method | Strategic Funnel Role |
| :--- | :--- | :--- | :--- |
| **Sunday (Hub)** | YouTube 16:9 Main Episode (14–25 min) | `PublishingAgent` + `DesignerAgent` V2 + dynamic Act chapters | Flagship authority & watch-time anchor |
| **Mon / Tue / Thu** | 3 Trending News Bridge Reels (9:16) | `CMOAgent.design_thematic_weekly_reels_plan()` | 80% resolution / 20% cliffhanger + Related Video link to Sunday |
| **Tuesday** | LinkedIn 7-Slide Bilingual Carousel (AR/EN) | `CMOAgent` + `DesignerAgent.generate_linkedin_carousel()` | Captures C-Suite & institutional decision-makers |
| **Wednesday** | Case Cutdown Dilemma Short + Poll | `EngagementAgent` + `micro_content_extraction_zones` | Sparks Socratic Boardroom Debate |
| **Thursday / Friday** | X / Twitter 6-Post Documentary Thread | `CMOAgent` + `skills.post_to_twitter()` | Drives debate traffic & Tear-Sheet sign-ups |
| **Friday** | Rapid Verdict Short (`60–90s`) | `CMOAgent.generate_rapid_verdict_brief()` | Closes weekly debate with SEC proof + Related Video link |

---

## 5. Season 0 & Post-Shoot Packaging Unification (`tools/package_season0_episode.py`)

Both Season 0 finished renders (`Ready For Upload`) and Hawadeet OS v5 Saturday shoots (`STATE_4`) converge on the same packaging standards:
1. **Transcript & Companion Ingestion:** `extract_episode_transcript()` extracts spoken Arabic audio/text.
2. **Upstream Packaging & Thematic Reels:** `CMOAgent.build_upstream_packaging_brief()` + `CMOAgent.design_thematic_weekly_reels_plan()` ensure every Main Episode ships with 3 compositional thumbnail variants, 5 archetype titles, 25 tags, 7-slide Bilingual LinkedIn carousel, 6-post X thread, and 3 weekday thematic Reels.
3. **Custom Plate HITL Bridge:** Drop optional Google AI Pro **Nano Banana Pro** plates into `media/season0_launch/<slug>/custom_plates/plate_{1,2,3}.png` and re-run with `--typography-only --version v2` for `<5s` iteration.

---

## 6. Packaging & Distribution KPIs

- **Thumbnail CTR Gate:** `>= 7.5%` (Variants A, B, C rotated across compositional archetypes).
- **Tightened Complementarity Threshold:** `overlap_ratio <= 0.20` and `thumbnail_word_count <= 5` (ideal `2–4` words).
- **Squint & Mobile Readability:** `>= 8.5:1` WCAG luminance contrast at `168×94` mobile preview scale.
- **Short-to-Long Conversion:** Every 3+2 Short/Reel carries a native YouTube `Related Video` link back to Sunday's Main Episode.

---

## 7. Bilingual Executive Carousel (AR/EN) 7-Slide Structure

| Slide | Visual Role | Bilingual Copy Pattern (AR Headline + EN MBA Term) |
| :-: | :--- | :--- |
| **1** | **Cover Paradox** | Arabic curiosity hook + *"STRATEGIC CASE STUDY"* kicker |
| **2** | **The Clash** | Arabic conflict summary + *Core Strategy vs. Blindspot* comparison |
| **3** | **Empirical Proof** | Audited SEC/market numbers + KPI shock cards |
| **4** | **Turning Point** | 3-step historical timeline + *Inflection Point* |
| **5** | **Framework Map** | Academic model diagram (*Porter / Mintzberg / Christensen*) |
| **6** | **Boardroom Mandates** | 3 Cairo/Riyadh/Dubai Monday-morning executive rules |
| **7** | **Masterclass CTA** | Direct bridge to Sunday's full Arabic YouTube documentary |

### Packaging Pre-Flight Audit Checklist
- [ ] **4-Element Lock:** Thumbnail (`<= 5` words), 5 Archetype Titles, 15s Silent Hover Hook (`V3` + `1.15x`), and 30s Spoken Payoff locked at `STATE_1`.
- [ ] **Zero Echo:** `skills.check_title_thumbnail_complementarity()` returns `overlap_ratio <= 0.20`.
- [ ] **Compositional Variety:** Variants A, B, and C cover *Forensic Split*, *Titan Duel*, and *Macro Anomaly*.
- [ ] **Art Critic Clearance:** `AgencyArtCriticAgent` verifies `>= 8.5:1` mobile squint contrast and zero random background crowd clutter.

---

## 8. Code & Artifact Bindings

- **CMO Packaging:** `agents/cmo.py` -> `CMOAgent.build_upstream_packaging_brief()`, `design_thematic_weekly_reels_plan()`
- **Complementarity Gate:** `tools/skills.py` -> `check_title_thumbnail_complementarity()`
- **Key-Art Director:** `studio/creative_agency/creative_director.py` -> `CreativeDirectorAgent`
- **Multimodal Critic:** `studio/creative_agency/art_critic.py` -> `AgencyArtCriticAgent`
- **Artifacts:** `.specify/01_packaging_pitches.json`, `.specify/01_approved_packaging.json`, `.specify/04_launch_kit.json`
