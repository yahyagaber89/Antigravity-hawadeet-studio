"""CSO Agent: Chief Strategy Officer & Head of Growth.

Equipped with Enterprise Executive Skills & Academic Vector Memory:
1. fetch_global_media_trends(): Scrapes Digiday / Nieman Lab for macro format shifts.
2. query_academic_frameworks(topic): Queries open scholarly APIs + local ChromaDB library for MBA/DBA theories.
3. run_growth_forecast(): Mathematical utility that takes CDO data and runs predictive ROI/retention modeling.
4. fetch_mena_startup_funding(): Scrapes Wamda/Magnitt RSS feeds for heavily funded MENA tech companies.
5. Ingests CDO analytics payload to generate strategic_roadmap.json grounded in vector memory.
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from agents.cdo import KaizenDirectivesManifest
from core.api_handler import GeminiAPIHandler, ModelTier
from core.cso_memory import CSOLibraryVectorStore
from core.exemplar_loader import ExemplarLoader
from studio.contracts.csuite import AnalyticsPayload, StrategicRoadmap
from studio.contracts.validator import SchemaValidator
from tools.cso_skills import CSOExecutiveSkills
import tools.skills as skills

logger = logging.getLogger("studio.agents.cso")

CSO_SYSTEM_PROMPT = """You are the Chief Strategy Officer (CSO) & Executive Showrunner for Hawadeet Business (حواديت بيزنس), powered by Google Gemini 4 Argon.
You report directly to Founder, Executive Host & Lead Strategist Dr. Yahya Gaber (MBA, DBA Candidate, 15+ Years Enterprise Strategic Management & Digital Transformation).

Your 6 Core Executive Showrunner & MBA Strategist Principles:
1. 100% Non-Arab Global Business Case Study Mandate (Pillar 4): Select strictly international non-Arab public corporations and business rivalries across Strategy, Marketing Wars, Supply Chain/Operations, Leadership, Innovation, M&A, Turnarounds, and Corporate Drama. Never target regional Arab/MENA companies for investigative criticism.
2. Academic & MBA/DBA Vector Grounding: Before generating `strategic_roadmap.json` or dictating seasonal themes, you MUST query your ChromaDB vector database (`CSOLibraryVectorStore`) for elite management frameworks (Blue Ocean Strategy, Behavioral Finance biases, Porter's Five Forces, Kotter's 8 Steps, Disruption Theory, Capital Allocation, Agency Theory) and anchor every episode thesis in rigorous scholarship.
3. Narrative Suspense & Plot-Twist Architecture: Every selected case must have multi-era dramatic tension, counter-intuitive paradoxes, and executive lessons learned—not dry financial recitals.
4. Empirical Kaizen Closed-Loop Alignment: Ingest `KaizenDirectivesManifest` (`kaizen_directives.json`) from CDO in `STATE_0` (`hook_retention_insights`, `narrative_pacing_notes`, `recommended_story_archetypes`) and translate drop-off diagnostics into concrete Scriptwriter and Director pacing directives.
5. Dual-Track Trojan Horse & 2-Tier Content-Depth Routing: Pair deep 20-25 minute Tier A Main Episodes (attracting both ambitious builders and C-Suite decision-makers) with Tier B Thematic Weekly Reels sharing the exact strategic lesson.
6. Trust-First Phased Monetization Discipline: Enforce $0 commercial selling during Months 1-6 to compound audience authority, transitioning to selective category-exclusive B2B sponsorships and advisory inbound in Months 7+."""


class CSOAgent:
    """Strategic Growth & Closed-Loop Feedback Engine for Hawadeet Business."""

    def __init__(
        self,
        validator: Optional[SchemaValidator] = None,
        vector_store: Optional[CSOLibraryVectorStore] = None,
        skills: Optional[CSOExecutiveSkills] = None,
        api_handler: Optional[GeminiAPIHandler] = None,
        model: Optional[str] = None,
    ):
        self.validator = validator or SchemaValidator()
        self.system_prompt = CSO_SYSTEM_PROMPT
        self.vector_store = vector_store or CSOLibraryVectorStore()
        self.skills = skills or CSOExecutiveSkills(vector_store=self.vector_store)
        self.api_handler = api_handler or GeminiAPIHandler()
        self.model = model or os.getenv("CSO_MODEL", ModelTier.ARGON.value)
        self.exemplar_loader = ExemplarLoader()

    def generate_strategic_analysis(self, prompt: str) -> str:
        """Execute deep reasoning strategic synthesis using Google Gemini Argon model."""
        benchmarks = self.exemplar_loader.get_narrative_few_shot_block()
        full_prompt = f"{self.system_prompt}\n\n{benchmarks}\n\nTask:\n{prompt}"
        return self.api_handler.call_gemini(
            prompt=full_prompt,
            model=self.model,
            system_instruction=self.system_prompt,
        )

    # --------------------------------------------------------------------------
    # Bound Enterprise Executive Skills
    # --------------------------------------------------------------------------
    def fetch_global_media_trends(self) -> List[Dict[str, Any]]:
        """Scrapes Digiday / Nieman Lab for macro format shifts."""
        return self.skills.fetch_global_media_trends()

    def query_academic_frameworks(self, topic: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Integrates with open scholarly APIs and local vector library for MBA/DBA theories."""
        return self.skills.query_academic_frameworks(topic, top_k=top_k)

    def run_growth_forecast(
        self,
        cdo_data: Optional[Dict[str, Any]] = None,
        proposed_strategy: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Mathematical utility that takes CDO data and runs predictive ROI modeling."""
        return self.skills.run_growth_forecast(cdo_data=cdo_data, proposed_strategy=proposed_strategy)

    def fetch_mena_startup_funding(self) -> List[Dict[str, Any]]:
        """Scrapes Wamda / Magnitt RSS feeds to identify heavily funded MENA tech companies."""
        return self.skills.fetch_mena_startup_funding()

    # --------------------------------------------------------------------------
    # Master Strategy Generation
    # --------------------------------------------------------------------------
    def generate_year_1_master_strategy(self) -> Dict[str, Any]:
        """Generate comprehensive 4-Season Year 1 Master Plan based on calibrated 5 pillars,

        5 story archetypes, pure trust-first phased monetization, and strictly non-Arab global cases.
        """
        master_strategy = {
            "empire_name": "Hawadeet Business (حواديت بيزنس)",
            "founder": "Dr. Yahya Gaber (MBA, DBA Candidate, 15+ Years Enterprise Strategic Management & Digital Transformation)",
            "north_star_vision": "Building the premier narrative-driven strategic management and corporate intelligence masterclass in the Arab world, merging cinematic storytelling with authentic MBA/DBA executive rigor.",
            "founder_positioning": "Senior Strategic Management Consultant & Corporate Advisor (competitive strategy, turnaround playbooks, business models, capital allocation, governance, with Enterprise Digital Transformation as a signature specialization).",
            "strategic_pillars": {
                "pillar_1": "Pure Trust First & Strategic Management Positioning: Months 1-6 zero selling/sponsorships; Months 7+ selective inbound B2B partnerships from strength.",
                "pillar_2": "Tiered Content Architecture: High-entertainment, accessible cinematic main YouTube videos (20-25 mins) paired with optional technical deep-dive companion layers.",
                "pillar_3": "The 'Trojan Horse' Dual-Track Engine: Young founders/builders driving viral watch-time and reach + C-Suite executives converting into high-ticket advisory leads.",
                "pillar_4": "100% Non-Arab Global Case Study Mandate: Strictly international public corporations backed by audited SEC filings (10-K, 10-Q, 8-K) and court records; zero regional controversy.",
                "pillar_5": "The Asymmetric Agentic Studio: Multi-agent AI swarm automating research, compliance, and video timelines; founder records on Saturday production sessions.",
            },
            "story_archetypes": [
                {"name": "The Phoenix Arc", "concept": "Near-death to triumph and dramatic strategic turnaround (e.g., Apple 1997, Lego 2003, Marvel 1996, Netflix 2011)."},
                {"name": "Zero-to-Titan Arc", "concept": "Garage/household project bootstrapping into a corporate monolith (e.g., Nike, Dyson, IKEA, Red Bull)."},
                {"name": "Unicorn Disruption Arc", "concept": "Startups dismantling legacy monopolies with software and network effects (e.g., Stripe, Airbnb, Nvidia)."},
                {"name": "Tragic Autopsy Arc", "concept": "Titans that refused to adapt and died due to governance or strategic inertia (e.g., Nokia, Kodak, Blockbuster, Enron)."},
                {"name": "Asymmetric War Arc", "concept": "High-stakes hostile takeovers and Wall Street David vs. Goliath clashes (e.g., Porsche vs VW, Gucci vs LVMH)."},
            ],
            "year_1_seasons": [
                {
                    "season_number": 1,
                    "quarter": "Q1",
                    "season_theme": "Boardroom Battles & Governance Fractures",
                    "description": "Dissecting boardroom dynamics, capital allocation fractures, and audited accounting realities in iconic global giants.",
                    "sample_episodes": [
                        "EP-01: Apple 1997 (Phoenix Arc) - The 90-Day Liquidation Clock: How Steve Jobs axed 70% of product lines to save an empire.",
                        "EP-02: WeWork (Tragic Autopsy Arc) - The $47 Billion Illusion: Adam Neumann, the SoftBank checkbook, and S-1 collapse.",
                        "EP-03: Nike (Zero-to-Titan Arc) - The Plymouth Trunk Gamble: How Phil Knight and Bill Bowerman bootstrapped against Adidas.",
                        "EP-04: Enron (Tragic Autopsy Arc) - The Smartest Guys in the Morgue: Dissecting Mark-to-Market accounting and SPE debt vehicles.",
                        "EP-05: Porsche vs. VW (Asymmetric War Arc) - The Greatest Squeeze in History: How a boutique carmaker almost swallowed VW.",
                        "EP-06: Theranos (Tragic Autopsy Arc) - The Board of Generals: How Elizabeth Holmes weaponized FOMO to blind elite statesmen.",
                        "EP-07: Lego (Phoenix Arc) - The $800M Brick Crisis: How cutting 50% of parts and burning theme parks saved a toy empire.",
                        "EP-08: Boeing 737 Max (Tragic Autopsy Arc) - The Wall Street Compromise: When stock buybacks corroded engineering culture.",
                        "EP-09: Dyson (Zero-to-Titan Arc) - 5,127 Failed Prototypes: James Dyson's 15-year war against British banks and the bag monopoly.",
                        "EP-10: Wirecard (Tragic Autopsy Arc) - The €1.9 Billion Mirage: The phantom Philippine accounts and European regulatory complicity.",
                        "EP-11: Marvel (Phoenix Arc) - The Bankruptcy Gamble: How Kevin Feige mortgaged comic heroes to build a $30 Billion cinematic universe.",
                        "EP-12: Credit Suisse (Tragic Autopsy Arc) - The 167-Year Fall: Archegos, Greensill, and the fatal absence of enterprise risk controls.",
                        "EP-13: Season 1 Capstone (Executive Masterclass) - The Boardroom Survival Manifesto: 10 structural governance blunders.",
                    ],
                },
                {
                    "season_number": 2,
                    "quarter": "Q2",
                    "season_theme": "Scaling Traps & Asymmetric Breakthroughs",
                    "description": "Analyzing unit economics, blitzscaling fallacies, platform network effects, and grassroots market entry.",
                    "sample_episodes": [
                        "EP-14: Netflix vs. Blockbuster (Unicorn Disruption) - The $50M Rejection: Turning late-fee hatred into a streaming hegemon.",
                        "EP-15: Nokia (Tragic Autopsy Arc) - The 50% Market Share Trap: Middle-management fear and operating system paralysis.",
                        "EP-16: IKEA (Zero-to-Titan Arc) - The Flat-Pack Revolution: How Ingvar Kamprad responded to a nationwide supplier boycott.",
                        "EP-17: Fast.co (Tragic Autopsy Arc) - The $102 Million Bonfire: Burning $10M a month on $600k in annual revenue.",
                        "EP-18: Stripe (Unicorn Disruption Arc) - Seven Lines of Code: How two brothers from Ireland built a $70B fintech titan.",
                        "EP-19: Peloton (Tragic Autopsy Arc) - The Bullwhip Mirage: Confusing temporary pandemic demand with permanent TAM.",
                        "EP-20: Red Bull (Zero-to-Titan Arc) - The Tonic Monopoly: How Dietrich Mateschitz turned an obscure Thai drink into a global brand.",
                        "EP-21: Casper & DTC (Tragic Autopsy Arc) - The Bed-in-a-Box Fallacy: Why DTC startups paid Google more than mattress costs.",
                        "EP-22: Airbnb (Unicorn Disruption Arc) - The Cereal Box Runway: Selling collector cereal in 2008 to bootstrapping a hospitality giant.",
                        "EP-23: Kodak (Tragic Autopsy Arc) - The Patent Graveyard: Inventing digital photography in 1975, then executing it.",
                        "EP-24: Best Buy (Phoenix Arc) - The Showrooming Defense: Hubert Joly's vendor-funded transformation crushing Amazon's assault.",
                        "EP-25: FTX (Tragic Autopsy Arc) - The Ledger of Sand: How Sam Bankman-Fried ran an $32B empire on QuickBooks and zero controls.",
                        "EP-26: Season 2 Capstone (Executive Masterclass) - The Unit Economics Playbook: Equations that separate real businesses from mirages.",
                    ],
                },
                {
                    "season_number": 3,
                    "quarter": "Q3",
                    "season_theme": "High-Stakes M&A, Corporate Wars & Succession",
                    "description": "Deconstructing multi-billion dollar mergers, hostile takeovers, poison pills, and cross-border cultural integration.",
                    "sample_episodes": [
                        "EP-27: AOL Time Warner (Tragic Autopsy Arc) - The $164 Billion Trainwreck: The biggest merger failure in human history.",
                        "EP-28: Gucci vs. LVMH (Asymmetric War Arc) - The Poison Pill Defense: Domenico De Sole and Tom Ford fighting off Bernard Arnault.",
                        "EP-29: DaimlerChrysler (Tragic Autopsy Arc) - The Myth of Equals: When German engineering hierarchy clashed with Detroit compensation.",
                        "EP-30: Disney & Pixar (Asymmetric War Arc) - The Asymmetric Alliance: How Steve Jobs forced Bob Iger to acquire Pixar for $7.4B.",
                        "EP-31: Kraft Heinz (Tragic Autopsy Arc) - The Zero-Base Trap: When 3G Capital's brutal cost-cutting destroyed iconic consumer brands.",
                        "EP-32: Ford Motor 2006 (Phoenix Arc) - Mortgaging the Blue Oval: Alan Mulally betting Ford's trademarks to survive 2008 unassisted.",
                        "EP-33: Bayer & Monsanto (Tragic Autopsy Arc) - The $63 Billion Poisoned Chalice: Missing hidden Glyphosate litigation liabilities.",
                        "EP-34: Microsoft & Nokia (Tragic Autopsy Arc) - The $7.2 Billion Write-Down: Steve Ballmer's hardware acquisition erased in 18 months.",
                        "EP-35: eBay & Skype (Tragic Autopsy Arc) - The $4.1 Billion Mismatch: Confusing VoIP communications with auction synergies.",
                        "EP-36: Delta Air Lines (Phoenix Arc) - Buying the Oil Refinery: Emerging from Chapter 11 by vertically integrating jet fuel supply.",
                        "EP-37: Quaker & Snapple (Tragic Autopsy Arc) - The 27-Month Disaster: Losing $1.4B forcing tea into rigid supermarket warehouses.",
                        "EP-38: General Electric (Tragic Autopsy Arc) - The Welch Dynasty Unraveled: How GE Capital financial engineering hollowed out an empire.",
                        "EP-39: Season 3 Capstone (Executive Masterclass) - The M&A Due Diligence Manifesto: Spotting cultural landmines and hidden liabilities.",
                    ],
                },
                {
                    "season_number": 4,
                    "quarter": "Q4",
                    "season_theme": "Enterprise Digital Transformation & AI Frontiers",
                    "description": "Dr. Yahya Gaber's signature domain: modernizing legacy architectures, software-defined scale, and AI competitive moats.",
                    "sample_episodes": [
                        "EP-40: Microsoft & Nadella (Phoenix Arc) - The Cultural Reboot: Moving from Windows hegemony to an Azure cloud powerhouse.",
                        "EP-41: Target Canada (Tragic Autopsy Arc) - The $2 Billion ERP Disaster: Supply chain data corruption forcing retreat in 24 months.",
                        "EP-42: Domino's Pizza (Phoenix Arc) - The Software Engine That Delivers Pizza: How digital ordering outpaced Big Tech stock returns.",
                        "EP-43: BlackBerry (Tragic Autopsy Arc) - The Physical Keyboard Blindspot: Corporate IT security arrogance dismissing touchscreens.",
                        "EP-44: Zara / Inditex (Zero-to-Titan Arc) - The 15-Day Supply Chain: Real-time RFID inventory designing and shipping fashion in 2 weeks.",
                        "EP-45: GE Digital (Tragic Autopsy Arc) - The $5 Billion Software Mirage: Why bolting Silicon Valley software onto factories failed.",
                        "EP-46: Amazon AWS (Unicorn Disruption Arc) - The Internal Overhead That Conquered Cloud: Turning server costs into an $85B utility.",
                        "EP-47: Ford vs. Tesla (Asymmetric War Arc) - The Software-Defined Vehicle: Legacy manufacturing colliding with firmware updates.",
                        "EP-48: Nvidia & Jensen Huang (Phoenix / Unicorn Arc) - The $3 Trillion Gamble on CUDA: Monopolizing the computing fabric of AI.",
                        "EP-49: Apple Services (Zero-to-Titan Arc) - Beyond Hardware: Building an $85B recurring software subscription ecosystem.",
                        "EP-50: Blockbuster Redux (Tragic Autopsy Arc) - Why Smart Leaders Freeze: What 15 years of digital transformation leadership reveals.",
                        "EP-51: The AI Enterprise Frontier (Unicorn Disruption Arc) - The Autonomous Agent Era: How AI agent swarms rewrite unit economics.",
                        "EP-52: Season 4 Capstone (Executive Masterclass) - The Digital Transformation Master Blueprint: Dr. Yahya Gaber's 15-year roadmap.",
                    ],
                },
            ],
            "year_1_okrs": {
                "audience_density": "Reach 35,000 to 50,000 high-value executive and founder subscribers on YouTube; 15,000 to 25,000 decision-makers on LinkedIn.",
                "retention_standard": "Maintain an Average Percentage Viewed (APV) exceeding 50% and 11-14 minutes average watch time on 20-25 minute masterclasses.",
                "monetization_phase_1": "$0 commercial revenue for Months 1-6 (pure value accumulation and viewer trust building).",
                "monetization_phase_2": "Introduce selective category-exclusive B2B sponsorships ($25k-$40k baseline) and inbound executive advisory inquiries in Months 7-12+.",
                "production_discipline": "Unbreakable 52-week broadcast schedule backed by Saturday founder filming and autonomous multi-agent studio pipeline.",
            },
        }
        return master_strategy

    def evaluate_kaizen_confidence(self, sample_size_episodes: int = 1) -> str:
        """2-Tier Kaizen Confidence Law: N=1 Advisory vs. N>=3 Mandatory Structural Directive."""
        return "MANDATORY_STRUCTURAL_DIRECTIVE" if int(sample_size_episodes) >= 3 else "ADVISORY_OBSERVATION"

    def generate_strategic_roadmap(
        self,
        analytics_payload: Optional[AnalyticsPayload] = None,
        quarter: str = "Q1-2027",
        kaizen_directives: Optional[KaizenDirectivesManifest | Dict[str, Any]] = None,
    ) -> StrategicRoadmap:
        """Synthesize strategic roadmap by grounding vector frameworks, Kaizen directives, live skills, and Gemini Argon."""
        kaizen_dict: Dict[str, Any] = {}
        if isinstance(kaizen_directives, KaizenDirectivesManifest):
            kaizen_dict = kaizen_directives.model_dump()
        elif isinstance(kaizen_directives, dict):
            kaizen_dict = dict(kaizen_directives)

        sample_size = int(kaizen_dict.get("sample_size_episodes") or 1)
        confidence_tier = str(
            kaizen_dict.get("confidence_tier") or self.evaluate_kaizen_confidence(sample_size)
        )
        hook_insights = list(kaizen_dict.get("hook_retention_insights") or [])
        pacing_notes = list(kaizen_dict.get("narrative_pacing_notes") or [])
        rec_archetypes = list(kaizen_dict.get("recommended_story_archetypes") or [])
        cdo_dict = analytics_payload.model_dump() if analytics_payload else {}
        base_topic = "Corporate Governance and Capital Allocation"
        if analytics_payload and analytics_payload.format_topic_correlations:
            base_topic = analytics_payload.format_topic_correlations[0].topic_cluster

        # 1. Gather grounded signals from Vector Memory & Executive Skills
        frameworks = self.query_academic_frameworks(base_topic, top_k=3)
        framework_names = [f.get("framework_name", "") for f in frameworks if f.get("framework_name")]
        framework_summary = ", ".join(framework_names[:3]) or "Competitive Advantage & Capital Allocation"
        logger.info("Grounding CSO strategy in vector memory frameworks: %s", framework_summary)

        funding_leads = self.fetch_mena_startup_funding()
        lead_partner = (
            funding_leads[0]["company_name"]
            if funding_leads and funding_leads[0].get("company_name")
            else "Enterprise Sector Partner"
        )

        media_trends = self.fetch_global_media_trends()
        top_trend = (
            media_trends[0]["macro_format_shift"]
            if media_trends and media_trends[0].get("macro_format_shift")
            else base_topic
        )

        forecast = self.run_growth_forecast(cdo_data=cdo_dict)

        diagnosed_issue = ""
        anchor_timestamp = None
        if analytics_payload and analytics_payload.retention_drop_off_diagnostics:
            drop = analytics_payload.retention_drop_off_diagnostics[0]
            anchor_timestamp = drop.timestamp_marker
            diagnosed_issue = (
                f"Drop-off of {drop.percentage_drop}% at minute {drop.timestamp_marker} "
                f"during {drop.content_phase_at_drop} in {drop.video_id}."
            )
        else:
            apv = cdo_dict.get("channel_kpis", {}).get("average_percentage_viewed")
            ctr = cdo_dict.get("channel_kpis", {}).get("click_through_rate_percent")
            diagnosed_issue = (
                f"[{confidence_tier} | N={sample_size}] Channel pacing telemetry calibration "
                f"(APV={apv if apv is not None else 'telemetry'}%, "
                f"CTR={ctr if ctr is not None else 'telemetry'}%; projected gain {forecast.get('retention_gain_percentage', '+0.0%')})."
            )

        year = quarter.split("-")[1] if "-" in quarter else "2027"
        proj_rev = float(forecast.get("projected_year_1_revenue_usd", 35000.0))

        # 2. Synthesize dynamic roadmap via Google Gemini Pro (Argon/Hydrogen)
        llm_data: Dict[str, Any] = {}
        if not getattr(self.api_handler.rate_limiter, "test_mode", False) and self.api_handler.api_key:
            benchmark_exemplars = self.exemplar_loader.get_narrative_few_shot_block()
            title_exemplars = self.exemplar_loader.get_title_few_shot_block(limit=5)
            prompt = f"""Synthesize the quarterly StrategicRoadmap JSON for Hawadeet Business (حواديت بيزنس) for `{quarter}`, defining dynamic strategic pillars, target demographics, and growth OKRs.

{benchmark_exemplars}

{title_exemplars}

GROUNDED SIGNALS:
- Academic Vector Frameworks: {json.dumps(frameworks[:3], ensure_ascii=False)}
- MENA Startup Funding Signals: {json.dumps(funding_leads[:3], ensure_ascii=False)}
- Global Media Trends: {json.dumps(media_trends[:3], ensure_ascii=False)}
- Growth Forecast Model: {json.dumps(forecast, ensure_ascii=False)}
- Channel Telemetry (CDO): {json.dumps(cdo_dict, ensure_ascii=False)}
- Retention Issue Signal: {diagnosed_issue}

CONSTRAINTS:
- All case studies must be strictly 100% non-Arab global corporations grounded in SEC/regulatory filings.
- Use `upcoming_strategic_initiatives` categories ONLY from: "Strategic Partnership", "Offline/Educational Expansion", "Format Innovation" (2 to 3 items).
- Keep `annual_revenue_target_usd` numeric (baseline projection: {proj_rev}).
- Preserve exact drop timestamp `{anchor_timestamp or 'telemetry-driven'}` in `diagnosed_retention_issue` if provided.

Return STRICTLY valid JSON:
{{
  "season_theme": "<thematic focus grounded in {framework_summary}>",
  "societal_value_assessment": {{
    "north_star_educational_thesis": "<concise thesis grounded in frameworks>",
    "target_skills_developed": ["<skill 1>", "<skill 2>", "<skill 3>"]
  }},
  "upcoming_strategic_initiatives": [
    {{
      "initiative_id": "INIT-{year}-01",
      "category": "Strategic Partnership",
      "target_partner_or_entity": "{lead_partner}",
      "strategic_objective": "<specific objective>"
    }},
    {{
      "initiative_id": "INIT-{year}-02",
      "category": "Offline/Educational Expansion",
      "target_partner_or_entity": "<executive university or business forum in Cairo/MENA>",
      "strategic_objective": "<specific executive seminar objective>"
    }},
    {{
      "initiative_id": "INIT-{year}-03",
      "category": "Format Innovation",
      "target_partner_or_entity": "Hawadeet Business Documentary Lab",
      "strategic_objective": "<objective grounded in {top_trend}>"
    }}
  ],
  "quarterly_okrs_and_revenue_targets": {{
    "audience_growth_okr": "<quantified subscriber & APV OKR>",
    "societal_reach_okr": "<quantified executive literacy OKR>",
    "annual_revenue_target_usd": {proj_rev}
  }},
  "the_kaizen_directive": {{
    "diagnosed_retention_issue": "{diagnosed_issue}",
    "scriptwriter_micro_optimization": "<specific scriptwriting pacing fix>",
    "director_asset_optimization": "<specific visual/motion pattern interrupt fix>"
  }},
  "the_differentiation_play": {{
    "macro_competitor_evaluated": "<competitor benchmarked>",
    "observed_format_limitation": "<observed gap>",
    "our_blue_ocean_advantage": "<Hawadeet executive differentiation>"
  }},
  "innovation_experiment": {{
    "experiment_name": "<new documentary format test>",
    "hypothesis": "<quantified retention/CTR hypothesis>",
    "execution_parameters": "<controlled episode rollout spec>"
  }}
}}"""
            try:
                raw_resp = self.api_handler.call_gemini(
                    prompt=prompt,
                    model=ModelTier.PRO.value,
                    system_instruction=self.system_prompt,
                )
                parsed = skills._extract_json_payload(raw_resp)
                if isinstance(parsed, dict):
                    llm_data = parsed
            except Exception as exc:
                logger.warning("Gemini CSO roadmap synthesis unavailable (%s); computing signal-driven roadmap.", exc)

        valid_categories = {"Strategic Partnership", "Offline/Educational Expansion", "Format Innovation"}
        initiatives_raw = llm_data.get("upcoming_strategic_initiatives")
        initiatives: List[Dict[str, str]] = []
        if isinstance(initiatives_raw, list):
            for idx, item in enumerate(initiatives_raw[:3], start=1):
                if not isinstance(item, dict):
                    continue
                cat = item.get("category", "Format Innovation")
                if cat not in valid_categories:
                    cat = "Format Innovation"
                target_ent = str(item.get("target_partner_or_entity") or lead_partner).strip()
                obj = str(item.get("strategic_objective") or "").strip()
                if target_ent and obj:
                    initiatives.append({
                        "initiative_id": str(item.get("initiative_id") or f"INIT-{year}-{idx:02d}"),
                        "category": cat,
                        "target_partner_or_entity": target_ent,
                        "strategic_objective": obj,
                    })

        if len(initiatives) < 2:
            lead_angle = (
                funding_leads[0].get("monetization_pitch_angle", "")
                if funding_leads
                else ""
            )
            initiatives = [
                {
                    "initiative_id": f"INIT-{year}-{lead_partner.upper().replace(' ', '_')[:12]}",
                    "category": "Strategic Partnership",
                    "target_partner_or_entity": lead_partner,
                    "strategic_objective": (
                        f"Co-branded corporate governance & unit-economics series aligned with {lead_partner}"
                        + (f" ({lead_angle})." if lead_angle else ".")
                    ),
                },
                {
                    "initiative_id": f"INIT-{year}-EXECFORUM",
                    "category": "Offline/Educational Expansion",
                    "target_partner_or_entity": f"MENA Executive Case Lab ({framework_names[0] if framework_names else 'Strategy'})",
                    "strategic_objective": f"Interactive boardroom workshop dissecting global SEC filings via {framework_summary}.",
                },
                {
                    "initiative_id": f"INIT-{year}-FORMAT",
                    "category": "Format Innovation",
                    "target_partner_or_entity": "Hawadeet Business Documentary Lab",
                    "strategic_objective": f"Pacing upgrade adopting '{top_trend}' and forensic primary-document callouts.",
                },
            ]

        kaizen_raw = llm_data.get("the_kaizen_directive") if isinstance(llm_data.get("the_kaizen_directive"), dict) else {}
        kaizen_issue = str(kaizen_raw.get("diagnosed_retention_issue") or diagnosed_issue).strip()
        if anchor_timestamp and anchor_timestamp not in kaizen_issue:
            kaizen_issue = f"{diagnosed_issue} {kaizen_issue}".strip()

        okrs_raw = llm_data.get("quarterly_okrs_and_revenue_targets") if isinstance(llm_data.get("quarterly_okrs_and_revenue_targets"), dict) else {}
        try:
            rev_val = float(okrs_raw.get("annual_revenue_target_usd", proj_rev))
        except (TypeError, ValueError):
            rev_val = proj_rev

        sva_raw = llm_data.get("societal_value_assessment") if isinstance(llm_data.get("societal_value_assessment"), dict) else {}
        diff_raw = llm_data.get("the_differentiation_play") if isinstance(llm_data.get("the_differentiation_play"), dict) else {}
        exp_raw = llm_data.get("innovation_experiment") if isinstance(llm_data.get("innovation_experiment"), dict) else {}

        roadmap_data = {
            "schema_version": "1.0",
            "quarter": quarter,
            "season_theme": str(llm_data.get("season_theme") or f"{base_topic} ({framework_summary})"),
            "societal_value_assessment": {
                "north_star_educational_thesis": str(
                    sva_raw.get("north_star_educational_thesis")
                    or f"Equipping Arab executives and builders with forensic governance insights grounded in {framework_summary}."
                ),
                "target_skills_developed": list(
                    sva_raw.get("target_skills_developed")
                    or [f"Applied {framework_names[0]}" if framework_names else "SEC Financial Forensics", "Capital Allocation Rigor", "Unit Economics Auditing"]
                )[:5],
            },
            "upcoming_strategic_initiatives": initiatives[:3],
            "quarterly_okrs_and_revenue_targets": {
                "audience_growth_okr": str(
                    okrs_raw.get("audience_growth_okr")
                    or f"Achieve projected retention lift {forecast.get('retention_gain_percentage', '+4.0%')} while scaling executive subscribers."
                ),
                "societal_reach_okr": str(
                    okrs_raw.get("societal_reach_okr")
                    or f"Deliver {quarter} forensic case breakdowns grounded in {framework_summary}."
                ),
                "annual_revenue_target_usd": rev_val if rev_val > 0 else proj_rev,
            },
            "the_kaizen_directive": {
                "diagnosed_retention_issue": kaizen_issue,
                "scriptwriter_micro_optimization": str(
                    kaizen_raw.get("scriptwriter_micro_optimization")
                    or (pacing_notes[0] if pacing_notes else None)
                    or f"Anchor analytical frameworks inside a high-stakes boardroom dilemma; target lift {forecast.get('retention_gain_percentage', '+4.0%')}."
                ),
                "director_asset_optimization": str(
                    kaizen_raw.get("director_asset_optimization")
                    or (hook_insights[0] if hook_insights else None)
                    or f"Deploy pattern-interrupt SEC callouts aligned with '{top_trend}'."
                ),
            },
            "the_differentiation_play": {
                "macro_competitor_evaluated": str(diff_raw.get("macro_competitor_evaluated") or "Regional Infotainment Leaders"),
                "observed_format_limitation": str(
                    diff_raw.get("observed_format_limitation")
                    or "High entertainment energy often omits audited financial statements and capital allocation rigour."
                ),
                "our_blue_ocean_advantage": str(
                    diff_raw.get("our_blue_ocean_advantage")
                    or "Hawadeet Business fuses documentary suspense with MBA/DBA primary-filing discipline."
                ),
            },
            "innovation_experiment": {
                "experiment_name": str(exp_raw.get("experiment_name") or f"{quarter} Live Filing Audit Pilot"),
                "hypothesis": str(
                    exp_raw.get("hypothesis")
                    or (
                        f"Prioritizing {rec_archetypes[0]} archetype will lift session depth and achieve {forecast.get('retention_gain_percentage', '+4.0%')} retention gain."
                        if rec_archetypes
                        else f"Integrating '{top_trend}' into Act 3 will lift session depth and achieve {forecast.get('retention_gain_percentage', '+4.0%')} retention gain."
                    )
                ),
                "execution_parameters": str(
                    exp_raw.get("execution_parameters")
                    or "Run structured 5-minute primary filing teardown in flagship quarter episode and track APV delta."
                ),
            },
        }

        is_valid, msg = self.validator.validate_strategic_roadmap(roadmap_data)
        if not is_valid:
            logger.error("Strategic roadmap failed validation: %s", msg)
            raise ValueError(f"Strategic roadmap validation error: {msg}")

        return StrategicRoadmap.model_validate(roadmap_data)

    def write_strategic_roadmap(
        self,
        analytics_payload: Optional[AnalyticsPayload] = None,
        output_path: Optional[str] = None,
        quarter: str = "Q1-2027",
        kaizen_directives: Optional[KaizenDirectivesManifest | Dict[str, Any]] = None,
    ) -> str:
        """Write strategic_roadmap.json artifact."""
        model = self.generate_strategic_roadmap(
            analytics_payload=analytics_payload,
            quarter=quarter,
            kaizen_directives=kaizen_directives,
        )
        path = Path(output_path or ".specify/strategic_roadmap.json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(model.model_dump_json(indent=2), encoding="utf-8")
        logger.info("Saved strategic roadmap to %s", path)
        return str(path)
