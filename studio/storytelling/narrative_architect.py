"""Investigative Mystery Docuseries Narrative Architect.

Engineers high-retention 5-Act documentary architectures:
- Act I: The Paradox Hook (Irreconcilable tension)
- Act II: The Genesis & The Hidden Flaw
- Act III: The Conflict & False Peak
- Act IV: The Reversal & Forensic Reveal (Plot Twist)
- Act V: The Masterclass & Strategic Verdict
Integrates open-loop curiosity gaps, performance pacing, and visual prompts.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from studio.storytelling.causality_linter import CausalityLinter, CausalityReport
from studio.storytelling.plot_twist_engine import PlotTwistBeat, PlotTwistEngine

logger = logging.getLogger("studio.storytelling.narrative_architect")


@dataclass
class ActStructure:
    """Structure for a single narrative act."""
    act_number: int
    act_name_arabic: str
    target_start_min: float
    target_end_min: float
    core_question_opened: str
    core_question_resolved: str
    dramatic_beat_summary: str


@dataclass
class MysteryDocuseriesScript:
    """Complete 5-Act Mystery Docuseries Blueprint."""
    topic: str
    paradox_hook: str
    plot_twist: PlotTwistBeat
    acts: List[ActStructure]
    blocks: List[Dict[str, Any]]
    causality_report: CausalityReport


class NarrativeArchitect:
    """Architects high-tension investigative business documentaries."""

    def __init__(self):
        self.twist_engine = PlotTwistEngine()
        self.causality_linter = CausalityLinter()

    def build_docuseries_blueprint(
        self,
        topic_or_company: str,
        core_framework: str = "Corporate Governance & Disruptive Innovation",
        key_figures: Optional[List[str]] = None,
        financial_metric_shock: Optional[str] = None,
    ) -> MysteryDocuseriesScript:
        """Construct full 5-act beat sheet with plot twists and open loops."""
        twist = self.twist_engine.select_twist_for_topic(topic_or_company)

        # Standard 5-Act Structure
        acts = [
            ActStructure(
                act_number=1,
                act_name_arabic="الفصل الأول: معضلة البداية المستحيلة",
                target_start_min=0.0,
                target_end_min=2.5,
                core_question_opened="كيف تنجو إمبراطورية من الموت المحتوم في غضون أسابيع معدودة؟",
                core_question_resolved="",
                dramatic_beat_summary="طرح التناقض الصادم: الأرقام تقول إفلاس، لكن النتيجة كانت أعظم شركة في التاريخ.",
            ),
            ActStructure(
                act_number=2,
                act_name_arabic="الفصل الثاني: المجد واللغم المخبأ",
                target_start_min=2.5,
                target_end_min=8.0,
                core_question_opened="ما هو الخطأ الفاتل الذي زرعته الإدارة في أوج عظمتها؟",
                core_question_resolved="بدايات الصعود والنشوة الأولى.",
                dramatic_beat_summary="استعراض النجاح الصاروخي، ولكن مع زرع أول خيط في الحبكة: الحسابات السرية والهوامش المتآكلة.",
            ),
            ActStructure(
                act_number=3,
                act_name_arabic="الفصل الثالث: حرب الغرف المغلقة والانهيار",
                target_start_min=8.0,
                target_end_min=15.0,
                core_question_opened="من الذي باع البطل في اللحظة الحاسمة؟",
                core_question_resolved="انكشاف الخلل المالي.",
                dramatic_beat_summary="الصراع الملحمي بين المؤسس ومجلس الإدارة، انخفاض السيولة حتى 63 يوماً من النهاية.",
            ),
            ActStructure(
                act_number=4,
                act_name_arabic="الفصل الرابع: المفاجأة الصادمة (The Reveal)",
                target_start_min=15.0,
                target_end_min=22.0,
                core_question_opened="ما هو المقابل الحقيقي الذي دفعه المنقذ؟",
                core_question_resolved="كشف هوية المنقذ الحقيقي وشيك الـ 150 مليون دولار.",
                dramatic_beat_summary=twist.the_reveal_climax,
            ),
            ActStructure(
                act_number=5,
                act_name_arabic="الفصل الخامس: الماستركلاس والدرس المستفاد",
                target_start_min=22.0,
                target_end_min=28.0,
                core_question_opened="",
                core_question_resolved="الحقيقة الكاملة وراء انتصار الإستراتيجية.",
                dramatic_beat_summary=f"تفكيك نظرية {core_framework} وتحويل التجربة إلى درس عملي لكل رائد أعمال عربي.",
            ),
        ]

        # Generate sample baseline blocks demonstrating the structure
        metric = financial_metric_shock or "45 مليار دولار"
        paradox = f"كيف استطاعت شركة كانت على بعد 63 يوماً فقط من إشهار إفلاسها، أن تتحول لأول شركة تتجاوز قيمتها 3 تريليون دولار؟ السر مكنش في التكنولوجيا وحدها.. السر كان في شيك سري بقيمة 150 مليون دولار كتبه ألد أعداء الشركة!"

        sample_blocks = [
            {
                "block_id": 1,
                "act": 1,
                "phase": "The Hook",
                "teleprompter_text_arabic": paradox,
                "performance_cue": "نظرة تركيز حادة للكاميرا، نبرة استقصائية هادئة وواثقة، سكتة لمدة ثانيتين بعد ذكر الـ 150 مليون دولار.",
                "visual_prompt": "لوحة رسومية داكنة مع شاشة كمبيوتر قديمة تعرض مؤشر أسهم يهوي باللون الأحمر مع دخان رمادي وأرقام إفلاس.",
                "shorts_tag": "SHORT_1_START",
            },
            {
                "block_id": 2,
                "act": 2,
                "phase": "The Genesis",
                "teleprompter_text_arabic": "في البداية، بدا أن كل شيء يسير وفق الخطة المتقنة، وبالتالي انهالت الاستثمارات وتضاعفت أرقام المبيعات، لكن تحت هذا البريق كان هناك لغم مدفون في الميزانية لا يراه أحد.",
                "performance_cue": "حركة يد توحي بالتوسع السريع ثم انقباضة خفيفة عند كلمة 'لغم مدفون'.",
                "visual_prompt": "مخطط بياني ثلاثي الأبعاد لصعود السهم الصاروخي يتبعه زووم مجهري على سطر أحمر صغير في وثيقة 10-K.",
                "shorts_tag": "None",
            },
            {
                "block_id": 3,
                "act": 3,
                "phase": "The Core Arc",
                "teleprompter_text_arabic": "مجلس الإدارة دخل في مواجهة مباشرة، وبالتالي اتخذوا القرار الكارثي بعزل القيادة التاريخية، لكن النتيجة كانت صدمة مروعة: النزيف تسارع حتى وصلت الشركة لحافة الهاوية.",
                "performance_cue": "نبرة درامية محتدمة، إشارة باليد تعبر عن الانقسام الحاد في مجلس الإدارة.",
                "visual_prompt": "محاكاة ثلاثية الأبعاد لغرفة اجتماعات فخمة في منتصف الليل مع إضاءة خافتة وأوراق عقود مبعثرة.",
                "shorts_tag": "SHORT_2_START",
            },
            {
                "block_id": 4,
                "act": 4,
                "phase": "The Reversal",
                "teleprompter_text_arabic": f"وهنا تسقط الرواية السائدة! الجميع ظن أن المعجزة كانت فردية، لكن الوثائق كشفت الحقيقة: {twist.the_reveal_climax}",
                "performance_cue": "اقتراب درامي من الكاميرا (Punch-in 1.12x)، كشف المستند الرسمي بنبرة قاطعة.",
                "visual_prompt": "انقضاض الختم الأحمر المطاطي FORENSIC CONFIDENTIAL مع خط أصفر يمسح بنود الاتفاقية السرية.",
                "shorts_tag": "SHORT_3_START",
            },
            {
                "block_id": 5,
                "act": 5,
                "phase": "The Masterclass",
                "teleprompter_text_arabic": f"الدرس هنا ليس مجرد حكاية من الماضي، بل هو التطبيق الحرفي لإستراتيجية {core_framework}.. إذا لم تكن قادراً على حماية هوامش أرباحك، حتى ألد أعدائك قد يتحول للورقة الوحيدة التي تملكها للنجاة.",
                "performance_cue": "ابتسامة مستشار خبير، نبرة معلم يشرح الخلاصة لرواد الأعمال، استرخاء في الجلسة.",
                "visual_prompt": "إنفوجرافيك ذهبي متحرك يفكك إطار العمل الاستراتيجي مع بطاقة تلخيصية من صفحة واحدة.",
                "shorts_tag": "SHORT_4_START",
            },
        ]

        causality_report = self.causality_linter.lint_blocks(sample_blocks)

        return MysteryDocuseriesScript(
            topic=topic_or_company,
            paradox_hook=paradox,
            plot_twist=twist,
            acts=acts,
            blocks=sample_blocks,
            causality_report=causality_report,
        )

