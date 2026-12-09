# 02. Content & Story Strategy — Hawadeet Business (حواديت بيزنس)

**Co-Authored By:** `IdeationAgent` (`agents/ideation.py`) + `ResearchAgent` (`agents/research.py`) + `ScriptwriterAgent` (`agents/scriptwriter.py`)  
**Architecture Baseline:** Hawadeet OS v5 (`specs/hawadeet_v5_architecture.md`)

---

## 1. The 60/20/20 Long-Form Portfolio Mix (`portfolio_tier`)

Shorts and Reels are **companion spokes on every episode**, while Long-Form Sunday episodes follow a disciplined **60 / 20 / 20 Rolling Cadence** tagged via `portfolio_tier` (`HUB` | `HERO` | `EVERGREEN_HELP`) in `IdeationAgent`:

| `portfolio_tier` | Rolling Share | Format & Examples | Strategic Role |
| :--- | :---: | :--- | :--- |
| **`HUB`** | **60%** | Deep Boardroom Case Autopsies & Turnarounds (*LEGO, Apple 1997, Nokia, WeWork*) | Core weekly executive masterclasses deepening subscriber trust |
| **`HERO`** | **20%** | Broad Viral Rivalries & Household-Name Paradoxes (*Netflix vs. Blockbuster, Sony vs. Nintendo*) | Cold-audience discovery & high-CTR viral expansion |
| **`EVERGREEN_HELP`** | **20%** | Problem-First Strategic Masterclasses (*Pricing Power, Zara Supply Chain, Toyota Kaizen*) | Perennial search-intent acquisition solving recurring boardroom problems |

---

## 2. The Harmonized "3+2 Weekly Short-Form Ecosystem"

Implemented via `skills.scan_and_route_global_business_trends()` (`IdeationAgent`) and `CaseDossierModel.micro_content_extraction_zones` (`ResearchAgent`):
- **Supported Global Themes:** `Strategy, Marketing Wars, Supply Chain, Leadership, Innovation, M&A, Turnarounds, Corporate Drama`.
- **Tier A (Weekly Main Episode Pitch):** Multi-era historical arc, HBR/academic depth, dramatic twists (`CURATED_OFFLINE_CATALYSTS`: *Netflix vs. Blockbuster, Sony vs. Nintendo, LEGO Group, Zara, Toyota, Apple*).
- **Tier B — The 3+2 Short-Form Matrix:**

| Short-Form Stream | Weekly Cadence | Source Field & Owner | Strategic Function |
| :--- | :---: | :--- | :--- |
| **3 "Trending News Bridge" Reels** | Mon / Tue / Thu | `linked_weekly_reel_seeds` (`IdeationAgent` + `CMOAgent`) | Fast-moving global business news/articles bridged by exact `strategic_theme` to prove Sunday's Main Episode lesson |
| **2 "Case Cutdown & Verdict" Shorts** | Wed / Fri | `micro_content_extraction_zones` (`ResearchAgent` + `CMOAgent`) | Wednesday's Socratic Dilemma Teaser & Friday's Rapid Verdict Short without duplicating the main narrative hook |

---

## 3. Multi-Dimensional Research & Human Conflict Matrix (`ResearchAgent`)

Hawadeet Business **never** writes dry corporate Wikipedia summaries—every strategic and financial lesson is anchored in human ambition, rivalry, and high-stakes boardroom choices:
1. **Multi-Source Aggregation (`skills.fetch_global_business_and_financial_sources`):**
   - **Historical Context:** Wikipedia MediaWiki API extracts + chronological phase timelines.
   - **Strategic & Academic Literature:** `web_search` for HBR case angles, executive biographies, and market-share battles.
   - **Supporting Financial Proof:** `fetch_stock_history` and `scrape_sec_edgar`, backed offline by 100% non-Arab `FINANCIAL_KNOWLEDGE_BASE` datasets (`NETFLIX, LEGO, NOKIA, WIRECARD, WEWORK`).
2. **Human Protagonist & Boardroom Conflict Matrix (`CaseDossierModel.human_conflict_matrix`):**
   - `protagonist_name_and_role`: Lead executive or founder at the center of the storm.
   - `psychological_blind_spot_or_obsession`: The human flaw or cognitive bias driving the decision.
   - `opposing_rival_or_faction`: Board coalition, activist investor, or arch-rival.
   - `decisive_boardroom_turning_point`: The exact meeting, memo, or betrayal that flipped the outcome.
3. **Standardized Output Contract (`02_case_dossier.json`):**
   - Includes `executive_5_bullets_ar`, `core_debate_question_ar`, `dramatic_plot_twists`, `lessons_learned_ar`, `linked_reel_articles`, and `human_conflict_matrix`.

---

## 4. The Creative Writers' Room & Retention Laws (`ScriptwriterAgent`)

`ScriptwriterAgent` (`agents/scriptwriter.py`, `ModelTier.PRO` / `gemini-4-argon`) is **decoupled from `VirtualDirectorAgent`** so the script clears `GuardianAgent` before cinematic directing begins:
1. **Creative Lens Debate (`brainstorm_bespoke_narrative_angle`):** Debates 3 lenses (*The Strategic Duel*, *The Comeback Miracle*, *The Blind-Spot Tragedy*, *The Heist/Pivot*, *In Media Res Mystery*) and eliminates textbook clichés.
2. **The Double-Loop Retention Law:** Never close Curiosity Loop A until Curiosity Loop B is already open in the viewer's mind.
3. **The Interwoven Micro-Insight Law:** Weave **60% of the MBA/DBA strategic insights inside the dramatic turning points of Acts 2–4**, eliminating the Minute-19 Drop-Off Cliff so Act 5 is a punchy 90–120s boardroom knockout.
4. **The Abrupt High-Impact Ending Law:** Ban outro throat-clearing (*"وبكده نكون وصلنا لنهاية حلقتنا..."*, *"متنسوش اللايك والسبسكرايب"*); end on `boardroom_takeaway_ar` + a 5-second bridge to the 2-Page Executive Tear-Sheet or next episode.
5. **Advisory Narrative Flow (`CausalityLinter`):** Flags monotonous exposition walls (`> 110` words) without forcing robotic keyword stuffing.
6. **Autonomous Self-Healing Loop (`max_retries = 2`):** Feeds `previous_guardian_critique` back to `ScriptwriterAgent` before escalating to `DidaAgent`.

---

## 5. Proportional Narrative Weights (14–25 Min Bespoke Runtimes)

| Act | Narrative Phase | Proportional Weight | Dramatic & Retention Function |
| :-: | :--- | :---: | :--- |
| **Act 1** | `HOOK` (The Paradox) | **`8–10%`** *(First-30s `<= 65 words`)* | Pays off `packaging_promise`; opens Curiosity Loop A |
| **Act 2** | `GENESIS` (The Stakes) | **`20%`** | Humanizes protagonists; weaves first MBA micro-insights |
| **Act 3** | `CORE_ARC` (Therefore/But) | **`45%`** | Double-Loop causal reversals, human conflict, and Plot Twist climax |
| **Act 4** | `RESOLUTION` (The Fallout) | **`15%`** | Shows **WHAT** happened while withholding the deeper strategic **WHY** |
| **Act 5** | `MASTERCLASS VERDICT` | **`10%`** *(`90–120s max`)* | Punchy boardroom knockout + `boardroom_takeaway_ar` + 5s bridge |

---

## 6. Weekly Editorial Cadence & Quality Gates

- **Monday (`STATE_0` -> `STATE_1`):** `IdeationAgent` routes 3 Tier A global pitches (`HUB`/`HERO`/`EVERGREEN_HELP`) + 9 Tier B reel seeds; Founder locks Gate 1.
- **Tuesday (`STATE_2`):** `ResearchAgent` compiles `02_case_dossier.json` (`human_conflict_matrix`); Dr. Yahya injects 2–3 min `.ogg` Voice-DNA at Gate 2.
- **Wednesday (`STATE_3`):** `ScriptwriterAgent` drafts -> `GuardianAgent` clears -> `VirtualDirectorAgent` scores `DirectorCueSheet` for Saturday shoot.

---

## 7. Human Conflict Matrix & 3+2 Anti-Duplication Examples

| Case Study | `protagonist_name_and_role` | `psychological_blind_spot_or_obsession` | `opposing_rival_or_faction` | `decisive_boardroom_turning_point` |
| :--- | :--- | :--- | :--- | :--- |
| **Netflix vs. Blockbuster** | Reed Hastings & John Antioco | Antioco protected `$800M` late-fee cash cow | Activist Carl Icahn & Netflix streaming pivot | 2000 Dallas meeting rejecting `$50M` buyout |
| **LEGO Group** | Jørgen Vig Knudstorp (CEO) | Predecessor over-diversified to `14,000` SKUs | Family board & LEGOLAND park expansionists | 2004 SKU 50% cut & park sale |
| **Nokia** | Olli-Pekka Kallasvuo & Stephen Elop | Middle-management fear hid Symbian delays | Apple iOS & Google Android ecosystems | 2011 "Burning Platform" memo leak |

### 3+2 Anti-Duplication & Retention Cliff Checklist
- [ ] **First-30s Rule:** Block 1 pays off `packaging_promise` in `<= 65` words with zero greeting filler.
- [ ] **Double-Loop Check:** Curiosity Loop B opens before Curiosity Loop A resolves in Acts 2–4.
- [ ] **60% Interwoven Micro-Insights:** Core MBA/DBA concepts embedded inside turning points—never saved for a 5-minute lecture.
- [ ] **Act 4 Withholding:** Act 4 reveals **WHAT** happened financially while holding the deeper strategic **WHY** for Act 5 (`90–120s`).
- [ ] **Abrupt High-Impact Ending:** Zero *"وبكده نكون وصلنا لنهاية حلقتنا"*; closes on `boardroom_takeaway_ar` + 5s bridge.
- [ ] **3+2 Short-Form Separation:** 3 Reels bridge live news (`linked_weekly_reel_seeds`); 2 Shorts extract Wednesday Debate & Friday Verdict (`micro_content_extraction_zones`).

---

## 8. Code & Artifact Bindings

- **Ideation Engine:** `agents/ideation.py` -> `IdeationAgent`, `classify_portfolio_tier()`
- **Research Engine:** `agents/research.py` -> `ResearchAgent.build_dossier_model()`
- **Dossier Schema:** `studio/contracts/dossier.py` -> `CaseDossierModel.human_conflict_matrix`
- **Scriptwriter Engine:** `agents/scriptwriter.py` -> `ScriptwriterAgent.brainstorm_bespoke_narrative_angle()`
- **Flow Critic:** `studio/storytelling/causality_linter.py` -> `CausalityLinter`
