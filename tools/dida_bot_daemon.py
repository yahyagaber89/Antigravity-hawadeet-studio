"""Dida Telegram Bot Standing Daemon.

Continuously listens for incoming voice notes and text instructions from Yahya on Telegram,
routes them to C-Suite agents and Orchestrator, and delivers real-time mobile responses.
"""

from __future__ import annotations

import logging
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests
from agents.cso import CSOAgent
from agents.dida import DIDA_SYSTEM_PROMPT, DidaAgent
from core.api_handler import GeminiAPIHandler, ModelTier, load_env_file
from studio.contracts.csuite import SystemRoutingCommand
from studio.contracts.state import PipelineStage
from studio.orchestrator.pipeline import StudioPipelineOrchestrator
from studio.orchestrator.state_manager import StateManager

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("studio.tools.dida_daemon")

load_env_file()


class DidaTelegramDaemon:
    def __init__(self):
        self.token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
        self.authorized_chat_id = str(os.getenv("TELEGRAM_CHAT_ID", "")).strip()
        if not self.token:
            raise ValueError("TELEGRAM_BOT_TOKEN is not configured in environment or .env")
        self.base_url = f"https://api.telegram.org/bot{self.token}"
        self.file_url = f"https://api.telegram.org/file/bot{self.token}"

        self.api_handler = GeminiAPIHandler(test_mode=False)
        self.state_manager = StateManager()
        self.dida = DidaAgent(
            api_handler=self.api_handler,
            state_manager=self.state_manager,
            telegram_bot_token=self.token,
            telegram_chat_id=self.authorized_chat_id,
        )
        self.cso = CSOAgent(api_handler=self.api_handler)
        self.orchestrator = StudioPipelineOrchestrator(auto_approve=False)
        self.orchestrator.dida = self.dida

        self.offset_file = Path(".specify/dida_telegram_offset.txt")
        self.offset_file.parent.mkdir(parents=True, exist_ok=True)
        self.last_update_id = self._load_last_offset()

    def _load_last_offset(self) -> int:
        if self.offset_file.exists():
            try:
                val = self.offset_file.read_text(encoding="utf-8").strip()
                if val.isdigit():
                    return int(val)
            except Exception as e:
                logger.warning("Could not read offset file: %s", e)
        return 0

    def _save_last_offset(self, offset: int) -> None:
        try:
            self.offset_file.write_text(str(offset), encoding="utf-8")
        except Exception as e:
            logger.warning("Could not save offset file: %s", e)

    def send_message(self, chat_id: str, text: str) -> bool:
        """Send message via Telegram API, splitting if too long."""
        if not text:
            return False

        max_len = 3900
        chunks = [text[i : i + max_len] for i in range(0, len(text), max_len)]

        success = True
        for chunk in chunks:
            sent_chunk = False
            for attempt in range(3):
                try:
                    resp = requests.post(
                        f"{self.base_url}/sendMessage",
                        json={"chat_id": chat_id, "text": chunk, "parse_mode": "Markdown"},
                        timeout=15,
                    )
                    if resp.status_code == 200 and resp.json().get("ok", False):
                        sent_chunk = True
                        break
                    # Retry without markdown in case of formatting issues
                    resp = requests.post(
                        f"{self.base_url}/sendMessage",
                        json={"chat_id": chat_id, "text": chunk},
                        timeout=15,
                    )
                    if resp.status_code == 200 and resp.json().get("ok", False):
                        sent_chunk = True
                        break
                    time.sleep(1)
                except Exception as e:
                    logger.error("Error sending Telegram message (attempt %d): %s", attempt + 1, e)
                    time.sleep(1)
            if not sent_chunk:
                success = False
        return success

    def download_voice_file(self, file_id: str) -> Optional[bytes]:
        """Download voice note audio bytes from Telegram."""
        try:
            file_info_resp = requests.get(f"{self.base_url}/getFile?file_id={file_id}", timeout=20)
            file_path = file_info_resp.json().get("result", {}).get("file_path")
            if file_path:
                audio_resp = requests.get(f"{self.file_url}/{file_path}", timeout=30)
                if audio_resp.status_code == 200:
                    return audio_resp.content
        except Exception as e:
            logger.error("Error downloading voice file: %s", e)
        return None

    def generate_dida_ai_response(self, user_prompt: str) -> str:
        """Generate executive conversational response using Gemini Flash with Dida persona."""
        prompt = f"""توجيه أو رسالة من المؤسس د. يحيى جابر:
"{user_prompt}"

المطلوب: الرد عليه كرئيسة المكتب والمساعد التنفيذي "ديدا" وفق المعايير التنفيذية بدقة وموافقة كاملة لتوجيهه، مع إبراز الإجراءات العملية التي تم اتخاذها في الاستوديو."""
        try:
            res = self.api_handler.call_gemini(
                prompt=prompt,
                model=ModelTier.FLASH.value,
                system_instruction=DIDA_SYSTEM_PROMPT,
            )
            return res.strip() if res else "تمام يا دكتور يحيى، جاري التنفيذ والتنسيق مع باقي الوكلاء فوراً."
        except Exception as e:
            logger.error("Error generating Dida AI response: %s", e)
            return "تمام يا دكتور يحيى، استلمت التوجيه وجاري التنسيق والتنفيذ فوراً."

    def process_message(self, message: Dict[str, Any]) -> None:
        """Process incoming text or voice note from Yahya."""
        chat = message.get("chat", {})
        sender_id = str(chat.get("id", ""))

        # Security check: only respond to authorized founder
        if self.authorized_chat_id and sender_id != self.authorized_chat_id:
            logger.warning("Unauthorized user tried to access Dida: %s", sender_id)
            self.send_message(sender_id, "عذراً، هذا البوت مخصص حصرياً للمؤسس د. يحيى جابر.")
            return

        text = message.get("text", "")
        voice = message.get("voice")

        # Handle voice note (including Gate 2 Voice-DNA extraction when awaiting Gate 2)
        if voice:
            file_id = voice.get("file_id")
            self.send_message(sender_id, "🎙️ *استلمت فويس نوت من حضرتك يا دكتور، جاري التفريغ الصوتي الآن عبر جيميناي 3.5 فلاش...*")
            ogg_bytes = self.download_voice_file(file_id)
            if ogg_bytes:
                active_state = self.state_manager.load_state()
                if active_state and active_state.current_state in (
                    PipelineStage.STATE_2_FORENSIC_RESEARCH_AND_VOICE_DNA,
                    PipelineStage.STATE_2_RESEARCH,
                ):
                    try:
                        dna_out = ".specify/02b_yahya_voice_dna.json"
                        dna = self.dida.extract_yahya_voice_dna(ogg_bytes, output_path=dna_out)
                        self.state_manager.register_artifact("voice_dna_file", dna_out)
                        self.send_message(
                            sender_id,
                            f"🧬 *تم استخراج البصمة الصوتية (Gate 2 Voice-DNA) بنجاح:*\n"
                            f"• *التشبيه:* {dna.get('signature_metaphor_ar', '')}\n"
                            f"• *عبارات حرفية محفوظة:* {len(dna.get('verbatim_punchlines', []))}\n"
                            f"• *الدرس الإداري:* {dna.get('boardroom_takeaway_ar', '')}",
                        )
                        return
                    except Exception as dna_exc:
                        logger.warning("Gate 2 Voice-DNA extraction fallback (%s)", dna_exc)
                text = self.dida.transcribe_voice_note(ogg_bytes)
                self.send_message(sender_id, f"📝 *نص التسجيل المفرغ:*\n_{text}_")
            else:
                self.send_message(sender_id, "⚠️ تعذر تحميل الفويس نوت، يرجى إعادة الإرسال.")
                return

        if not text:
            return

        clean_text = text.strip()
        logger.info("Processing message from Yahya: %s", clean_text)

        # 1. Handle /start
        if clean_text == "/start":
            welcome_msg = """👋 *أهلاً بك يا دكتور يحيى في غرفة عمليات حواديت بيزنس!*

أنا "ديدا" مساعدتك التنفيذية ومسؤولة التنسيق بين جميع وكلاء المنظومة (CSO, CDO, CMO, Guardian, Orchestrator).

📌 *الأوامر السريعة المتاحة لحضرتك:*
• `/plan` : استعراض خطة ومواضيع المواسم الأربعة للسنة الأولى.
• `/status` : فحص خط الإنتاج وجاهزية جلسة تصوير السبت.
• `/gate1` : تشغيل محرك الأفكار (Generator + Critic) وعرض أفضل 5 موضوعات.
• `/gate2 <الموضوع>` : إعداد الملف البحثي والسكريبت وتدقيق الجارديان.
• `/gate3 <الموضوع>` : توليد الثمنيل + الكاروسيل + الموشن وإرسال المعاينة.
• `/gate4 <الموضوع>` : تجميع خطة المونتاج والتسويق والرعايات.
• إرسال أي *فويس نوت* لتفريغها وتحويلها لمهام فورية.
• اعتماد الحلقات بكلمة *اعتمد* أو *موافق* أو تعديل التصميم بكلمة *عدل الثمنيل*.

أنا معك لحظة بلحظة، وتحت أمر حضرتك في أي وقت! 🚀"""
            self.send_message(sender_id, welcome_msg)
            return

        # 2. Handle /status
        if clean_text == "/status":
            state = self.state_manager.load_state()
            if state:
                status_msg = f"""📊 *تقرير جاهزية الاستوديو - حواديت بيزنس*
• *الحلقة الحالية:* `{state.current_episode_id}`
• *المرحلة:* `{state.current_state}`
• *حالة البوابة 1 (الفكرة):* `{'معتمدة ✅' if state.gate_1_approved else 'بانتظار الاعتماد ⏳'}`
• *حالة البوابة 2 (الملف البحثي):* `{'معتمدة ✅' if state.gate_2_approved else 'بانتظار الاعتماد ⏳'}`
• *حالة البوابة 3 (السكريبت والتدقيق):* `{'معتمدة ✅' if state.gate_3_approved else 'بانتظار الاعتماد ⏳'}`

🎯 *الهدف:* جاهزية التلقين والسكريبت الكامل قبل جلسة تصوير السبت."""
            else:
                status_msg = "✅ المنظومة مهيأة وجاهزة لإطلاق الحلقة الأولى فور اعتماد حضرتك."
            self.send_message(sender_id, status_msg)
            return

        # 3. Route /plan explicitly to live CSO Agent
        if clean_text == "/plan":
            try:
                roadmap = self.cso.generate_strategic_roadmap()
                init_lines = "\n".join(
                    f"• *{init.category}:* {init.target_partner_or_entity} — {init.strategic_objective}"
                    for init in roadmap.upcoming_strategic_initiatives
                )
                plan_summary = (
                    f"🗺️ *خارطة الطريق الديناميكية ({roadmap.quarter}) | حواديت بيزنس*\n"
                    f"🏛️ *المحور الرئيسي:* {roadmap.season_theme}\n\n"
                    f"*المبادرات الاستراتيجية:*\n{init_lines}\n\n"
                    f"🎯 *الأهداف:* {roadmap.quarterly_okrs_and_revenue_targets.audience_growth_okr}\n"
                    f"🔧 *توجيه كايزن:* {roadmap.the_kaizen_directive.scriptwriter_micro_optimization}"
                )
                self.send_message(sender_id, plan_summary)
            except Exception as exc:
                logger.error("Dynamic CSO roadmap routing failed (%s); falling back to AI response.", exc)
                self.send_message(sender_id, self.generate_dida_ai_response(clean_text))
            return

        # 3b. Route 4-Gate Human-in-the-Loop Orchestration commands (/gate1 .. /gate4)
        self.orchestrator.dida.telegram_chat_id = str(sender_id)
        lower_text = clean_text.lower()
        if lower_text.startswith("/gate1"):
            self.send_message(sender_id, "⏳ جاري تشغيل البوابة 1: محرك الأفكار ونقد المحرر التنفيذي (Critic)...")
            try:
                res = self.orchestrator.run_gate_1_ideation()
                if res.get("telegram_dispatch", {}).get("status") != "sent":
                    pitches = res.get("pitches", [])
                    summary = "\n".join(
                        f"{i + 1}. *{p.get('topic', '')}* ({p.get('critic_score', '-')}/30)\n   _{p.get('paradox_angle', '')}_"
                        for i, p in enumerate(pitches[:5])
                    )
                    self.send_message(sender_id, f"💡 *نتائج البوابة 1:*\n{summary}\n\nأرسل `/gate2 <الموضوع>` للانتقال للبحث والسكريبت.")
            except Exception as exc:
                logger.error("Gate 1 execution failed: %s", exc)
                self.send_message(sender_id, f"⚠️ تعذر إكمال البوابة 1: {exc}")
            return

        if lower_text.startswith(("/gate2", "/gate3", "/gate4")):
            import json as _json
            parts = clean_text.split(maxsplit=1)
            arg_topic = parts[1].strip() if len(parts) > 1 else ""
            if not arg_topic:
                g2_path = Path(".specify/gate2_approved_script.json")
                g1_path = Path(".specify/gate1_ideation_pitches.json")
                if g2_path.exists():
                    try:
                        arg_topic = str(_json.loads(g2_path.read_text(encoding="utf-8")).get("title", "")).replace("كواليس ", "").split("|")[0].strip()
                    except Exception:
                        pass
                if not arg_topic and g1_path.exists():
                    try:
                        p_list = _json.loads(g1_path.read_text(encoding="utf-8")).get("pitches", [])
                        if p_list:
                            arg_topic = str(p_list[0].get("topic", "")).strip()
                    except Exception:
                        pass
            selected_topic = arg_topic or "SLACK"

            try:
                if lower_text.startswith("/gate2"):
                    self.send_message(sender_id, f"⏳ جاري تشغيل البوابة 2 لملف *{selected_topic}* (بحث SEC + سكريبت + تدقيق الجارديان)...")
                    res = self.orchestrator.run_gate_2_research_and_script(selected_topic)
                    if res.get("telegram_dispatch", {}).get("status") != "sent":
                        self.send_message(sender_id, f"📜 اكتملت البوابة 2 لملف *{selected_topic}* (السببية: {res.get('script', {}).get('causality_score', '-')}). أرسل `/gate3 {selected_topic}`.")
                elif lower_text.startswith("/gate3"):
                    self.send_message(sender_id, f"⏳ جاري تشغيل البوابة 3 لملف *{selected_topic}* (ثمنيل A/B + كاروسيل + موشن ProRes 4444)...")
                    res = self.orchestrator.run_gate_3_creative_suite(selected_topic)
                    if res.get("telegram_dispatch", {}).get("status") != "sent":
                        self.send_message(sender_id, f"🎨 اكتملت البوابة 3 لملف *{selected_topic}*. أرسل `اعتمد` أو `عدل الثمنيل <ملاحظتك>` أو `/gate4 {selected_topic}`.")
                elif lower_text.startswith("/gate4"):
                    self.send_message(sender_id, f"⏳ جاري تشغيل البوابة 4 لملف *{selected_topic}* (خطة المونتاج + تقويم CMO + الرعايات)...")
                    res = self.orchestrator.run_gate_4_post_and_launch(selected_topic)
                    if res.get("telegram_dispatch", {}).get("status") != "sent":
                        self.send_message(sender_id, f"🚀 اكتملت البوابة 4 لملف *{selected_topic}*. أرسل `اعتمد بوابة 4` للإطلاق النهائي.")
            except Exception as exc:
                logger.error("Gate command (%s) failed: %s", clean_text, exc)
                self.send_message(sender_id, f"⚠️ تعذر تنفيذ البوابة لملف {selected_topic}: {exc}")
            return

        # 3c. Route thumbnail amendment natural-language directives ('عدل الثمنيل', ...)
        if any(phrase in lower_text for phrase in ("عدل الثمنيل", "غير الثمنيل", "تعديل الثمنيل", "modify thumbnail")):
            try:
                from agents.designer_agent import DesignerAgent
                designer = DesignerAgent(api_handler=self.api_handler, dida_agent=self.dida)
                amend_res = designer.handle_dida_amendment(clean_text)
                self.send_message(
                    sender_id,
                    f"🎨 *تم تسجيل تعديل الثمنيل بنجاح:*\n{amend_res.get('summary_ar', '')}\n• التعديلات المطبقة: `{amend_res.get('diffs_applied', {})}`",
                )
            except Exception as exc:
                logger.error("Thumbnail amendment failed: %s", exc)
                self.send_message(sender_id, f"⚠️ تعذر تطبيق تعديل الثمنيل: {exc}")
            return

        # 4. Route ALL natural-language messages through DidaAgent & live Gemini
        cmd = self.dida.parse_natural_language_command(clean_text)
        if cmd.action in {"APPROVE_GATE", "REJECT_GATE", "TRIGGER_PIPELINE"}:
            _, msg = self.dida.execute_routing_command(cmd)
            if cmd.action == "APPROVE_GATE":
                gate_num = int(cmd.payload_parameters.get("gate_number", 1))
                next_hint = {
                    1: "أرسل `/gate2 <الموضوع>` للانتقال للبحث والسكريبت.",
                    2: "أرسل `/gate3 <الموضوع>` لتوليد الباقة البصرية والثمنيل.",
                    3: "أرسل `/gate4 <الموضوع>` لتجهيز خطة المونتاج والإطلاق.",
                    4: "أرسل `اعتمد بوابة 5` للنشر النهائي.",
                }.get(gate_num, "اكتملت البوابات الإنتاجية بنجاح.")
                msg = f"{msg}\n➡️ *الخطوة التالية:* {next_hint}"
            self.send_message(sender_id, msg)
            return

        ai_reply = self.generate_dida_ai_response(f"{clean_text}\n[Routed Agent: {cmd.target_agent} | Intent: {cmd.action}]")
        self.send_message(sender_id, ai_reply)

    def start_polling(self) -> None:
        """Run continuous long-polling loop."""
        logger.info("🚀 Dida Telegram Daemon started. Listening for Yahya on chat %s (offset: %d)...", self.authorized_chat_id, self.last_update_id)
        while True:
            try:
                url = f"{self.base_url}/getUpdates?offset={self.last_update_id + 1}&timeout=20"
                resp = requests.get(url, timeout=30)
                if resp.status_code == 200:
                    data = resp.json()
                    for update in data.get("result", []):
                        up_id = update["update_id"]
                        self.last_update_id = up_id
                        self._save_last_offset(up_id)
                        msg = update.get("message")
                        if msg:
                            self.process_message(msg)
                elif resp.status_code == 409:
                    logger.warning("Telegram conflict (another instance running?), waiting 5s...")
                    time.sleep(5)
                else:
                    logger.warning("Telegram API error status: %s", resp.status_code)
                    time.sleep(3)
            except Exception as e:
                logger.error("Polling exception: %s", e)
                time.sleep(3)


def main():
    daemon = DidaTelegramDaemon()
    daemon.start_polling()


if __name__ == "__main__":
    main()
