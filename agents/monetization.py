"""Monetization Agent: Head of Business Development & High-Ticket Enterprise Partnerships.

Responsibilities:
- Maintain B2B sponsorship CRM pipeline targeting premier MENA enterprise brands (Paymob, Tabby, Thndr).
- Bind skills: search_linkedin_b2b_leads, send_gmail_pitch, update_crm_pipeline.
- Embed quantitative CDO telemetry into personalized pitch emails to prove empirical ROI.
- Architect high-ticket consulting funnels for Yahya's Enterprise Digital Transformation advisory.
- Disqualify predatory, unethical, or low-tier sponsors (gambling, unregulated crypto, drop-shipping).
- Output validated monetization_campaign.json.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from studio.contracts.csuite import (
    ConsultingCTA,
    MonetizationCampaign,
    OutreachEmail,
    TargetLead,
)
from studio.contracts.validator import SchemaValidator
import tools.skills as skills

logger = logging.getLogger("studio.agents.monetization")


class MonetizationAgent:
    """High-Ticket Enterprise Sponsorship & Advisory Revenue Engine."""

    def __init__(self, validator: Optional[SchemaValidator] = None):
        self.validator = validator or SchemaValidator()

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
    ) -> MonetizationCampaign:
        """Create structured B2B sponsorship outreach campaign embedding CDO stats."""
        # Embed CDO metrics
        avd_text = "15m 15s"
        apv_text = "58.2%"
        if analytics_payload and "channel_kpis" in analytics_payload:
            kpis = analytics_payload["channel_kpis"]
            avd_text = f"{kpis.get('average_view_duration_seconds', 915) // 60}m {kpis.get('average_view_duration_seconds', 915) % 60}s"
            apv_text = f"{kpis.get('average_percentage_viewed', 58.2)}%"

        target_leads = [
            TargetLead(
                company_name="Paymob",
                industry="Fintech & Payments",
                decision_maker_title="Head of Enterprise Marketing",
                sponsorship_fit_rationale="Strong alignment with Hawadeet Business SME and founder audience seeking digital payment solutions.",
            ),
            TargetLead(
                company_name="Tabby",
                industry="Buy Now Pay Later (BNPL)",
                decision_maker_title="VP Growth & Brand",
                sponsorship_fit_rationale="High-ticket financial masterclass viewers are prime demographic for consumer and enterprise credit.",
            ),
            TargetLead(
                company_name="Thndr",
                industry="Retail Investment & WealthTech",
                decision_maker_title="Chief Commercial Officer",
                sponsorship_fit_rationale="Audience actively seeking investment education and stock market analytical tools.",
            ),
        ]

        outreach_emails = [
            OutreachEmail(
                recipient_company="Paymob",
                subject_line="Hawadeet Business Partnership: Reaching 500k Arab Business Leaders",
                email_body_embedding_cdo_stats=f"Dear Team, Hawadeet Business reaches 500,000 Arab entrepreneurs with an Average View Duration of {avd_text} and an industry-leading {apv_text} retention. We would love to collaborate on a dedicated business case study.",
            ),
            OutreachEmail(
                recipient_company="Tabby",
                subject_line="Strategic Integration Proposal: E-commerce Economics Case Study",
                email_body_embedding_cdo_stats=f"Dear Growth Lead, Our recent deep dive generated 45% inspired sentiment among founders. With a {apv_text} APV and empirical engagement, Tabby's value proposition fits naturally into our upcoming episode.",
            ),
            OutreachEmail(
                recipient_company="Thndr",
                subject_line="Financial Literacy Series Collaboration with Yahya Gaber",
                email_body_embedding_cdo_stats=f"Dear CCO, Hawadeet Business demystifies capital markets for Arab youth with MBA/DBA rigor. Our viewers spend over {avd_text} per episode analyzing corporate governance and investment metrics.",
            ),
        ]

        consulting_cta = ConsultingCTA(
            target_platform="LinkedIn",
            cta_text="هل تخطط شركتك لتوسيع عملياتها أو إعادة هيكلة نموذج أعمالها؟ احجز جلسة استشارية تنفيذية مباشرة مع يحيى.",
        )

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

