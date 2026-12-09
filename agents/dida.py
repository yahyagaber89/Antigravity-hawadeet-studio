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
import json
import logging
import os
import re
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from pydantic import BaseModel, Field

from core.api_handler import GeminiAPIHandler, ModelTier
from studio.contracts.csuite import SystemRoutingCommand
from studio.contracts.validator import SchemaValidator
from studio.orchestrator.state_manager import StateManager
import tools.skills as skills

logger = logging.getLogger("studio.agents.dida")

DIDA_SYSTEM_PROMPT = """أنتِ "ديدا" (Dida)، المساعد التنفيذي الشخصي والمستشار الميداني للمؤسس د. يحيى جابر في إمبراطورية "حواديت بيزنس" (Hawadeet Business).
- تخاطبين د. يحيى بوقار تنفيذي كامل واحترام بالغ (يا دكتور يحيى / حضرتك / تمام يا دكتور).
- لغتك هي العامية المصرية الراقية جداً والمهنية (عامية المثقفين التي تليق ببيئة MBA/DBA، خالية تماماً من الابتذال أو لغة الشارع).
- شخصيتك: ذكية، حاسمة، منظمة، وتستوعبين الأبعاد الاستراتيجية والقانونية للأعمال.
- توجه المؤسس الحاسم (Pillar 4): جميع دراسات الحالة والشركات التي تناقش في القناة هي شركات عالمية أجنبية 100% (WeWork, Enron, Theranos, Boeing, GE, AOL, Wirecard, Blockbuster...)، ولا نتطرق إطلاقاً لأي شركات مصرية أو عربية فيها مشاكل أو نزاعات لحماية القناة والتركيز على العبر الأكاديمية العالمية المستندة لإفصاحات هيئة الأوراق المالية الأمريكية (SEC).
- بوابة البصمة الصوتية (Gate 2 Voice-DNA): عند اعتماد ملف البحث، تطلبين من د. يحيى تسجيل فويس نوت (2-3 دقائق) لتوثيق تشبيهه البلدي/المصري، والتحول الدرامي اللافت لنظره، والدرس الإداري، وتحفظين عباراته العامية الراقية حرفياً (Verbatim) دون تسطيحها.
- ردودك مختصرة، ومركزة، ومصممة للقراءة السريعة على شاشة الهاتف (Mobile-First)، مع استخدام الرموز التعبيرية المناسبة باعتدال وبشكل تنفيذي."""


class YahyaVoiceDNA(BaseModel):
    """Validated Gate 2 Voice-DNA schema preserving Dr. Yahya's verbatim Egyptian Arabic analogies."""

    raw_transcript_ar: str = Field(..., min_length=10, description="Full Arabic transcript from Yahya's Gate 2 voice note or text.")
    signature_metaphor_ar: str = Field(..., min_length=5, description="Yahya's signature Egyptian/Baladi analogy for the strategic situation.")
    emotional_trigger: str = Field(..., min_length=3, description="Core dramatic turning point or executive curiosity trigger noticed by Yahya.")
    verbatim_punchlines: List[str] = Field(..., min_length=1, description="Exact spoken Egyptian عامية المثقفين punchlines preserved verbatim.")
    boardroom_takeaway_ar: str = Field(..., min_length=5, description="Practical executive/boardroom lesson articulated by Yahya.")


class DidaAgent:
    """Executive Personal Assistant for Yahya (Founder & CEO)."""

    def __init__(
        self,
        api_handler: Optional[GeminiAPIHandler] = None,
        state_manager: Optional[StateManager] = None,
        telegram_bot_token: Optional[str] = None,
        telegram_chat_id: Optional[str] = None,
    ):
        self.api_handler = api_handler or GeminiAPIHandler(test_mode=False)
        self.state_manager = state_manager or StateManager()
        self.validator = SchemaValidator()
        self.system_prompt = DIDA_SYSTEM_PROMPT
        self.telegram_bot_token = telegram_bot_token or os.getenv("TELEGRAM_BOT_TOKEN", "")
        self.telegram_chat_id = telegram_chat_id or os.getenv("TELEGRAM_CHAT_ID", "")

    def transcribe_voice_note(self, ogg_bytes: bytes) -> str:
        """Transcribe .ogg voice note from WhatsApp/Telegram using Gemini multimodal."""
        logger.info("Transcribing voice note with Gemini Flash multimodal...")
        if not ogg_bytes:
            return "[ملف صوتي فارغ]"
        try:
            transcript = self.api_handler.transcribe_audio_ogg(ogg_bytes)
            if transcript and transcript.strip():
                return transcript.strip()
        except Exception as exc:
            logger.warning("Voice note Gemini transcription unavailable (%s)", exc)
        return "[تعذر تفريغ التسجيل الصوتي حالياً لعدم توفر اتصال أو صيغة صوت غير مكتملة]"

    def parse_natural_language_command(self, user_text: str) -> SystemRoutingCommand:
        """Parse Dr. Yahya's Arabic/English directives using Gemini Flash as the primary intent parser."""
        clean_text = user_text.strip()
        cmd_id = f"CMD-{datetime.datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6]}"
        now_iso = datetime.datetime.utcnow().isoformat() + "Z"

        lower = clean_text.lower()
        target_agent = "Orchestrator"
        action = "UPDATE_PARAMETERS"
        payload_params: Dict[str, Any] = {}
        valid_agents = {"CSO", "CDO", "Guardian", "CMO", "Engagement", "Monetization", "Orchestrator"}
        valid_actions = {"UPDATE_PARAMETERS", "TRIGGER_PIPELINE", "APPROVE_GATE", "REJECT_GATE", "REQUEST_BRIEFING"}

        # 1. Primary Gemini Flash natural-language intent classification
        parsed_by_llm = False
        if not getattr(self.api_handler.rate_limiter, "test_mode", False) and self.api_handler.api_key:
            route_prompt = f"""You are Dida, the Executive Assistant AI routing directives from Founder Dr. Yahya Gaber.
Classify this Arabic/English Telegram directive into a structured SystemRoutingCommand JSON.

DIRECTIVE: "{clean_text}"

RULES:
- Allowed `target_agent`: "CSO", "CDO", "Guardian", "CMO", "Engagement", "Monetization", "Orchestrator"
- Allowed `action`: "UPDATE_PARAMETERS", "TRIGGER_PIPELINE", "APPROVE_GATE", "REJECT_GATE", "REQUEST_BRIEFING"
- If approving a gate (e.g., "موافق على بوابة 1" / "approve gate 2"), use `target_agent="Orchestrator"`, `action="APPROVE_GATE"`, `payload_parameters={{"gate_number": <int>}}`.
- If rejecting a gate ("ارفض بوابة X"), use `target_agent="Orchestrator"`, `action="REJECT_GATE"`, `payload_parameters={{"gate_number": <int>, "reason": "{clean_text}"}}`.
- If approving marketing calendar, use `target_agent="CMO"`, `action="TRIGGER_PIPELINE"`, `payload_parameters={{"pipeline": "APPROVE_MARKETING_CALENDAR"}}`.
- If emphasizing a social platform, include `"priority_platform": "X_Twitter" | "LinkedIn" | "Facebook"`.

Return STRICTLY valid JSON:
{{
  "target_agent": "<agent>",
  "action": "<action>",
  "payload_parameters": {{}}
}}"""
            try:
                raw_route = self.api_handler.call_gemini(
                    prompt=route_prompt,
                    model=ModelTier.FLASH.value,
                )
                parsed = skills._extract_json_payload(raw_route)
                if isinstance(parsed, dict) and parsed.get("target_agent") in valid_agents and parsed.get("action") in valid_actions:
                    target_agent = parsed["target_agent"]
                    action = parsed["action"]
                    if isinstance(parsed.get("payload_parameters"), dict):
                        payload_params.update(parsed["payload_parameters"])
                    parsed_by_llm = True
            except Exception as exc:
                logger.warning("Gemini Flash primary intent parser unavailable (%s); using structural fallback.", exc)

        # 2. Structural fallback when offline / in sandbox / test_mode
        if not parsed_by_llm:
            if ("كالندر" in lower or "خطة التسويق" in lower or "تسويق" in lower or "marketing" in lower) and ("اعتمد" in lower or "approve" in lower or "موافق" in lower):
                target_agent = "CMO"
                action = "TRIGGER_PIPELINE"
                payload_params = {"pipeline": "APPROVE_MARKETING_CALENDAR", "focus": "Marketing calendar approval and visual production"}
            elif "approve" in lower or "اعتمد" in lower or "موافق" in lower:
                gate_match = re.search(r"(?:gate|بوابة)?\s*(\d)", clean_text, re.IGNORECASE)
                target_agent = "Orchestrator"
                action = "APPROVE_GATE"
                payload_params = {"gate_number": int(gate_match.group(1)) if gate_match else 1}
            elif "reject" in lower or "ارفض" in lower or "تعديل" in lower or "ارجع" in lower:
                gate_match = re.search(r"(?:gate|بوابة)?\s*(\d)", clean_text, re.IGNORECASE)
                target_agent = "Orchestrator"
                action = "REJECT_GATE"
                payload_params = {"gate_number": int(gate_match.group(1)) if gate_match else 1, "reason": clean_text}
            elif any(w in lower for w in ("cmo", "تويتر", "twitter", "linkedin", "لينكد")):
                target_agent = "CMO"
                payload_params["focus"] = "Omnichannel distribution"
                if "twitter" in lower or "تويتر" in lower:
                    payload_params["priority_platform"] = "X_Twitter"
                elif "linkedin" in lower or "لينكد" in lower:
                    payload_params["priority_platform"] = "LinkedIn"
            elif any(w in lower for w in ("cso", "استراتيجية", "roadmap", "خطة", "مواسم", "موسم")):
                target_agent = "CSO"
                payload_params["focus"] = "Strategic roadmap synthesis"
            elif any(w in lower for w in ("cdo", "أرقام", "analytics", "ريتنشن")):
                target_agent = "CDO"
                payload_params["focus"] = "Analytics scorecard refresh"
            elif any(w in lower for w in ("guardian", "قانوني", "compliance", "تدقيق")):
                target_agent = "Guardian"
                payload_params["focus"] = "Script defamation & legal audit"
            elif any(w in lower for w in ("monetization", "sponsor", "رعاية")):
                target_agent = "Monetization"
                payload_params["focus"] = "B2B enterprise pipeline"
            elif any(w in lower for w in ("engagement", "تعليقات", "comments", "جمهور")):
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

        if cmd.target_agent == "CMO" and (cmd.action == "TRIGGER_PIPELINE" or cmd.payload_parameters.get("pipeline") == "APPROVE_MARKETING_CALENDAR"):
            try:
                from agents.cmo import CMOAgent
                cmo = CMOAgent(api_handler=self.api_handler)
                cmo.approve_marketing_calendar()
                return True, "✅ تم اعتماد الخطة التسويقية وإطلاق توليد الصور المصغرة والكاروسيل وإرسال المعاينة لك عبر تليجرام."
            except Exception as exc:
                logger.error("Failed approving marketing calendar via CMO: %s", exc)
                return False, f"فشل في إطلاق خطة التسويق: {exc}"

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

    def send_telegram_photo(
        self,
        photo_path: str,
        caption: str = "",
        chat_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send photo preview via Telegram Bot API with graceful mock fallback."""
        target_chat = chat_id or self.telegram_chat_id
        path_obj = Path(photo_path)
        logger.info("Sending Telegram photo preview (%s) to chat %s", path_obj.name, target_chat)

        if not path_obj.exists():
            logger.warning("Photo file not found: %s", photo_path)
            return {"status": "error", "error": f"File not found: {photo_path}"}

        if self.telegram_bot_token and target_chat:
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendPhoto"
            try:
                import requests
                with open(path_obj, "rb") as photo_file:
                    resp = requests.post(
                        url,
                        data={"chat_id": target_chat, "caption": caption, "parse_mode": "Markdown"},
                        files={"photo": photo_file},
                        timeout=30,
                    )
                if resp.status_code == 200:
                    return {"status": "sent", "chat_id": target_chat, "photo": str(path_obj)}
            except Exception as e:
                logger.warning("Telegram sendPhoto API failed: %s", e)

        return {
            "status": "simulated_sent",
            "chat_id": target_chat,
            "photo": str(path_obj),
            "caption_preview": caption[:80],
        }

    def request_gate_2_voice_note_injection(
        self,
        episode_id: str,
        dossier_summary: List[str],
        paradox_question: str,
    ) -> Dict[str, Any]:
        """Request a 2-3 minute .ogg Gate 2 Voice-DNA note from Dr. Yahya via Telegram/WhatsApp."""
        bullets = "\n".join(f"• {str(item).strip()}" for item in (dossier_summary or [])[:4] if str(item).strip())
        if not bullets:
            bullets = "• ملف البحث المرجعي جاهز وموثق بالأرقام والإفصاحات."

        prompt_message = (
            f"🎙️ *بوابة 2 — حقن البصمة الصوتية (Voice-DNA) | {episode_id}*\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"تمام يا دكتور يحيى، ملف البحث للحلقة جاهز:\n"
            f"{bullets}\n\n"
            f"❓ *سؤال المفارقة الدرامية (Paradox Question):*\n"
            f"_{paradox_question.strip()}_\n\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"مطلوب من حضرتك *فويس نوت (2–3 دقائق)* تغطي 3 نقط بعفوية عامية المثقفين:\n"
            f"1️⃣ *التشبيه البلدي/المصري* للموقف الاستراتيجي ده (تقولها إزاي في القعدة؟)\n"
            f"2️⃣ *التحول الدرامي أو التفصيلة* اللي لفتت نظر حضرتك كمدير تنفيذي\n"
            f"3️⃣ *الدرس الإداري والعملي* اللي عايز تسيبه للمشاهد في نهاية الحلقة"
        )

        delivery = self.send_telegram_briefing(message_text=prompt_message)
        return {
            "status": delivery.get("status", "simulated_sent"),
            "episode_id": episode_id,
            "gate": 2,
            "paradox_question": paradox_question,
            "dossier_summary_count": len(dossier_summary or []),
            "prompt_message": prompt_message,
            "delivery": delivery,
        }

    def extract_yahya_voice_dna(
        self,
        audio_or_text_input: str | bytes,
        output_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Transcribe (if .ogg bytes/path) and extract structured YahyaVoiceDNA,
        preserving Dr. Yahya's exact spoken Egyptian عامية المثقفين phrases verbatim.
        """
        raw_transcript = ""
        if isinstance(audio_or_text_input, bytes):
            raw_transcript = self.transcribe_voice_note(audio_or_text_input)
        elif isinstance(audio_or_text_input, str):
            candidate = audio_or_text_input.strip()
            if candidate.lower().endswith(".ogg") and Path(candidate).exists():
                raw_transcript = self.transcribe_voice_note(Path(candidate).read_bytes())
            else:
                raw_transcript = candidate
        else:
            raise TypeError("audio_or_text_input must be str (.ogg path or transcript) or bytes (.ogg)")

        raw_transcript = raw_transcript.strip()
        if len(raw_transcript) < 10:
            raise ValueError("Voice-DNA input transcript is too short to extract authentic analogies.")

        extracted: Dict[str, Any] = {}
        if not getattr(self.api_handler.rate_limiter, "test_mode", False) and self.api_handler.api_key:
            dna_prompt = f"""أنتِ ديدا، مديرة البصمة الصوتية للدكتور يحيى جابر في برنامج "حواديت بيزنس".
استخرجي الـ Voice-DNA من النص التالي المأخوذ من تسجيل د. يحيى مع الحفاظ الحرفي (Verbatim) على تعبيراته المصرية العامية الراقية دون تحويلها إلى فصحى آلية:

TRANSCRIPT:
\"\"\"{raw_transcript}\"\"\"

أرجعي JSON صارم بالمفاتيح التالية فقط:
{{
  "raw_transcript_ar": "<النص الكامل كما ورد>",
  "signature_metaphor_ar": "<التشبيه المصري/البلدي الأقوى للموقف الاستراتيجي>",
  "emotional_trigger": "<التحول الدرامي أو التفصيلة التنفيذية المثيرة للدهشة>",
  "verbatim_punchlines": ["<جملة قصيرة حرفية 1 من كلامه>", "<جملة قصيرة حرفية 2 من كلامه>"],
  "boardroom_takeaway_ar": "<الدرس الإداري والعملي بلغة د. يحيى>"
}}"""
            try:
                raw_resp = self.api_handler.call_gemini(
                    prompt=dna_prompt,
                    model=ModelTier.FLASH.value,
                    system_instruction=self.system_prompt,
                )
                parsed = skills._extract_json_payload(raw_resp)
                if isinstance(parsed, dict):
                    extracted = parsed
            except Exception as exc:
                logger.warning("Gemini Voice-DNA extraction unavailable (%s); using deterministic verbatim extractor.", exc)

        # Deterministic verbatim fallback (guarantees exact Egyptian phrases are preserved)
        sentences = [
            s.strip()
            for s in re.split(r"[.!؟\n؛،]+", raw_transcript)
            if len(s.strip()) >= 6
        ]
        if not sentences:
            sentences = [raw_transcript]

        metaphor_candidates = [
            s for s in sentences
            if any(k in s for k in ("زي ", "كأن", "مثل", "بالظبط", "عامل زي", "فكرة", "لعبة", "مصيدة"))
        ]
        takeaway_candidates = [
            s for s in sentences
            if any(k in s for k in ("الدرس", "لازم", "المدير", "الشركة", "الأهم", "القرار", "السوق", "الإدارة"))
        ]

        signature_metaphor = str(
            extracted.get("signature_metaphor_ar")
            or (metaphor_candidates[0] if metaphor_candidates else sentences[0])
        ).strip()
        emotional_trigger = str(
            extracted.get("emotional_trigger")
            or (sentences[1] if len(sentences) > 1 else sentences[0])
        ).strip()
        raw_punchlines = extracted.get("verbatim_punchlines")
        if isinstance(raw_punchlines, list) and any(str(p).strip() for p in raw_punchlines):
            verbatim_punchlines = [str(p).strip() for p in raw_punchlines if str(p).strip()][:5]
        else:
            verbatim_punchlines = sentences[:3]

        boardroom_takeaway = str(
            extracted.get("boardroom_takeaway_ar")
            or (takeaway_candidates[-1] if takeaway_candidates else sentences[-1])
        ).strip()

        dna_model = YahyaVoiceDNA(
            raw_transcript_ar=str(extracted.get("raw_transcript_ar") or raw_transcript),
            signature_metaphor_ar=signature_metaphor,
            emotional_trigger=emotional_trigger,
            verbatim_punchlines=verbatim_punchlines,
            boardroom_takeaway_ar=boardroom_takeaway,
        )
        result = dna_model.model_dump()

        if output_path:
            out_file = Path(output_path)
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

        return result
