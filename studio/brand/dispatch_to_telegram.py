"""Dispatch Hawadeet Business Brand Identity Suite & Proof Boards to CEO via Dida on Telegram."""

import os
import sys
from pathlib import Path

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from agents.dida import DidaAgent


def dispatch_brand_suite():
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "")
    
    print(f"[>] Initializing DidaAgent for CEO Dispatch (Chat ID: {chat_id})...")
    dida = DidaAgent(telegram_bot_token=bot_token, telegram_chat_id=chat_id)
    
    # 1. Dispatch Opening C-Suite Briefing Message
    briefing_text = (
        "👑 *موجز القيادة التنفيذية | حواديت بيزنس*\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "🏛️ *اعتماد الهوية البصرية الرسمية (Phase 0: Brand Identity Sprint)*\n\n"
        "يا دكتور يحيى، تم بنجاح هندسة الهوية البصرية الشاملة لقناة *حواديت بيزنس* "
        "وفق أعلى معايير البث الوثائقي (Bloomberg Originals & المخبر الاقتصادي).\n\n"
        "📌 *الحزمة المرفقة للاعتماد:*\n"
        "1️⃣ حزمة الشعارات الرسمية (Master Light, Dark Mode, Crest Plaque, Monogram Bug).\n"
        "2️⃣ لوحة المعاينة رقم 1: الصورة المصغرة لحلقة SLACK (النمط الأصلي 1: المذيف مع ستيوارت باترفيلد).\n"
        "3️⃣ لوحة المعاينة رقم 2: لوحة الموشن الرسومية للوضع الليلي (Forensic Boardroom Dark Mode).\n"
        "4️⃣ لوحة المعاينة رقم 3: لوحة الموشن الأرشيفية بنمط Financial Times (Parchment Docket Mode).\n\n"
        "🎯 *القرار المطلوب:* مراجعة التصاميم وإرسال 'اعتمد' للموافقة الفورية."
    )
    res_msg = dida.send_telegram_briefing(message_text=briefing_text)
    print(f"  [+] Sent Executive Briefing: {res_msg.get('status')}")
    
    # Assets to dispatch
    dispatches = [
        {
            "path": "assets/brand/variations/logo_crest_badge.png",
            "caption": (
                "🛡️ *1. Crest Badge Plaque (لوحة الشعار الزجاجية الرئاسية)*\n"
                "مخصصة لأعلى زاوية الفيديو والصور المصغرة الفاخرة، تجمع بين الخط الذهبي البارز "
                "وأرضية الزمرد الإمبراطوري (#0D3B2A) وكلمة BUSINESS العاجية."
            ),
        },
        {
            "path": "assets/brand/variations/logo_monogram_bug.png",
            "caption": (
                "💠 *2. Monogram Bug (المونوغرام المدمج)*\n"
                "أيقونة احترافية تجمع حرف 'ح' العربي مع سهم الصعود المالي الذهبي "
                "داخل قاعدة زمردية مستديرة الزوايا للعلامة المائية والأفاتار."
            ),
        },
        {
            "path": "assets/brand/variations/preview_board_1.jpg",
            "caption": (
                "🎬 *3. Board 1: ثمنيل حلقة SLACK (Archetype 1)*\n"
                "• د. يحيى (يمين الإطار بدقة 4K مع تنقية ومعالجة الوجه وإزالة المايكروفون وإضاءة حافة ذهبية).\n"
                "• ستيوارت باترفيلد مع بورصة نيويورك بتدرج الزمرد والبنفسجي.\n"
                "• خطاف الفضول العربي الحائم: 'حدوتة SLACK / كنز بالصدفة!' مع ظل عميق ثلاثي الأبعاد."
            ),
        },
        {
            "path": "assets/brand/variations/preview_board_2.jpg",
            "caption": (
                "📈 *4. Board 2: لوحة موشن جرافيك - الوضع الليلي (Dark Mode)*\n"
                "• منصة التحقيق المالي (Hawadeet Forensic Boardroom) على خلفية الإردواز البركاني (#091410).\n"
                "• منحنى الصعود المالي الذهبي حتى تقييم الاستحواذ التاريخي 27.7 مليار دولار.\n"
                "• ختم التدقيق السري الأحمر والمونوغرام في الزاوية."
            ),
        },
        {
            "path": "assets/brand/variations/preview_board_3.jpg",
            "caption": (
                "📜 *5. Board 3: لوحة موشن أرشيفية - نمط فايننشال تايمز (Parchment Mode)*\n"
                "• تصميم صحفي استقصائي أرشيفي على ورق الفايننشال تايمز العاجي (#F5F2EB).\n"
                "• جدول تسوية تقرير SEC 10-K مع تأثير قلم التظليل الذهبي على سنة الاستحواذ 2020.\n"
                "• ختم التدقيق الرسمي الأحمر 'VERIFIED // SEC 10-K AUDIT' وبطاقة الدرس الاستراتيجي."
            ),
        },
    ]
    
    for item in dispatches:
        p = item["path"]
        cap = item["caption"]
        print(f"  [>] Uploading to Telegram: {p}...")
        res = dida.send_telegram_photo(photo_path=p, caption=cap)
        print(f"  [+] Status: {res.get('status')}")
        
    print("\n--- All Assets Dispatched to Telegram Successfully ---")


if __name__ == "__main__":
    dispatch_brand_suite()
