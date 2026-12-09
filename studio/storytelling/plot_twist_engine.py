"""Non-Fiction Business Plot Twist Engineering Suite.

Synthesizes 6 proven corporate docuseries reversal archetypes inspired by
top investigative business storytelling (Bloomberg Originals, Al-Mokhber Al-Iqtisadi):
1. The Arch-Rival Bailout (Bill Gates saving Apple 1997)
2. The Self-Inflicted Wound (Kodak inventing digital photography)
3. The Footnote Fraud (Enron / Lehman Repo 105)
4. The Boardroom Coup (Travis Kalanick / Steve Jobs 1985)
5. The Trojan Horse Pivot (Slack / AWS)
6. The Cannibalization Gambit (Netflix killing DVDs)
"""

from __future__ import annotations

import enum
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


class PlotTwistArchetype(str, enum.Enum):
    ARCH_RIVAL_BAILOUT = "arch_rival_bailout"
    SELF_INFLICTED_WOUND = "self_inflicted_wound"
    FOOTNOTE_FRAUD = "footnote_fraud"
    BOARDROOM_COUP = "boardroom_coup"
    TROJAN_HORSE_PIVOT = "trojan_horse_pivot"
    CANNIBALIZATION_GAMBIT = "cannibalization_gambit"


@dataclass
class PlotTwistBeat:
    """The 4-stage narrative anatomy of an authentic business plot twist."""
    archetype: PlotTwistArchetype
    title_arabic: str
    setup_breadcrumbs: str       # Placed in Act I/II (seemingly harmless clue)
    false_narrative: str         # The comfortable conventional wisdom
    the_reveal_climax: str       # The shocking forensic document reveal in Act IV
    mindset_reframe: str         # The paradigm shift for the audience


class PlotTwistEngine:
    """Engine that selects, structures, and injects docuseries plot twists."""

    ARCHETYPES: Dict[PlotTwistArchetype, Dict[str, str]] = {
        PlotTwistArchetype.ARCH_RIVAL_BAILOUT: {
            "title_arabic": "طوق نجاة من ألد الأعداء",
            "setup": "الإشارة في الدقائق الأولى إلى أن الموت كان حتمياً، وأن الإنقاذ تطلب معجزة غير منطقية.",
            "false_narrative": "الاعتقاد السائد أن عبقرية المؤسس وإطلاق منتج جديد هو ما أنقذ الشركة بمفرده.",
            "reveal": "الكشف عن شيك سري ومكالمة هاتفية في منتصف الليل من المنافس الأول في السوق لضخ سيولة فورية وشراء حصة أسهم دون تصويت.",
            "reframe": "المنافس لم ينقذ الشركة بدافع الشهامة؛ بل أنقذها ليهرب من مقصلة مكافحة الاحتكار ويضمن استمرار احتكاره للسوق الأكبر.",
        },
        PlotTwistArchetype.SELF_INFLICTED_WOUND: {
            "title_arabic": "رصاصة في الرأس.. بيد صاحبها",
            "setup": "براءة اختراع أو تقرير بحث وتطوير مهمل في أرشيف الشركة يسبق الطفرة العالمية بسنوات.",
            "false_narrative": "الشركة كانت ضحية تغير تكنولوجي مباغت وعنيف لم تكن مستعدة له.",
            "reveal": "مهندسو الشركة أنفسهم هم من اخترعوا التقنية الثورية أولاً، لكن الإدارة التنفيذية دفنت الابتكار عمداً خوفاً على هوامش ربح المنتج القديم.",
            "reframe": "الشركات الكبرى لا تموت بسبب جهلها بالمستقبل؛ بل تموت بسبب إدمانها لأرباح الماضي السهلة.",
        },
        PlotTwistArchetype.FOOTNOTE_FRAUD: {
            "title_arabic": "الجريمة المخبأة في الحاشية 4B",
            "setup": "التركيز على أرقام الإيرادات الفلكية وصعود السهم الصاروخي الذي خدع كبرى بنوك وول ستريت.",
            "false_narrative": "الاحتيال كان معقداً وغامضاً لدرجة استعصت على أذكى مراجعي الحسابات والجهات التنظيمية.",
            "reveal": "الحقيقة لم تكن سرية؛ بل كانت مدونة بوقاحة في الحاشية رقم 4B بتقرير الـ SEC السنوي، لكن أحداً لم يكلف نفسه عناء قراءة السطور الصغيرة.",
            "reframe": "أخطر الأكاذيب في عالم المال ليست تلك التي يتم إخفاؤها في الخزائن؛ بل التي تُكتب أمام أعين الجميع بخط صغير لا يقرأه أحد.",
        },
        PlotTwistArchetype.BOARDROOM_COUP: {
            "title_arabic": "انقلاب منتصف الليل في غرفة الاجتماعات",
            "setup": "تصوير المؤسس كإله لا يُقهر داخل شركته، يملك كل الصلاحيات ويحظى بولاء الجميع المطلق.",
            "false_narrative": "استقالة المؤسس كانت طوعية أو نتيجة رغبة في التفرغ لمشاريع أخرى.",
            "reveal": "خطاب مباغت سلمه كبار المستثمرين في غرفة فندق الساعة 2:00 صباحاً يُجبر المؤسس على التوقيع على عزله الفوري وإلا إغراق الشركة في أزمة ديون.",
            "reframe": "الكاريزما تبيع المنتجات للمستهلكين، لكن جداول الإكسل وحسابات العوائد هي من تملك الرصاصة الأخيرة في غرف مجالس الإدارة.",
        },
        PlotTwistArchetype.TROJAN_HORSE_PIVOT: {
            "title_arabic": "حصان طروادة.. الفشل الذي تحول لاحتكار",
            "setup": "فشل ذريع لمنتج استهلاكي رئيسي واحتراق ملايين الدولارات في مشروع بدا ككارثة كارثية.",
            "false_narrative": "الشركة خسرت الرهان بالكامل وشارفت على الخروج من المنافسة.",
            "reveal": "الأداة الداخلية البسيطة التي بناها الفريق على الهامش لتنظيم عملهم أثناء الفشل هي التي أصبحت أعظم محرك أرباح في تاريخ قطاع التكنولوجيا.",
            "reframe": "أعظم ابتكارات البيزنس لا تولد في خطط الاستراتيجية الخمسية؛ بل تنبت كحلول جانبية لمشاكل الفشل اليومية.",
        },
        PlotTwistArchetype.CANNIBALIZATION_GAMBIT: {
            "title_arabic": "التضحية بالبقرة الحلوب",
            "setup": "الشركة تملك منتجاً يدر 90% من تدفقاتها النقدية بهوامش ربح تتجاوز 70%.",
            "false_narrative": "الإدارة ستستمر في حلب هذا المنتج لعقود لتأمين أرباح المساهمين.",
            "reveal": "المؤسس يعلن فجأة وبشكل صادم للمستثمرين وقف الاستثمار في هذا المنتج المربح بالكامل وقتله بيده لإطلاق بديل رخيص يدمر نموذج عملهم القديم.",
            "reframe": "إذا لم تأكل منتجك الأكثر ربحية بنفسك، سيأتي شخص آخر في السوق ويأكله نيابة عنك.",
        },
    }

    def select_twist_for_topic(self, topic_or_company: str) -> PlotTwistBeat:
        """Select the most compelling dramatic archetype based on the company's real history."""
        t = topic_or_company.lower()
        if "apple" in t or "أبل" in t or "gates" in t or "1997" in t:
            arch = PlotTwistArchetype.ARCH_RIVAL_BAILOUT
        elif "kodak" in t or "كوداك" in t or "nokia" in t or "نوكيا" in t:
            arch = PlotTwistArchetype.SELF_INFLICTED_WOUND
        elif "enron" in t or "إنرون" in t or "wirecard" in t or "lehman" in t or "احتيال" in t:
            arch = PlotTwistArchetype.FOOTNOTE_FRAUD
        elif "uber" in t or "أوبر" in t or "kalanick" in t or "open ai" in t or "altman" in t:
            arch = PlotTwistArchetype.BOARDROOM_COUP
        elif "netflix" in t or "نتفلكس" in t or "dvd" in t:
            arch = PlotTwistArchetype.CANNIBALIZATION_GAMBIT
        else:
            arch = PlotTwistArchetype.TROJAN_HORSE_PIVOT

        data = self.ARCHETYPES[arch]
        return PlotTwistBeat(
            archetype=arch,
            title_arabic=data["title_arabic"],
            setup_breadcrumbs=data["setup"],
            false_narrative=data["false_narrative"],
            the_reveal_climax=data["reveal"],
            mindset_reframe=data["reframe"],
        )

