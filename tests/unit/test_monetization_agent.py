"""Unit tests for Monetization Agent (B2B CRM leads, pitch emails, ethical sponsor filter)."""

from pathlib import Path
from agents.monetization import MonetizationAgent


def test_monetization_ethical_sponsor_filtering():
    agent = MonetizationAgent()
    assert agent.is_ethical_sponsor("Paymob", "Fintech & Payments") is True
    assert agent.is_ethical_sponsor("Thndr", "Investment App") is True
    assert agent.is_ethical_sponsor("QuickCasino", "Online Gambling") is False
    assert agent.is_ethical_sponsor("Crypto100x", "Forex Unregulated Trading") is False


def test_monetization_campaign_generation_embedding_cdo_stats(tmp_path):
    agent = MonetizationAgent()
    cdo_mock = {
        "channel_kpis": {
            "average_view_duration_seconds": 960,  # 16 mins
            "average_percentage_viewed": 61.5,
        }
    }
    campaign = agent.generate_monetization_campaign(analytics_payload=cdo_mock, campaign_id="MONET-2026-W44")
    assert campaign.campaign_id == "MONET-2026-W44"
    assert len(campaign.target_leads) >= 3
    assert len(campaign.outreach_emails) >= 3

    # Check CDO stats embedded
    paymob_email = campaign.outreach_emails[0].email_body_embedding_cdo_stats
    assert "16m 0s" in paymob_email
    assert "61.5%" in paymob_email


def test_monetization_write_campaign_artifact(tmp_path):
    agent = MonetizationAgent()
    out_file = tmp_path / "monetization_campaign.json"
    saved = agent.write_monetization_campaign(output_path=str(out_file), campaign_id="MONET-2026-W44")
    assert Path(saved).exists()
    assert Path(saved).stat().st_size > 0


def test_monetization_year_1_plan():
    agent = MonetizationAgent()
    plan = agent.generate_year_1_monetization_plan()
    assert "Head of Business Development" in plan
    assert "Advisory" in plan
    assert "Phase 1" in plan

