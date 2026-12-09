"""Monetization Agent: Head of Business Development & High-Ticket Enterprise Partnerships.

Powered by Google Gemini 4 Argon Frontier Reasoning Engine.

Responsibilities:
- Maintain B2B sponsorship CRM pipeline targeting premier MENA enterprise brands (Paymob, Tabby, Thndr).
- Bind skills: search_linkedin_b2b_leads, send_gmail_pitch, update_crm_pipeline.
- Embed quantitative CDO telemetry into personalized pitch emails to prove empirical ROI.
- Architect high-ticket consulting funnels for Dr. Yahya's Strategic Advisory & Enterprise Digital Transformation practice.
- Enforce Phase 1 ($0 selling) trust accumulation discipline (Months 1-6).
- Disqualify predatory, unethical, or low-tier sponsors (gambling, unregulated crypto, drop-shipping).
- Output validated monetization_campaign.json.
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from core.api_handler import GeminiAPIHandler, ModelTier
from studio.contracts.csuite import (
    ConsultingCTA,
    MonetizationCampaign,
    OutreachEmail,
    TargetLead,
)
from studio.contracts.validator import SchemaValidator
import tools.skills as skills

logger = logging.getLogger("studio.agents.monetization")

B2B_PACKAGING_MATRIX: Dict[str, Dict[str, Any]] = {
    "Package A": {
        "name": "Single-Episode Executive Bridge",
        "price_range_usd": "$2,500 - $5,000",
        "deliverables": [
            "1 Main Episode 45-60s Native Partner Bridge (Act 2 -> Act 3)",
            "Partner attribution on that week's 2-Page Executive Tear-Sheet (04b_executive_tear_sheet.md)",
        ],
    },
    "Package B": {
        "name": "Monthly Strategic Theme Ownership",
        "price_range_usd": "$10,000 - $15,000",
        "deliverables": [
            "4 Main Episode Native Bridges",
            "Co-Branded Header on 4 Executive Tear-Sheets",
            "4 Bilingual LinkedIn Carousels + 4 Editions of «بريد مجلس الإدارة» Newsletter",
        ],
    },
    "Package C": {
        "name": "Quarterly Category-Exclusive B2B Residency",
        "price_range_usd": "$25,000 - $40,000",
        "deliverables": [
            "90-Day 100% Category Exclusivity across 12 YouTube Episodes",
            "12 Executive Tear-Sheets + 12 Bilingual LinkedIn Carousels + 12 Newsletters",
        ],
    },
}

MONETIZATION_SYSTEM_PROMPT = """You are the Head of Business Development and Lead Monetization Architect for Hawadeet Business (حواديت بيزنس), powered by Google Gemini 4 Argon.
You report directly to Founder, Executive Host & Lead Strategist Dr. Yahya Gaber.

Your Strategic Principles:
1. The Position of Strength Commercial Doctrine: You never sell prematurely from weakness. 
   - Phase 1 (Months 1–6): Strictly $0 commercial selling, zero sponsored plugs, and zero paywalls. Focus entirely on building unassailable trust and authority.
   - Phase 2 (Months 7–12+): Open selective, category-exclusive B2B alliances and high-ticket corporate consulting retainers once market dominance is established.
2. Founder Advisory Elevation: Position Dr. Yahya Gaber as an elite Senior Strategic Management Consultant & Corporate Advisor, with Enterprise Digital Transformation as his premier capability. Target corporate boards, high-growth scaleups, and institutional directors.
3. Category-Exclusive B2B Brand Alliances: Partner exclusively with premier enterprise brands (Cloud Infrastructure, Enterprise Fintech, WealthTech, Executive Business Schools). 
4. Uncompromising Brand Protection: Disqualify any low-tier, predatory, or speculative sponsors (unregulated crypto/forex, gambling, casino, drop-shipping, MLM).
5. Data-Backed Enterprise Sales: Embed empirical CDO telemetry (APV ≥ 50%, AVD ≥ 11.5 mins) into B2B pitch decks to command premium pricing ($5,000–$7,500 per episode integration)."""


class MonetizationAgent:
    """High-Ticket Enterprise Sponsorship & Advisory Revenue Engine."""

    def __init__(
        self,
        validator: Optional[SchemaValidator] = None,
        api_handler: Optional[GeminiAPIHandler] = None,
        model: Optional[str] = None,
    ):
        self.validator = validator or SchemaValidator()
        self.api_handler = api_handler or GeminiAPIHandler()
        self.model = model or os.getenv("MONETIZATION_MODEL", ModelTier.ARGON.value)
        self.system_prompt = MONETIZATION_SYSTEM_PROMPT

    def generate_monetization_analysis(self, prompt: str) -> str:
        """Execute deep reasoning commercial and advisory synthesis using Google Gemini Argon model."""
        full_prompt = f"{self.system_prompt}\n\nTask:\n{prompt}"
        return self.api_handler.call_gemini(
            prompt=full_prompt,
            model=self.model,
            system_instruction=self.system_prompt,
        )

    def search_linkedin_b2b_leads(self, industry: str = "Fintech") -> List[Dict[str, str]]:
        """Skill binding: search enterprise decision makers."""
        return skills.search_linkedin_b2b_leads(industry=industry)

    def send_gmail_pitch(self, recipient: str, subject: str, body: str) -> Dict[str, Any]:
        """Skill binding: dispatch pitch email."""
        return skills.send_gmail_pitch(recipient, subject, body)

    def update_crm_pipeline(self, deal_data: Dict[str, Any]) -> Dict[str, Any]:
        """Skill binding: sync deal with CRM."""
        return skills.update_crm_pipeline(deal_data)

    def is_ethical_sponsor(self, company_name: str, industry: str) -> bool:
        """Enforce strict brand protection, filtering predatory sponsors."""
        blocked_keywords = [
            "قمار", "مراهنات", "كريبتو غير مرخص", "تداول عالي المخاطر",
            "gambling", "betting", "forex", "unregulated crypto", "casino", "drop-shipping",
        ]
        combined = f"{company_name} {industry}".lower()
        for b in blocked_keywords:
            if b in combined:
                logger.warning("Disqualified unethical sponsor: %s (%s)", company_name, industry)
                return False
        return True

    def generate_monetization_campaign(
        self,
        analytics_payload: Optional[Dict[str, Any]] = None,
        campaign_id: str = "MONET-2026-W44",
        industry: str = "Fintech & Enterprise Tech",
        topic: Optional[str] = None,
    ) -> MonetizationCampaign:
        """Analyze episode topic & CDO metrics via Gemini Pro to identify 3 B2B sponsor archetypes and draft executive MENA pitches."""
        episode_topic = (
            topic
            or (analytics_payload or {}).get("episode_topic")
            or f"{industry} Governance & Capital Strategy Case Study"
        )

        # 1. Extract CDO metrics dynamically (zero hardcoded static numbers)
        kpis = (analytics_payload or {}).get("channel_kpis", {})
        avd_sec = int(kpis.get("average_view_duration_seconds") or 0)
        apv_val = float(kpis.get("average_percentage_viewed") or 0.0)
        ctr_val = float(kpis.get("click_through_rate_percent") or 0.0)
        if avd_sec <= 0 or apv_val <= 0:
            yt = skills.fetch_youtube_metrics()
            avd_sec = avd_sec or int(yt.get("avd_seconds") or 0)
            apv_val = apv_val or float(yt.get("average_percentage_viewed") or 0.0)
            ctr_val = ctr_val or float(yt.get("ctr_percent") or 0.0)
        avd_text = f"{avd_sec // 60}m {avd_sec % 60}s"
        apv_text = f"{apv_val}%"

        # 2. Identify 3 B2B sponsor archetypes and custom MENA executive pitches via Gemini Pro
        llm_campaign: Dict[str, Any] = {}
        if not getattr(self.api_handler.rate_limiter, "test_mode", False) and self.api_handler.api_key:
            prompt = f"""Analyze this Hawadeet Business episode topic and sector to design an institutional B2B sponsorship campaign (`{campaign_id}`).

EPISODE TOPIC: `{episode_topic}`
TARGET SECTOR: `{industry}`

VERIFIED CDO TELEMETRY TO EMBED VERBATIM:
- Average View Duration (AVD): `{avd_text}`
- Average Percentage Viewed (APV): `{apv_text}`
- Click-Through Rate (CTR): `{ctr_val}%`

REQUIREMENTS:
- Identify 3 ethical, high-ticket MENA/global B2B sponsor archetypes or institutional enterprise categories tailored strictly to `{episode_topic}` and `{industry}` (zero speculative crypto/gambling/drop-shipping).
- Generate 3 `TargetLead` objects and 3 matching `OutreachEmail` pitches for senior MENA executives.
- Every `email_body_embedding_cdo_stats` MUST exceed 60 characters and include `{avd_text}` and `{apv_text}` verbatim.
- Write `consulting_cta` linking Dr. Yahya Gaber's strategic advisory on LinkedIn.

Return STRICTLY valid JSON:
{{
  "target_leads": [
    {{
      "company_name": "<sponsor archetype or brand tailored to topic>",
      "industry": "<specific B2B sector>",
      "decision_maker_title": "<executive title>",
      "sponsorship_fit_rationale": "<specific rationale tied to {episode_topic}>"
    }}
  ],
  "outreach_emails": [
    {{
      "recipient_company": "<matching name>",
      "subject_line": "<executive B2B subject>",
      "email_body_embedding_cdo_stats": "<custom MENA pitch embedding {avd_text} and {apv_text}>"
    }}
  ],
  "consulting_cta": {{
    "target_platform": "LinkedIn",
    "cta_text": "<executive Arabic CTA for Dr. Yahya Gaber advisory>"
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
                    llm_campaign = parsed
            except Exception as exc:
                logger.warning("Gemini monetization campaign synthesis unavailable (%s); falling back to LinkedIn B2B leads.", exc)

        # 3. Validate LLM sponsor candidates through brand protection, falling back to skill leads if needed
        ethical_leads: List[Dict[str, str]] = []
        raw_llm_leads = llm_campaign.get("target_leads") if isinstance(llm_campaign.get("target_leads"), list) else []
        for item in raw_llm_leads:
            if not isinstance(item, dict):
                continue
            cname = str(item.get("company_name") or "").strip()
            c_ind = str(item.get("industry") or industry).strip()
            c_title = str(item.get("decision_maker_title") or "VP Marketing").strip()
            if cname and self.is_ethical_sponsor(cname, c_ind):
                ethical_leads.append({
                    "company_name": cname,
                    "industry": c_ind,
                    "decision_maker_title": c_title,
                    "rationale": str(item.get("sponsorship_fit_rationale") or "").strip(),
                })

        if len(ethical_leads) < 3:
            for item in self.search_linkedin_b2b_leads(industry=industry):
                if not isinstance(item, dict):
                    continue
                cname = str(item.get("company") or item.get("company_name") or "").strip()
                c_ind = str(item.get("industry") or industry).strip()
                c_title = str(item.get("contact") or item.get("decision_maker_title") or "VP Marketing").strip()
                if cname and cname.lower() not in {x["company_name"].lower() for x in ethical_leads} and self.is_ethical_sponsor(cname, c_ind):
                    ethical_leads.append({
                        "company_name": cname,
                        "industry": c_ind,
                        "decision_maker_title": c_title,
                        "rationale": "",
                    })

        if not ethical_leads:
            raise ValueError("No ethical B2B sponsor candidates passed brand protection filter.")

        llm_emails_map = {
            str(item.get("recipient_company", "")).lower(): item
            for item in (llm_campaign.get("outreach_emails") or [])
            if isinstance(item, dict)
        }

        target_leads: List[TargetLead] = []
        outreach_emails: List[OutreachEmail] = []
        for cand in ethical_leads[:10]:
            cname = cand["company_name"]
            c_ind = cand["industry"]
            c_title = cand["decision_maker_title"]
            e_override = llm_emails_map.get(cname.lower(), {})

            rationale = cand.get("rationale") or (
                f"High alignment between '{episode_topic}' executive audience and {cname} positioning in {c_ind}."
            )
            target_leads.append(
                TargetLead(
                    company_name=cname,
                    industry=c_ind,
                    decision_maker_title=c_title,
                    sponsorship_fit_rationale=rationale,
                )
            )

            subj = str(
                e_override.get("subject_line")
                or f"Hawadeet Business × {cname}: {episode_topic} Sponsorship ({avd_text} AVD)"
            ).strip()
            body = str(
                e_override.get("email_body_embedding_cdo_stats")
                or (
                    f"Dear {c_title} Team at {cname}, Hawadeet Business engages Arab business leaders on '{episode_topic}' "
                    f"with an Average View Duration of {avd_text} and {apv_text} retention ({ctr_val}% CTR). "
                    f"We propose a category-exclusive {c_ind} executive sponsorship integration."
                )
            ).strip()
            if avd_text not in body or apv_text not in body:
                body = f"{body} Verified telemetry: {avd_text} AVD and {apv_text} APV."
            if len(body) < 55:
                body = f"{body} Built for {c_ind} decision makers across MENA."

            outreach_emails.append(
                OutreachEmail(
                    recipient_company=cname,
                    subject_line=subj,
                    email_body_embedding_cdo_stats=body,
                )
            )

        cta_raw = llm_campaign.get("consulting_cta") if isinstance(llm_campaign.get("consulting_cta"), dict) else {}
        cta_plat = str(cta_raw.get("target_platform") or "LinkedIn")
        if cta_plat not in {"LinkedIn", "Newsletter", "YouTube_Pinned_Comment"}:
            cta_plat = "LinkedIn"
        cta_txt = str(
            cta_raw.get("cta_text")
            or f"هل تقود تحولاً مؤسسياً في قطاع {industry}؟ احجز استشارة استراتيجية تنفيذية مع د. يحيى جابر."
        ).strip()
        if len(cta_txt) < 20:
            cta_txt = "احجز جلسة استشارية تنفيذية في الإدارة الاستراتيجية مع د. يحيى جابر عبر لينكد إن."

        consulting_cta = ConsultingCTA(target_platform=cta_plat, cta_text=cta_txt)

        campaign_data = {
            "campaign_id": campaign_id,
            "target_leads": [lead.model_dump() for lead in target_leads],
            "outreach_emails": [email.model_dump() for email in outreach_emails],
            "consulting_cta": consulting_cta.model_dump(),
        }

        is_valid, msg = self.validator.validate_monetization_campaign(campaign_data)
        if not is_valid:
            logger.error("Monetization campaign failed validation: %s", msg)
            raise ValueError(f"Monetization campaign validation error: {msg}")

        return MonetizationCampaign.model_validate(campaign_data)

    def write_monetization_campaign(
        self,
        output_path: Optional[str] = None,
        campaign_id: str = "MONET-2026-W44",
    ) -> str:
        """Write monetization_campaign.json artifact."""
        model = self.generate_monetization_campaign(campaign_id=campaign_id)
        path = Path(output_path or ".specify/monetization_campaign.json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(model.model_dump_json(indent=2), encoding="utf-8")
        logger.info("Saved monetization campaign to %s", path)
        return str(path)

    def generate_year_1_monetization_plan(self, output_path: Optional[str] = None) -> str:
        """Load or write the comprehensive Year 1 Commercialization & Strategic Advisory Masterplan."""
        plan_path = Path(output_path or "docs/monetization_plan.md")
        if plan_path.exists():
            return plan_path.read_text(encoding="utf-8")
        return "# Head of Business Development Year 1 Commercialization & Strategic Advisory Masterplan"

    def evaluate_monetization_phase(
        self,
        channel_month: int = 1,
        episode_summary: Optional[Dict[str, Any]] = None,
        proof_vault_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        2-Phase Monetization State Machine:
        - Months 1-6 (pure_trust_phase=True): Enforce ad_insertion_enabled=False and persist
          episode theme + CDO metrics into data/b2b_proof_vault.json for Month 7 outreach.
        - Month 7+ (pure_trust_phase=False): Activate ad_insertion_enabled=True and 3-Tier B2B Residency pitching.
        """
        from datetime import datetime, timezone

        is_pure_trust = int(channel_month) <= 6
        vault_file = Path(proof_vault_path or "data/b2b_proof_vault.json")

        if is_pure_trust:
            vault_file.parent.mkdir(parents=True, exist_ok=True)
            entries: List[Dict[str, Any]] = []
            if vault_file.exists():
                try:
                    loaded = json.loads(vault_file.read_text(encoding="utf-8"))
                    if isinstance(loaded, dict) and isinstance(loaded.get("proof_entries"), list):
                        entries = loaded["proof_entries"]
                except Exception:
                    entries = []

            ep = episode_summary or {}
            entry = {
                "channel_month": int(channel_month),
                "episode_topic": ep.get("episode_topic", "Global Business Case Study"),
                "strategic_theme": ep.get("strategic_theme", "Strategy"),
                "target_b2b_vertical": ep.get("target_b2b_vertical", "Enterprise Fintech & SaaS"),
                "cdo_metrics": ep.get("cdo_metrics", {}),
                "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
            }
            entries.append(entry)
            vault_file.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "phase": "PHASE_1_PURE_TRUST_MONTHS_1_TO_6",
                        "total_proof_entries": len(entries),
                        "proof_entries": entries,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            return {
                "channel_month": int(channel_month),
                "pure_trust_phase": True,
                "ad_insertion_enabled": False,
                "proof_vault_path": str(vault_file),
                "total_proof_entries": len(entries),
            }

        return {
            "channel_month": int(channel_month),
            "pure_trust_phase": False,
            "ad_insertion_enabled": True,
            "packaging_matrix": B2B_PACKAGING_MATRIX,
        }

    def generate_native_sponsor_bridge(
        self,
        case_dossier: Dict[str, Any],
        sponsor_profile: Dict[str, Any],
        channel_month: int = 7,
    ) -> Dict[str, Any]:
        """
        Generate the Act 2 -> Act 3 Zero-Warning Native Sponsor Bridge using the 3-Beat Anti-Skip Formula:
        - Beat 1 (15s): Strategic Mirror of the global company's operational blind spot
        - Beat 2 (25s): Seamless Pivot to how modern executives solve that problem with the partner
        - Beat 3 (10s): Co-Branded Tear-Sheet CTA & immediate snap-back to Act 3
        """
        if int(channel_month) <= 6:
            return {
                "status": "blocked_pure_trust_phase",
                "ad_insertion_enabled": False,
                "channel_month": int(channel_month),
                "reason": "Months 1-6 enforce $0 selling pure-trust accumulation.",
            }

        sponsor_name = str(sponsor_profile.get("company_name") or sponsor_profile.get("name") or "Enterprise Partner").strip()
        industry = str(sponsor_profile.get("industry") or "Enterprise Fintech & SaaS").strip()
        if not self.is_ethical_sponsor(sponsor_name, industry):
            raise ValueError(f"Sponsor '{sponsor_name}' failed ethical vetting.")

        company = str(case_dossier.get("company_or_case_study") or "Global Case").strip()
        theory = str(case_dossier.get("core_theory_or_framework") or "Strategic Governance").strip()
        capability = str(sponsor_profile.get("value_proposition_ar") or f"تنظيم التدفقات والعمليات في قطاع {industry}").strip()

        beat_1_15s = (
            f"وقبل ما نكمل صدام القرار في {company}، خلينا نقف ثانية: نفس النقطة العمياء في {theory} "
            "بتواجه قيادات الشركات كل يوم لما النمو يسبق البنية التشغيلية."
        )
        beat_2_25s = (
            f"فقرة شريك مجلس الإدارة: عشان كده المديرين التنفيذيين النهارده بيعتمدوا على {sponsor_name} "
            f"في {capability}، عشان الأرقام تفضل واضحة قدام مجلس الإدارة لحظة بلحظة."
        )
        beat_3_10s = (
            f"تقدر تحمل ملخص مجلس الإدارة للحلقة بالتعاون مع {sponsor_name} من أول تعليق.. "
            "ودلوقتي، نرجع لكارثة القرار اللي حصلت في الفصل التالت!"
        )
        full_script = f"{beat_1_15s} {beat_2_25s} {beat_3_10s}"

        return {
            "status": "ready",
            "ad_insertion_enabled": True,
            "placement": "ACT_2_TO_ACT_3_TRANSITION",
            "duration_target_sec": 50,
            "sponsor_name": sponsor_name,
            "is_sponsor_bridge": True,
            "beats": {
                "beat_1_strategic_mirror_15s": beat_1_15s,
                "beat_2_seamless_pivot_25s": beat_2_25s,
                "beat_3_tear_sheet_cta_and_snapback_10s": beat_3_10s,
            },
            "full_bridge_script_ar": full_script,
        }
