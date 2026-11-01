"""Scriptwriter Agent (Heavy Thinker - Gemini 1.5 Pro).

Responsibilities:
- Drafts masterclass documentary scripts adhering to the 5-phase narrative arc.
- Enforces pure Egyptian Arabic without street slang.
- Binds skill query_channel_memory(keyword) to enable callbacks to previous episodes.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from core.api_handler import GeminiAPIHandler, ModelTier
import tools.skills as skills

logger = logging.getLogger("studio.agents.scriptwriter")


class ScriptwriterAgent:
    """Masterclass Scriptwriter Agent for Hawadeet Business."""

    def __init__(self, api_handler: Optional[GeminiAPIHandler] = None):
        self.api_handler = api_handler or GeminiAPIHandler(test_mode=True)

    def query_channel_memory(self, keyword: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Skill binding: query past episodes for callbacks and narrative consistency."""
        logger.info("Querying channel memory for callback: '%s'", keyword)
        return skills.query_channel_memory(keyword, top_k=top_k)

    def generate_script(
        self,
        dossier: Dict[str, Any],
        kaizen_directive: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Generate full documentary script embedding previous episode callbacks."""
        topic = dossier.get("topic", "Corporate Governance")
        # Query callbacks
        callbacks = self.query_channel_memory(topic)
        callback_note = f"مستنداً إلى ما طرحناه سابقاً في حلقة {callbacks[0]['title']}" if callbacks else ""

        prompt = f"""
اكتب سكريبت حلقة وثائقية جديدة لحواديت بيزنس مع يحيى.
الموضوع: {topic}
توجيه الكايزن: {kaizen_directive or 'لا يوجد'}
الربط بالحلقات السابقة: {callback_note}
الصوت: عامية راقية ذكية، نبرة أستاذ جامعي ومستشار استراتيجي.
"""
        response_text = self.api_handler.call_gemini(prompt, model=ModelTier.PRO.value)

        return {
            "title": f"كواليس {topic} | حواديت بيزنس",
            "callbacks_used": [c["title"] for c in callbacks],
            "kaizen_applied": bool(kaizen_directive),
            "script_text": response_text,
        }

