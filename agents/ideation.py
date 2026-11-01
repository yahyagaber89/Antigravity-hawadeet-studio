"""Ideation Agent (Fast Executor - Gemini 1.5 Flash).

Responsibilities:
- Ingest real-time economic data and search velocity.
- Binds skill fetch_google_trends(region="EG").
- Binds skill read_rss_feeds().
- Generates high-impact documentary pitches passing the Societal Value Test.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from core.api_handler import GeminiAPIHandler, ModelTier
import tools.skills as skills

logger = logging.getLogger("studio.agents.ideation")


class IdeationAgent:
    """Documentary Ideation & Trend Discovery Agent."""

    def __init__(self, api_handler: Optional[GeminiAPIHandler] = None):
        self.api_handler = api_handler or GeminiAPIHandler(test_mode=True)

    def fetch_google_trends(self, region: str = "EG") -> List[Dict[str, Any]]:
        """Skill binding: fetch regional Google Trends."""
        return skills.fetch_google_trends(region=region)

    def read_rss_feeds(self, feed_urls: Optional[List[str]] = None) -> List[Dict[str, str]]:
        """Skill binding: read economic RSS feeds."""
        return skills.read_rss_feeds(feed_urls=feed_urls)

    def discover_candidate_topics(self) -> List[Dict[str, Any]]:
        """Synthesize trends and RSS headlines into high-potential documentary topics."""
        trends = self.fetch_google_trends("EG")
        news = self.read_rss_feeds()

        topics = []
        for t in trends[:2]:
            topics.append({
                "topic": t["topic"],
                "velocity": t.get("trend_velocity", "High"),
                "academic_framework": "Corporate Governance & Unit Economics",
                "societal_value": "High - Financial literacy for Arab youth",
            })
        for n in news[:2]:
            topics.append({
                "topic": n["title"],
                "source": n.get("link", ""),
                "academic_framework": "Capital Structure & Cash Runway Analysis",
                "societal_value": "High - Macroeconomic education",
            })
        return topics

