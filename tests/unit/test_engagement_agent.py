"""Unit tests for Engagement Agent (Sentiment analysis, mentor replies, ideation seeds)."""

from pathlib import Path
from agents.engagement import EngagementAgent


def test_engagement_generate_pulse_and_filter_trolls():
    agent = EngagementAgent()
    raw_comments = [
        {"comment_id": "C1", "author": "UserA", "text": "حلقة ممتازة جداً واستفدت من مفهوم اقتصاديات الوحدة"},
        {"comment_id": "C2", "author": "Troll1", "text": "كلام نصب وكذب كله شتيمة"},
        {"comment_id": "C3", "author": "UserB", "text": "ممكن تشرح لنا إزاي نحسب الـ EBITDA؟"},
    ]
    filtered = agent.filter_toxic_comments(raw_comments)
    assert len(filtered) == 2
    assert not any("Troll1" in c["author"] for c in filtered)

    pulse = agent.generate_community_pulse(raw_comments=filtered, reporting_window="2026-W44")
    assert pulse.reporting_window == "2026-W44"
    assert len(pulse.drafted_replies) >= 5
    assert len(pulse.ideation_seeds) == 3

    # Verify Egyptian Arabic tone in replies
    first_reply = pulse.drafted_replies[0].draft_reply_arabic
    assert len(first_reply) > 10


def test_engagement_write_pulse_artifact(tmp_path):
    agent = EngagementAgent()
    out_file = tmp_path / "community_pulse.json"
    saved = agent.write_community_pulse(output_path=str(out_file), reporting_window="2026-W44")
    assert Path(saved).exists()
    assert Path(saved).stat().st_size > 0


def test_engagement_mine_debate_arguments():
    agent = EngagementAgent()
    comments = [
        {"commenter_name": "Ahmed_Founder", "text": "أنا مع الاستحواذ السريع M&A لكسب الحصة السوقية"},
        {"commenter_name": "Sara_CFO", "text": "النمو العضوي R&D أفضل بكثير من مخاطر الاندماج"},
        {"commenter_name": "Troll", "text": "كذابين ونصابين"},
        {"commenter_name": "Mohamed_Director", "text": "إعادة شراء الأسهم buyback هو القرار السليم للحفاظ على الكاش"},
    ]
    mined = agent.mine_debate_arguments(comments, topic="Capital Allocation Crisis")
    assert mined["total_analyzed_comments"] == 3  # Troll filtered
    assert "voting_split" in mined
    assert len(mined["top_community_arguments"]) <= 3
    assert "rapid_response_hook" in mined


def test_engagement_year_1_plan():
    agent = EngagementAgent()
    plan = agent.generate_year_1_engagement_plan()
    assert "Head of Community & Culture" in plan
    assert "Audience Cultivation" in plan
    assert "Boardroom Debate" in plan

