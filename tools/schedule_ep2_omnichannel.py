"""Idempotent Omnichannel Scheduler for Episode 2 (Nokia 2007-2013) + Issue 02 Teaser + 3 Extracted Shorts.

Locked Week 2 Release Calendar (6:00 PM Cairo Time, UTC+2 -> 16:00:00Z UTC):
  1. Thu Nov 26, 2026 18:00 Cairo (16:00Z): Issue No. 02 Magazine Cover Pre-Launch Teaser (FB/IG/LI)
  2. Fri Nov 27, 2026 18:00 Cairo (16:00Z): Episode 2 Master (YouTube 16:9) + FB/IG Launch + LI 7-Slide PDF Carousel
  3. Sat Nov 28, 2026 18:00 Cairo (16:00Z): Extracted Short #1 (short_1.mp4 — 64.9s)
  4. Mon Nov 30, 2026 18:00 Cairo (16:00Z): Extracted Short #2 (short_2.mp4 — 83.4s)
  5. Wed Dec  2, 2026 18:00 Cairo (16:00Z): Extracted Short #3 (short_3.mp4 — 130.2s)

(Sun Nov 29 & Tue Dec 1 standalone 3-min Weekly Shorts will be appended once Dr. Yahya films them.)
"""

from __future__ import annotations

import datetime
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from core.api_credentials_manager import APICredentialsManager
from core.social_publishers import MetaGraphPublisher
from core.youtube_client import YouTubeClient

EP2_DIR = ROOT_DIR / "media" / "season0_launch" / "ep2_nokia"
SHORTS_DIR = EP2_DIR / "shorts"
STATE_PATH = EP2_DIR / "ep2_schedule_state.json"
BROWSER_MANIFEST_PATH = EP2_DIR / "browser_schedule_manifest.json"
LEAD_THUMB_PATH = EP2_DIR / "v2" / "concept_1_forensic_banner.jpg"
TEASER_CARD_PATH = EP2_DIR / "issue_02_magazine_teaser_card.png"
CAROUSEL_PDF_PATH = EP2_DIR / "linkedin_carousel" / "linkedin_carousel_deck.pdf"
EP2_MASTER_VIDEO = Path(
    r"C:\Users\YahyaGaberTAQAHoldin\OneDrive - TAQA Arabia\AG Projects\Channel Videos\Ready For Upload\Ep2 - Ready for Upload-2.mp4"
)
LINKEDIN_COMPANY_URL = "https://www.linkedin.com/company/145458840"


def _utc_6pm_cairo(year: int, month: int, day: int) -> datetime.datetime:
    return datetime.datetime(year, month, day, 16, 0, 0, tzinfo=datetime.timezone.utc)


def _load_state() -> Dict[str, Any]:
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {
        "episode": "ep2_nokia",
        "timezone": "Africa/Cairo (UTC+2)",
        "default_posting_time_cairo": "18:00",
        "youtube": {},
        "youtube_pinned_comment": None,
        "facebook": {},
        "browser_scheduled": {"instagram": {}, "tiktok": {}, "linkedin_page": {}},
    }


def _save_state(state: Dict[str, Any]) -> None:
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _verify_youtube_brand_channel(svc: Any, expected_handle: str = "@7awadeetbusiness") -> Dict[str, str]:
    resp = svc.channels().list(part="id,snippet,status", mine=True).execute()
    items = resp.get("items") or []
    if not items:
        raise RuntimeError("Authenticated YouTube OAuth token has 0 accessible channels.")
    ch = items[0]
    snip = ch.get("snippet") or {}
    handle = str(snip.get("customUrl") or "").strip()
    title = str(snip.get("title") or "").strip()
    cid = str(ch.get("id") or "").strip()
    if handle.lower() != expected_handle.lower():
        raise RuntimeError(f"WRONG YOUTUBE CHANNEL CONNECTED: {title!r} ({handle!r}, id={cid}). Expected {expected_handle!r}.")
    print(f"[YT GUARD OK] Verified Brand Account: {title} ({handle}, id={cid})", flush=True)
    return {"channel_id": cid, "title": title, "customUrl": handle}


def build_ep2_plan() -> Dict[str, Any]:
    ep2_tags = [
        "حواديت بيزنس", "Business حواديت", "يحيى جابر", "نوكيا", "سقوط نوكيا", "Nokia",
        "Stephen Elop", "Burning Platform Memo", "Osborne Effect", "تأثير أوسبورن",
        "نوكيا ومايكروسوفت", "قصة نجاح وسقوط نوكيا", "ستيف جوبز وآيفون 2007", "Symbian vs iOS",
        "إدارة استراتيجية", "دراسة حالة هارفارد", "Harvard Business Case", "Success Trap",
        "Cognitive Trap", "فخ النجاح", "The Innovator's Dilemma", "بيزنس واقتصاد",
        "التحليل الاستراتيجي للشركات", "وثائقي بيزنس", "ريادة الأعمال",
    ]

    ep2_yt_desc = (
        "في 3 سبتمبر 2013، العالم صحي على خبر صدم كوكب الأرض: بيع قطاع الموبايلات في شركة نوكيا، صاحبة الـ 40% من سوق المحمول العالمي، لشركة مايكروسوفت بمبلغ 7.2 مليار دولار فقط.. في نفس الوقت اللي تطبيق زي \"واتساب\" بـ 60 موظف اتباع لـ فيسبوك بـ 19 مليار دولار!\n\n"
        "كيف تحولت الشركة التي كانت تملك نصف هواتف العالم وتصرف 5 أضعاف منافسيها على البحث والتطوير إلى \"خردة\" تباع بتلت تمن أبليكيشن؟ هل كان السبب تفوق الآيفون والتكنولوجيا؟ أم أن هناك كواليس إدارية مظلمة، وفخاخاً إدراكية، وتقارير متجمّلة من الخوف أدت لأكبر انهيار في تاريخ الشركات العالمية؟\n\n"
        "في هذه الحلقة من «Business حواديت»، يفكك يحيى جابر التشريح الجنائي والإداري لسقوط إمبراطورية نوكيا، ويكشف التحليل الحقيقي لفخ النجاح (The Success Trap)، الفخ الإدراكي (Cognitive Trap)، وظاهرة «تأثير أوسبورن» (Osborne Effect).\n\n"
        "الأقسام الزمانية الدقيقة:\n"
        "00:00 - بيع نوكيا وسقوط العملاق: الصدمة التي هزت العالم\n"
        "01:06 - تاريخ نوكيا: من الأخشاب والجزم الكاوتش إلى أزمة الاتحاد السوفيتي\n"
        "02:15 - خطوة \"يورما أوليلا\" والرهان على شبكات الـ GSM\n"
        "03:00 - الانطلاقة الكبرى وسيطرة 1998 على سوق الاتصالات\n"
        "03:32 - أسباب الصعود الـ 3 حسب دراسة جامعة هارفارد\n"
        "04:06 - التكامل الرأسي وهيمنة نظام سيمبيان (Symbian) على 65% من العالم\n"
        "05:07 - نقطة التحول: يناير 2007 وزلزال الآيفون وشاشة التاتش\n"
        "06:00 - الفخ الإدراكي (Cognitive Trap): خطأ مهندسي نوكيا في تقييم الآيفون\n"
        "07:00 - تغير سلوك المستهلك وتجاهل خطر الأندرويد\n"
        "07:45 - دخول ستيفن إيلوب (Stephen Elop) ورئاسة الشركة\n"
        "08:15 - مذكرة \"المنصة التي تحترق\" (Burning Platform Memo)\n"
        "09:00 - تأثير أوسبورن (Osborne Effect): القرار الكارثي الذي دمر مبيعات الشركة\n"
        "09:35 - التداعي المالي: بيع المقر الرئيسي وانهيار السهم 14%\n"
        "10:13 - 3 سبتمبر 2013: الاستحواذ الإجباري ونهاية الحقبة\n"
        "10:35 - التحليل الاستراتيجي: فخ النجاح (Success Trap) والإنكار\n"
        "12:00 - كواليس التقرير الداخلي المضلل وخوف الموظفين على مناصبهم\n"
        "12:25 - الدروس المستفادة لكل مدير ورائد أعمال: كيف تحمي شركتك من التغيير؟\n\n"
        "🔗 تابع Business حواديت على باقي المنصات:\n"
        f"• LinkedIn: {LINKEDIN_COMPANY_URL}\n"
        "• Instagram & TikTok: @7awadeetbusiness\n"
        "• YouTube: https://youtube.com/@7awadeetbusiness"
    )

    pinned_comment_ar = (
        "لو إنت مكان «ستيفن إيلوب» في فبراير ٢٠١١ ونوكيا بتخسر حصتها قدام الآيفون والأندرويد: "
        "كنت هتتبنى نظام Android زي سامسونج، ولا تراهن على Windows Phone «بطريقة نوكيا»؟ "
        "ومين الشركة النهاردة اللي شايفها بتكرر نفس غلطة نوكيا؟ شاركنا رأيك 👇"
    )

    fb_teaser_ar = (
        "هلسنكي، فنلندا — يناير ٢٠٠٧.\n"
        "جوا معمل سري لشركة كانت حرفياً بتملك ٤٠٪ من موبايلات كوكب الأرض، وبتصرف ٥ أضعاف منافسيها على البحث والتطوير.. قعد مهندسين «نوكيا» يفككوا أول آيفون نزل السوق مسمار مسمار.\n\n"
        "وبعد ساعات من الفحص، طلع التقرير الرسمي للإدارة العليا بـ ٣ جمل مليانة ثقة: «الجهاز ده غالي، بيتكسر بسهولة، وهاردويره ضعيف.. مش هينافسنا أصلاً!».\n\n"
        "بعد ٦ سنين بس — يوم ٣ سبتمبر ٢٠١٣ — نفس الإمبراطورية اللي لا تُقهر، بمصانعها وبراءات اختراعها و١٠٠ ألف موظف، اتباعت لمايكروسوفت بـ ٧.٢ مليار دولار بس.. في نفس الفترة اللي تطبيق شات صغير اسمه «واتساب» بـ ٦٠ موظف اتباع بـ ١٩ مليار دولار!\n\n"
        "إيه اللي حصل جوا مجلس إدارة نوكيا بين ٢٠٠٧ و٢٠١٣؟ وإزاي «إيميل واحد» كتب شهادة وفاة إمبراطورية عمرها ١٥٠ سنة؟\n"
        "⏳ بكره الجمعة ٢٧ نوفمبر الساعة ٦ مساءً — الحلقة التانية من Business حواديت على يوتيوب.\n"
        "🔗 اشترك في القناة وفعل الجرس: https://youtube.com/@7awadeetbusiness\n\n"
        "— Business حواديت — يحيى جابر\n"
        "#حواديت_بيزنس #نوكيا #إدارة_الأعمال #استراتيجية #ريادة_الأعمال"
    )

    ig_teaser_ar = (
        "هلسنكي، فنلندا — يناير ٢٠٠٧.\n"
        "جوا معمل سري لشركة كانت بتملك ٤٠٪ من موبايلات كوكب الأرض، قعد مهندسين «نوكيا» يفككوا أول آيفون مسمار مسمار.. وضحكوا عليه!\n\n"
        "بعد ٦ سنين بس، الإمبراطورية اللي كانت «لا تُقهر» اتباعت بـ ٧.٢ مليار دولار — يعني بتلت تمن تطبيق «واتساب» اللي مكنش فيه غير ٦٠ موظف!\n\n"
        "السر الحقيقي كان في ٣ كوارث إدارية جوا غرفة الاجتماعات: «فخ النجاح»، وتقارير متجمّلة من الخوف، و«مذكرة المنصة المحترقة» اللي قتلت المبيعات في ليلة واحدة!\n\n"
        "⏳ بكره الجمعة ٢٧ نوفمبر الساعة ٦ مساءً — الحلقة التانية من Business حواديت على يوتيوب.\n"
        "🔗 لينك القناة في البايو 👇\n\n"
        "— Business حواديت — يحيى جابر\n"
        "#حواديت_بيزنس #نوكيا #إدارة_الأعمال #استراتيجية #ريادة_الأعمال"
    )

    fb_main_template = (
        "ليه شركة كانت بتملك ٤٠٪ من موبايلات العالم وبتصرف ٥ أضعاف منافسيها على الـ R&D، اتباعت بتلت تمن «واتساب»؟!\n\n"
        "في ٣ سبتمبر ٢٠١٣، نوكيا اتباعت لمايكروسوفت بـ ٧.٢ مليار دولار بس — في حين إن تطبيق شات بـ ٦٠ موظف (واتساب) اتباع بـ ١٩ مليار دولار!\n"
        "الحلقة التانية من «Business حواديت» بتفكك الكواليس الجنائية لسقوط نوكيا: الفخ الإدراكي (Cognitive Trap)، تجميل التقارير من الخوف، و«تأثير أوسبورن» اللي مسح ٧٥٪ من قيمة الشركة!\n\n"
        "▶ شاهد الحلقة التانية كاملة على يوتيوب الآن:\n{EP2_URL}\n\n"
        "قولنا في التعليقات: مين الشركة النهاردة اللي شايفها بتكرر نفس غلطة نوكيا؟ 👇\n\n"
        "— Business حواديت — يحيى جابر\n"
        "#حواديت_بيزنس #نوكيا #إدارة_الأعمال #ريادة_الأعمال"
    )

    ig_main_caption = (
        "ليه شركة كانت بتملك ٤٠٪ من موبايلات العالم وبتصرف ٥ أضعاف منافسيها على الـ R&D، اتباعت بتلت تمن «واتساب»؟!\n\n"
        "الحلقة التانية من «Business حواديت» نزلت دلوقتي على يوتيوب — تشريح جنائي لسقوط نوكيا: فخ النجاح، تقارير متجمّلة من الخوف، و«مذكرة المنصة المحترقة» اللي مسحت ٧٥٪ من قيمة الشركة.\n\n"
        "🔗 لينك الحلقة الكاملة على يوتيوب في البايو 👇\n\n"
        "— Business حواديت — يحيى جابر\n"
        "#حواديت_بيزنس #نوكيا #إدارة_الأعمال #ريادة_الأعمال"
    )

    li_main_en_template = (
        "In September 2013, the business world witnessed one of the most sobering corporate liquidations in history.\n\n"
        "Nokia—holding over 40% global mobile market share and spending 5x more on R&D than its Western peers—sold its mobile phone division to Microsoft for $7.2B.\n"
        "Shortly after, WhatsApp—with fewer than 60 engineers—was acquired by Facebook for $19B.\n\n"
        "When CEO Stephen Elop said 'We didn't do anything wrong, but somehow we lost', he voiced the ultimate executive delusion. Here is the forensic strategic teardown:\n"
        "1) The Cognitive Trap (2007): Engineers tore down the iPhone and mocked its drop-test durability while missing the shift from hardware to developer ecosystems.\n"
        "2) Fear-Filtered Reporting: Middle management sugarcoated Symbian's software debt to protect budgets and careers.\n"
        "3) The Osborne Effect (2011): The 'Burning Platform' memo declared Symbian dead before Windows Phone was ready to ship—freezing sales overnight.\n\n"
        "Swipe through the 7-slide Executive Strategy Playbook below.\n\n"
        "▶ Watch Episode 02 (Arabic Forensic Documentary) on YouTube:\n{EP2_URL}\n\n"
        "#StrategicManagement #InnovatorsDilemma #CorporateGovernance #ExecutiveLeadership #HawadeetBusiness"
    )

    li_teaser_en = (
        "Helsinki, January 2007.\n\n"
        "Inside the R&D lab of a company holding 40% global market share and outspending US peers 5-to-1 on R&D, Nokia engineers tore down the first iPhone—and laughed at its drop-test durability.\n\n"
        "Six years later, Nokia's entire mobile empire was liquidated for $7.2B—roughly one-third of WhatsApp's $19B price tag.\n\n"
        "Tomorrow (Friday, Nov 27 at 6:00 PM Cairo), Episode 02 of Business حواديت dissects the real boardroom causes: The Success Trap, Fear-Filtered Reporting, and the Osborne Effect.\n\n"
        "Subscribe on YouTube: https://youtube.com/@7awadeetbusiness\n"
        "#CorporateStrategy #Nokia #InnovatorsDilemma #HawadeetBusiness"
    )

    items: List[Dict[str, Any]] = [
        {
            "key": "ep2_teaser",
            "label": "Issue No. 02 Pre-Launch Teaser — Nokia",
            "day_cairo": "Thu Nov 26, 2026 @ 6:00 PM",
            "dt_utc": _utc_6pm_cairo(2026, 11, 26),
            "has_youtube": False,
            "fb_mode": "photo_post",
            "fb_image": TEASER_CARD_PATH,
            "fb_caption_template": fb_teaser_ar,
            "ig_mode": "image_post",
            "ig_media": TEASER_CARD_PATH,
            "ig_caption_template": ig_teaser_ar,
            "li_mode": "image_post",
            "li_media": TEASER_CARD_PATH,
            "li_caption_template": li_teaser_en,
        },
        {
            "key": "ep2_main",
            "label": "Episode 2 — Nokia (2007-2013)",
            "day_cairo": "Fri Nov 27, 2026 @ 6:00 PM",
            "dt_utc": _utc_6pm_cairo(2026, 11, 27),
            "has_youtube": True,
            "is_short": False,
            "video_path": EP2_MASTER_VIDEO,
            "thumbnail_path": LEAD_THUMB_PATH,
            "yt_title": 'ليه أكبر إمبراطورية موبايلات اتباعت بتلت تمن "واتساب"؟.. القصة الحقيقية لسقوط نوكيا | حواديت بيزنس',
            "yt_desc": ep2_yt_desc,
            "yt_tags": ep2_tags,
            "fb_mode": "photo_post",
            "fb_image": LEAD_THUMB_PATH,
            "fb_caption_template": fb_main_template,
            "ig_mode": "image_post",
            "ig_media": LEAD_THUMB_PATH,
            "ig_caption_template": ig_main_caption,
            "li_mode": "pdf_carousel",
            "li_media": CAROUSEL_PDF_PATH,
            "li_title": "7-Slide Strategic Management Playbook: Nokia (The Innovator's Dilemma)",
            "li_caption_template": li_main_en_template,
        },
        {
            "key": "short_1_ext",
            "label": "EP2 Extracted Short #1 — نوكيا اتباعت خردة!",
            "day_cairo": "Sat Nov 28, 2026 @ 6:00 PM",
            "dt_utc": _utc_6pm_cairo(2026, 11, 28),
            "has_youtube": True,
            "is_short": True,
            "video_path": SHORTS_DIR / "short_1.mp4",
            "yt_title": "نوكيا اتباعت خردة بتلت تمن واتساب! أكبر كذبة في تاريخ الإدارة #Shorts",
            "yt_desc_template": (
                "ليه شركة كانت بتملك نص تليفونات الأرض تتباع بتلت سعر أبليكيشن زي واتساب؟ الصدمة في Business حواديت! 📱💥\n\n"
                "▶ شاهد الحلقة التانية كاملة (سقوط نوكيا):\n{EP2_URL}\n\n"
                "#Shorts #حواديت_بيزنس #نوكيا #إدارة_الأعمال"
            ),
            "yt_tags": ep2_tags[:18] + ["Shorts", "YouTube Shorts"],
            "fb_mode": "reel_or_video",
            "fb_title": "نوكيا اتباعت خردة بتلت تمن واتساب!",
            "fb_caption_template": (
                "ليه شركة كانت بتملك نص تليفونات الأرض تتباع بتلت سعر أبليكيشن زي واتساب؟ 📱💥\n\n"
                "▶ شاهد الحلقة التانية كاملة على يوتيوب:\n{EP2_URL}\n\n"
                "#حواديت_بيزنس #نوكيا #ريادة_أعمال #إدارة_الأعمال"
            ),
            "ig_mode": "reel",
            "ig_media": SHORTS_DIR / "short_1.mp4",
            "ig_caption_template": (
                "نوكيا اتباعت خردة بتلت تمن واتساب! | احفظ الريل ده لمناقشة التيم بتاعك.\n"
                "ليه شركة كانت بتملك ٤٠٪ من العالم اتباعت بـ ٧.٢ مليار بس؟ #حواديت_بيزنس #نوكيا #استراتيجية\n\n"
                "▶ الحلقة الكاملة على يوتيوب (الرابط في البايو)"
            ),
            "tt_media": SHORTS_DIR / "short_1.mp4",
            "tt_caption_template": "نوكيا اتباعت خردة بتلت تمن واتساب 🤯 إزاي ده حصل؟ #بيزنس #نوكيا #حواديت_بيزنس #ريادة_اعمال #fyp",
            "li_mode": "video",
            "li_media": SHORTS_DIR / "short_1.mp4",
            "li_caption_template": (
                "Executive Lesson #1 (Nokia): How a 40% global market leader was liquidated for $7.2B—one-third of WhatsApp's valuation.\n\n"
                "▶ Full Episode on YouTube: {EP2_URL}\n#CorporateStrategy #Nokia #InnovatorsDilemma #HawadeetBusiness"
            ),
        },
        {
            "key": "short_2_ext",
            "label": "EP2 Extracted Short #2 — غلطة الآيفون القاتلة!",
            "day_cairo": "Mon Nov 30, 2026 @ 6:00 PM",
            "dt_utc": _utc_6pm_cairo(2026, 11, 30),
            "has_youtube": True,
            "is_short": True,
            "video_path": SHORTS_DIR / "short_2.mp4",
            "yt_title": "لما مهندسين نوكيا فككوا الآيفون في 2007 وضحكوا! الفخ الإدراكي القاتل #Shorts",
            "yt_desc_template": (
                "في 2007 مهندسين نوكيا فككوا أول آيفون وضحكوا عليه! شوف الفخ الإدراكي (Cognitive Trap) اللي دمر إمبراطوريتهم ⚠️\n\n"
                "▶ شاهد الحلقة التانية كاملة (سقوط نوكيا):\n{EP2_URL}\n\n"
                "#Shorts #حواديت_بيزنس #نوكيا #آيفون #استراتيجية"
            ),
            "yt_tags": ep2_tags[:18] + ["Shorts", "iPhone 2007"],
            "fb_mode": "reel_or_video",
            "fb_title": "لما مهندسين نوكيا فككوا الآيفون وضحكوا!",
            "fb_caption_template": (
                "في 2007 مهندسين نوكيا فككوا أول آيفون وضحكوا عليه! شوف الفخ الإدراكي اللي دمر إمبراطوريتهم ⚠️\n\n"
                "▶ شاهد الحلقة التانية كاملة على يوتيوب:\n{EP2_URL}\n\n"
                "#حواديت_بيزنس #نوكيا #إدارة_الأعمال #استراتيجية"
            ),
            "ig_mode": "reel",
            "ig_media": SHORTS_DIR / "short_2.mp4",
            "ig_caption_template": (
                "غلطة الآيفون القاتلة! | احفظ الريل ده لمناقشة التيم بتاعك.\n"
                "في ٢٠٠٧ مهندسين نوكيا فككوا الآيفون وضحكوا عليه.. ووقعوا في الفخ الإدراكي (Cognitive Trap). #حواديت_بيزنس #نوكيا #استراتيجية\n\n"
                "▶ الحلقة الكاملة على يوتيوب (الرابط في البايو)"
            ),
            "tt_media": SHORTS_DIR / "short_2.mp4",
            "tt_caption_template": "لما مهندسين نوكيا فككوا أول آيفون في ٢٠٠٧ وضحكوا عليه 🤯 شوف الكارثة! #بيزنس #نوكيا #حواديت_بيزنس #fyp",
            "li_mode": "video",
            "li_media": SHORTS_DIR / "short_2.mp4",
            "li_caption_template": (
                "Executive Lesson #2 (Nokia): The 2007 Cognitive Trap — why optimizing legacy hardware metrics blinded Nokia to the software ecosystem shift.\n\n"
                "▶ Full Episode on YouTube: {EP2_URL}\n#CorporateStrategy #Nokia #CognitiveTrap #HawadeetBusiness"
            ),
        },
        {
            "key": "short_3_ext",
            "label": "EP2 Extracted Short #3 — كارثة تأثير أوسبورن!",
            "day_cairo": "Wed Dec 2, 2026 @ 6:00 PM",
            "dt_utc": _utc_6pm_cairo(2026, 12, 2),
            "has_youtube": True,
            "is_short": True,
            "video_path": SHORTS_DIR / "short_3.mp4",
            "yt_title": "إيميل واحد دمر مبيعات نوكيا! كارثة مذكرة المنصة المحترقة وتأثير أوسبورن #Shorts",
            "yt_desc_template": (
                "إزاي إيميل واحد ورسالة إدارية من المدير التنفيذي تسببت في قتل مبيعات نوكيا تماماً (Osborne Effect)؟ 📉\n\n"
                "▶ شاهد الحلقة التانية كاملة (سقوط نوكيا):\n{EP2_URL}\n\n"
                "#Shorts #حواديت_بيزنس #نوكيا #تأثير_أوسبورن #إدارة_الأعمال"
            ),
            "yt_tags": ep2_tags[:18] + ["Shorts", "Osborne Effect"],
            "fb_mode": "video",  # 130.2s (>90s FB Reel cap) -> native scheduled FB video
            "fb_title": "كارثة مذكرة المنصة المحترقة وتأثير أوسبورن في نوكيا!",
            "fb_caption_template": (
                "إزاي إيميل واحد من المدير التنفيذي قتل مبيعات نوكيا تماماً وخلاها «رقصت على السلالم»؟ (Osborne Effect) 📉\n\n"
                "▶ شاهد الحلقة التانية كاملة على يوتيوب:\n{EP2_URL}\n\n"
                "#حواديت_بيزنس #نوكيا #إدارة_الأعمال #استراتيجية"
            ),
            "ig_mode": "reel",
            "ig_media": SHORTS_DIR / "short_3.mp4",
            "ig_caption_template": (
                "كارثة تأثير أوسبورن (Osborne Effect) | احفظ الريل ده لمناقشة التيم بتاعك.\n"
                "إزاي إيميل واحد من مدير نوكيا قتل مبيعات الشركة قبل ما المنتج البديل يجهز؟ #حواديت_بيزنس #نوكيا #إدارة_الأعمال\n\n"
                "▶ الحلقة الكاملة على يوتيوب (الرابط في البايو)"
            ),
            "tt_media": SHORTS_DIR / "short_3.mp4",
            "tt_caption_template": "إزاي إيميل واحد من المدير التنفيذي قتل مبيعات نوكيا؟ 📉 كارثة تأثير أوسبورن! #بيزنس #نوكيا #حواديت_بيزنس #fyp",
            "li_mode": "video",
            "li_media": SHORTS_DIR / "short_3.mp4",
            "li_caption_template": (
                "Executive Lesson #3 (Nokia): The Osborne Effect in action — how the 'Burning Platform' memo froze Symbian sales before Windows Phone was ready.\n\n"
                "▶ Full Episode on YouTube: {EP2_URL}\n#CorporateStrategy #OsborneEffect #Nokia #HawadeetBusiness"
            ),
        },
    ]

    for it in items:
        if it.get("has_youtube"):
            assert len(it["yt_title"]) <= 100, f"Title > 100 chars: {it['key']} ({len(it['yt_title'])})"

    return {"items": items, "pinned_comment_ar": pinned_comment_ar}


def write_browser_manifest(plan: Dict[str, Any], ep2_url: str) -> Path:
    manifest: Dict[str, Any] = {
        "episode": "ep2_nokia",
        "ep2_youtube_url": ep2_url,
        "default_posting_time_cairo": "18:00",
        "pinned_comment_ar": plan["pinned_comment_ar"],
        "instagram_schedule": [],
        "tiktok_schedule": [],
        "linkedin_page_145458840_schedule": [],
    }
    for it in plan["items"]:
        date_str = it["dt_utc"].strftime("%Y-%m-%d")
        manifest["instagram_schedule"].append({
            "key": it["key"],
            "day_cairo": it["day_cairo"],
            "date_yyyy_mm_dd": date_str,
            "time_cairo": "18:00",
            "mode": it["ig_mode"],
            "media_path": str(it["ig_media"]),
            "caption": it["ig_caption_template"].replace("{EP2_URL}", ep2_url),
        })
        if "tt_media" in it:
            manifest["tiktok_schedule"].append({
                "key": it["key"],
                "day_cairo": it["day_cairo"],
                "date_yyyy_mm_dd": date_str,
                "time_cairo": "18:00",
                "video_path": str(it["tt_media"]),
                "caption": it["tt_caption_template"],
            })
        li_entry: Dict[str, Any] = {
            "key": it["key"],
            "company_page_urn": "urn:li:organization:145458840",
            "company_page_url": LINKEDIN_COMPANY_URL,
            "day_cairo": it["day_cairo"],
            "date_yyyy_mm_dd": date_str,
            "time_cairo": "18:00",
            "mode": it["li_mode"],
            "media_path": str(it["li_media"]),
            "caption": it["li_caption_template"].replace("{EP2_URL}", ep2_url),
        }
        if "li_title" in it:
            li_entry["document_title"] = it["li_title"]
        manifest["linkedin_page_145458840_schedule"].append(li_entry)

    BROWSER_MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return BROWSER_MANIFEST_PATH


def run_all() -> None:
    APICredentialsManager()
    plan = build_ep2_plan()
    state = _load_state()

    # 1. YOUTUBE API (Main EP2 + 3 Extracted Shorts)
    yt = YouTubeClient()
    svc = yt.get_service()
    if svc is None:
        raise RuntimeError("YouTube service unavailable")
    state["youtube_channel"] = _verify_youtube_brand_channel(svc, "@7awadeetbusiness")
    _save_state(state)

    for it in plan["items"]:
        if not it.get("has_youtube"):
            continue
        key = it["key"]
        prev = (state.get("youtube") or {}).get(key) or {}
        if prev.get("status") == "UPLOADED" and prev.get("video_id"):
            print(f"[SKIP YT] {key} already uploaded -> {prev['url']}", flush=True)
            continue

        ep2_url = str(state.get("ep2_youtube_url") or "")
        if key != "ep2_main" and not ep2_url:
            raise RuntimeError("Cannot upload Shorts before ep2_main provides ep2_youtube_url.")

        desc = it["yt_desc"] if "yt_desc" in it else it["yt_desc_template"].replace("{EP2_URL}", ep2_url)
        print(f"\n[YT SCHEDULE] {key} ({it['day_cairo']} -> {it['dt_utc'].strftime('%Y-%m-%dT%H:%M:%SZ')})...", flush=True)
        res = yt.upload_video(
            video_path=it["video_path"],
            title=it["yt_title"],
            description=desc,
            tags=it["yt_tags"],
            is_short=bool(it["is_short"]),
            publish_at=it["dt_utc"],
            thumbnail_path=it.get("thumbnail_path"),
        )
        state.setdefault("youtube", {})[key] = res
        if key == "ep2_main" and res.get("status") == "UPLOADED" and res.get("video_id"):
            state["ep2_video_id"] = res["video_id"]
            state["ep2_youtube_url"] = res["url"]
        _save_state(state)
        print(f"[YT RESULT] {key}: {res.get('status')} -> {res.get('url')} (thumb={res.get('thumbnail_status')})", flush=True)
        if res.get("status") != "UPLOADED":
            raise RuntimeError(f"YouTube upload failed for {key}: {res}")

    ep2_url = str(state.get("ep2_youtube_url") or "")
    manifest_p = write_browser_manifest(plan, ep2_url)
    state["browser_manifest_path"] = str(manifest_p)
    _save_state(state)
    print(f"\n[MANIFEST OK] {manifest_p} (EP2 URL = {ep2_url})", flush=True)

    # 2. FACEBOOK GRAPH API (All 5 items: Teaser, Launch, Short 1, Short 2, Short 3)
    meta = MetaGraphPublisher()
    for it in plan["items"]:
        key = it["key"]
        prev_fb = (state.get("facebook") or {}).get(key) or {}
        if prev_fb.get("status") in ("scheduled", "published") and (prev_fb.get("post_id") or prev_fb.get("video_id")):
            print(f"[SKIP FB] {key} already {prev_fb['status']} -> {prev_fb.get('post_id') or prev_fb.get('video_id')}", flush=True)
            continue

        epoch = int(it["dt_utc"].timestamp())
        caption = it["fb_caption_template"].replace("{EP2_URL}", ep2_url)
        print(f"\n[FB SCHEDULE] {key} ({it['day_cairo']} / epoch={epoch}) mode={it['fb_mode']}...", flush=True)
        if it["fb_mode"] == "photo_post":
            fb_res = meta.publish_facebook_photo(it["fb_image"], caption, scheduled_publish_time=epoch)
        elif it["fb_mode"] == "reel_or_video":
            fb_res = meta.publish_facebook_reel(it["video_path"], caption, scheduled_publish_time=epoch)
            if fb_res.get("status") != "scheduled":
                print(f"    [FB REEL FALLBACK] -> /videos upload: {fb_res}", flush=True)
                fb_res = meta.publish_facebook_video(
                    it["video_path"],
                    title=it["fb_title"],
                    description=caption,
                    scheduled_publish_time=epoch,
                )
        else:
            fb_res = meta.publish_facebook_video(
                it["video_path"],
                title=it["fb_title"],
                description=caption,
                scheduled_publish_time=epoch,
            )

        state.setdefault("facebook", {})[key] = fb_res
        _save_state(state)
        print(f"    [FB RESULT] {key}: {fb_res.get('status')} id={fb_res.get('post_id') or fb_res.get('video_id')}", flush=True)
        if fb_res.get("status") not in ("scheduled", "published"):
            raise RuntimeError(f"Facebook scheduling failed for {key}: {fb_res}")

    print("\n=== ALL EP2 YOUTUBE & FACEBOOK API SCHEDULING COMPLETE ===", flush=True)


if __name__ == "__main__":
    run_all()
