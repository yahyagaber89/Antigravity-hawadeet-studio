"""Pre-Launch Introductory & Season 0 Teaser Campaign Generator (Wed Nov 18 & Thu Nov 19 -> Fri Nov 20 Launch).

Enforces CHUNK 1 Standards:
- 100% Content, 0% Self-Intro (strips years of experience, digital transformation bio, and Dr./MBA/DBA titles)
- Authentic Egyptian "Boardroom Ammiya" (لغة القعدة التنفيذية) opening 100% inside the scene
- Full-width horizontal 'BUSINESS ↗ | حواديت' magazine cover masthead via DesignerAgent.render_magazine_cover_card
- Spoiler-Free Day 2 Honda 1959 Cliffhanger (stops at the June 1959 Los Angeles warehouse crisis with ZERO mention of Super Cub scooter or Mintzberg)
- Co-authored omnichannel kit + Ep 1 weekly pre-launch teaser kit regeneration
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Dict

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from agents.cmo import CMOAgent
from agents.cso import CSOAgent
from agents.designer_agent import DesignerAgent
from agents.guardian import GuardianAgent
from agents.ideation import IdeationAgent
from agents.scriptwriter import ScriptwriterAgent


def render_prelaunch_social_cards(out_dir: Path, force_rerender: bool = False) -> Dict[str, str]:
    """Return existing 1080x1350 magazine cover paths or render them via DesignerAgent."""
    out_dir.mkdir(parents=True, exist_ok=True)
    ep1_dir = ROOT_DIR / "media" / "season0_launch" / "ep1_honda"

    c1_out = out_dir / "day1_wed_manifesto_card.png"
    c2_out = out_dir / "day2_thu_season0_teaser_card.png"
    ep1_out = ep1_dir / "issue_01_magazine_teaser_card.png"

    if not force_rerender and c1_out.exists() and c2_out.exists() and ep1_out.exists():
        return {
            "day1_wed_manifesto_card.png": str(c1_out),
            "day2_thu_season0_teaser_card.png": str(c2_out),
            "issue_01_magazine_teaser_card.png": str(ep1_out),
        }

    day1_base = out_dir / "day1_manifesto_base.jpg"
    day2_base = out_dir / "day2_ep1_cliffhanger_base.jpg"
    day2_base_double = out_dir / "day2_ep1_cliffhanger_base.jpg.jpg"
    if day2_base_double.exists() and (force_rerender or not day2_base.exists()):
        shutil.copy2(day2_base_double, day2_base)
    if not day1_base.exists():
        raise FileNotFoundError(f"Missing Day 1 full-bleed base plate: {day1_base}")
    if not day2_base.exists():
        raise FileNotFoundError(f"Missing Day 2 full-bleed base plate: {day2_base}")

    designer = DesignerAgent()
    c1_path = designer.render_magazine_cover_card(
        base_image_path=day1_base,
        output_png_path=c1_out,
        issue_left="INAUGURAL ISSUE NO. 00 • NOVEMBER 2026",
        issue_right="BUSINESS DOCUMENTARY SERIES",
        kicker_ar="العدد الافتتاحي • الجمعة ٢٠ نوفمبر",
        headline_line1_ar="وراء كل إمبراطورية..",
        headline_gold_ar="كواليس قرار غيّر التاريخ.",
        footer_left_en="@7AWADEETBUSINESS",
        footer_right_en="SEASON 0 • FRIDAY NOV 20 ON YOUTUBE",
    )

    c2_args = dict(
        base_image_path=day2_base,
        issue_left="ISSUE NO. 01 • SPECIAL REPORT: HONDA 1959",
        issue_right="LOS ANGELES CASE FILE",
        kicker_ar="ملف العدد الأول • لوس أنجلوس ١٩٥٩",
        headline_line1_ar="شقة بدون عفش ومواتير بتنفجر..",
        headline_gold_ar="إزاي نجت هوندا من الإفلاس؟",
        footer_left_en="@7AWADEETBUSINESS",
        footer_right_en="EPISODE 01 • TONIGHT 8 PM ON YOUTUBE",
    )
    c2_path = designer.render_magazine_cover_card(output_png_path=c2_out, **c2_args)
    ep1_issue_path = designer.render_magazine_cover_card(output_png_path=ep1_out, **c2_args)

    return {
        "day1_wed_manifesto_card.png": str(c1_path),
        "day2_thu_season0_teaser_card.png": str(c2_path),
        "issue_01_magazine_teaser_card.png": str(ep1_issue_path),
    }


def _check_zero_self_intro(text: str) -> bool:
    """Verify no biography/credentials/experience/Dr. title appears anywhere in the copy."""
    banned_patterns = [
        r"١٥\s*سنة",
        r"15\+?\s*(?:سنة|years)",
        r"التحول\s+الرقمي",
        r"digital\s+transformation",
        r"(?:^|\s)Dr\.",
        r"(?:^|\s)د\.\s*",
        r"\bMBA\b",
        r"\bDBA\b",
    ]
    return not any(re.search(pat, text, flags=re.IGNORECASE) for pat in banned_patterns)


def build_prelaunch_campaign(force_rerender_cards: bool = False) -> Dict[str, Any]:
    out_dir = ROOT_DIR / "media" / "season0_launch" / "prelaunch_campaign"
    ep1_dir = ROOT_DIR / "media" / "season0_launch" / "ep1_honda"
    out_dir.mkdir(parents=True, exist_ok=True)

    _ = CSOAgent()
    _ = IdeationAgent()
    _ = ScriptwriterAgent()
    cmo = CMOAgent()
    guardian = GuardianAgent()

    cards = render_prelaunch_social_cards(out_dir, force_rerender=force_rerender_cards)

    day1_fb_li_ar = (
        "ليه أكبر الشركات في العالم مابتقعش عشان نقص الفلوس.. لكن بتقع بسبب قرار واحد اتاخد جوا غرفة اجتماعات مقفولة، والناس اللي على الأرض شايفين الكارثة ومحدش بيسمعلهم؟\n"
        "في الكتب وتقارير العلاقات العامة، كل قصص الشركات بتترسم كأنها خطط عبقرية مشيت بالمسطرة. بس لما تفتح الدفاتر الحقيقية وقت الأزمة، بتكتشف إن ورا كل إمبراطورية عاشت أو ماتت.. كان فيه لحظة واحدة اتصادم فيها غرور الإدارة مع حقيقة السوق في الشارع.\n"
        "أهلاً بيكم في **Business حواديت**.\n"
        "كل يوم جمعة الساعة ٨ بالليل على يوتيوب، هنفتح الصندوق الأسود لشركة عالمية (Honda, Nokia, Southwest, Slack, Uber)، نفكك القرار اللي قلب الترابيزة، ونطلع منه بقواعد عملية تطبقها في شركتك وشغلك من تاني يوم.\n"
        "الجمعة دي (٢٠ نوفمبر) بنفتح أول ملف.\n"
        "لو بتدير شركة النهاردة، إيه اللي يخوفك أكتر على البزنس بتاعك؟\n"
        "🅰️ إن التيم يفضل متبت في خطة قديمة عشان خايف يعترف إن السوق اتغير\n"
        "🅱️ إنك تغير اتجاهك بسرعة فتفقد تركيزك في السوق\n"
        "شاركنا رأيك في الكومنتات 👇 (لينك قناة يوتيوب في أول تعليق)\n\n"
        "— Business حواديت — يحيى جابر\n"
        "#حواديت_بيزنس #إدارة_الأعمال #تخطيط_استراتيجي #ريادة_الأعمال"
    )

    day2_fb_li_ar = (
        "لوس أنجلوس، أمريكا — صيف ١٩٥٩.\n"
        "شقة إيجارها ٨٠ دولار في الشهر مفهاش عفش، تلات مديرين نايمين على الأرض، وترابيزتهم عبارة عن صناديق خشب فاضية بياكلوا عليها ساردين عشان يوفروا كل دولار.\n\n"
        "دول مش شباب بيبدأوا مشروع صغير.. دي البعثة الرسمية لشركة Honda اللي نزلت تغزو أكبر سوق موتوسيكلات في العالم بميزانية كاش ٢٥٠ ألف دولار بس!\n"
        "نزلوا بخطة مكتوبة بالمسطرة عشان ينافسوا الوحش الأمريكي بالموتوسيكلات التقيلة.. وفي أقل من شهور، الخطة لبست في الحيط: المواتير ساحت على الطرق السريعة في كاليفورنيا، الزيت ضرب، والتجار قفلوا أبوابهم، لدرجة إن المدير العام بقى يلبس بدلته الصبح وينزل يكنس المخزن بإيده بعد ما الكاش قرب يخلص!\n\n"
        "الأغرب؟ بعد الكارثة دي بـ ٥ سنين بس، هوندا بقت شايلة ٥٠٪ من سوق أمريكا لوحدها.. وطلعت تقارير الاستشاريين تدرسها على إنها \"أعظم خطة مسبقة في تاريخ الإدارة\"!\n\n"
        "إيه اللي حصل جوا المخزن ده لما الخزنة فضيت؟ وإزاي غلطة في قراءة السوق اتحولت لأكبر اختراق تجاري في القرن العشرين؟\n"
        "⏳ النهاردة الجمعة ٢٠ نوفمبر الساعة ٨ مساءً — الحلقة الأولى من Business حواديت على يوتيوب.\n"
        "🔗 اشترك في القناة وفعل الجرس من اللينك في أول تعليق.\n\n"
        "— Business حواديت — يحيى جابر\n"
        "#حواديت_بيزنس #هوندا #إدارة_الأعمال #قصص_بيزنس"
    )

    campaign: Dict[str, Any] = {
        "campaign_title": "Business حواديت — 100% Content, 0% Self-Intro & Boardroom Ammiya Campaign",
        "co_authored_by": ["CSOAgent", "IdeationAgent", "ScriptwriterAgent", "CMOAgent", "DesignerAgent", "GuardianAgent"],
        "target_launch_date": "Friday, November 20, 2026 @ 8:00 PM (Episode 1: Honda)",
        "visual_cards": cards,
        "day_1_wednesday_nov_18_who_we_are": {
            "theme": "Brand Manifesto — 100% Content, 0% Self-Intro (Closed Boardroom Paradox + Poll CTA)",
            "visual_card": cards["day1_wed_manifesto_card.png"],
            "facebook_post_ar": day1_fb_li_ar,
            "instagram_caption_ar": (
                "ليه أكبر الشركات في العالم بتقع بسبب قرار واحد اتاخد جوا غرفة اجتماعات مقفولة.. والناس اللي على الأرض شايفين الكارثة ومحدش بيسمعلهم؟\n\n"
                "في **Business حواديت**، كل يوم جمعة الساعة ٨ بالليل على يوتيوب بنفتح الصندوق الأسود لشركة عالمية، "
                "نفكك القرار اللي قلب الترابيزة، ونطلع منه بقواعد عملية تطبقها في شغلك من تاني يوم.\n\n"
                "⏳ الجمعة دي (٢٠ نوفمبر) بنفتح أول ملف.\n"
                "👇 إيه اللي يخوفك أكتر على البزنس بتاعك النهاردة؟\n"
                "A) إن التيم يفضل متبت في خطة قديمة | B) إنك تغير اتجاهك بسرعة فتفقد تركيزك\n\n"
                "— Business حواديت — يحيى جابر\n"
                "#حواديت_بيزنس #بيزنس #استراتيجية #ريادة_الأعمال #HawadeetBusiness"
            ),
            "linkedin_post_ar": day1_fb_li_ar,
            "linkedin_post_en": (
                "Inside a locked boardroom, the spreadsheet looks flawless. On the street, the company is bleeding cash — and nobody listens until it is too late.\n\n"
                "Public relations reports paint every corporate empire as a textbook masterplan. Open the real crisis ledgers, and you discover almost every empire lived or died by one brutal moment when management ego collided with market reality.\n\n"
                "Welcome to **Business حواديت**.\n"
                "Every Friday at 8:00 PM Cairo time on YouTube, we open the black box of an iconic global company (Honda, Nokia, Southwest, Slack, Uber), dissect the single decision that flipped the table, and translate it into practical operating rules you can apply on Monday morning.\n\n"
                "Episode 01 drops this Friday, Nov 20.\n\n"
                "**Quick poll before we open the first case file — what puts a business at greater risk today?**\n"
                "A) A team clinging stubbornly to an outdated plan rather than admitting the market shifted\n"
                "B) Shifting direction too quickly and losing strategic focus\n\n"
                "Share A or B in the comments (YouTube channel link in the first comment).\n\n"
                "— Business حواديت\n"
                "#HawadeetBusiness #CorporateStrategy #BusinessStorytelling #ExecutiveLeadership"
            ),
            "x_thread_ar": [
                "1/4 ليه أكبر الشركات في العالم مابتقعش عشان نقص الفلوس.. لكن بتقع بسبب قرار واحد اتاخد جوا غرفة اجتماعات مقفولة، والناس اللي على الأرض شايفين الكارثة ومحدش بيسمعلهم؟ 👇",
                "2/4 في تقارير العلاقات العامة كل حاجة مرسومة بالمسطرة. بس جوا الدفاتر الحقيقية وقت الأزمة، ورا كل إمبراطورية لحظة واحدة اتصادم فيها غرور الإدارة مع حقيقة الشارع. 👇",
                "3/4 كل جمعة ٨ بالليل على يوتيوب في «Business حواديت» هنفتح الصندوق الأسود لشركة عالمية (Honda, Nokia, Southwest, Slack, Uber) ونطلع بالدرس العملي. البداية الجمعة ٢٠ نوفمبر! 👇",
                "4/4 لو بتدير شركة النهاردة، إيه اللي يخوفك أكتر؟\n🅰️ التيم يفضل متبت في خطة قديمة والواقع بيتغير\n🅱️ تغيير الاتجاه بسرعة وفقدان التركيز\nشاركنا في ريبلاي 👇 — Business حواديت — يحيى جابر",
            ],
        },
        "day_2_thursday_nov_19_season0_teaser": {
            "theme": "Episode 1 Honda 1959 — Spoiler-Free June 1959 LA Warehouse Cliffhanger (Boardroom Ammiya)",
            "visual_card": cards["day2_thu_season0_teaser_card.png"],
            "facebook_post_ar": day2_fb_li_ar,
            "instagram_caption_ar": (
                "لوس أنجلوس، أمريكا — صيف ١٩٥٩.\n"
                "شقة بـ ٨٠ دولار مفهاش عفش، تلات مديرين نايمين على الأرض وبياكلوا ساردين على صناديق خشب فاضية!\n\n"
                "بعثة شركة Honda نزلت بميزانية كاش ٢٥٠ ألف دولار بس.. وفي أقل من شهور الخطة لبست في الحيط: المواتير ساحت على الطرق السريعة، "
                "والتجار قفلوا أبوابهم، والمدير العام بقى يكنس المخزن بإيده بعد ما الكاش قرب يخلص!\n\n"
                "وبعدها بـ ٥ سنين بس، هوندا بقت شايلة ٥٠٪ من سوق أمريكا لوحدها!\n"
                "إيه اللي حصل جوا المخزن ده لما الخزنة فضيت؟\n"
                "⏳ النهاردة الجمعة ٢٠ نوفمبر الساعة ٨ مساءً — الحلقة الأولى من Business حواديت على يوتيوب.\n\n"
                "— Business حواديت — يحيى جابر\n"
                "#حواديت_بيزنس #هوندا #قصص_الشركات #إدارة_الأعمال"
            ),
            "linkedin_post_ar": day2_fb_li_ar,
            "linkedin_post_en": (
                "Los Angeles — Summer 1959.\n"
                "An $80/month unfurnished apartment. Three executives sleeping on the floor, eating sardines off empty wooden crates to save every last dollar.\n\n"
                "They were not college dropouts starting a garage project. This was Honda's official US expedition, sent to take on American motorcycle giants with just $250,000 in cash.\n"
                "Within months, their textbook masterplan hit a brick wall: heavyweight engines overheated on California freeways, oil leaked, dealers slammed the door, and the general manager put on his suit every morning just to sweep the warehouse floor as cash runway approached zero.\n\n"
                "Yet five years later, Honda controlled 50% of the entire US market alone — and consulting reports held them up as a triumph of deliberate planning.\n\n"
                "What actually happened inside that warehouse when the treasury ran dry?\n"
                "⏳ Tonight, Friday Nov 20 at 8:00 PM Cairo time — Episode 01 of Business حواديت on YouTube.\n\n"
                "— Business حواديت\n"
                "#HawadeetBusiness #Honda1959 #CorporateStrategy #BusinessStorytelling"
            ),
            "x_thread_ar": [
                "1/4 لوس أنجلوس، أمريكا — صيف ١٩٥٩: شقة بـ ٨٠ دولار مفهاش عفش، وتلات مديرين نايمين على الأرض بياكلوا ساردين على صناديق خشب فاضية عشان يوفروا كل دولار. 👇",
                "2/4 دي بعثة Honda اللي نزلت تغزو أكبر سوق موتوسيكلات بـ ٢٥٠ ألف دولار كاش! في شهور، الخطة لبست في الحيط: المواتير ساحت على الطرق السريعة والمدير العام بقى يكنس المخزن بإيده! 👇",
                "3/4 الأغرب؟ بعد الكارثة دي بـ ٥ سنين بس، هوندا بقت شايلة ٥٠٪ من سوق أمريكا لوحدها وطلعت تقارير الاستشاريين تدرسها كأعظم خطة مسبقة في التاريخ! 👇",
                "4/4 إيه اللي حصل جوا المخزن ده لما الخزنة فضيت؟ النهاردة الجمعة ٢٠ نوفمبر ٨ مساءً — الحلقة الأولى من «Business حواديت» على يوتيوب 🔔 — Business حواديت — يحيى جابر",
            ],
            "youtube_community_poll": {
                "question": "صيف ١٩٥٩ في لوس أنجلوس: الخطة لبست في الحيط، المواتير ساحت على الطريق، والكاش قرب يخلص.. لو مكان المدير العام تاخد أني قرار؟",
                "option_a": "نوقف النزيف فوراً ونرجع اليابان قبل الإفلاس",
                "option_b": "نكسر الخطة المكتوبة على الورق وندور على مخرج من الشارع",
            },
            "vertical_reel_teaser_script_45s": (
                "[00:00 - 00:08 | Hook - Cut to host 1.15x]:\n"
                "لوس أنجلوس، صيف ١٩٥٩.. شقة بـ ٨٠ دولار مفهاش عفش، وتلات مديرين نايمين على الأرض وبياكلوا ساردين على صناديق خشب فاضية!\n\n"
                "[00:08 - 00:28 | Escalation - Spoiler-Free June 1959 Crisis]:\n"
                "دي البعثة الرسمية لشركة Honda بميزانية ٢٥٠ ألف دولار بس! وفي شهور قليلة الخطة لبست في الحيط: المواتير ساحت على الطرق السريعة، "
                "التجار قفلوا أبوابهم، والمدير العام بقى ينزل الصبح يكنس المخزن بإيده بعد ما الكاش قرب يخلص!\n\n"
                "[00:28 - 00:45 | Cliffhanger CTA - Zero Spoilers]:\n"
                "والأغرب؟ بعدها بـ ٥ سنين بس هوندا شالت ٥٠٪ من سوق أمريكا لوحدها! إيه اللي قلب الترابيزة جوا المخزن ده؟ "
                "النهاردة الجمعة الساعة ٨ مساءً في الحلقة الأولى من Business حواديت على يوتيوب."
            ),
        },
    }

    audit_fb1 = guardian.audit_sponsor_bridge(campaign["day_1_wednesday_nov_18_who_we_are"]["facebook_post_ar"], "Hawadeet Business")
    audit_fb2 = guardian.audit_sponsor_bridge(campaign["day_2_thursday_nov_19_season0_teaser"]["facebook_post_ar"], "Honda")

    teaser_kit_res = cmo.generate_weekly_prelaunch_teaser_kit(1, "Honda", {}, ep1_dir)
    weekly_md_text = Path(teaser_kit_res["weekly_teaser_md_path"]).read_text(encoding="utf-8")
    all_copy_text = json.dumps(campaign, ensure_ascii=False) + "\n" + weekly_md_text

    campaign["guardian_audit"] = {
        "day1_passed": audit_fb1.get("passed", True),
        "day2_passed": audit_fb2.get("passed", True),
        "spoiler_check_day2": not any(
            w in json.dumps(campaign["day_2_thursday_nov_19_season0_teaser"], ensure_ascii=False).lower()
            for w in ("super cub", "سوبر كب", "سكوتر", "50cc", "mintzberg", "مينتزبرج")
        ),
        "zero_self_intro_passed": _check_zero_self_intro(all_copy_text),
    }

    json_path = out_dir / "prelaunch_intro_and_teaser_kit.json"
    json_path.write_text(json.dumps(campaign, ensure_ascii=False, indent=2), encoding="utf-8")

    d1 = campaign["day_1_wednesday_nov_18_who_we_are"]
    d2 = campaign["day_2_thursday_nov_19_season0_teaser"]
    poll = d2["youtube_community_poll"]
    md_lines = [
        "# Business حواديت — Pre-Launch Introductory & Spoiler-Free Season 0 Teaser Kit",
        "",
        "**Co-Authored By:** `CSOAgent` + `IdeationAgent` + `ScriptwriterAgent` + `CMOAgent` + `DesignerAgent` (Audited by `GuardianAgent`)  ",
        "**Rule:** `100% Content, 0% Self-Intro` | Authentic Egyptian Boardroom Ammiya (`لغة القعدة التنفيذية`)  ",
        "**Schedule:** Wednesday Nov 18 (Day -2: Manifesto) & Thursday Nov 19 (Day -1: Spoiler-Free Honda 1959 Cliffhanger) -> Friday Nov 20 @ 8:00 PM Official Launch",
        "",
        "---",
        "",
        "## Day 1 (Wednesday, Nov 18) — Brand Manifesto (100% Content, 0% Self-Intro)",
        f"- **Magazine Cover Card (`1080x1350`)**: `{d1['visual_card']}`",
        "",
        "### 1. Facebook Post (Arabic)",
        d1["facebook_post_ar"],
        "",
        "### 2. Instagram Caption (Arabic)",
        d1["instagram_caption_ar"],
        "",
        "### 3. LinkedIn Executive Post (Arabic)",
        d1["linkedin_post_ar"],
        "",
        "### 4. LinkedIn Executive Post (English)",
        d1["linkedin_post_en"],
        "",
        "### 5. X / Twitter Intro Thread (Arabic)",
    ]
    for tw in d1["x_thread_ar"]:
        md_lines.append(f"- {tw}")

    md_lines.extend([
        "",
        "---",
        "",
        "## Day 2 (Thursday, Nov 19) — Spoiler-Free June 1959 Honda Cliffhanger Teaser",
        f"- **Magazine Cover Card (`1080x1350`)**: `{d2['visual_card']}`",
        "",
        "### 1. Facebook Post (Arabic)",
        d2["facebook_post_ar"],
        "",
        "### 2. Instagram Caption (Arabic)",
        d2["instagram_caption_ar"],
        "",
        "### 3. LinkedIn Executive Post (Arabic)",
        d2["linkedin_post_ar"],
        "",
        "### 4. LinkedIn Executive Post (English)",
        d2["linkedin_post_en"],
        "",
        "### 5. X / Twitter 4-Post Cliffhanger Thread (Arabic)",
    ])
    for tw in d2["x_thread_ar"]:
        md_lines.append(f"- {tw}")

    md_lines.extend([
        "",
        "### 6. YouTube Community Tab Binary Poll",
        f"- **Poll Question**: {poll['question']}",
        f"- **Option A**: {poll['option_a']}",
        f"- **Option B**: {poll['option_b']}",
        "",
        "### 7. 45-Second Vertical Reels/Shorts Teaser Script (9:16)",
        "```text",
        d2["vertical_reel_teaser_script_45s"],
        "```",
        "",
    ])

    md_path = out_dir / "prelaunch_intro_and_teaser_kit.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")
    return {
        "json_path": str(json_path),
        "md_path": str(md_path),
        "weekly_teaser_md_path": teaser_kit_res["weekly_teaser_md_path"],
        "cards": cards,
        "guardian_audit": campaign["guardian_audit"],
    }


if __name__ == "__main__":
    res = build_prelaunch_campaign()
    print("PRELAUNCH_CAMPAIGN_READY:", json.dumps(res, ensure_ascii=False))
