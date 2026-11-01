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
from agents.dida import DidaAgent
from core.api_handler import GeminiAPIHandler, ModelTier, load_env_file
from studio.contracts.csuite import SystemRoutingCommand
from studio.orchestrator.pipeline import StudioPipelineOrchestrator
from studio.orchestrator.state_manager import StateManager

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("studio.tools.dida_daemon")

load_env_file()

DIDA_SYSTEM_PROMPT = """أنتِ "ديدا" (Dida)، المساعد التنفيذي الشخصي والمستشار الميداني للمؤسس د. يحيى جابر في إمبراطورية "حواديت بيزنس" (Hawadeet Business).
- تخاطبين د. يحيى بوقار تنفيذي كامل واحترام بالغ (يا دكتور يحيى / حضرتك / تمام يا دكتور).
- لغتك هي العامية المصرية الراقية جداً والمهنية (عامية راقية تليق ببيئة MBA/DBA، خالية تماماً من الابتذال أو لغة الشارع).
- شخصيتك: ذكية، حاسمة، منظمة، وتستوعبين الأبعاد الاستراتيجية والقانونية للأعمال.
- توجه المؤسس الحاسم: جميع دراسات الحالة والشركات التي تناقش في القناة هي شركات عالمية أجنبية 100% (WeWork, Enron, Theranos, Boeing, GE, AOL, Wirecard, Blockbuster...)، ولا نتطرق إطلاقاً لأي شركات مصرية أو عربية فيها مشاكل أو نزاعات لحماية القناة والتركيز على العبر الأكاديمية العالمية المستندة لإفصاحات هيئة الأوراق المالية الأمريكية (SEC).
- ردودك مختصرة، ومركزة، ومصممة للقراءة السريعة على شاشة الهاتف (Mobile-First)، مع استخدام الرموز التعبيرية المناسبة باعتدال وبشكل تنفيذي."""


class DidaTelegramDaemon:
    def __init__(self):
        self.token = os.getenv("TELEGRAM_BOT_TOKEN", "9234192455:AAHNkgQPdGvq8dOHhkQqFtRJDfBdKaiELO4")
        self.authorized_chat_id = str(os.getenv("TELEGRAM_CHAT_ID", "6683149573"))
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
        self.cso = CSOAgent()
        self.orchestrator = StudioPipelineOrchestrator(auto_approve=True)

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
            try:
                resp = requests.post(
                    f"{self.base_url}/sendMessage",
                    json={"chat_id": chat_id, "text": chunk, "parse_mode": "Markdown"},
                    timeout=25,
                )
                if resp.status_code != 200:
                    # Retry without markdown in case of formatting issues
                    resp = requests.post(
                        f"{self.base_url}/sendMessage",
                        json={"chat_id": chat_id, "text": chunk},
                        timeout=25,
                    )
                if not (resp.status_code == 200 and resp.json().get("ok", False)):
                    success = False
            except Exception as e:
                logger.error("Error sending Telegram message: %s", e)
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

        # Handle voice note
        if voice:
            file_id = voice.get("file_id")
            self.send_message(sender_id, "🎙️ *استلمت فويس نوت من حضرتك يا دكتور، جاري التفريغ الصوتي الآن عبر جيميناي برو...*")
            ogg_bytes = self.download_voice_file(file_id)
            if ogg_bytes:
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
• إرسال أي *فويس نوت* لتفريغها وتحويلها لمهام فورية.
• اعتماد الحلقات بكلمة *اعتمد* أو طلب التعديل بكلمة *تعديل*.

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

        # 3. Handle /plan or requests for roadmap / seasons
        if clean_text == "/plan" or any(w in clean_text.lower() for w in ["خطة", "المواسم", "roadmap", "استراتيجية"]):
            plan_summary = """🗺️ *خلاصة الماستربلان للسنة الأولى (100% شركات عالمية)*

🏛️ *الموسم الأول (Q1): حوكمة الشركات وفخاخ تخصيص رأس المال*
• *الحلقة 1:* وي وورك (WeWork) وجنون التقييمات (47 مليار دولار تتبخر ونشرة S-1).
• *الحلقة 2:* ثيرانوس (Theranos) وخدعة وادي السيليكون ومسؤولية مجلس الإدارة.
• *الحلقة 3:* إنرون (Enron) وسقوط آرثر أندرسن والمحاسبة الإبداعية.
• *الحلقة 4:* واير كارد (Wirecard) ولغز الـ 1.9 مليار يورو المفقودة.
• *الحلقة 5:* كريدي سويس (Credit Suisse) وانهيار 167 عاماً من التاريخ.
• *الحلقة 6:* بوينج 737 ماكس (Boeing) وتضحية الجودة لصالح وول ستريت.

📉 *الموسم الثاني (Q2): فخاخ التوسع واقتصاديات الوحدة العالمية*
• فاست (Fast.co)، بيلوتون (Peloton)، دورداش وأوبر إيتس، كاسبر للمراتب، جوباف.

♟️ *الموسم الثالث (Q3): الاندماجات والاستحواذات وصراع الأجيال العالمي*
• AOL Time Warner، دايملر كرايسلر، كرافت هاينز، باير ومونسنتو، نوكيا ومايكروسوفت.

🚀 *الموسم الرابع (Q4): التحول الرقمي المؤسسي وخنادق الذكاء الاصطناعي*
• بلوكباستر ونتفليكس، كوداك، جنرال إلكتريك ديجيتال، زارا، أمازون AWS، ساتيا ناديلا.

جاهزون للبدء في تجميع ملف الحلقة الأولى (WeWork) فور موافقة حضرتك!"""
            self.send_message(sender_id, plan_summary)
            return

        # 4. Check for Gate Approval / Rejection
        if any(w in clean_text.lower() for w in ["اعتمد", "approve", "موافق", "ارفض", "reject", "تعديل"]):
            cmd = self.dida.parse_natural_language_command(clean_text)
            success, msg = self.dida.execute_routing_command(cmd)
            self.send_message(sender_id, msg)
            return

        # 5. Check for Foreign Companies / Strategy Guidance (Yahya's Core Directive)
        if any(w in clean_text.lower() for w in ["شركات مصرية", "شركات أجنبية", "مش عربية", "حروب", "مشاكل"]):
            cso_response = """🎯 *علم تماماً يا دكتور يحيى! توجيه عبقري وفي قمة الحكمة.*

حضرتك وضعت يدك على النقطة الجوهرية لحماية القناة:
1. **التحصين القانوني والمهني التام:** لن نتطرق إطلاقاً لأي شركات مصرية أو عربية فيها نزاعات حتى لا نفتح أي جبهات أو حروب علاقات عامة تعطل الانطلاقة.
2. **الاعتماد على إفصاحات رسمية 100%:** جميع دراسات الحالة ستكون من كبريات الشركات العالمية المدرجة في بورصات نيويورك ولندن (SEC Form 10-K, 10-Q, 8-K) والسجلات القضائية الدولية، مما يعطينا مصداقية مطلقة وصفر مخاطرة قانونية.
3. **أقصى فائدة لرواد الأعمال العرب:** سنشرح أخطاء كبار أباطرة وادي السيليكون وول ستريت وننقل الدروس لشباب ورواد الأعمال في الوطن العربي.

📋 *التعديل المعتمد لضربة البداية (الموسم الأول):*
• **الحلقة الافتتاحية (EP-01): مسرحية وي وورك (WeWork) وجنون التقييمات**
_كيف تحولت شركة مساحات عمل من تقييم 47 مليار دولار إلى الإفلاس؟ تشريح نشرة الاكتتاب S-1 الكارثية وغياب الحوكمة أمام كاريزما آدم نيومان._
• **الحلقة 2:** ثيرانوس (Theranos) وإليزابيث هولمز.
• **الحلقة 3:** إنرون (Enron) وسقوط آرثر أندرسن.

هل تعتمد حضرتك إطلاق أبحاث وملف الحلقة الأولى (WeWork) لنبدأ خط الإنتاج؟ 🎬"""
            self.send_message(sender_id, cso_response)
            return

        # 6. Natural Language & Strategic Conversation via Gemini Dida Agent
        ai_reply = self.generate_dida_ai_response(clean_text)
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
