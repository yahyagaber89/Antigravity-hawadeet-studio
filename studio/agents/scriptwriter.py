"""Scriptwriter Agent for Hawadeet Business.

Transforms case_dossier into a full documentary teleprompter script (production_script.json)
in smart professional Egyptian Arabic (عامية المثقفين).
Embeds 3 in-episode shorts tags (Group A) and 2 bespoke bonus take blocks (Group B).
Enforces zero street slang via EgyptianArabicLinter and validates against JSON Schema.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from studio.agents.virtual_director import VirtualDirectorAgent
from studio.contracts.script import (
    AssetType,
    EpisodeMetadata,
    NarrativePhase,
    ProductionScriptModel,
    ScriptBlock,
    SEOPublishingPayload,
    ShortsExtractionMarker,
    VirtualDirectorSetup,
    VisualAssetPrompt,
    YouTubeChapter,
)
from studio.contracts.validator import SchemaValidator
from studio.utils.dialect_linter import DialectLinter

logger = logging.getLogger("studio.agents.scriptwriter")


class ScriptwriterAgent:
    """Showrunner and Scriptwriter agent generating documentary teleprompter scripts."""

    def __init__(self, schemas_dir: Optional[Path] = None):
        self.validator = SchemaValidator(schemas_dir)
        self.linter = DialectLinter()
        self.director = VirtualDirectorAgent()
        repo_root = Path(__file__).resolve().parent.parent.parent
        self.default_output_path = repo_root / ".specify" / "production_script.json"

    def generate_script(
        self,
        dossier_data: Dict[str, Any],
        target_duration: int = 25,
    ) -> ProductionScriptModel:
        """Synthesize production script blocks from case dossier."""
        company = dossier_data.get("company_or_case_study", "Company")
        pitch_id = dossier_data.get("pitch_id", "PITCH-2026-UNKNOWN")
        theory = dossier_data.get("core_theory_or_framework", "Strategic Theory")
        exec_summary = dossier_data.get("executive_summary", {})
        quant_proof = dossier_data.get("quantitative_financial_proof", {})
        zones = dossier_data.get("micro_content_extraction_zones", {})
        masterclass = dossier_data.get("framework_application_masterclass", {})

        # Virtual director setup
        vd_call_sheet = self.director.generate_call_sheet(pitch_id, company, theory)
        vd_setup = VirtualDirectorSetup(
            lighting_schematic=vd_call_sheet["lighting_schematic"],
            wardrobe_suggestion=vd_call_sheet["wardrobe_suggestion"],
            global_pacing_notes=vd_call_sheet["global_pacing_notes"],
        )

        blocks: List[ScriptBlock] = []

        # ---------------- 1. THE HOOK (Blocks 1-3) ----------------
        blocks.append(
            ScriptBlock(
                block_id=1,
                narrative_phase=NarrativePhase.HOOK,
                teleprompter_text_arabic=(
                    f"أهلاً بيك في حلقة جديدة من حواديت بيزنس.. النهاردة هنفتح مع بعض واحدة من أكثر الدفاتر إثارة في عالم الشركات: "
                    f"قصة صعود وسقوط {company}."
                ),
                performance_cue="Direct gaze into lens, professional authoritative posture, slight welcoming nod.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.ON_SCREEN_TEXT,
                    generation_instruction=f"Title card: حواديت بيزنس | كواليس قصة {company}",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.SHORT_1_START,
            )
        )

        blocks.append(
            ScriptBlock(
                block_id=2,
                narrative_phase=NarrativePhase.HOOK,
                teleprompter_text_arabic=zones.get(
                    "short_1_hook_catalyst",
                    f"كيف تحولت شركة انطلقت بتقييم هائل إلى أزمة سيولة خانقة في بضعة أشهر فقط؟",
                ),
                performance_cue="Lean in slightly toward camera, dramatic pause, serious analytical expression.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.CHART,
                    generation_instruction=(
                        f"Financial line chart displaying peak valuation of "
                        f"{quant_proof.get('peak_valuation_or_revenue', 'Peak')} dropping to "
                        f"{quant_proof.get('trough_valuation_or_revenue', 'Trough')}."
                    ),
                ),
                shorts_extraction_marker=ShortsExtractionMarker.SHORT_1_END,
            )
        )

        blocks.append(
            ScriptBlock(
                block_id=3,
                narrative_phase=NarrativePhase.HOOK,
                teleprompter_text_arabic=(
                    "السر مش في تقلبات السوق المفاجئة ولا سوء الحظ.. السر في قانون اقتصادي وإداري صارم "
                    "تم تجاهله بالكامل في قاعة مجلس الإدارة."
                ),
                performance_cue="Open hand gesture, slow measured emphasis, steady eye contact.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.FRAMEWORK_GRAPHIC,
                    generation_instruction=f"Diagram introducing academic theory: {theory}",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.NONE,
            )
        )

        # ---------------- 2. THE GENESIS (Blocks 4-6) ----------------
        blocks.append(
            ScriptBlock(
                block_id=4,
                narrative_phase=NarrativePhase.GENESIS,
                teleprompter_text_arabic=(
                    f"عشان نفهم اللحظة اللي انكسر فيها الميزان، لازم نرجع للبداية الأولى. "
                    f"فكرة المشروع بدأت كحل ذكي لمشكلة يومية حقيقية كان بيعاني منها ملايين المستخدمين."
                ),
                performance_cue="Relaxed posture, narrative storytelling cadence, hands comfortably clasped.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.B_ROLL,
                    generation_instruction="Historical archival footage or founding era team photographs.",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.NONE,
            )
        )

        blocks.append(
            ScriptBlock(
                block_id=5,
                narrative_phase=NarrativePhase.GENESIS,
                teleprompter_text_arabic=(
                    "في المراحل المبكرة، التدفقات التمويلية كانت بتنهال من صناديق الاستثمار الجريء، "
                    "وكان المقياس الوحيد للنجاح هو معدل النمو الشهري، بغض النظر عن صافي الربحية."
                ),
                performance_cue="Raise eyebrows thoughtfully, analytical pause after mentioning venture capital.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.CHART,
                    generation_instruction="Venture funding timeline graphic showing consecutive funding rounds.",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.NONE,
            )
        )

        blocks.append(
            ScriptBlock(
                block_id=6,
                narrative_phase=NarrativePhase.GENESIS,
                teleprompter_text_arabic=(
                    "لكن هل النمو في عدد العمليات التشغيلية معناه بالضرورة إن الشركة بتبني خندق اقتصادي حقيقي؟ "
                    "الإجابة الصادمة هي اللي اتكشفت في الفصل التالي."
                ),
                performance_cue="Reflective pause, look slightly off-center then return sharp to lens.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.ON_SCREEN_TEXT,
                    generation_instruction="Section Transition: فخ النمو المتسارع",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.NONE,
            )
        )

        # ---------------- 3. THE CORE ARC (Blocks 7-10) ----------------
        blocks.append(
            ScriptBlock(
                block_id=7,
                narrative_phase=NarrativePhase.CORE_ARC,
                teleprompter_text_arabic=(
                    f"دخلت الشركة مرحلة التوسع الدولي العنيف، واعتمدت على حرق السيولة النقدية بمعدلات قياسية "
                    f"لإزاحة المنافسين والسيطرة على الحصص السوقية."
                ),
                performance_cue="Intense delivery, lean forward on the desk, crisp hand gestures cutting through air.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.B_ROLL,
                    generation_instruction="Global expansion map animation highlighting rapid geographic blitzscaling.",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.SHORT_2_START,
            )
        )

        blocks.append(
            ScriptBlock(
                block_id=8,
                narrative_phase=NarrativePhase.CORE_ARC,
                teleprompter_text_arabic=zones.get(
                    "short_2_catchy_conflict",
                    "الخطيئة الكبرى كانت التوسع بحرق كاش مهول قبل تأمين هوامش ربحية تغطي تكاليف التشغيل المباشرة.",
                ),
                performance_cue="Sharp vocal cadence, index finger raised to highlight the strategic blunder.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.CHART,
                    generation_instruction=(
                        f"Financial bar comparison: Revenue vs Operating Cash Burn ({quant_proof.get('key_metric_shift', 'Shift')})."
                    ),
                ),
                shorts_extraction_marker=ShortsExtractionMarker.SHORT_2_END,
            )
        )

        blocks.append(
            ScriptBlock(
                block_id=9,
                narrative_phase=NarrativePhase.CORE_ARC,
                teleprompter_text_arabic=(
                    f"هنا اصطدم النموذج بنظرية {theory}. لما تكلفة الاستحواذ على العميل تتجاوز القيمة الدائمة للعميل، "
                    f"كل عملية بيع جديدة بتتحول لنزيف نقدي بدلاً من مكسب تشغيلي."
                ),
                performance_cue="Step back to wider perspective, measured pedagogical explanation.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.FRAMEWORK_GRAPHIC,
                    generation_instruction=f"Unit Economics formula infographic: LTV vs CAC comparison.",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.NONE,
            )
        )

        blocks.append(
            ScriptBlock(
                block_id=10,
                narrative_phase=NarrativePhase.CORE_ARC,
                teleprompter_text_arabic=(
                    "ومع التغير المفاجئ في أسعار الفائدة وشح السيولة العالمية، انغلقت صنابير التمويل، "
                    "ووجدت الإدارة التنفيذية نفسها أمام استحقاقات ديون ونفقات تشغيل لا ترحم."
                ),
                performance_cue="Sober vocal cadence, solemn analytical expression.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.ON_SCREEN_TEXT,
                    generation_instruction="Audited citation display: SEC / EGX Regulatory Disclosure Excerpt.",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.NONE,
            )
        )

        # ---------------- 4. THE RESOLUTION (Blocks 11-13) ----------------
        blocks.append(
            ScriptBlock(
                block_id=11,
                narrative_phase=NarrativePhase.RESOLUTION,
                teleprompter_text_arabic=(
                    "بدأت قرارات الإنقاذ القاسية: إغلاق الأسواق غير المربحة، تسريح أعداد كبيرة من الكفاءات، "
                    "وإعادة هيكلة الديون في محاولة مستميتة للحفاظ على البقاء."
                ),
                performance_cue="Controlled tension, measured voice, hands spread wide.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.B_ROLL,
                    generation_instruction="Headlines montage of corporate restructuring, downsizing, and emergency meetings.",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.NONE,
            )
        )

        blocks.append(
            ScriptBlock(
                block_id=12,
                narrative_phase=NarrativePhase.RESOLUTION,
                teleprompter_text_arabic=(
                    f"القيمة السوقية هوت من أرقامها الفلكية إلى جزء يسير، تاركة دروساً لا تُنسى "
                    f"في دفاتر كليات إدارة الأعمال العالمية."
                ),
                performance_cue="Reflective pause, quiet authority, steady eye contact.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.CHART,
                    generation_instruction=f"Market capitalization summary card: {quant_proof.get('trough_valuation_or_revenue', 'Trough')}.",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.NONE,
            )
        )

        blocks.append(
            ScriptBlock(
                block_id=13,
                narrative_phase=NarrativePhase.RESOLUTION,
                teleprompter_text_arabic=(
                    "القصة دي مش مجرد سيرة ذاتية لشركة عابرة، دي جرس إنذار حقيقي لكل مدير تنفيذي "
                    "ورائد أعمال عربي بيخطط لمستقبل مؤسسته."
                ),
                performance_cue="Nod slowly, pivot shoulders toward the Masterclass transition.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.ON_SCREEN_TEXT,
                    generation_instruction="Section Transition: ماستركلاس حواديت بيزنس",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.NONE,
            )
        )

        # ---------------- 5. THE MASTERCLASS & 5 SHORTS (Blocks 14-18) ----------------
        blocks.append(
            ScriptBlock(
                block_id=14,
                narrative_phase=NarrativePhase.MASTERCLASS,
                teleprompter_text_arabic=(
                    f"نصل الآن إلى جوهر حلقتنا: الماستركلاس الأكاديمي. النظرية التي تحكمت في هذه النتيجة هي "
                    f"{theory}."
                ),
                performance_cue="Full authoritative posture, commanding tone, master teacher presence.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.FRAMEWORK_GRAPHIC,
                    generation_instruction=f"Full-screen theoretical framework breakdown for {theory}.",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.NONE,
            )
        )

        # In-Episode Short 3: The Strategic Recommendation
        blocks.append(
            ScriptBlock(
                block_id=15,
                narrative_phase=NarrativePhase.MASTERCLASS,
                teleprompter_text_arabic=zones.get(
                    "short_3_strategic_recommendation",
                    masterclass.get(
                        "actionable_takeaway",
                        "القاعدة الذهبية: الربحية التشغيلية لكل وحدة بيعية هي الأساس الصلب الذي يُبنى عليه أي توسع حقيقي.",
                    ),
                ),
                performance_cue="Lean in close, warm but intensely disciplined advisory delivery.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.ON_SCREEN_TEXT,
                    generation_instruction="Key Takeaway Card: الوصية الإدارية لرواد الأعمال",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.SHORT_3_START,
            )
        )

        blocks.append(
            ScriptBlock(
                block_id=16,
                narrative_phase=NarrativePhase.MASTERCLASS,
                teleprompter_text_arabic=(
                    "لو استفدت من التحليل ده، شارك الحلقة مع شريكك الإداري أو فريق عملك، "
                    "واشترك في القناة عشان يوصلك تشريح الأسبوع القادم من حواديت بيزنس.. أشوفكم على خير."
                ),
                performance_cue="Warm engaging smile, sign-off gesture, fade out.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.ON_SCREEN_TEXT,
                    generation_instruction="Outro screen with subscribe button and Hawadeet Business branding.",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.SHORT_3_END,
            )
        )

        # ---------------- GROUP B: BESPOKE ON-SET RAW TAKES (Blocks 17-18) ----------------
        # Short 4: Theory in Simple Language (Everyday Metaphor)
        blocks.append(
            ScriptBlock(
                block_id=17,
                narrative_phase=NarrativePhase.MASTERCLASS,
                teleprompter_text_arabic=zones.get(
                    "short_4_theory_simplified",
                    f"النظرية في دقيقة: كيف تفهم {theory} بمثال بسيط من واقع الحياة اليومية بعيداً عن التعقيدات الأكاديمية.",
                ),
                performance_cue="Energetic, conversational on-camera presence, natural illustrative hand gestures.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.FRAMEWORK_GRAPHIC,
                    generation_instruction="Simple visual metaphor illustration (9:16 vertical overlay).",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.SHORT_4_START,
            )
        )

        # Short 5: Current Trend Reflection
        blocks.append(
            ScriptBlock(
                block_id=18,
                narrative_phase=NarrativePhase.MASTERCLASS,
                teleprompter_text_arabic=zones.get(
                    "short_5_trend_reflection",
                    "كيف ينطبق هذا الدرس الإداري على موجة التحولات التكنولوجية والاستثمارية التي نعيشها اليوم في الشرق الأوسط.",
                ),
                performance_cue="Thought-provoking pause, direct inquiry into camera, forward-looking stance.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.ON_SCREEN_TEXT,
                    generation_instruction="Market Trend Callout Card (9:16 vertical overlay).",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.SHORT_5_START,
            )
        )

        # Lint all teleprompter texts for dialect purity
        lint_report = self.linter.lint_script_blocks(
            [{"block_id": b.block_id, "teleprompter_text_arabic": b.teleprompter_text_arabic} for b in blocks]
        )
        if not lint_report["passed"]:
            raise ValueError(f"Scriptwriter generated dialect violations: {lint_report}")

        # Assemble full script model
        script = ProductionScriptModel(
            schema_version="1.0",
            channel="Hawadeet Business",
            episode_metadata=EpisodeMetadata(
                pitch_id=pitch_id,
                working_title_arabic=f"كواليس لغز {company} | حواديت بيزنس",
                target_duration_minutes=target_duration,
            ),
            virtual_director_setup=vd_setup,
            script_blocks=blocks,
            seo_and_publishing_payload=SEOPublishingPayload(
                youtube_chapters=[
                    YouTubeChapter(timestamp_marker="block_1", chapter_title_arabic="المقدمة واللغز الافتتاحي"),
                    YouTubeChapter(timestamp_marker="block_4", chapter_title_arabic="البداية وفخ النمو السريع"),
                    YouTubeChapter(timestamp_marker="block_7", chapter_title_arabic="الصدام الاستراتيجي وحرق الكاش"),
                    YouTubeChapter(timestamp_marker="block_11", chapter_title_arabic="سقوط التقييم وهيكلة الديون"),
                    YouTubeChapter(timestamp_marker="block_14", chapter_title_arabic="ماستركلاس حواديت بيزنس والوصية الإدارية"),
                ],
                suggested_video_tags=[
                    "حواديت بيزنس",
                    "يحيى",
                    company,
                    theory,
                    "إدارة الأعمال",
                    "ريادة الأعمال",
                    "اقتصاد",
                    "استراتيجية",
                ],
            ),
        )
        return script

    def compile_and_save(
        self,
        dossier_path: Optional[Path] = None,
        output_path: Optional[Path] = None,
        target_duration: int = 25,
    ) -> Path:
        """Read dossier, generate validated production script, and save to JSON."""
        repo_root = Path(__file__).resolve().parent.parent.parent
        src_dossier_json = repo_root / ".specify" / "case_dossier.json"
        target_file = output_path or self.default_output_path

        if not src_dossier_json.exists():
            # If json doesn't exist, check markdown or trigger research
            raise FileNotFoundError(f"Case dossier json not found at {src_dossier_json}. Run research agent first.")

        with open(src_dossier_json, "r", encoding="utf-8") as f:
            dossier_data = json.load(f)

        script_model = self.generate_script(dossier_data, target_duration=target_duration)
        script_dict = script_model.model_dump(mode="json")

        # Validate against JSON schema
        is_valid, error = self.validator.validate_script(script_dict)
        if not is_valid:
            raise ValueError(f"Production script failed schema validation: {error}")

        target_file.parent.mkdir(parents=True, exist_ok=True)
        with open(target_file, "w", encoding="utf-8") as f:
            json.dump(script_dict, f, ensure_ascii=False, indent=2)

        logger.info(f"Production script successfully generated: {target_file}")
        return target_file


def main() -> None:
    parser = argparse.ArgumentParser(description="Hawadeet Business Scriptwriter Agent")
    parser.add_argument("--dossier", type=str, default=None, help="Path to case dossier JSON")
    parser.add_argument("--output", type=str, default=None, help="Output production script JSON path")
    parser.add_argument("--duration", type=int, default=25, help="Target duration in minutes")
    args = parser.parse_args()

    agent = ScriptwriterAgent()
    out = agent.compile_and_save(
        dossier_path=Path(args.dossier) if args.dossier else None,
        output_path=Path(args.output) if args.output else None,
        target_duration=args.duration,
    )
    print(f"SUCCESS: Production script generated and verified at {out}")


if __name__ == "__main__":
    main()
