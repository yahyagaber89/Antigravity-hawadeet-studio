"""Dida Agent: Executive Personal Assistant & Comms Hub (WhatsApp & Telegram).

Responsibilities:
- Ingest natural language voice notes (.ogg) and texts from Yahya.
- Transcribe audio via Gemini 1.5 Pro multimodal.
- Parse commands into validated SystemRoutingCommand objects.
- Synthesize complex metrics into mobile-first briefings (whatsapp_message_payload.md / Telegram).
- Manage HITL (Human-in-the-Loop) gate approvals & vetoes (Constitution Law 5).
- Monitor production bottlenecks and alert the founder before Saturday filming.
"""

from __future__ import annotations

import datetime
import logging
import os
import re
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from core.api_handler import GeminiAPIHandler, ModelTier
from studio.contracts.csuite import SystemRoutingCommand
from studio.contracts.validator import SchemaValidator
from studio.orchestrator.state_manager import StateManager

logger = logging.getLogger("studio.agents.dida")


class DidaAgent:
    """Executive Personal Assistant for Yahya (Founder & CEO)."""

    def __init__(
        self,
        api_handler: Optional[GeminiAPIHandler] = None,
        state_manager: Optional[StateManager] = None,
        telegram_bot_token: Optional[str] = None,
        telegram_chat_id: Optional[str] = None,
    ):
        self.api_handler = api_handler or GeminiAPIHandler(test_mode=True)
        self.state_manager = state_manager or StateManager()
        self.validator = SchemaValidator()
        self.telegram_bot_token = telegram_bot_token or os.getenv("TELEGRAM_BOT_TOKEN", "")
        self.telegram_chat_id = telegram_chat_id or os.getenv("TELEGRAM_CHAT_ID", "")

    def transcribe_voice_note(self, ogg_bytes: bytes) -> str:
        """Transcribe .ogg voice note from WhatsApp/Telegram using Gemini multimodal."""
        logger.info("Transcribing voice note with Gemini 1.5 Pro...")
        return self.api_handler.transcribe_audio_ogg(ogg_bytes)

    def parse_natural_language_command(self, user_text: str) -> SystemRoutingCommand:
        """Convert natural language founder prompt into structured SystemRoutingCommand."""
        clean_text = user_text.strip()
        cmd_id = f"CMD-{datetime.datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6]}"
        now_iso = datetime.datetime.utcnow().isoformat() + "Z"

        lower = clean_text.lower()

        # Gate approval pattern
        if "approve" in lower or "اعتمد" in lower or "موافق" in lower:
            gate_match = re.search(r"(?:gate|بوابة)?\s*(\d)", clean_text, re.IGNORECASE)
            gate_num = int(gate_match.group(1)) if gate_match else 1
            return SystemRoutingCommand(
                command_id=cmd_id,
                timestamp=now_iso,
                source_input=clean_text,
                target_agent="Orchestrator",
                action="APPROVE_GATE",
                payload_parameters={"gate_number": gate_num},
            )

        # Gate rejection / veto pattern
        if "reject" in lower or "ارفض" in lower or "تعديل" in lower or "ارجع" in lower:
            gate_match = re.search(r"(?:gate|بوابة)?\s*(\d)", clean_text, re.IGNORECASE)
            gate_num = int(gate_match.group(1)) if gate_match else 1
            return SystemRoutingCommand(
                command_id=cmd_id,
                timestamp=now_iso,
                source_input=clean_text,
                target_agent="Orchestrator",
                action="REJECT_GATE",
                payload_parameters={"gate_number": gate_num, "reason": clean_text},
            )

        # Routing to specific C-suite agents
        target_agent = "Orchestrator"
        action = "UPDATE_PARAMETERS"
        payload_params: Dict[str, Any] = {}

        if "cmo" in lower or "تويتر" in lower or "twitter" in lower or "linkedin" in lower or "لينكد" in lower:
            target_agent = "CMO"
            payload_params["focus"] = "Omnichannel distribution"
            if "twitter" in lower or "تويتر" in lower:
                payload_params["priority_platform"] = "X_Twitter"
            if "linkedin" in lower or "لينكد" in lower:
                payload_params["priority_platform"] = "LinkedIn"

        elif any(w in lower for w in ["cso", "استراتيجية", "roadmap", "خطة", "شركات", "مواضيع", "مواسم", "موسم", "أجنبية", "مصرية"]):
            target_agent = "CSO"
            payload_params["focus"] = "Strategic roadmap synthesis"

        elif "cdo" in lower or "أرقام" in lower or "analytics" in lower or "ريتنشن" in lower:
            target_agent = "CDO"
            payload_params["focus"] = "Analytics scorecard refresh"

        elif "guardian" in lower or "قانوني" in lower or "compliance" in lower or "تدقيق" in lower:
            target_agent = "Guardian"
            payload_params["focus"] = "Script defamation & legal audit"

        elif "monetization" in lower or "sponsor" in lower or "رعاية" in lower or "thndr" in lower or "paymob" in lower:
            target_agent = "Monetization"
            payload_params["focus"] = "B2B enterprise pipeline"
            if "thndr" in lower:
                payload_params["target_company"] = "Thndr"
            elif "paymob" in lower:
                payload_params["target_company"] = "Paymob"

        elif "engagement" in lower or "تعليقات" in lower or "comments" in lower or "جمهور" in lower:
            target_agent = "Engagement"
            payload_params["focus"] = "Community sentiment & mentor replies"

        return SystemRoutingCommand(
            command_id=cmd_id,
            timestamp=now_iso,
            source_input=clean_text,
            target_agent=target_agent,
            action=action,
            payload_parameters=payload_params,
        )

    def execute_routing_command(self, cmd: SystemRoutingCommand) -> Tuple[bool, str]:
        """Dispatch routing command to orchestrator or agents."""
        valid, err = self.validator.validate_system_routing_command(cmd.model_dump())
        if not valid:
            logger.error("Invalid routing command: %s", err)
            return False, f"Invalid routing command: {err}"

        if cmd.action == "APPROVE_GATE":
            gate_num = cmd.payload_parameters.get("gate_number", 1)
            if self.state_manager.load_state() is None:
                self.state_manager.initialize_episode("EP-AUTO")
            self.state_manager.approve_gate(gate_num)
            return True, f"✅ تم اعتماد البوابة رقم {gate_num} بنجاح يا دكتور يحيى."

        if cmd.action == "REJECT_GATE":
            gate_num = cmd.payload_parameters.get("gate_number", 1)
            reason = cmd.payload_parameters.get("reason", "")
            if self.state_manager.load_state() is None:
                self.state_manager.initialize_episode("EP-AUTO")
            self.state_manager.reject_gate(gate_num, reason=reason)
            return True, f"🛑 تم رفض البوابة {gate_num} وإرجاع العمل للتعديل: {reason}"

        return True, f"📨 تم توجيه التعليمات إلى {cmd.target_agent} بنجاح."

    def format_mobile_digest(
        self,
        headline: str,
        key_insights: List[str],
        decision_cta: str,
        status_emoji: str = "📊",
    ) -> str:
        """Format concise, scannable briefing for WhatsApp / Telegram with single CTA."""
        bullets = "\n".join(f"• {insight}" for insight in key_insights[:3])
        digest = f"""{status_emoji} *موجز القيادة التنفيذية | حواديت بيزنس*
━━━━━━━━━━━━━━━━━━
*{headline}*

{bullets}

━━━━━━━━━━━━━━━━━━
🎯 *القرار المطلوب الآن:*
*{decision_cta}*

*(أرسل 'اعتمد' أو 'تعديل' للرد الفوري)*
"""
        return digest.strip()

    def generate_whatsapp_payload_artifact(
        self,
        headline: str,
        key_insights: List[str],
        decision_cta: str,
        output_path: Optional[str] = None,
    ) -> str:
        """Write mobile briefing payload to whatsapp_message_payload.md."""
        content = self.format_mobile_digest(headline, key_insights, decision_cta)
        path = Path(output_path or ".specify/whatsapp_message_payload.md")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return str(path)

    def check_production_bottlenecks(self) -> Optional[str]:
        """Check pipeline state progression and alert founder if Saturday recording is at risk."""
        state = self.state_manager.load_state()
        if not state:
            return None

        # Check if Gate 3 (Script) is approved
        if not state.gate_approvals.gate_3_script_approved:
            return "🚨 تنبيه جدول الإنتاج: لم يتم اعتماد السكريبت النهائي بعد! جلسة التصوير المقررة السبت تتطلب تدقيق الجارديان واعتمادك الفوري."
        return None

    def send_telegram_briefing(self, chat_id: Optional[str] = None, message_text: str = "") -> Dict[str, Any]:
        """Send message via Telegram Bot API or mock."""
        target_chat = chat_id or self.telegram_chat_id
        logger.info("Sending Telegram briefing to chat %s", target_chat)
        if self.telegram_bot_token and target_chat:
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
            try:
                import requests
                resp = requests.post(url, json={"chat_id": target_chat, "text": message_text, "parse_mode": "Markdown"}, timeout=10)
                if resp.status_code == 200:
                    return {"status": "sent", "chat_id": target_chat}
            except Exception as e:
                logger.warning("Telegram API post failed: %s", e)

        return {"status": "simulated_sent", "chat_id": target_chat, "preview": message_text[:100]}
