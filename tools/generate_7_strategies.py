"""Hawadeet OS v5: Master 7 Creator Strategies Generator.

Orchestrates the canonical agents in `agents/` and `studio/creative_agency/`
(with both live Gemini Pro enrichment and deterministic offline synthesis)
to generate the 7 Master Strategy Playbooks in `strategy_master/`.

Usage:
  python tools/generate_7_strategies.py --part 1
  python tools/generate_7_strategies.py --part 2
  python tools/generate_7_strategies.py --all
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from agents.asset_engine import StudioAssetEngine
from agents.cdo import CDOAgent
from agents.cmo import CMOAgent
from agents.cso import CSOAgent
from agents.designer_agent import DesignerAgent
from agents.dida import DidaAgent
from agents.engagement import EngagementAgent
from agents.guardian import GuardianAgent
from agents.ideation import CURATED_OFFLINE_CATALYSTS, IdeationAgent
from agents.monetization import MonetizationAgent
from agents.post_production import PostProductionAgent
from agents.research import FINANCIAL_KNOWLEDGE_BASE, ResearchAgent
from agents.scriptwriter import ScriptwriterAgent
from agents.virtual_director import VirtualDirectorAgent
from core.api_handler import GeminiAPIHandler, ModelTier
import tools.skills as skills

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("tools.generate_7_strategies")


def _maybe_enrich_with_llm(
    api_handler: GeminiAPIHandler,
    section_title: str,
    context_summary: str,
    use_live_llm: bool = False,
) -> str:
    """Optionally synthesize an executive addendum via ModelTier.PRO when live LLM is enabled."""
    if not use_live_llm:
        return ""
    if getattr(api_handler.rate_limiter, "test_mode", False) or not api_handler.api_key:
        return ""
    prompt = (
        f"You are Dr. Yahya Gaber's Chief Strategy Advisor for Hawadeet Business (حواديت بيزنس).\n"
        f"Write a concise 4-bullet Executive Field Note (English + Egyptian Arabic boardroom terms) "
        f"for the playbook '{section_title}' grounded in this system state:\n{context_summary}"
    )
    try:
        res = api_handler.call_gemini(prompt=prompt, model=ModelTier.PRO.value)
        if res and res.strip():
            return f"\n\n## Executive Field Addendum (Gemini Pro)\n{res.strip()}\n"
    except Exception as exc:
        logger.warning("LLM enrichment skipped for '%s': %s", section_title, exc)
    return ""


def generate_strategy_01(
    api_handler: GeminiAPIHandler,
    use_live_llm: bool = False,
) -> str:
    """01: Brand & Positioning Strategy (CSOAgent + GuardianAgent)."""
    cso = CSOAgent(api_handler=api_handler)
    guardian = GuardianAgent(api_handler=api_handler)
    master = cso.generate_year_1_master_strategy()
    pillars = master.get("strategic_pillars", {})

    addendum = _maybe_enrich_with_llm(
        api_handler,
        "Brand & Positioning Strategy",
        f"Empire: {master.get('empire_name')}, Pillars: {list(pillars.keys())}",
        use_live_llm=use_live_llm,
    )

    return f"""# 01. Brand & Positioning Strategy — Hawadeet Business (حواديت بيزنس)

**Co-Authored By:** `CSOAgent` (`agents/cso.py`) + `GuardianAgent` (`agents/guardian.py`)  
**Founder & Executive Host:** Dr. Yahya Gaber (MBA, DBA Candidate, 15+ Years Enterprise Strategic Management & Digital Transformation)  
**Architecture Baseline:** Hawadeet OS v5 (`specs/hawadeet_v5_architecture.md`)

---

## 1. "Category of One" Positioning & 3-Tier Arab Executive Avatar Matrix

Hawadeet Business is **NOT** a generic finance news channel, a book-summary channel, or a regional gossip outlet. It occupies a **Category of One**: **Forensic Global Business Documentary Storytelling** delivered in refined Egyptian *عامية المثقفين* for Arab executives, founders, and ambitious professionals.

| Positioning Dimension | Legacy Arab Business Channels | Hawadeet Business (Category of One) |
| :--- | :--- | :--- |
| **Narrative Engine** | Textbook definitions or dry news recaps | Counter-intuitive paradoxes, plot twists, and human boardroom rivalries |
| **Geographic Scope** | Regional startups / local politics | **100% Non-Arab Global Business Case Studies** (US, Europe, Asia — public & private titans) |
| **Evidence Standard** | Unverified blogs or hype commentary | **2-Tier Evidence Protocol** (`CaseDossierModel` SEC/HBR + attributed investigative drama) |
| **Language Register** | Robotic MSA or sloppy street slang | **Sophisticated Egyptian Arabic (*عامية المثقفين*)** with zero AI-translated clichés |
| **Monetization Posture** | Early affiliate links & intrusive promos | **Months 1–6 `$0` Selling Discipline** -> Months 7+ Category-Exclusive B2B |

### The 3-Tier Audience Avatar Matrix (11:00 PM Psychological Pain Points)
| Tier | Target Persona | Age | 11:00 PM Pain Points & Boardroom Stakes |
| :-: | :--- | :---: | :--- |
| **Tier 1** | **The C-Suite & Family-Business Transformation Leader** | `35–55` | Fighting organizational inertia, legacy resistance, supply-chain/currency shocks, and "yes-man" boardroom culture |
| **Tier 2** | **The High-Growth Founder & Operator** | `27–40` | Navigating unit-economics traps, premature scaling, co-founder friction, and governance blind spots |
| **Tier 3** | **The Ambitious Intrapreneur & Future Executive** | `23–30` | Hungry to master real-world boardroom strategy, capital allocation, and executive decision-making |

### The "Global Case, Local Boardroom Mirror" Law
While Pillar 4 mandates that **100% of case studies are Non-Arab Global corporations** (public or private titans across the US, Europe, and Asia), Dr. Yahya's `signature_metaphor_ar` and `boardroom_takeaway_ar` must hold up a **mirror to the management habits and boardroom realities** our audience faces every Monday morning in **Cairo, Riyadh, and Dubai**:

| Global Case Study | Universal Strategic Failure / Win | Local Boardroom Mirror (Cairo / Riyadh / Dubai) |
| :--- | :--- | :--- |
| **Nokia (2007–2013)** | Middle-management fear hid bad news | Breaking "yes-man" reporting culture in family & corporate conglomerates |
| **LEGO (2003–2005)** | Unchecked SKU & capex diversification | Cutting unprofitable side-ventures during high-interest-rate cycles |
| **WeWork (2019)** | Storytelling masking unit-economics deficits | Auditing real cash-flow vs. vanity GMV/valuation decks |

---

## 2. Creator Archetype Phase-Shift Law & Gate 2 Voice-DNA

To prevent tone clashing (lecturing too early before earning emotional investment), Dr. Yahya's three archetypes shift deliberately across the 5-Act timeline:

| Episode Acts | Narrative Phase | Archetype Mix | Tone & Directing Mandate |
| :--- | :--- | :---: | :--- |
| **Acts 1 & 2** | `HOOK` & `GENESIS` | **100% Executive Storyteller (0% Lecturer)** | Pure intrigue, human stakes, and empathy for why the protagonist's decision looked smart at the time |
| **Acts 3 & 4** | `CORE_ARC` & `RESOLUTION` | **70% Critical Challenger / 30% Storyteller** | Forensic interrogation of strategic blind spots, hubris, or brilliant counter-moves |
| **Act 5** | `MASTERCLASS` | **100% Boardroom Mentor** | Calm, authoritative peer-to-peer synthesis of the MBA/DBA framework |

### Gate 2 `.ogg` Voice-DNA Integration (`agents/dida.py` -> `YahyaVoiceDNA`)
To ensure AI-drafted scripts never flatten Dr. Yahya's authentic personality, `STATE_2_FORENSIC_RESEARCH_AND_VOICE_DNA` enforces a mandatory **Gate 2 Voice-DNA Injection** via `DidaAgent.request_gate_2_voice_note_injection(...)` and `DidaAgent.extract_yahya_voice_dna(...)`.

| Schema Field (`YahyaVoiceDNA`) | Purpose in Scriptwriting (`ScriptwriterAgent`) | Guardian Verification (`GuardianAgent`) |
| :--- | :--- | :--- |
| `raw_transcript_ar` | Full verbatim transcript of Yahya's 2–3 min `.ogg` Telegram/WhatsApp note | Preserved as ground truth |
| `signature_metaphor_ar` | Yahya's Egyptian/Baladi strategic analogy mirrored to Cairo/Riyadh/Dubai realities | `check_voice_dna_integrity` verifies presence |
| `emotional_trigger` | The exact dramatic twist or executive detail that surprised Yahya | Anchors Act 3 climax framing |
| `verbatim_punchlines` | Exact spoken *عامية المثقفين* lines preserved **verbatim** | At least **2** verbatim punchlines required |
| `boardroom_takeaway_ar` | Practical executive rule articulated in Yahya's own words | Anchors Act 5 Masterclass verdict |

---

## 3. The *عامية المثقفين* Linguistic Bible & Anti-AI Blacklist

1. **The Anti-AI Translated-Idiom Blacklist (`agents/guardian.py` -> `BANNED_AI_TRANSLATED_CLICHES`):**
   `GuardianAgent` deterministically flags and vetoes robotic translated English phrases: `"في نهاية اليوم"`, `"دعنا نغوص في"`, `"لم يكن مجرد"`, `"الرقصة المعقدة"`, `"سلاح ذو حدين"`, `"في عالم يتسم بـ"`, and `"شهادة على"`.
2. **The Bilingual Executive Code-Switching Rule:**
   State natural English boardroom terms (*Unit Economics, Cash Burn, Turnaround, Supply Chain, Hostile Takeover, Margin Call*) where Arabic translations feel stiff, and immediately unpack them in sharp Egyptian boardroom Arabic (*"يعني بالبلدي كده..."*).
3. **Signature Verbal Rituals:**
   - **Cold-Open Paradox Drop:** Shatter conventional wisdom in the first 30 seconds without preamble.
   - **Act 5 Mentor Transition:** *"خلينا نقعد على طرابيزة مجلس الإدارة"* before unpacking the academic framework.
   - **Socratic Debate Sign-Off:** Close with a boardroom dilemma rather than a generic *"لا تنسوا اللايك"*.

---

## 4. Visual & Sonic Identity Bible ("The Late-Night Executive War Room")

### The Visual World Metaphor
Every visual asset evokes **The Late-Night Executive War Room**—where classified corporate dossiers are examined under a single directional desk lamp:

| Token Name | Hex Code | Psychological Role in Visual World |
| :--- | :--- | :--- |
| **Obsidian-Emerald Base** | `#050D0A` | Primary deep obsidian-emerald background & right 45% negative-space vignette |
| **Studio Forest Emerald** | `#081C15` | Card/banner surfaces matching Dr. Yahya's emerald-green studio wall |
| **Logo Emerald Accent** | `#1B4D3E` | Matches the `BUSINESS` typography in the official channel crest |
| **Bullion Gold** | `#F59E0B` / `#D4AF37` | Intellectual illumination—`حواديت` calligraphy, highlighter sweeps & key metrics |
| **Forensic Crimson** | `#DC2626` / `#B91C1C` | Urgency, `CONFIDENTIAL` rubber stamps, and strategic warning markers |
| **Financial Parchment** | `#F5F0E6` | Authentic tactile paper contrast for SEC dockets and archival broadsheets |

- **Typography Standard:** `Cairo-Black` (Weight 900), strict RTL optical justification, zero vertical stretching.

### The Sonic Identity Bible
- **Musical Stems:** Minimalist acoustic/electronic tension (cello, muted piano, subtle analog pulse). **Strictly banned:** upbeat corporate ukulele, generic lo-fi hip-hop, or melodramatic horror stingers.
- **Tactile Archival SFX:** Physical fountain-pen highlighter sweeps, paper/docket slides, microfiche clicks, and subtle sub-bass drops on valuation reveals. **Strictly banned:** cartoon YouTube whooshes or boings.
- **Vocal Cadence Standard:** Measured `125–135 WPM` baritone authority with deliberate `0.5s–0.7s` silence before key numerical or plot-twist reveals.

---

## 5. The Trust Manifesto & 2-Tier Evidence Protocol (`BR-02`)

`GuardianAgent` (`agents/guardian.py`, powered by `ModelTier.ARGON` / `PRO`) holds **Absolute Veto Authority** (`approved=False` halts the pipeline):
1. **Pillar 4 Jurisdictional Shield:** 100% Non-Arab Global Business Case Studies (public or private titans like *LEGO, IKEA, Zara, Sony, Netflix*). Code Anchor: `{pillars.get('pillar_4', '100% Non-Arab Global Case Study Mandate')}`.
2. **2-Tier Evidence Protocol (`BR-02`):**
   - **Tier 1 — Quantitative, Financial & Structural Claims:** Require primary verification from `CaseDossierModel` (SEC `10-K`/`20-F`/`8-K`, global exchange filings, HBR/academic cases, or market data).
   - **Tier 2 — Closed-Door Boardroom Drama & Human Rivalries:** Biographical and investigative reconstructions are permitted when framed with **Explicit Arabic Journalistic Attribution** (*"بحسب ما وثق..."*, *"على حسب مذكرات..."*, *"التقارير اللي خرجت من كواليس الاجتماع بتقول..."*) so `GuardianAgent` never vetoes vivid human storytelling.
3. **Transformative Fair Use & Dialect Purity:** Zero `Shutterstock`/`Getty`/`iStock`, zero AI face deepfakes, `DialectLinter` + `BANNED_AI_TRANSLATED_CLICHES` clean, and `SocietalValueTest` verified.

| Check ID | Gate / Agent | Enforcement Rule | Pass / Veto Condition |
| :-: | :--- | :--- | :--- |
| `BR-01` | `GuardianAgent` | Pillar 4 Global Case Study Mandate | Veto if any regional Arab/MENA entity is targeted |
| `BR-02` | `GuardianAgent` | 2-Tier Evidence Protocol (`verify_factual_claim`) | Tier 1 requires `CaseDossierModel` citations; Tier 2 requires Arabic journalistic attribution |
| `BR-03` | `GuardianAgent` | `DialectLinter` + `BANNED_AI_TRANSLATED_CLICHES` | Veto if street slang or robotic AI-translated idioms appear |
| `BR-04` | `GuardianAgent` | `check_voice_dna_integrity` | Veto if `signature_metaphor_ar` or `< 2` `verbatim_punchlines` missing |
| `BR-05` | `DesignerAgent` | Zero AI Faces & Fair Use | Veto if commercial stock or synthetic deepfake faces appear |

---

## 6. Quarterly Brand Health KPIs (`CDOAgent` + `CSOAgent`)

- **Audience Density Target:** `35,000–50,000` high-value executive & founder subscribers on YouTube; `15,000–25,000` decision-makers on LinkedIn in Year 1.
- **Retention & Authority Gate:** `APV >= 50.0%` and `CTR >= 7.5%` without sensationalist clickbait.
- **Zero-Trust-Erosion Guarantee:** `0` legal retractions, `0` unverified Tier 1 financial claims, and `100%` adherence to `$0` selling during Months 1–6.
- **Linguistic Purity Rate:** `100%` pass rate against `DialectLinter` and `BANNED_AI_TRANSLATED_CLICHES` across all published teleprompter scripts.
- **Voice-DNA Authenticity:** `100%` of Main Episodes include Dr. Yahya's Gate 2 `signature_metaphor_ar` and `>= 2` `verbatim_punchlines`.

### Weekly Brand Sign-Off Ritual
1. Confirm `01_approved_packaging.json` mirrors a Cairo/Riyadh/Dubai Monday-morning dilemma.
2. Verify `02b_yahya_voice_dna.json` preserves spoken *عامية المثقفين* verbatim.
3. Enforce `GuardianAgent` `BR-01`–`BR-05` zero-veto clearance before `VirtualDirectorAgent` scores `DirectorCueSheet`.
{addendum}"""


def generate_strategy_02(
    api_handler: GeminiAPIHandler,
    use_live_llm: bool = False,
) -> str:
    """02: Content & Story Strategy (IdeationAgent + ResearchAgent + ScriptwriterAgent)."""
    _ = IdeationAgent(api_handler=api_handler)
    _ = ResearchAgent(api_handler=api_handler)
    _ = ScriptwriterAgent(api_handler=api_handler)
    routed = skills.scan_and_route_global_business_trends()
    catalyst_names = ", ".join(c["company"] for c in CURATED_OFFLINE_CATALYSTS[:6])
    kb_names = ", ".join(FINANCIAL_KNOWLEDGE_BASE.keys())

    addendum = _maybe_enrich_with_llm(
        api_handler,
        "Content & Story Strategy",
        f"Global catalysts: {catalyst_names}; KB: {kb_names}; Themes: {routed.get('supported_themes')}",
        use_live_llm=use_live_llm,
    )

    return f"""# 02. Content & Story Strategy — Hawadeet Business (حواديت بيزنس)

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
- **Supported Global Themes:** `{", ".join(routed.get("supported_themes", []))}`.
- **Tier A (Weekly Main Episode Pitch):** Multi-era historical arc, HBR/academic depth, dramatic twists (`CURATED_OFFLINE_CATALYSTS`: *{catalyst_names}*).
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
   - **Supporting Financial Proof:** `fetch_stock_history` and `scrape_sec_edgar`, backed offline by 100% non-Arab `FINANCIAL_KNOWLEDGE_BASE` datasets (`{kb_names}`).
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
{addendum}"""


def generate_strategy_03(
    api_handler: GeminiAPIHandler,
    use_live_llm: bool = False,
) -> str:
    """03: Packaging & Distribution Strategy (CMOAgent + DesignerAgent + creative_agency)."""
    cmo = CMOAgent(api_handler=api_handler)
    sample_brief = cmo.build_upstream_packaging_brief({
        "company_or_case_study": "Netflix vs. Blockbuster",
        "working_title_arabic": "لماذا رفضت بلوكباستر شراء نتفليكس بـ 50 مليون دولار؟ | حواديت بيزنس",
        "thumbnail_concept": {"arabic_text_hook": "رفضوا 50 مليون!"},
        "the_hook_mystery": "كيف تحولت الصفقة المرفوضة إلى إمبراطورية بـ 300 مليار دولار؟",
    })

    addendum = _maybe_enrich_with_llm(
        api_handler,
        "Packaging & Distribution Strategy",
        f"Complementarity check: {sample_brief.get('complementarity_audit')}",
        use_live_llm=use_live_llm,
    )

    return f"""# 03. Packaging & Distribution Strategy — Hawadeet Business (حواديت بيزنس)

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
3. **Custom Plate HITL Bridge:** Drop optional Google AI Pro **Nano Banana Pro** plates into `media/season0_launch/<slug>/custom_plates/plate_{{1,2,3}}.png` and re-run with `--typography-only --version v2` for `<5s` iteration.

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
{addendum}"""


def generate_strategy_04(
    api_handler: GeminiAPIHandler,
    use_live_llm: bool = False,
) -> str:
    """04: Audience & Community Strategy (EngagementAgent + DidaAgent)."""
    engagement = EngagementAgent(api_handler=api_handler)
    pulse = engagement.generate_community_pulse()

    addendum = _maybe_enrich_with_llm(
        api_handler,
        "Audience & Community Strategy",
        f"Drafted replies: {len(pulse.drafted_replies)}; Ideation seeds: {len(pulse.ideation_seeds)}",
        use_live_llm=use_live_llm,
    )

    return f"""# 04. Audience & Community Strategy — Hawadeet Business (حواديت بيزنس)

**Co-Authored By:** `EngagementAgent` (`agents/engagement.py`) + `DidaAgent` (`agents/dida.py`)  
**Playbook Reference:** `.agents/skills/community-debate-and-b2b-crm/SKILL.md`  
**Architecture Baseline:** Hawadeet OS v5 (`specs/hawadeet_v5_architecture.md`)

---

## 1. The Community Funnel (Rented Land -> Owned Land)

YouTube, LinkedIn, and X are **rented distribution platforms**. Hawadeet Business systematically converts passive viewers into **owned executive relationships**:

```
Stage 1: Discovery (Rented)       ──> Sunday Main Episode + 3+2 Weekly Short-Form Ecosystem
Stage 2: Participation (Active)   ──> Wednesday–Friday Socratic Boardroom Debate & Poll
Stage 3: Value Exchange (Lead)    ──> 2-Page Executive Tear-Sheet ("ملخص مجلس الإدارة") via Pinned Comment
Stage 4: Owned Asset (Moat)       ──> «بريد مجلس الإدارة» Newsletter + Executive Telegram/WhatsApp Vault
```

---

## 2. The 2-Page Executive Tear-Sheet & Dual-Purpose Pinned Comment Engine

Implemented deterministically in `tools/skills.py` (`generate_executive_tear_sheet`) and wired into `EngagementAgent.build_executive_tear_sheet_and_pinned_comment()`:

### The 2-Page Executive Tear-Sheet (*ملخص مجلس الإدارة* — `04b_executive_tear_sheet.md`)
- **Page 1 (Case Autopsy & Timeline):** The core paradox, `human_conflict_matrix`, and verified strategic/financial turning points from `CaseDossierModel`.
- **Page 2 (Monday Morning Boardroom Checklist):** The MBA/DBA framework + Dr. Yahya's `boardroom_takeaway_ar` distilled into **3 diagnostic questions** an executive can ask their team on Monday morning.

### The Dual-Purpose Strategic Pinned Comment (`pinned_comment_ar`)
| Section | Content | Strategic Purpose |
| :--- | :--- | :--- |
| **Part A (Top)** | `core_debate_question_ar` Socratic Boardroom Dilemma | Sparks high-IQ executive debate & boosts comment velocity |
| **Part B (Bottom)** | Dual-Path Owned Capture Links: (1) *«بريد مجلس الإدارة»* Executive Newsletter + (2) Executive Telegram/WhatsApp Broadcast Vault | Converts YouTube viewers into owned subscribers with zero friction |

---

## 3. 4-Tier Comment Triage, Socratic Steel-Man Protocol & Pillar 4 Community Shield

Implemented in `EngagementAgent.triage_comment()` and `ENGAGEMENT_SYSTEM_PROMPT`:

| Tier | Comment Type | Handling Protocol | Action / Output |
| :-: | :--- | :--- | :--- |
| **Tier 1** | **Executive Insight & Counter-Thesis** | **Socratic "Steel-Man" Technique** in *عامية المثقفين*: validate business logic, add dossier nuance, ask a follow-up boardroom question | `SOCRATIC_STEEL_MAN_REPLY` |
| **Tier 2** | **Case Requests & Operational Questions** | Mine directly into next week's research & short-form backlog | `EXTRACT_TO_IDEATION_SEED` (`community_pulse.json`) |
| **Tier 3** | **Regional Defamation / Political Bait** | **Pillar 4 Community Shield:** Never validate or name-drop regional Arab companies/politics; pivot to universal global principles | `PILLAR_4_SHIELD_HOLD_OR_PIVOT` |
| **Tier 4** | **Crypto / WhatsApp Spam & Abuse** | Zero public engagement | `REJECT_AND_BLOCK` |

### The "Executive Comment Spotlight" Co-Creation Ritual
Every week, `EngagementAgent.select_spotlight_executive_comment()` selects the **#1 sharpest executive comment or counter-argument** (`spotlight_executive_comment` in `community_pulse.json`) to be featured on-screen in **Friday's Rapid Verdict Short** and in **Tuesday's «بريد مجلس الإدارة» Newsletter**—rewarding C-Suite viewers with intellectual prestige.

---

## 4. «بريد مجلس الإدارة» (Boardroom Briefing) Newsletter & Golden Hour HITL

### The 4-Block Weekly Executive Newsletter Blueprint
1. **Block 1 — Dr. Yahya's Voice-DNA Opening Note:** Personal Monday-morning boardroom reflection anchored in `02b_yahya_voice_dna.json`.
2. **Block 2 — The 2-Page Executive Tear-Sheet Download:** Direct access to `04b_executive_tear_sheet.md` / PDF.
3. **Block 3 — This Week's Boardroom Dilemma Poll:** Live link to Wednesday's Socratic debate.
4. **Block 4 — Last Week's `spotlight_executive_comment`:** Celebrating the sharpest reader/viewer insight.

### Sunday Golden Hour Community HITL (`DidaAgent` + `EngagementAgent`)
During the critical **First 60–120 Minutes** after Sunday's Main Episode launch:
- `EngagementAgent` drafts 5 Socratic Steel-Man replies + the Dual-Purpose Pinned Comment (`{len(pulse.drafted_replies)}` replies, `{len(pulse.ideation_seeds)}` ideation seeds).
- `DidaAgent` sends the drafted replies + Pinned Comment to Dr. Yahya on Telegram for **1-tap HITL approval** before `YouTubeClient` / `post_youtube_reply()` publishes live.

---

## 5. Weekly Community Operations Rhythm

| Window | Owner | Action | Output Artifact |
| :--- | :--- | :--- | :--- |
| **Sunday +0h to +2h** | `EngagementAgent` + `DidaAgent` | Golden Hour HITL approval -> post 5 Steel-Man replies + Dual-Purpose Pinned Comment | `04b_executive_tear_sheet.md` + live replies |
| **Tuesday** | `EngagementAgent` + `CMOAgent` | Publish 4-Block *«بريد مجلس الإدارة»* Newsletter | Owned subscriber conversion |
| **Wednesday 13:00** | `EngagementAgent` + `CMOAgent` | Launch Boardroom Debate Poll across YouTube, LinkedIn, and X | `boardroom_inquiry` payload |
| **Friday 15:00** | `CMOAgent` | Publish Rapid Verdict Short featuring `spotlight_executive_comment` | Vertical Short + debate recap |
| **Sunday (`STATE_0`)** | `EngagementAgent` | Mine Tier 2 comments & select `spotlight_executive_comment` | `.specify/community_pulse.json` |

---

## 6. Community Health KPIs & Code Bindings

- **Golden Hour Response Rate:** `100%` of Tier 1 executive comments replied to within 2 hours of Sunday launch.
- **Subscriber Conversion Rate:** `15–20` new subscribers per `1,000` views (`sub_conversion_per_1k`).
- **Pillar 4 Shield Compliance:** `0` regional Arab defamation/political bait engagements in public replies.
- **Code Bindings:** `agents/engagement.py` (`EngagementAgent`, `triage_comment`, `select_spotlight_executive_comment`), `tools/skills.py` (`generate_executive_tear_sheet`), `.specify/community_pulse.json`, `.specify/04b_executive_tear_sheet.md`.

---

## 7. Socratic "Steel-Man" Reply Examples & Golden Hour HITL Checklist

### Steel-Man Reply Pattern (*عامية المثقفين*)
| Viewer Comment (Tier 1) | Weak Generic Reply (Banned) | Steel-Man Executive Reply (Required) |
| :--- | :--- | :--- |
| *"بس التوسع السريع كان ضروري عشان حصة السوق"* | *"شكراً لرأيك يا فندم"* | *"نقطة ذكية جداً — فعلاً في أسواق الشبكات السرعة بتفرق، بس الأرقام في ملف SEC بتوضح إن تكلفة الاستحواذ فضلت أعلى من العائد. تفتكر إيه المؤشر اللي كان المفروض يوقفهم بدري؟"* |

### Sunday Golden Hour HITL Checklist (`DidaAgent` -> Telegram)
- [ ] **Step 1:** `EngagementAgent.build_executive_tear_sheet_and_pinned_comment()` generates `04b_executive_tear_sheet.md` + `pinned_comment_ar`.
- [ ] **Step 2:** `EngagementAgent.triage_comment()` classifies incoming comments into Tiers 1–4 (blocking Tier 4, shielding Tier 3).
- [ ] **Step 3:** `DidaAgent` sends 5 drafted Steel-Man replies + Dual-Purpose Pinned Comment to Dr. Yahya on Telegram for 1-tap approval.
- [ ] **Step 4:** Approved replies publish via `YouTubeClient` / `post_youtube_reply()` within 120 minutes of launch.
- [ ] **Step 5:** `EngagementAgent.write_community_pulse()` persists `spotlight_executive_comment` for Tuesday's *«بريد مجلس الإدارة»* and Friday's Rapid Verdict Short.
{addendum}"""


def generate_strategy_05(
    api_handler: GeminiAPIHandler,
    use_live_llm: bool = False,
) -> str:
    """05: Monetization & B2B Strategy (MonetizationAgent + GuardianAgent)."""
    monet = MonetizationAgent(api_handler=api_handler)
    cdo = CDOAgent(api_handler=api_handler)
    _ = GuardianAgent(api_handler=api_handler)
    cdo_payload = cdo.generate_analytics_payload()
    campaign = monet.generate_monetization_campaign(analytics_payload=cdo_payload.model_dump())
    lead_names = ", ".join(lead.company_name for lead in campaign.target_leads[:4]) or "Paymob, Tabby, Thndr"

    addendum = _maybe_enrich_with_llm(
        api_handler,
        "Monetization & B2B Strategy",
        f"Leads: {lead_names}; Leads count: {len(campaign.target_leads)}",
        use_live_llm=use_live_llm,
    )

    return f"""# 05. Monetization & B2B Strategy — Hawadeet Business (حواديت بيزنس)

**Co-Authored By:** `MonetizationAgent` (`agents/monetization.py`) + `GuardianAgent` (`agents/guardian.py`)  
**Playbook Reference:** `.agents/skills/community-debate-and-b2b-crm/SKILL.md`  
**Architecture Baseline:** Hawadeet OS v5 (`specs/hawadeet_v5_architecture.md`)

---

## 1. The Revenue Pyramid, 3-Tier B2B Packaging Matrix & Tier-3 Owned Assets

### The 3-Tier Revenue Pyramid
| Tier | Revenue Stream | Launch Window | Strategic Purpose |
| :--- | :--- | :---: | :--- |
| **Tier 1 (Baseline)** | YouTube AdSense & High-CPM Executive Finance/B2B Inventory | Month 1+ | Passive baseline covering studio tooling overhead |
| **Tier 2 (Core B2B)** | 3-Tier B2B Executive Brand Partnerships (`{lead_names}`) | Month 7+ | High-margin institutional partnerships backed by CDO telemetry |
| **Tier 3 (Owned High-Ticket)** | Executive Workshops, Cohort Masterclasses & Advisory Inbound | Month 9+ | Highest-LTV consulting & executive education flywheel |

### The 3-Tier B2B Partnership Packaging Matrix (`B2B_PACKAGING_MATRIX`)
| Package | Tier Name | Investment | Included Deliverables |
| :-: | :--- | :---: | :--- |
| **Package A** | **Single-Episode Executive Bridge** | **`$2,500 – $5,000`** | 1 Main Episode 45–60s Native Bridge + Partner Attribution on `04b_executive_tear_sheet.md` |
| **Package B** | **Monthly Strategic Theme Ownership** | **`$10,000 – $15,000`** | 4 Native Bridges + Co-Branded Header on 4 Tear-Sheets + 4 Bilingual LinkedIn Carousels + 4 *«بريد مجلس الإدارة»* Newsletters |
| **Package C** | **Quarterly Category-Exclusive B2B Residency** | **`$25,000 – $40,000`** | 90-Day 100% Category Exclusivity across 12 YouTube Episodes, 12 Tear-Sheets, 12 LinkedIn Carousels, and 12 Newsletters |

### The 3 Concrete Tier-3 Owned High-Ticket Assets
Leveraging Dr. Yahya Gaber's MBA/DBA and 15+ years of enterprise transformation leadership:
1. **Corporate "Boardroom War-Game" Executive Workshops:** Private simulation workshops for enterprise leadership teams in Egypt & GCC.
2. **The "Hawadeet Business Executive Cohort":** Quarterly Strategic Management & Digital Transformation Masterclass.
3. **High-Status Inbound C-Suite Advisory Funnel:** Subtle executive inquiry link on Page 2 of `04b_executive_tear_sheet.md` and inside *«بريد مجلس الإدارة»*.

---

## 2. Strict Church-and-State Firewall & Act 2 -> Act 3 Zero-Warning Native Bridge

### Resolving the Pillar 4 vs. Regional B2B Sponsor Paradox
- **Law 1 (Zero Paid Documentary Episodes):** Hawadeet Business **NEVER** sells full editorial episodes about a sponsor at any price. 100% of editorial case studies (`Acts 1–5`) remain Non-Arab Global Case Studies (Pillar 4).
- **Law 2 (`GuardianAgent.audit_sponsor_bridge` Isolation):** Approved regional/global B2B partners (`Paymob, Tabby, Thndr`, enterprise SaaS) are permitted inside the clearly labeled 45–60s **Executive Partner Bridge (*فقرة شريك مجلس الإدارة*)** without triggering a false-positive Pillar 4 editorial veto, while Pillar 4 remains strictly enforced across Editorial Acts 1–5.

### The Act 2 -> Act 3 Zero-Warning Native Sponsor Bridge (`generate_native_sponsor_bridge`)
Strictly placed at the **Act 2 -> Act 3 transition** right after opening a major Curiosity Loop (never in Act 1 or Act 5):
1. **Beat 1 (`15s`) — Strategic Mirror:** Reflects the global company's operational blind spot in the episode.
2. **Beat 2 (`25s`) — Seamless Pivot:** Shows how modern executives solve that exact problem using the partner (`*فقرة شريك مجلس الإدارة*`).
3. **Beat 3 (`10s`) — Tear-Sheet CTA & Snap-Back:** Points to the co-branded Tear-Sheet and snaps immediately back into Act 3.

---

## 3. The 2-Phase Monetization State Machine & B2B CRM (`data/b2b_sponsor_crm.json`)

Implemented via `MonetizationAgent.evaluate_monetization_phase(channel_month)`:
- **Phase 1 (`channel_month <= 6` — Pure Trust Vault):** Enforces `ad_insertion_enabled = False`, `$0` selling, 90/10 sponsor vetting filter, and persists episode themes + `CDOAgent` metrics into **`data/b2b_proof_vault.json`** as empirical proof for Month 7 outreach.
- **Phase 2 (`channel_month >= 7` — Active B2B Residency):** Unlocks `ad_insertion_enabled = True`, `generate_native_sponsor_bridge()`, and 10:1 Give-to-Ask B2B outreach via `skills.update_crm_pipeline()`.

| CRM Stage | Trigger & Owner | Empirical Proof Attached (`CDOAgent`) |
| :--- | :--- | :--- |
| **`Lead Identified`** | `CSOAgent` / `MonetizationAgent` targets fintech & SaaS leaders | Audience executive density & `data/b2b_proof_vault.json` |
| **`Pitch Sent`** | `MonetizationAgent` embeds live `AnalyticsPayload` metrics | CTR (`{cdo_payload.channel_kpis.click_through_rate_percent}%`), AVD, APV (`{cdo_payload.channel_kpis.average_percentage_viewed}%`) |
| **`Discovery Call`** | Founder / B2B Advisor reviews Package A / B / C exclusivity | 2-Page Executive Tear-Sheet co-branding options |
| **`Contracted`** | `GuardianAgent.audit_sponsor_bridge()` clears compliance | Persistent upsert in `data/b2b_sponsor_crm.json` |

---

## 4. Sponsor Evaluation SOP & Code Bindings

| Step | Owner | Verification Action | Exit Criteria |
| :-: | :--- | :--- | :--- |
| **1** | `MonetizationAgent` | `evaluate_monetization_phase(channel_month)` | Month `<= 6` logs Proof Vault; Month `>= 7` enables bridge |
| **2** | `MonetizationAgent` | `is_ethical_sponsor()` 90/10 vetting filter | Enterprise SaaS / Fintech / Executive Ed only |
| **3** | `GuardianAgent` | `audit_sponsor_bridge()` Church-and-State check | Isolated `sponsor_bridge` cleared; Acts 1–5 Pillar 4 intact |
| **4** | `skills.update_crm_pipeline` | Persist deal status into `data/b2b_sponsor_crm.json` | `status == "persisted"` |

- **Code & Artifact Bindings:** `agents/monetization.py` (`MonetizationAgent`, `B2B_PACKAGING_MATRIX`, `evaluate_monetization_phase`, `generate_native_sponsor_bridge`), `agents/guardian.py` (`audit_sponsor_bridge`), `data/b2b_proof_vault.json`, `data/b2b_sponsor_crm.json`.

---

## 5. 90/10 Sponsor Vetting & Disqualification Matrix

| Category | Status | Rationale (`MonetizationAgent.is_ethical_sponsor`) |
| :--- | :---: | :--- |
| **Enterprise Fintech & Payment Rails** (`Paymob`, `Tabby`) | `APPROVED` | Directly serves MENA founders & C-Suite operational needs |
| **WealthTech, Cloud & Enterprise SaaS** (`Thndr`, ERP/Cloud) | `APPROVED` | Aligns with Dr. Yahya's Digital Transformation specialization |
| **Executive Business Schools & MBA Programs** | `APPROVED` | Reinforces Societal Value Test & academic authority |
| **Unregulated Crypto / Forex / Gambling / Drop-Shipping** | `DISQUALIFIED` | Immediate hard block; erodes executive trust |

---

## 6. Tier-3 High-Ticket Executive Asset Blueprints (Months 9+)

1. **Corporate "Boardroom War-Game" Workshops (Egypt & GCC):**
   - Full-day live case simulation where C-Suite teams dissect an audited global turnaround/crisis and defend capital-allocation decisions before Dr. Yahya.
2. **Hawadeet Business Executive Cohort:**
   - 6-week quarterly cohort translating Season 1–4 global case studies into an actionable Strategic Management & Digital Transformation playbook.
3. **Inbound C-Suite Advisory Funnel:**
   - Zero cold outreach; high-trust inbound inquiries triggered from Page 2 of `04b_executive_tear_sheet.md` and *«بريد مجلس الإدارة»*.

### Month 1–6 `data/b2b_proof_vault.json` Record Format
```json
{{
  "channel_month": 3,
  "episode_topic": "Netflix vs. Blockbuster",
  "strategic_theme": "Strategy",
  "target_b2b_vertical": "Enterprise Fintech & SaaS",
  "cdo_metrics": {{"ctr_percent": 8.4, "average_percentage_viewed": 54.2}}
}}
```

### Month 7+ B2B Commercial KPIs
- **Inbound Discovery Rate:** Target 2+ qualified C-Suite or regional B2B inquiries/month via Tear-Sheet funnel.
- **Sponsor Retention:** Target >= 50% renewal from Package A pilots into Package B/C retainers.
- **Retention Guardrail:** Sponsor integration segment drop-off <= 4% relative to pre-bridge baseline.
- **Firewall Compliance:** 100% pass rate on `GuardianAgent.audit_sponsor_bridge` and 0% Pillar 4 editorial violations.
- **Tier-3 Pipeline:** Convert at least 1 flagship sponsor/quarter into a Corporate Boardroom War-Game Workshop.
{addendum}"""


def generate_strategy_06(
    api_handler: GeminiAPIHandler,
    use_live_llm: bool = False,
) -> str:
    """06: Operations & Production Strategy (VirtualDirectorAgent + PostProductionAgent + StudioAssetEngine)."""
    vd = VirtualDirectorAgent(api_handler=api_handler)
    pp = PostProductionAgent(api_handler=api_handler)
    _ = StudioAssetEngine()
    cam = vd.calculate_camera_framing()
    audio = vd.calculate_audio_placement()
    prompter = vd.calculate_teleprompter_rig_spec()
    audio_master = pp.get_audio_mastering_spec()

    addendum = _maybe_enrich_with_llm(
        api_handler,
        "Operations & Production Strategy",
        f"Camera: {cam.get('aspect_ratio')}; Mic: {audio.get('transmitter_1_placement')}; LUFS: {audio_master.get('target_integrated_lufs')}",
        use_live_llm=use_live_llm,
    )

    return f"""# 06. Operations & Production Strategy — Hawadeet Business (حواديت بيزنس)

**Co-Authored By:** `VirtualDirectorAgent` (`agents/virtual_director.py`) + `PostProductionAgent` (`agents/post_production.py`) + `StudioAssetEngine` (`agents/asset_engine.py`)  
**Architecture Baseline:** Hawadeet OS v5 (`specs/hawadeet_v5_architecture.md`)

---

## 1. The Frictionless Studio, Anti-Eye-Scan Teleprompter & Hardware Bible

Dr. Yahya's solo-host studio is standardized for **zero-setup-friction Saturday filming** and broadcast-grade 4K output:

| Subsystem | Locked Specification | Operational Rule |
| :--- | :--- | :--- |
| **Camera (`A-Cam`)** | `{cam.get('aspect_ratio', '16:9 native 4K UHD at 25fps')}` | Shutter `{cam.get('shutter_speed', '1/50s')}`, `{cam.get('aperture', 'f/2.8 - f/4.0')}`, `{cam.get('iso', 'ISO 100-400')}` |
| **Lighting (`COOPIC`)** | 45° camera-left Key Bounce Umbrella + camera-right Fill (`1/8`–`1/16`) | Tripod stands locked at eye-level; 4:1 dramatic or 2:1 analytical ratio |
| **Audio (`JOUNIVO`)** | `{audio.get('transmitter_1_placement', '18cm below chin')}` | Dual-channel `-6dB` belt safety backup + unity `0dB` external recorder |
| **Teleprompter (`teleprompter_rig_spec`)** | Center `{prompter.get('column_width_percent', 35)}%` column width, `{prompter.get('recommended_words_per_line', '4-5')}` Arabic words/line at `{prompter.get('lens_distance_meters', 2.2)}m` | **Anti-Eye-Scan Protocol:** `YahyaVoiceDNA` punchlines tagged `[OFF-PROMPTER / IMPROVISE WITH GESTURE]` |
| **Wardrobe** | Navy or charcoal tailored blazer, crisp open-collar shirt | Zero moiré patterns; **blazer/collar change cue** between Main 16:9 Episode and 3 Thematic 9:16 Reels |

---

## 2. The 90-Minute Saturday 1+3 Batch Shoot, Weekly Calendar & 2-Episode Buffer Vault

### A. Saturday 90-Minute 1+3 Batch Shoot Session (`build_saturday_batch_shoot_bundle`)
- **Unified Session (90 min):** Shoot **1 Main 16:9 Episode** (`55 min`) + **10-min blazer/collar change cue** + **3 Thematic 9:16 Reels** (`25 min`) in a single studio setup.
- **2-Episode Evergreen Buffer Vault (`media/buffer_vault/`):** Always maintain **2 fully edited, Gate-4-approved evergreen episodes** inside `media/buffer_vault/` so executive travel, illness, or boardroom emergencies never risk a missed Sunday upload.

| Time Window | Block | Aspect Ratio | Operational Action |
| :--- | :--- | :--- | :--- |
| **00:00–00:05** | Studio Pre-Flight | `16:9` | Verify COOPIC 45° key, JOUNIVO `-6dB` safety, `35%` teleprompter column at `2.2m` |
| **00:05–01:00** | Main Episode | `16:9` | Deliver Acts 1–5; improvise `[OFF-PROMPTER / IMPROVISE WITH GESTURE]` DNA punchlines |
| **01:00–01:10** | Wardrobe Reset | Transition | Blazer/collar change cue + quick water/vocal reset |
| **01:10–01:30** | 3 Thematic Reels | `9:16` | Record 3 standalone vertical hooks/takeaways (`Reel 1`–`Reel 3`) for weekly distribution |

- **Buffer Vault Rotation Rule:** Whenever a banked episode from `media/buffer_vault/` is promoted to Sunday publish, the very next Saturday `1+3` session replenishes the vault back to `2` ready episodes before any live-week slot is skipped.
- **Clap & Retake Discipline:** If a line is stumbled on set, say `"إعادة"` (or double-clap) and immediately restart the sentence—`detect_and_prune_retakes` automatically strips the aborted attempt in post.

### B. Weekly 5-State Production Calendar (`STATE_0` -> `STATE_5`)

| Day | Pipeline State | Responsible Agents | Gate / Output Artifact |
| :--- | :--- | :--- | :--- |
| **Sunday** | `STATE_0_TELEMETRY` | `CDOAgent` + `CSOAgent` + `EngagementAgent` | `kaizen_directives.json`, `strategic_roadmap.json`, `community_pulse.json` |
| **Monday** | `STATE_1_PACKAGING_FIRST` | `IdeationAgent` + `CMOAgent` + `DesignerAgent` | `01_packaging_pitches.json` -> **Gate 1** -> `01_approved_packaging.json` |
| **Tuesday** | `STATE_2_FORENSIC_RESEARCH_AND_VOICE_DNA` | `ResearchAgent` + `DidaAgent` | `02_case_dossier.json` -> **Gate 2 (`.ogg`)** -> `02b_yahya_voice_dna.json` |
| **Wed–Thu** | `STATE_3_SCRIPT_GUARDIAN_AND_DIRECTOR` | `ScriptwriterAgent` -> `CausalityLinter` + `GuardianAgent` (max 2 retries) -> **Sequential** `VirtualDirectorAgent` | `production_script.json` + `03b_director_cues_and_callsheet.json` -> **Gate 3** |
| **Saturday** | **90-Min 1+3 Batch Shoot** | Dr. Yahya + Narrow Teleprompter (`35%`) + `media/raw_footage/` | Raw 4K `.mp4` (16:9 + 3 Reels) + external `.m4a/.wav` |
| **Sunday** | `STATE_4` & `STATE_5` | `PostProductionAgent` + `StudioAssetEngine` + `DesignerAgent` + `CMOAgent` -> `PublishingAgent` + `MonetizationAgent` | `04_launch_kit.json`, Filmora XML -> **Gate 4** -> Omnichannel Launch |

---

## 3. Automated Retake Pruning, Artistic Post-Production & 3-Stem Audio Mastering (`-14.0 LUFS`)

1. **Automated Retake Deduplication Engine (`detect_and_prune_retakes`):**
   - Scans consecutive Whisper/script segments for explicit Arabic retake markers (`"إعادة"`, `"تاني"`, `[RETAKE]`, or double-clap audio spikes) OR consecutive segments with `>= 0.65` normalized Arabic token overlap.
   - Automatically marks aborted earlier attempts as `pruned_retake=True` and keeps **only the final clean take** in the assembled Filmora XML timeline.
2. **Sequential Director-Driven Editing:**
   - `VirtualDirectorAgent.generate_shoot_and_edit_cues(approved_script)` scores every script block *after* `GuardianAgent` approval, producing `DirectorCueSheet` (`03b_director_cues_and_callsheet.json`) with bespoke `punch_in_blocks` (`"1.0x"` vs. `"1.15x"`), `vocal_delivery_cue_ar`, `v3_overlay_trigger`, `teleprompter_rig_spec`, and `batch_shoot_bundle`.
   - `StudioAssetEngine._resolve_director_cues()` and `PostProductionAgent.apply_director_cues()` consume those dynamic cues—zero hardcoded block numbers.
3. **Breath-Aware Silence Compression:**
   - Normal speech pauses are tightened to `0.25s` for crisp forward momentum, while dramatic reveals preserve `0.5s–0.7s` breath pauses (`detect_and_trim_silence(..., dramatic_reveal=True)`).
4. **3-Stem Broadcast Audio Mastering & Sidechain Spec (`-14.0 LUFS` / `-1.0 dBTP`):**
   - **`A1` Broadcast Voice Chain:** `85Hz` High-Pass Filter -> `250Hz` mud cut -> `6kHz` Arabic Fricative De-Esser (`س، ص، ش`) -> `3:1` Compressor -> **`-14.0 LUFS`** Integrated Loudness (`-1.0 dBTP` True Peak).
   - **`A2` Dynamic Sidechain Ducking:** Minimalist tension stem at **`-24 LUFS`** under active speech, automatically swelling **`+6dB`** during `0.5s–0.7s` dramatic reveal pauses.
   - **`A3` Tactile Archival SFX:** Crisp foley hits (crimson rubber stamps, yellow highlighter sweeps, paper turns, ticker clicks) capped at `-3.0 dBTP`.

---

## 4. Pre-Flight XML Asset Verification & Saturday-to-Sunday SOP

| Phase | Owner | Verification Check | Artifact / Output |
| :--- | :--- | :--- | :--- |
| **Pre-Shoot** | `VirtualDirectorAgent` | Confirm `03b_director_cues_and_callsheet.json` + `teleprompter_rig_spec` locked after Gate 3 | `DirectorCueSheet` |
| **On-Set Audio** | Host / Studio Rig | Dual-channel JOUNIVO `-6dB` safety + `0dB` external `.wav`/`.m4a` | Synced scratch + master audio |
| **Ingest** | `studio/orchestrator/watcher.py` | Drop `.mp4` into `media/raw_footage/` -> `trigger_state_4_on_footage()` | Triggers `STATE_4` |
| **Retake & V3 Check** | `StudioAssetEngine` | `detect_and_prune_retakes()` + `verify_and_materialize_v3_assets()` (`V1`, `V2`, `V3`, `A1–A3`) | Zero "Media Offline" errors (`v3_preflight_manifest.json`) |
| **Assembly** | `StudioAssetEngine` | `_resolve_director_cues()` loads `punch_in_blocks` dynamically | `hawadeet_business_timeline.xml` |
| **Finishing** | `PostProductionAgent` | `grade_frame_unified()` + `apply_3band_psf_deconvolution()` + `-14.0 LUFS` 3-stem mix | 4K Master Render + `media/buffer_vault/` |

---

## 5. Production SLA & Quality Benchmarks

- **Saturday Filming Window:** Maximum **90 minutes** on set for the **1+3 Batch Shoot** (1 Main 16:9 Episode + 3 Thematic 9:16 Reels).
- **Audio Clarity Gate:** `-14.0 LUFS` integrated broadcast loudness (`-1.0 dBTP` true peak), zero clipping, `< -32 dB` room noise floor, `A2` tension stem at `-24 LUFS` with `+6dB` reveal swells.
- **Buffer Continuity Gate:** Minimum `2` evergreen episodes staged in `media/buffer_vault/` at all times.
- **Zero-Offline Guarantee:** `verify_and_materialize_v3_assets()` must report `media_offline_risk: false` before any Filmora XML leaves `StudioAssetEngine`.
- **Retake Hygiene:** Zero `"إعادة"` / `"تاني"` / double-clap aborted takes in `clean_segments` prior to `extract_shorts_timestamps()`.
- **Turnaround SLA:** Raw drop on Saturday -> `04_launch_kit.json`, zero-offline Filmora XML, and V2 thumbnails ready for Gate 4 sign-off within 12 hours.

---

## 6. Post-Production & Filmora Track Mapping Reference (`V1–V3` + `A1–A3`)

| Track | Layer Name | Source / Processor | Key Parameters |
| :--- | :--- | :--- | :--- |
| **`V1`** | 4K Room Plate | `media/backgrounds/executive_boardroom_4k.jpg` | Ambient light-wrap reference |
| **`V2`** | Host Master | `PostProductionAgent` (`el_daheeh_pipeline.py`) | Multi-band despill (`+30%` R, `+10%` B) + 3-Band PSF + Rec.709 Teal-Orange + `1.15x` `punch_in_blocks` |
| **`V3`** | Motion Overlays | `tools/creative_studio/motion_engine.py` + `verify_and_materialize_v3_assets()` | Apple ProRes 4444 RGBA (`v3_overlay_trigger` tear-sheets, stock charts, fallback 2.5D cards) |
| **`A1`** | Host Voice Master | JOUNIVO Dual-Channel `.wav`/`.m4a` | `85Hz` HPF -> `250Hz` cut -> `6kHz` De-Esser (`س، ص، ش`) -> `3:1` Comp -> `-14.0 LUFS` (`-1.0 dBTP`) |
| **`A2`** | Tension Stems | Minimalist Documentary Score | `-24 LUFS` under speech; sidechain `+6dB` swell on `0.5s–0.7s` reveal pauses |
| **`A3`** | Tactile SFX | Archival Foley Bed | Rubber stamp, highlighter sweep, paper turn (`-3.0 dBTP` ceiling) |

---

## 7. Code & Artifact Bindings

- **Director:** `agents/virtual_director.py` -> `VirtualDirectorAgent.generate_shoot_and_edit_cues()`, `calculate_teleprompter_rig_spec()`, `build_saturday_batch_shoot_bundle()`
- **Asset Bridge:** `agents/asset_engine.py` -> `StudioAssetEngine.process_raw_footage()`, `detect_and_prune_retakes()`, `verify_and_materialize_v3_assets()`
- **Post Engine:** `agents/post_production.py` -> `PostProductionAgent.detect_and_prune_retakes()`, `get_audio_mastering_spec()`, `apply_director_cues()`
- **Watcher:** `studio/orchestrator/watcher.py` -> `create_raw_footage_watcher()`
- **Cue Artifact:** `.specify/03b_director_cues_and_callsheet.json` (`DirectorCueSheet`)
{addendum}"""


def generate_strategy_07(
    api_handler: GeminiAPIHandler,
    use_live_llm: bool = False,
) -> str:
    """07: Data Analytics & Kaizen Strategy (CDOAgent + CSOAgent)."""
    cdo = CDOAgent(api_handler=api_handler)
    _ = CSOAgent(api_handler=api_handler)
    payload = cdo.generate_analytics_payload()
    kaizen = cdo.generate_kaizen_directives_manifest()

    addendum = _maybe_enrich_with_llm(
        api_handler,
        "Data Analytics & Kaizen Strategy",
        f"CTR: {payload.channel_kpis.click_through_rate_percent}%, APV: {payload.channel_kpis.average_percentage_viewed}%, Health: {kaizen.overall_health}",
        use_live_llm=use_live_llm,
    )

    return f"""# 07. Data Analytics & Kaizen Strategy — Hawadeet Business (حواديت بيزنس)

**Co-Authored By:** `CDOAgent` (`agents/cdo.py`) + `CSOAgent` (`agents/cso.py`)  
**Architecture Baseline:** Hawadeet OS v5 (`specs/hawadeet_v5_architecture.md`)

---

## 1. The 3 Core Diagnostic Metrics & 3 Micro-Zone Retention Checkpoints (`CDOAgent`)

`CDOAgent` operates with **Radical Empirical Objectivity**—diagnosing mathematical reality without excuses and optimizing the YouTube satisfaction equation: `Impressions × CTR × (APV × Session Multiplier)`.

| Checkpoint / Metric | Target Benchmark | Current Baseline | Diagnostic Action When Below Gate |
| :--- | :---: | :---: | :--- |
| **`first_30s_hook_hold_pct`** | `>= 70.0%` | `{kaizen.first_30s_hook_hold_pct}%` | Tighten `packaging_promise` payoff in Block 1; cut preamble |
| **`sponsor_bridge_hold_delta_pct`** (Act 2->3) | `< 3.0%` drop | `{kaizen.sponsor_bridge_hold_delta_pct}%` | Enforce 3-Beat Anti-Skip Sponsor Bridge (`15s` mirror + `25s` pivot + `10s` CTA) |
| **`act5_verdict_survival_pct`** (Act 4->5) | `>= 80.0%` | `{kaizen.act5_verdict_survival_pct}%` | Sharpen MBA Verdict & Tear-Sheet callout in Act 5 |
| **Average Percentage Viewed (APV)** | `>= 50.0%` | `{payload.channel_kpis.average_percentage_viewed}%` | Inspect Act-by-Act slope in `correlate_retention_to_script_blocks` |
| **Contextual CTR** | `7.5% – 9.5%` | `{payload.channel_kpis.click_through_rate_percent}%` | Run `diagnose_launch_triage()` before any packaging swap |

---

## 2. First-24-Hour Launch Triage: The 3-Scenario Contextual CTR Diagnostic Matrix

`CDOAgent.diagnose_launch_triage(ctr_pct, first_30s_hold_pct, apv_pct, impression_velocity_ratio)` governs every Sunday launch:

| Scenario | Trigger Conditions | Automated Decision (`action`) | Operational Rule |
| :--- | :--- | :--- | :--- |
| **A — `PACKAGING_BOTTLENECK`** | `velocity < 1.3` & `CTR < 5.5%` & `30s_hold >= 70.0%` | `EXECUTE_HOUR_3_TITLE_THUMBNAIL_SWAP` | Content holds strong; swap to highest-contrast backup Title + Thumbnail |
| **B — `HEALTHY_VIRAL_EXPANSION`** | `velocity >= 1.8` & `CTR >= 4.8%` & `APV >= 48.0%` | `HOLD_STEADY_COLD_BROWSE_EXPANSION` | **Never swap packaging** during a wide cold-browse algorithmic surge |
| **C — `HOOK_PACKAGING_MISMATCH`** | `CTR >= 7.5%` & `30s_hold < 55.0%` | `EMIT_BLOCK_1_HOOK_KAIZEN_ALERT` | High click-in, weak Block-1 payoff; log Kaizen alert for `ScriptwriterAgent` |

---

## 3. Creative Attribution Telemetry, Full-Funnel Authority Ratios & 2-Tier Kaizen Confidence Law

### A. Creative Attribution & Full-Funnel Authority Ratios
- **Creative Attribution Dimensions:** Every episode logs winning **Portfolio Tier** (`HUB | HERO | EVERGREEN_HELP`), **Writers' Room Lens**, **Compositional Thumbnail Archetype** (*Forensic Split*, *Titan Duel*, *Macro Anomaly*), and **Title Archetype**.
- **3 Full-Funnel Authority Ratios:**
  1. **Returning vs. New Viewer Mix:** Target `30–40%` Returning Executive Core vs. `60–70%` New Discovery.
  2. **3+2 Short-to-Long Assist Rate:** Track % of `9:16` Reel viewers converting into Main `16:9` Episode sessions.
  3. **Executive Tear-Sheet Capture Rate:** Track % of viewers downloading `04b_executive_tear_sheet.md` / Lead Magnet.

### B. The 2-Tier Kaizen Confidence Law (`evaluate_kaizen_confidence`)
- **`N = 1` (`ADVISORY_OBSERVATION`):** Single-episode dips are logged as advisory observations only—never overreact or mutate core prompts after one outlier.
- **`N >= 3` (`MANDATORY_STRUCTURAL_DIRECTIVE`):** A pattern confirmed across `>= 3` rolling episodes triggers a mandatory structural directive handed off from `CDOAgent` to `CSOAgent`.

```json
{{
  "confidence_tier": "{kaizen.confidence_tier}",
  "sample_size_episodes": {kaizen.sample_size_episodes},
  "creative_attribution": {{
    "portfolio_tier": "HUB | HERO | EVERGREEN_HELP",
    "writers_room_lens": "Boardroom Autopsy | Asymmetric War | Behavioral Finance",
    "thumbnail_archetype": "Forensic Split | Titan Duel | Macro Anomaly",
    "title_archetype": "Paradox Question | Quantitative Shock | Strategic Mystery"
  }},
  "full_funnel_authority_ratios": {{
    "returning_vs_new_target": "30-40% Returning / 60-70% New",
    "short_to_long_assist_target": ">= 12%",
    "tear_sheet_capture_target": ">= 4%"
  }}
}}
```

---

## 4. The Closed-Loop Kaizen Engine (`STATE_0_TELEMETRY`)

Implemented via `skills.correlate_retention_to_script_blocks(retention_curve, script_blocks)` -> `CDOAgent.generate_kaizen_directives_manifest()`:

```
YouTube Retention Curve + Script Blocks
   └──> skills.correlate_retention_to_script_blocks()
           ├── Computes 3 Micro-Zone Checkpoints + worst_dropoff_block & best_spike_block
           └──> CDOAgent.write_kaizen_directives_manifest() -> .specify/kaizen_directives.json (KaizenDirectivesManifest)
                   └──> CSOAgent.write_strategic_roadmap(kaizen_directives=...) [N=1 Advisory vs N>=3 Mandatory]
                           └──> ScriptwriterAgent (STATE_3) + VirtualDirectorAgent (STATE_3)
```

---

## 5. Retention Drop-Off Diagnosis & Action Matrix

| Retention Symptom | Diagnostic Root Cause (`CDOAgent`) | Automated Kaizen Fix (`STATE_0` -> `STATE_3`) |
| :--- | :--- | :--- |
| **`first_30s_hook_hold_pct < 70%`** | Disconnect between thumbnail hook and Block-1 payoff | Enforce `packaging_promise` payoff in Block 1 (`ScriptwriterAgent`) |
| **`sponsor_bridge_hold_delta_pct >= 3%`** | Abrupt pitch break between Act 2 and Act 3 | Enforce 3-Beat Anti-Skip Sponsor Bridge (`MonetizationAgent`) |
| **`act5_verdict_survival_pct < 80%`** | Weak Act 4 -> Act 5 MBA Verdict handoff | Sharpen Boardroom Takeaway & Tear-Sheet bridge (`ScriptwriterAgent`) |
| **Act 2–3 Slope > -5 pts/block** | Monotonous exposition wall without visual reset | Trigger `v3_overlay_trigger` 2.5D tear-sheet + `1.15x` punch-in (`VirtualDirectorAgent`) |

---

## 6. Weekly `STATE_0_TELEMETRY` Execution Checklist & A/B Governance

1. Run `CDOAgent.write_analytics_payload()` & `CDOAgent.write_kaizen_directives_manifest()` (with `evaluate_kaizen_confidence`).
2. Run `CSOAgent.write_strategic_roadmap(kaizen_directives=...)` to lock weekly archetype & pacing priorities.
3. Run `EngagementAgent.write_community_pulse()` to capture audience debate seeds in `.specify/community_pulse.json`.
4. Feed `.specify/kaizen_directives.json` directly into `IdeationAgent` (`STATE_1`) and `ScriptwriterAgent` (`STATE_3`).

| Experiment Type | Controlled Variable | Minimum Sample Window | Success Threshold |
| :--- | :--- | :---: | :--- |
| **Thumbnail Packaging** | 3 `creative_agency` Archetypes (*Forensic Split*, *Titan Duel*, *Macro Anomaly*) | First 7 days (`Test & Compare`) | `CTR >= 7.5%` & highest `CTR × APV` |
| **Title Complementarity** | Hour-3 Arabic Title swap (Scenario A only) | 3 hours post-launch | Lift CTR `+1.5%` with `overlap_ratio <= 0.40` |
| **Narrative Pacing** | `1.15x` punch-ins & `0.6s` reveal pauses (`DirectorCueSheet`) | Per episode retention curve | `< 5%` drop per block |
| **Thematic Reels Bridge** | 3 Weekday 9:16 Reels (`design_thematic_weekly_reels_plan`) | 7 days post-Sunday | Measurable `3+2` Short-to-Long Assist lift |

---

## 7. Code & Artifact Bindings

- **Analytics Engine:** `agents/cdo.py` -> `CDOAgent.diagnose_launch_triage()`, `evaluate_kaizen_confidence()`, `generate_kaizen_directives_manifest()`
- **Correlation Tool:** `tools/skills.py` -> `correlate_retention_to_script_blocks()` (3 Micro-Zone Checkpoints)
- **Strategy Consumer:** `agents/cso.py` -> `CSOAgent.evaluate_kaizen_confidence()`, `write_strategic_roadmap(kaizen_directives=...)`
- **Artifacts:** `.specify/kaizen_directives.json` (`KaizenDirectivesManifest`), `.specify/analytics_payload.json`, `.specify/executive_dashboard.md`
{addendum}"""


def generate_strategy_readme() -> str:
    """Generate strategy_master/README.md mapping all 7 strategies to agents, states, artifacts, and gates."""
    return """# Hawadeet Business (حواديت بيزنس) — Master 7 Creator Strategies Suite

**Architecture:** Hawadeet OS v5 (`specs/hawadeet_v5_architecture.md`)  
**Founder & Executive Host:** Dr. Yahya Gaber (MBA, DBA Candidate)  
**Generator:** `tools/generate_7_strategies.py`

---

## Master Strategy Index

| # | Strategy Playbook | Co-Authoring Agents | Pipeline States | Key Artifacts & Schemas | HITL Gate |
| :-: | :--- | :--- | :--- | :--- | :---: |
| **01** | [01_brand_and_positioning_strategy.md](01_brand_and_positioning_strategy.md) | `CSOAgent` + `GuardianAgent` | `STATE_0`, `STATE_3` | `strategic_roadmap.json`, `compliance_audit_report.json`, `YahyaVoiceDNA` | Gate 2, Gate 3 |
| **02** | [02_content_and_story_strategy.md](02_content_and_story_strategy.md) | `IdeationAgent` + `ResearchAgent` + `ScriptwriterAgent` | `STATE_1`, `STATE_2`, `STATE_3` | `EpisodePitchManifest`, `CaseDossierModel` (`02_case_dossier.json`), `ProductionScriptModel` | Gate 1, Gate 2, Gate 3 |
| **03** | [03_packaging_and_distribution_strategy.md](03_packaging_and_distribution_strategy.md) | `CMOAgent` + `DesignerAgent` + `studio/creative_agency/` | `STATE_1`, `STATE_4`, `STATE_5` | `01_packaging_pitches.json`, `01_approved_packaging.json`, `04_launch_kit.json`, V2 Thumbnails | Gate 1, Gate 4 |
| **04** | [04_audience_and_community_strategy.md](04_audience_and_community_strategy.md) | `EngagementAgent` + `DidaAgent` | `STATE_0`, `STATE_2`, `STATE_5` | `community_pulse.json`, `02b_yahya_voice_dna.json`, 2-Page Executive Tear-Sheet | Gate 1–4 |
| **05** | [05_monetization_and_b2b_strategy.md](05_monetization_and_b2b_strategy.md) | `MonetizationAgent` + `GuardianAgent` | `STATE_5` | `monetization_campaign.json`, `data/b2b_sponsor_crm.json` | Gate 4 |
| **06** | [06_operations_and_production_strategy.md](06_operations_and_production_strategy.md) | `VirtualDirectorAgent` + `PostProductionAgent` + `StudioAssetEngine` | `STATE_3`, `STATE_4` | `03b_director_cues_and_callsheet.json` (`DirectorCueSheet`), Filmora FCP-7 XML | Gate 3, Gate 4 |
| **07** | [07_data_analytics_and_kaizen_strategy.md](07_data_analytics_and_kaizen_strategy.md) | `CDOAgent` + `CSOAgent` | `STATE_0` | `kaizen_directives.json` (`KaizenDirectivesManifest`), `analytics_payload.json` | Closed-Loop |

---

## Quick Regeneration

```bash
# Regenerate all 7 playbooks + README index (deterministic offline mode)
.venv\\Scripts\\python.exe tools/generate_7_strategies.py --all

# Regenerate with live Gemini Pro executive addenda
.venv\\Scripts\\python.exe tools/generate_7_strategies.py --all --live-llm
```
"""


def generate_strategies(
    parts: List[int],
    output_dir: Path,
    use_live_llm: bool = False,
) -> Dict[str, Path]:
    """Generate requested strategy playbooks into output_dir."""
    output_dir.mkdir(parents=True, exist_ok=True)
    api_handler = GeminiAPIHandler(test_mode=not use_live_llm)

    registry: Dict[int, tuple[str, Callable[[GeminiAPIHandler, bool], str]]] = {
        1: ("01_brand_and_positioning_strategy.md", generate_strategy_01),
        2: ("02_content_and_story_strategy.md", generate_strategy_02),
        3: ("03_packaging_and_distribution_strategy.md", generate_strategy_03),
        4: ("04_audience_and_community_strategy.md", generate_strategy_04),
        5: ("05_monetization_and_b2b_strategy.md", generate_strategy_05),
        6: ("06_operations_and_production_strategy.md", generate_strategy_06),
        7: ("07_data_analytics_and_kaizen_strategy.md", generate_strategy_07),
    }

    written: Dict[str, Path] = {}
    for idx in parts:
        if idx not in registry:
            logger.warning("Strategy #%d is not yet registered in this part; skipping.", idx)
            continue
        fname, builder = registry[idx]
        content = builder(api_handler, use_live_llm)
        target = output_dir / fname
        target.write_text(content.strip() + "\n", encoding="utf-8")
        written[fname] = target
        logger.info("Generated %s (%d lines)", target, len(content.splitlines()))

    if any(p in parts for p in (5, 6, 7)):
        readme_path = output_dir / "README.md"
        readme_content = generate_strategy_readme()
        readme_path.write_text(readme_content.strip() + "\n", encoding="utf-8")
        written["README.md"] = readme_path
        logger.info("Generated %s (%d lines)", readme_path, len(readme_content.splitlines()))

    return written


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Hawadeet OS v5 Master Creator Strategies.")
    parser.add_argument("--part", type=int, choices=[1, 2], default=None, help="Generate Part 1 (1-4) or Part 2 (5-7).")
    parser.add_argument("--all", action="store_true", help="Generate all available strategies.")
    parser.add_argument("--live-llm", action="store_true", help="Enable live Gemini Pro executive addenda.")
    parser.add_argument("--output-dir", type=str, default="strategy_master", help="Target directory.")
    args = parser.parse_args()

    if args.part == 1:
        parts = [1, 2, 3, 4]
    elif args.part == 2:
        parts = [5, 6, 7]
    else:
        parts = [1, 2, 3, 4, 5, 6, 7]

    written = generate_strategies(
        parts=parts,
        output_dir=ROOT_DIR / args.output_dir,
        use_live_llm=args.live_llm,
    )
    print(f"SUCCESS: Generated {len(written)} strategy playbooks -> {list(written.keys())}")


if __name__ == "__main__":
    main()
