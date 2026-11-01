"""Contract tests for Monetization Agent (MonetizationCampaign schema)."""

from studio.contracts.csuite import MonetizationCampaign
from studio.contracts.validator import SchemaValidator


def test_monetization_campaign_schema():
    validator = SchemaValidator()
    payload = {
        "campaign_id": "MONET-2026-W44",
        "target_leads": [
            {
                "company_name": "Paymob",
                "industry": "Fintech & Payments",
                "decision_maker_title": "Head of Enterprise Marketing",
                "sponsorship_fit_rationale": "Strong alignment with Hawadeet Business SME and founder audience seeking digital payment solutions.",
            },
            {
                "company_name": "Tabby",
                "industry": "Buy Now Pay Later (BNPL)",
                "decision_maker_title": "VP Growth & Brand",
                "sponsorship_fit_rationale": "High-ticket financial masterclass viewers are prime demographic for consumer and enterprise credit.",
            },
            {
                "company_name": "Thndr",
                "industry": "Retail Investment & WealthTech",
                "decision_maker_title": "Chief Commercial Officer",
                "sponsorship_fit_rationale": "Audience actively seeking investment education and stock market analytical tools.",
            },
        ],
        "outreach_emails": [
            {
                "recipient_company": "Paymob",
                "subject_line": "Hawadeet Business Partnership: Reaching 500k Arab Business Leaders",
                "email_body_embedding_cdo_stats": "Dear Team, Hawadeet Business reaches 500,000 Arab entrepreneurs with an Average View Duration of 15m 15s and an industry-leading 58.2% retention. We would love to collaborate on a dedicated business case study.",
            },
            {
                "recipient_company": "Tabby",
                "subject_line": "Strategic Integration Proposal: E-commerce Economics Case Study",
                "email_body_embedding_cdo_stats": "Dear Growth Lead, Our recent deep dive generated 45% inspired sentiment among founders. With a 58.2% APV and empirical engagement, Tabby's value proposition fits naturally into our upcoming episode.",
            },
            {
                "recipient_company": "Thndr",
                "subject_line": "Financial Literacy Series Collaboration with Yahya Gaber",
                "email_body_embedding_cdo_stats": "Dear CCO, Hawadeet Business demystifies capital markets for Arab youth with MBA/DBA rigor. Our viewers spend over 15 minutes per episode analyzing corporate governance and investment metrics.",
            },
        ],
        "consulting_cta": {
            "target_platform": "LinkedIn",
            "cta_text": "هل تخطط شركتك لتوسيع عملياتها أو إعادة هيكلة نموذج أعمالها؟ احجز جلسة استشارية تنفيذية مباشرة مع يحيى.",
        },
    }
    is_valid, msg = validator.validate_monetization_campaign(payload)
    assert is_valid, f"Monetization campaign contract failed: {msg}"

    model = MonetizationCampaign.model_validate(payload)
    assert model.campaign_id == "MONET-2026-W44"
    assert len(model.target_leads) == 3
    assert len(model.outreach_emails) == 3

