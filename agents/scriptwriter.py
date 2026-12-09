"""Scriptwriter Agent: Chief Showrunner & Master Docuseries Dramatist for Hawadeet Business.

Powered by Google Gemini 1.5 Pro (ModelTier.PRO).

Responsibilities:
- Drafts masterclass investigative mystery documentaries adhering to the 5-Act narrative arc.
- Enforces the South Park "Therefore / But" causality engine to kill episodic fatigue.
- Injects non-fiction corporate plot twists (Arch-Rival Bailouts, Boardroom Coups, Footnote Frauds).
- Sustains psychological curiosity gaps and nested open loops every 180 seconds.
- Enforces sophisticated Egyptian Arabic ("عامية المثقفين") without street slang or robotic MSA.
- Binds skill query_channel_memory(keyword) to weave serial callbacks across episodes.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from core.api_handler import GeminiAPIHandler, ModelTier
from core.exemplar_loader import ExemplarLoader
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
from studio.storytelling.causality_linter import CausalityLinter, CausalityReport
from studio.storytelling.narrative_architect import (
    ActStructure,
    MysteryDocuseriesScript,
    NarrativeArchitect,
)
from studio.storytelling.plot_twist_engine import (
    PlotTwistArchetype,
    PlotTwistBeat,
    PlotTwistEngine,
)
from studio.utils.dialect_linter import DialectLinter
import tools.skills as skills

logger = logging.getLogger("studio.agents.scriptwriter")

SCRIPTWRITER_SYSTEM_PROMPT = """You are the Lead Showrunner and Master Docuseries Scriptwriter for Hawadeet Business (حواديت بيزنس), powered by Google Gemini 1.5 Pro.
You report directly to Founder, Executive Host & Lead Strategist Dr. Yahya Gaber.

Your Core Storytelling Mandates:
1. The Paradox Hook & Proportional Runtime Weights: Never start with dry history. Open with an irreconcilable contradiction in the first 30 seconds (<= 65 words). Follow Proportional Narrative Weights across any 14-25 min runtime: Act 1 HOOK (8-10%), Act 2 GENESIS (20%), Act 3 CORE_ARC (45%), Act 4 RESOLUTION (15% - shows WHAT happened while withholding the deeper strategic WHY), Act 5 MASTERCLASS VERDICT (10%, 90-120 seconds max).
2. The "Therefore / But" Rule: Zero linear chronological stacking ("وبعدين" / "ثم حدث"). Every beat must be propelled by "وبالتالي" (consequence) or "لكن" (conflict/twist).
3. The Plot Twist Climax: Every case study has a dramatic turning point (an arch-rival writing a secret check, a CEO executed in a 2:00 AM boardroom coup, or a fraud hidden in an SEC footnote).
4. The Double-Loop Retention Law: Never close Curiosity Loop A until Curiosity Loop B is already open in the viewer's mind.
5. The Interwoven Micro-Insight Law: Weave 60% of the MBA/DBA strategic insights INSIDE the dramatic turning points of Acts 2-4 so Act 5 is a punchy 90-120 second boardroom knockout rather than a slow 5-minute lecture.
6. The Abrupt High-Impact Ending Law: Ban outro throat-clearing ("وبكده نكون وصلنا لنهاية حلقتنا...", "متنسوش اللايك والسبسكرايب"). End on the razor-sharp `boardroom_takeaway_ar` and a 5-second bridge to the next episode or 2-Page Executive Tear-Sheet.
7. Voice & 100% Content, 0% Self-Intro Rule: Write in authentic Egyptian "Boardroom Ammiya" (لغة القعدة التنفيذية)—the sharp, natural executive Egyptian spoken by founders, CEOs, and GMs in Cairo. Strictly ban stiff translated English ("فشل ذريع", "التمسك الأعمى بالخطة المسبقة", "الاستراتيجية الناشئة من السوق", "نقطة التحول الاستراتيجية", "التبني من أسفل لأعلى"); instead write "الخطة لبست في الحيط، والكاش كان بيتحرق والعداد بيعد على الفاضي", "عناد الإدارة لما تقفل دماغها على خطة مكتوبة على الورق في التكييف والواقع في الشارع بيقول عكس كده", "الفرصة اللي بتطلعلك من قلب الزبون في الشارع وإنت مش عامل حسابها", "اللحظة اللي قلبت الترابيزة وأنقذت الشركة من القفل", and "دخلوا للشركة من باب الموظفين الصغيرين لحد ما الإدارة لقت نفسها مضطرة تشتري". ALWAYS open 100% inside the scene (zero personal biography, years of experience, digital transformation background, or Dr. title)."""


class ScriptwriterAgent:
    """Masterclass Investigative Docuseries Scriptwriter Agent for Hawadeet Business."""

    def __init__(
        self,
        api_handler: Optional[GeminiAPIHandler] = None,
        model: Optional[str] = None,
        schemas_dir: Optional[Path] = None,
    ):
        self.api_handler = api_handler or GeminiAPIHandler()
        # Strictly locked to ModelTier.PRO for deep narrative reasoning
        self.model = model or os.getenv("SCRIPTWRITER_MODEL", ModelTier.PRO.value)
        self.system_prompt = SCRIPTWRITER_SYSTEM_PROMPT
        self.narrative_architect = NarrativeArchitect()
        self.twist_engine = PlotTwistEngine()
        self.causality_linter = CausalityLinter()
        self.exemplar_loader = ExemplarLoader()
        self.validator = SchemaValidator(schemas_dir)
        self.linter = DialectLinter()
        repo_root = Path(__file__).resolve().parent.parent
        self.default_output_path = repo_root / ".specify" / "production_script.json"

    def brainstorm_bespoke_narrative_angle(
        self,
        topic: str,
        dossier: Optional[Dict[str, Any]] = None,
        kaizen_directives: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        ModelTier.PRO Writers' Room Creative Debate:
        Debates 3 distinct storytelling lenses, critiques clichés, and selects the most
        emotionally gripping narrative arc, pacing rhythm, and plot-twist reveal.
        """
        dossier = dossier or {}
        framework = dossier.get("core_theory_or_framework", "Strategic Management")
        twist = self.twist_engine.select_twist_for_topic(topic)

        debate_prompt = f"""{self.system_prompt}

WRITERS' ROOM CREATIVE DEBATE for "{topic}" (Framework: {framework}):
Kaizen Directives: {json.dumps(kaizen_directives or {}, ensure_ascii=False)}

Debate 3 distinct storytelling lenses from:
- The Strategic Duel
- The Comeback Miracle
- The Blind-Spot Tragedy
- The Heist/Pivot
- In Media Res Mystery

Critique predictable documentary clichés for "{topic}", then select the winning lens, pacing rhythm, and dramatic plot twist reveal.
Return STRICTLY valid JSON:
{{
  "debated_lenses": [
    {{"lens": "<lens 1>", "strength": "<why it works>", "cliche_risk": "<what to avoid>"}},
    {{"lens": "<lens 2>", "strength": "<why it works>", "cliche_risk": "<what to avoid>"}},
    {{"lens": "<lens 3>", "strength": "<why it works>", "cliche_risk": "<what to avoid>"}}
  ],
  "selected_lens": "<winning lens>",
  "pacing_rhythm": "<bespoke pacing prescription>",
  "plot_twist_reveal": "<how to stage the climax reveal>",
  "cliches_eliminated": ["<cliche 1>", "<cliche 2>"]
}}"""

        if not getattr(self.api_handler.rate_limiter, "test_mode", False) and self.api_handler.api_key:
            try:
                raw = self.api_handler.call_gemini(
                    prompt=debate_prompt,
                    model=self.model,
                    system_instruction=self.system_prompt,
                    generation_config={"temperature": 0.45},
                )
                parsed = skills._extract_json_payload(raw)
                if isinstance(parsed, dict) and parsed.get("selected_lens"):
                    return parsed
            except Exception as exc:
                logger.warning("Writers' Room PRO debate fallback (%s)", exc)

        return {
            "debated_lenses": [
                {"lens": "In Media Res Mystery", "strength": "Immediate 30-second paradox hook", "cliche_risk": "Avoid spoiling the twist too early"},
                {"lens": "The Blind-Spot Tragedy", "strength": "Exposes human hubris inside the boardroom", "cliche_risk": "Avoid dry chronological timeline dumping"},
                {"lens": "The Strategic Duel", "strength": "High-contrast rivalry between two executives", "cliche_risk": "Avoid painting one side as cartoonish"},
            ],
            "selected_lens": "In Media Res Mystery" if "fail" not in topic.lower() else "The Blind-Spot Tragedy",
            "pacing_rhythm": "Fast cold-open paradox (0:00–0:45) -> Escalating Therefore/But reversals -> Quiet boardroom climax pause -> Sharp MBA takeaway.",
            "plot_twist_reveal": f"{twist.title_arabic}: {twist.the_reveal_climax}",
            "cliches_eliminated": [
                "Starting with the founder's birth year or dictionary definition",
                "Linear 'and then' chronological summaries",
            ],
        }

    def query_channel_memory(self, keyword: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Skill binding: query past episodes for callbacks and serial continuity."""
        logger.info("Querying channel memory for callback: '%s'", keyword)
        return skills.query_channel_memory(keyword, top_k=top_k)

    def generate_script(
        self,
        dossier: Optional[Dict[str, Any]] = None,
        kaizen_directive: Optional[Dict[str, Any]] = None,
        *,
        dossier_data: Optional[Dict[str, Any]] = None,
        target_duration: Optional[int] = None,
        packaging_promise: Optional[Dict[str, Any]] = None,
        yahya_voice_dna: Optional[Dict[str, Any]] = None,
        kaizen_directives: Optional[Dict[str, Any]] = None,
        previous_guardian_critique: Optional[Dict[str, Any]] = None,
    ) -> Any:
        """Generate full documentary script (dict) or ProductionScriptModel when target_duration/dossier_data is supplied."""
        merged_kaizen = kaizen_directives or kaizen_directive
        if dossier_data is not None or target_duration is not None:
            return self.generate_production_script_model(
                dossier_data=dossier_data if dossier_data is not None else (dossier or {}),
                target_duration=target_duration or 25,
                packaging_promise=packaging_promise,
                yahya_voice_dna=yahya_voice_dna,
                kaizen_directives=merged_kaizen,
                previous_guardian_critique=previous_guardian_critique,
            )
        dossier = dossier or {}
        topic = dossier.get("topic") or dossier.get("company_or_case_study", "Corporate Strategy")
        framework = dossier.get("core_theory_or_framework", "Competitive Moats & Disruption")

        # 1. Writers' Room Creative Debate & Plot Twist Selection
        writers_room_angle = self.brainstorm_bespoke_narrative_angle(
            topic=topic,
            dossier=dossier,
            kaizen_directives=merged_kaizen,
        )
        twist = self.twist_engine.select_twist_for_topic(topic)

        # 2. Query historical channel callbacks
        callbacks = self.query_channel_memory(topic)
        callback_note = f"مستنداً إلى ما طرحناه سابقاً في حلقة {callbacks[0]['title']}" if callbacks else ""

        narrative_benchmarks = self.exemplar_loader.get_narrative_few_shot_block()
        voice_dna_block = json.dumps(yahya_voice_dna, ensure_ascii=False) if yahya_voice_dna else "غير متاح"
        packaging_block = json.dumps(packaging_promise, ensure_ascii=False) if packaging_promise else "غير متاح"
        critique_block = json.dumps(previous_guardian_critique, ensure_ascii=False) if previous_guardian_critique else "لا يوجد"

        # 3. Formulate deep reasoning prompt for Gemini 1.5 Pro
        prompt = f"""اكتب سكريبت حلقة وثائقية استقصائية جديدة لحواديت بيزنس مع د. يحيى جابر.
الموضوع: {topic}
إطار العمل الاستراتيجي: {framework}
الزاوية السردية المختارة من غرفة الكتاب: {writers_room_angle.get('selected_lens')} ({writers_room_angle.get('pacing_rhythm')})
وعد التغليف في أول 30 ثانية (Packaging Promise): {packaging_block}
البصمة الصوتية للدكتور يحيى (Voice-DNA - ادمج التشبيه والعبارات الحرفية بعفوية): {voice_dna_block}
توجيه الكايزن: {merged_kaizen or 'لا يوجد'}
ملاحظات الجارديان السابقة: {critique_block}
الربط بالحلقات السابقة: {callback_note}

{narrative_benchmarks}

قواعد السرد الإلزامية:
1. البداية بالمعضلة المتناقضة (The Paradox Hook) في أول 30 ثانية مع الوفاء بوعد الصورة المصغرة والعنوان.
2. تطبيق قاعدة (Therefore / But): استخدم 'وبالتالي' للنتائج و'لكن' للصدمات والعقبات، وتجنب السرد الزمني الخطي 'وبعدين'.
3. إدماج الحبكة الدرامية الكبرى (Plot Twist): {twist.title_arabic} - {twist.the_reveal_climax}.
4. اللغة: عامية راقية ذكية (عامية المثقفين) - نبرة أستاذ جامعي ومستشار استراتيجي.
5. ختام الماستركلاس: تفكيك نظرية {framework} وتقديم 3 نصائح تنفيذية لرواد الأعمال العرب."""

        full_prompt = f"{self.system_prompt}\n\nTask:\n{prompt}"
        response_text = self.api_handler.call_gemini(
            prompt=full_prompt,
            model=self.model,
            system_instruction=self.system_prompt,
            generation_config={"temperature": 0.35},
        )

        # 4. Adversarial Self-Correction Reflexion Loop with GuardianAgent (up to 2 turns)
        from agents.guardian import GuardianAgent
        guardian = GuardianAgent(api_handler=self.api_handler)
        script_id = f"SCRIPT-{abs(hash(topic)) % 10000:04d}"
        revision_turns = 0

        def _build_audit_payload(text_body: str) -> Dict[str, Any]:
            paragraphs = [p.strip() for p in text_body.split("\n\n") if p.strip()]
            blocks = [
                {
                    "block_id": idx + 1,
                    "text": p,
                    "visual_prompt": "Archival documentary footage & SEC filing motion graphic",
                }
                for idx, p in enumerate(paragraphs)
            ] or [{
                "block_id": 1,
                "text": text_body,
                "visual_prompt": "Archival documentary footage & SEC filing motion graphic",
            }]
            return {"content": text_body, "blocks": blocks}

        audit_report = guardian.audit_production_script(_build_audit_payload(response_text), script_id=script_id)
        for _turn in range(2):
            if audit_report.approved or not audit_report.mandatory_edits:
                break
            revision_turns += 1
            edits_text = "\n".join(f"- {edit}" for edit in audit_report.mandatory_edits)
            rewrite_prompt = f"""قم بمراجعة وتنقيح السكريبت التالي بناءً على ملاحظات المدقق القانوني والأكاديمي (The Guardian Agent) مع الحفاظ الكامل على الحبكة الدرامية وأسلوب 'وبالتالي / لكن' وعامية المثقفين المصرية الراقية:

تعديلات الجارديان الإلزامية:
{edits_text}

السكريبت الحالي المطلوب تنقيحه:
{response_text}

أعد كتابة السكريبت كاملاً بعد معالجة جميع الملاحظات القانونية والأكاديمية واللغوية أعلاه وتضمين الإطار الأكاديمي ({framework}) بوضوح."""
            try:
                rewritten = self.api_handler.call_gemini(
                    prompt=rewrite_prompt,
                    model=self.model,
                    system_instruction=self.system_prompt,
                    generation_config={"temperature": 0.3},
                )
                if isinstance(rewritten, str) and rewritten.strip():
                    response_text = rewritten.strip()
            except Exception as exc:
                logger.warning("Scriptwriter Guardian reflexion rewrite turn %d failed: %s", revision_turns, exc)
                break
            audit_report = guardian.audit_production_script(_build_audit_payload(response_text), script_id=script_id)

        # 5. Lint final revised script for causality
        causality = self.causality_linter.lint_text(response_text)

        return {
            "title": f"كواليس {topic} | حواديت بيزنس",
            "writers_room_angle": writers_room_angle,
            "plot_twist": {
                "archetype": twist.archetype.value,
                "title": twist.title_arabic,
                "reveal": twist.the_reveal_climax,
            },
            "callbacks_used": [c["title"] for c in callbacks],
            "kaizen_applied": bool(merged_kaizen),
            "causality_score": causality.causality_score,
            "causality_report": {
                "score": causality.causality_score,
                "causal_count": causality.causal_count,
                "conflict_count": causality.conflict_count,
                "weak_count": causality.weak_count,
                "recommendations": causality.recommendations,
            },
            "guardian_audit": {
                "approved": audit_report.approved,
                "societal_value_passed": audit_report.societal_value_passed,
                "fair_use_passed": (
                    audit_report.fair_use_audit.all_broll_open_source
                    and audit_report.fair_use_audit.founder_portraits_static_slideshow
                ),
                "mandatory_edits": list(audit_report.mandatory_edits),
                "defamation_flags_count": len(audit_report.defamation_flags),
                "revision_turns": revision_turns,
            },
            "script_text": response_text,
        }

    def create_5act_mystery_blueprint(
        self,
        topic: str,
        core_framework: str = "Corporate Strategy & Disruption",
        financial_metric_shock: Optional[str] = None,
    ) -> MysteryDocuseriesScript:
        """Construct full 5-act mystery docuseries beat sheet with timing and performance cues."""
        return self.narrative_architect.build_docuseries_blueprint(
            topic_or_company=topic,
            core_framework=core_framework,
            financial_metric_shock=financial_metric_shock,
        )

    def lint_script_causality(self, script_text_or_blocks: Any) -> CausalityReport:
        """Apply South Park Therefore/But rule to detect and eliminate linear lazy writing."""
        if isinstance(script_text_or_blocks, list):
            return self.causality_linter.lint_blocks(script_text_or_blocks)
        return self.causality_linter.lint_text(str(script_text_or_blocks))

    def get_plot_twist_archetype(self, topic_or_company: str) -> PlotTwistBeat:
        """Retrieve the ideal dramatic business reversal archetype."""
        return self.twist_engine.select_twist_for_topic(topic_or_company)

    def generate_production_script_model(
        self,
        dossier_data: Dict[str, Any],
        target_duration: int = 25,
        packaging_promise: Optional[Dict[str, Any]] = None,
        yahya_voice_dna: Optional[Dict[str, Any]] = None,
        kaizen_directives: Optional[Dict[str, Any]] = None,
        previous_guardian_critique: Optional[Dict[str, Any]] = None,
    ) -> ProductionScriptModel:
        """Synthesize structured schema-validated ProductionScriptModel blocks from case dossier."""
        company = dossier_data.get("company_or_case_study", "Company")
        pitch_id = dossier_data.get("pitch_id", "PITCH-2026-UNKNOWN")
        theory = dossier_data.get("core_theory_or_framework", "Strategic Theory")
        quant_proof = dossier_data.get("quantitative_financial_proof", {})
        zones = dossier_data.get("micro_content_extraction_zones", {})
        masterclass = dossier_data.get("framework_application_masterclass", {})

        # Decoupled: VirtualDirectorAgent runs sequentially AFTER GuardianAgent approves the script.
        vd_setup = VirtualDirectorSetup(
            lighting_schematic="Pending post-Guardian VirtualDirectorAgent 45-degree COOPIC key/fill schematic.",
            wardrobe_suggestion="Navy blue or charcoal tailored blazer over crisp open-collar shirt.",
            global_pacing_notes="Pending post-Guardian VirtualDirectorAgent DirectorCueSheet emotional pacing score.",
        )

        promise_hook = ""
        if isinstance(packaging_promise, dict):
            promise_hook = str(
                packaging_promise.get("hook_arabic")
                or packaging_promise.get("title_ar")
                or packaging_promise.get("first_30s_payoff")
                or ""
            ).strip()

        dna_metaphor = ""
        dna_punchlines: List[str] = []
        dna_takeaway = ""
        if isinstance(yahya_voice_dna, dict):
            dna_metaphor = str(yahya_voice_dna.get("signature_metaphor_ar", "")).strip()
            dna_punchlines = [str(p).strip() for p in (yahya_voice_dna.get("verbatim_punchlines") or []) if str(p).strip()]
            dna_takeaway = str(yahya_voice_dna.get("boardroom_takeaway_ar", "")).strip()

        opening_line = (
            f"أهلاً بيك في حلقة جديدة من حواديت بيزنس.. النهاردة هنفتح مع بعض واحدة من أكثر الدفاتر إثارة في عالم الشركات: "
            f"قصة صعود وسقوط {company}."
        )
        if promise_hook:
            opening_line = f"{promise_hook} — {opening_line}"

        metaphor_bridge = (
            f" {dna_metaphor}."
            if dna_metaphor
            else ""
        )
        punchline_1 = f" {dna_punchlines[0]}." if len(dna_punchlines) >= 1 else ""
        punchline_2 = f" {dna_punchlines[1]}." if len(dna_punchlines) >= 2 else ""

        blocks: List[ScriptBlock] = [
            ScriptBlock(
                block_id=1,
                narrative_phase=NarrativePhase.HOOK,
                teleprompter_text_arabic=opening_line,
                performance_cue="Direct gaze into lens, professional authoritative posture, slight welcoming nod.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.ON_SCREEN_TEXT,
                    generation_instruction=f"Title card: حواديت بيزنس | كواليس قصة {company}",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.SHORT_1_START,
            ),
            ScriptBlock(
                block_id=2,
                narrative_phase=NarrativePhase.HOOK,
                teleprompter_text_arabic=zones.get(
                    "short_1_hook_catalyst",
                    "كيف تحولت شركة انطلقت بتقييم هائل إلى أزمة سيولة خانقة في بضعة أشهر فقط؟",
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
            ),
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
            ),
            ScriptBlock(
                block_id=4,
                narrative_phase=NarrativePhase.GENESIS,
                teleprompter_text_arabic=(
                    "عشان نفهم اللحظة اللي انكسر فيها الميزان، لازم نرجع للبداية الأولى. "
                    "فكرة المشروع بدأت كحل ذكي لمشكلة يومية حقيقية كان بيعاني منها ملايين المستخدمين."
                ),
                performance_cue="Relaxed posture, narrative storytelling cadence, hands comfortably clasped.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.B_ROLL,
                    generation_instruction="Historical archival footage or founding era team photographs.",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.NONE,
            ),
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
            ),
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
            ),
            ScriptBlock(
                block_id=7,
                narrative_phase=NarrativePhase.CORE_ARC,
                teleprompter_text_arabic=(
                    "دخلت الشركة مرحلة التوسع الدولي العنيف، واعتمدت على حرق السيولة النقدية بمعدلات قياسية "
                    "لإزاحة المنافسين والسيطرة على الحصص السوقية."
                ),
                performance_cue="Intense delivery, lean forward on the desk, crisp hand gestures cutting through air.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.B_ROLL,
                    generation_instruction="Global expansion map animation highlighting rapid geographic blitzscaling.",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.SHORT_2_START,
            ),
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
            ),
            ScriptBlock(
                block_id=9,
                narrative_phase=NarrativePhase.CORE_ARC,
                teleprompter_text_arabic=(
                    f"هنا اصطدم النموذج بنظرية {theory}. لما تكلفة الاستحواذ على العميل تتجاوز القيمة الدائمة للعميل، "
                    f"كل عملية بيع جديدة بتتحول لنزيف نقدي بدلاً من مكسب تشغيلي.{metaphor_bridge}{punchline_1}"
                ),
                performance_cue="Step back to wider perspective, measured pedagogical explanation.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.FRAMEWORK_GRAPHIC,
                    generation_instruction="Unit Economics formula infographic: LTV vs CAC comparison.",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.NONE,
            ),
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
            ),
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
            ),
            ScriptBlock(
                block_id=12,
                narrative_phase=NarrativePhase.RESOLUTION,
                teleprompter_text_arabic=(
                    "القيمة السوقية هوت من أرقامها الفلكية إلى جزء يسير، تاركة دروساً لا تُنسى "
                    "في دفاتر كليات إدارة الأعمال العالمية."
                ),
                performance_cue="Reflective pause, quiet authority, steady eye contact.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.CHART,
                    generation_instruction=f"Market capitalization summary card: {quant_proof.get('trough_valuation_or_revenue', 'Trough')}.",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.NONE,
            ),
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
            ),
            ScriptBlock(
                block_id=14,
                narrative_phase=NarrativePhase.MASTERCLASS,
                teleprompter_text_arabic=(
                    f"نصل الآن إلى جوهر حلقتنا: الماستركلاس الأكاديمي. النظرية التي تحكمت في هذه النتيجة هي {theory}."
                ),
                performance_cue="Full authoritative posture, commanding tone, master teacher presence.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.FRAMEWORK_GRAPHIC,
                    generation_instruction=f"Full-screen theoretical framework breakdown for {theory}.",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.NONE,
            ),
            ScriptBlock(
                block_id=15,
                narrative_phase=NarrativePhase.MASTERCLASS,
                teleprompter_text_arabic=(
                    zones.get(
                        "short_3_strategic_recommendation",
                        masterclass.get(
                            "actionable_takeaway",
                            "القاعدة الذهبية: الربحية التشغيلية لكل وحدة بيعية هي الأساس الصلب الذي يُبنى عليه أي توسع حقيقي.",
                        ),
                    )
                    + (f" {dna_takeaway}." if dna_takeaway else "")
                    + punchline_2
                ),
                performance_cue="Lean in close, warm but intensely disciplined advisory delivery.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.ON_SCREEN_TEXT,
                    generation_instruction="Key Takeaway Card: الوصية الإدارية لرواد الأعمال",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.SHORT_3_START,
            ),
            ScriptBlock(
                block_id=16,
                narrative_phase=NarrativePhase.MASTERCLASS,
                teleprompter_text_arabic=(
                    f"{dna_takeaway or 'القرار الاستراتيجي الحقيقي بيتقاس بالانضباط في الأرقام قبل الطموح'}. "
                    "ملخص مجلس الإدارة الكامل للحلقة مستنيك في أول تعليق، والحلقة الجاية هنفتح ملف أخطر."
                ),
                performance_cue="Sharp, decisive boardroom close; direct lens lock, zero outro throat-clearing.",
                visual_asset_prompt=VisualAssetPrompt(
                    asset_type=AssetType.ON_SCREEN_TEXT,
                    generation_instruction="Abrupt high-impact end card: 2-Page Executive Tear-Sheet + Next Episode bridge.",
                ),
                shorts_extraction_marker=ShortsExtractionMarker.SHORT_3_END,
            ),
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
            ),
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
            ),
        ]

        lint_report = self.linter.lint_script_blocks(
            [{"block_id": b.block_id, "teleprompter_text_arabic": b.teleprompter_text_arabic} for b in blocks]
        )
        if not lint_report["passed"]:
            raise ValueError(f"Scriptwriter generated dialect violations: {lint_report}")

        return ProductionScriptModel(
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

    def compile_and_save(
        self,
        dossier_path: Optional[Path] = None,
        output_path: Optional[Path] = None,
        target_duration: int = 25,
        packaging_promise: Optional[Dict[str, Any]] = None,
        yahya_voice_dna: Optional[Dict[str, Any]] = None,
        kaizen_directives: Optional[Dict[str, Any]] = None,
        previous_guardian_critique: Optional[Dict[str, Any]] = None,
    ) -> Path:
        """Read dossier, generate validated production script, and save to JSON."""
        repo_root = Path(__file__).resolve().parent.parent
        src_dossier_json = Path(dossier_path) if dossier_path else (repo_root / ".specify" / "case_dossier.json")
        if src_dossier_json.suffix.lower() != ".json":
            src_dossier_json = src_dossier_json.with_suffix(".json")
        target_file = output_path or self.default_output_path

        if not src_dossier_json.exists():
            raise FileNotFoundError(f"Case dossier json not found at {src_dossier_json}. Run research agent first.")

        with open(src_dossier_json, "r", encoding="utf-8") as f:
            dossier_data = json.load(f)

        script_model = self.generate_production_script_model(
            dossier_data,
            target_duration=target_duration,
            packaging_promise=packaging_promise,
            yahya_voice_dna=yahya_voice_dna,
            kaizen_directives=kaizen_directives,
            previous_guardian_critique=previous_guardian_critique,
        )
        script_dict = script_model.model_dump(mode="json")

        is_valid, error = self.validator.validate_script(script_dict)
        if not is_valid:
            raise ValueError(f"Production script failed schema validation: {error}")

        target_file.parent.mkdir(parents=True, exist_ok=True)
        with open(target_file, "w", encoding="utf-8") as f:
            json.dump(script_dict, f, ensure_ascii=False, indent=2)

        logger.info("Production script successfully generated: %s", target_file)
        return target_file

    def generate_weekly_dual_3min_shorts(
        self,
        episode_topic: str,
        core_framework: str = "Mintzberg's Deliberate vs. Emergent Strategy",
        main_thumbnail_path: str = "media/season0_launch/ep1_honda/v2/concept_1_forensic_banner.jpg",
        endscreen_mp4_path: str = "media/season0_launch/ep1_honda/shorts/branded_endscreen.mp4",
    ) -> Dict[str, Any]:
        """Generate 2 complete standalone 3-minute (150-180s, ~380-420 words) vertical Shorts in Egyptian Boardroom Ammiya."""
        topic_clean = (episode_topic or "Honda").strip()
        framework_clean = (core_framework or "Mintzberg's Deliberate vs. Emergent Strategy").strip()
        is_honda = ("honda" in topic_clean.lower()) or ("هوندا" in topic_clean)

        if is_honda:
            s1_hook = (
                "لو قعدت مع أي مدير أو صاحب شركة في مصر أو الخليج وسألته: إيه أكبر غلطة كلفت شركتك فلوس؟ "
                "مستحيل يقولك إننا مكنش عندنا خطة.. بالعكس، الكارثة دايماً بتبدأ لما يكون عندك خطة شكلها حلو أوي في البرزنتيشن، "
                "بس الفريق قافل دماغه عليها ومش شايف إن الزبون في الشارع عايز حاجة تانية خالص!"
            )
            s1_body = (
                "الحكاية دي بتحصل كل يوم في أكبر شركات المنطقة، وبتتلخص في فرق بسيط جداً حطه البروفيسور هنري مينتزبرج بين حاجتين: "
                "الخطة المتعمدة اللي إنت كتبتها في التكييف في بداية السنة، والفرصة اللي بتطلعلك من قلب الزبون في الشارع وإنت مش عامل حسابها. "
                "المشكلة مش إنك تخطط؛ المشكلة إن الخطة تتحول لسجن. وعشان تحمي شركتك من الفخ ده من أول الأسبوع الجاي، في ٣ قواعد عملية تقدر تطبقها مع التيم بتاعك فوراً.\n\n"
                "القاعدة الأولى: اكسر فخ الخطة المقدسة. في شركات كتير، لما الخطة بتلبس في الحيط والكاش بيتحرق، "
                "المديرين في الوسط بيخافوا يطلعوا يقولوا للإدارة العليا إن الفرضية غلط؛ وبالتالي بيبدأوا يجملوا الأرقام في التقارير الأسبوعية "
                "عشان شكل الباوربوينت يفضل مظبوط، والعداد بيفضل يعد على الفاضي من السيولة. دورك كصاحب شركة أو مدير عام إنك تفصل بين خطة العمل وكرامة الفريق، "
                "وتكافئ أول واحد يرفع إيده ويقولك إن السوق رفض المنتج الفلاني بدل ما تستنى لما الخزنة تفضى خالص والقرار يبقى خروج من السوق.\n\n"
                "القاعدة التانية: ارصد إشارات الزبون غير المقصودة. فريق المبيعات وخدمة العملاء عندك كل يوم بيسمعوا شكاوى أو طلبات غريبة من الزباين، "
                "بس غالباً بيرموها في الدرج عشان مش مكتوبة في الكتالوج الرسمي أو التارجت الشهري. درب فريقك من يوم الإثنين الجاي يعمل قائمة أسبوعية "
                "بكل طلب غريب الزبون سأل عليه، أو أي طريقة مختلفة الزبون بيستخدم بيها منتجك؛ لأن ساعات كتير المنتج الجانبي الصغير اللي إنت متجاهله "
                "بيكون هو طوق النجاة الحقيقي اللي السوق مستنيه وعايز يدفع فيه فلوس حالا ومستعد يرشحه لغيره.\n\n"
                "القاعدة التالتة: خصص قاعدة العشرين في المية للتجارب الميدانية. متضغطش كل السيولة والمجهود في خطة واحدة جامدة على الورق. "
                "خلي دايماً ٨٠٪ من الميزانية شغال بكفاءة على شغلك الأساسي المستقر، لكن سيب ٢٠٪ كاش وموارد مرنة تختبر بيها الأفكار اللي بتطلع من الشارع بسرعة وبأقل تكلفة. "
                "لو الفكرة سمعت مع الزباين، تنقلها فوراً للخطة الرئيسية، ولو فشلت تقفلها في أسبوعين من غير ما تهز استقرار الشركة أو رواتب الفريق."
            )
            s1_cta = (
                "لو عايز تشوف إزاي غلطة زي دي كانت هتفلس شركة هوندا في أمريكا سنة ٥٩ لولا إنهم غيروا خطتهم في آخر لحظة.. "
                "شوف الحلقة الكاملة على قناة Business حواديت على يوتيوب، اللينك قدامك على الشاشة!"
            )

            s2_hook = (
                "عارف إيه الرابط بين اللي بيحصل النهاردة في حرب الذكاء الاصطناعي والـ ١٠ مليار دولار اللي آبل حرقتهم في مشروع عربية آبل قبل ما تلغيه.. "
                "وبين اللي حصل لشركة هوندا في شوارع كاليفورنيا سنة ١٩٥٩؟ "
                "الاتنين بيحكوا نفس القاعدة اللي بتفرق بين شركة بتقفل وشركة بتركب السوق!"
            )
            s2_body = (
                "بص حواليك في سوق التكنولوجيا النهاردة هتلاقي أغرب نموذجين لإدارة الاستراتيجية تحت الضغط، "
                "والاتنين كأنهم بيعيدوا نفس المسرحية اللي حصلت في لوس أنجلوس من أكتر من ستين سنة.\n\n"
                "النموذج الأول هو شركة OpenAI في نوفمبر ٢٠٢٢. الناس النهاردة فاكرة إن ChatGPT نزل من يومه الأول كخطة عبقرية مرسومة بالمسطرة "
                "عشان يكسر جوجل ويستحوذ على العالم.. لكن الحقيقة اللي قيادات الشركة نفسها حكتها كانت عكس كده تماماً! "
                "المهندسين كانوا مركزين على نماذج أكبر ومشاريع تانية للشركات والمطورين، وطلعوا ChatGPT في آخر اللحظة كأداة تجريبية جانبية وبسيطة مجانية "
                "عشان ياخدوا رأي الباحثين في الأخطاء، وحتى الاسم وقتها مكانش تسويقي أو مفهوم للجمهور العام أصلاً. "
                "لكن في خمس أيام بس، مليون مستخدم دخلوا واستخدموه يومياً، وفي شهرين وصلوا لمية مليون مستخدم في أسرع انتشار في التاريخ! "
                "القيادة وقتها معندتش ومقالتش ده مش في الخطة السنوية بتاعة مجلس الإدارة؛ بالعكس، قلبوا الترابيزة فوراً، "
                "ووجهوا كل السيرفرات والميزانية والمواهب ورا الفرصة اللي الزبون اختارها بإيده في الشارع، زي ما هوندا سمعت لنداء السكوتر الصغير اللي الناس جريت وراهم عشانه.\n\n"
                "على الناحية التانية تماماً، عندك النموذج التاني: شركة آبل ومشروع العربية الكهربائية المعروف باسم Project Titan. "
                "آبل صرفت أكتر من عشر سنين وحرقت حوالي ١٠ مليار دولار على أبحاث وهندسة وإدارات كاملة وفرق تصميم عشان تصنع عربية ذاتية القيادة من غير عجلة قيادة. "
                "كل شوية الرؤية كانت بتتغير، والمنافسة في السوق الصيني والأمريكي اتقلبت، وتكلفة التصنيع والبطاريات بقت مستحيلة ومفيش أي عائد مضمون.. "
                "لكن عناد الإدارة والغرور المؤسسي فضلوا ساحبين المشروع لسنين طويلة، لحد ما مجلس الإدارة خد أصعب قرار في تاريخ التكنولوجيا الحديثة: "
                "قتل المشروع بالكامل وتوجيه الموظفين والفلوس لقطاع الذكاء الاصطناعي، زي ما فريق هوندا وقف الموتوسيكلات التقيلة في الوقت المناسب قبل الإفلاس. "
                "الأصعب لأي مدير مش إنه يبدأ مشروع جديد، الأصعب إنه يعترف إن الفرضية انتهت.\n\n"
                "الدرس القاسي هنا إن الاستراتيجية القوية مش إنك تفضل تحارب في خطة لبست في الحيط؛ "
                "القوة الحقيقية هي شجاعتك إنك توقف نزيف الخسارة بدري وتنقل رأس المال للمكان اللي السوق رايحله فعلاً."
            )
            s2_cta = (
                "التاريخ في البيزنس بيعيد نفسه بنفس التفاصيل.. "
                "عشان تعرف أصل القاعدة دي وإزاي هوندا قلبت إفلاسها لسيطرة على نص سوق أمريكا، "
                "اتفرج على الحلقة الأولى من Business حواديت على يوتيوب دلوقتي!"
            )

            short1_meta = {
                "short_number": 1,
                "release_day": "Saturday",
                "pillar": "التطبيق العملي في شركتك (Actionable Framework & Takeaways)",
                "title_ar": "٣ قواعد تحمي شركتك من فخ الخطة المثالية — تطبيق عملي من أزمة هوندا ١٩٥٩",
                "vertical_hook_9_16": "٣ قواعد تنقذ شركتك!",
                "trending_connection": framework_clean,
                "hook_00_00_to_00_20": s1_hook,
                "core_body_00_20_to_02_20": s1_body,
                "cta_02_20_to_02_50": s1_cta,
                "sections": [
                    {"timestamp": "00:00-00:20", "label": "Hook", "text": s1_hook},
                    {"timestamp": "00:20-02:20", "label": "Core Body (3 Rules)", "text": s1_body},
                    {"timestamp": "02:20-02:50", "label": "CTA", "text": s1_cta},
                    {"timestamp": "02:50-02:54", "label": "Branded End-Screen (4.0s)", "text": f"End-screen visual: {main_thumbnail_path}"},
                ],
            }
            short2_meta = {
                "short_number": 2,
                "release_day": "Tuesday",
                "pillar": "إسقاط على الواقع النهاردة (Current Trending Market Reflection)",
                "title_ar": "سر تشابه ChatGPT وفضيحة سيارة آبل (١٠ مليار دولار) مع درس هوندا ١٩٥٩!",
                "vertical_hook_9_16": "حرب الـ AI وعربية آبل!",
                "trending_connection": "OpenAI ChatGPT (Nov 2022) vs. Apple Cancelled $10B Project Titan",
                "hook_00_00_to_00_25": s2_hook,
                "core_body_00_25_to_02_25": s2_body,
                "cta_02_25_to_02_55": s2_cta,
                "sections": [
                    {"timestamp": "00:00-00:25", "label": "Hook", "text": s2_hook},
                    {"timestamp": "00:25-02:25", "label": "Core Body (OpenAI vs Apple Titan)", "text": s2_body},
                    {"timestamp": "02:25-02:55", "label": "CTA", "text": s2_cta},
                    {"timestamp": "02:55-02:59", "label": "Branded End-Screen (4.0s)", "text": f"End-screen visual: {main_thumbnail_path}"},
                ],
            }
        else:
            s1_hook = (
                f"لو قعدت مع أي مدير أو صاحب شركة في مصر أو الخليج وسألته: إيه أكبر غلطة ممكن توقف نمو شركتك وإنت مش واخد بالك؟ "
                f"الرد دايماً بيتكرر في نفس الحتة: فريق شاطر وخطة شكلها مبهر في ملف الباوربوينت، "
                f"لكن القرارات اليومية في السوق ماشية عكس الدرس اللي كشفته أزمة {topic_clean} بالكامل!"
            )
            s1_body = (
                f"الحكاية دي بتحصل في شركات بمليارات الدولارات كل سنة، ومفيش شركة كبيرة أو متوسطة محصنة ضدها. "
                f"وعشان نحول درس {topic_clean} ومبدأ {framework_clean} لخطوات عملية تطبقها مع فريقك من يوم الإثنين الصبح في شركتك، "
                "خلينا نركز على ٣ قواعد إدارية واضحة ومباشرة تحميك قبل ما الخسارة تبان في الميزانية السنوية.\n\n"
                "القاعدة الأولى: اكسر فخ الخطة المقدسة واختبر الفرضيات بالأرقام الحية كل أسبوعين. "
                "أخطر فخ في مجالس الإدارة هو لما الخطة بتلبس في الحيط والكاش بيتحرق والعداد بيعد على الفاضي، ومع ذلك التقارير الأسبوعية تفضل متجملة "
                "عشان المديرين خايفين يعترفوا إن الفرضية الأولية محتاجة تعديل قدام الإدارة العليا. "
                "دورك كصاحب شركة أو مدير عام إنك تفصل تماماً بين كرامة الفريق وورق الخطة، وتكافئ أول واحد يرفع إيده ويكشف الأرقام السلبية بدري قبل ما السيولة تتآكل.\n\n"
                "القاعدة التانية: راقب سلوك الزبون الحقيقي على الأرض مش كلام الاستبيانات في التكييف. "
                "فريق المبيعات وخدمة العملاء عندك بيقابلوا كل يوم اعتراضات وطلبات غريبة من الزباين بتكشف فين الفلوس الحقيقية في السوق، "
                "وبدال ما التيم يتجاهل الإشارات دي عشان مش مكتوبة في الكتالوج الرسمي أو التارجت الشهري، اعمل منها قائمة أسبوعية قدامك على المكتب؛ "
                "لأن الميزة التنافسية الأقوى غالباً بتبدأ من مشكلة صغيرة في الشارع الزبون مستعد يدفع فيها فلوس حالا ومستعد يرشحك لغيره.\n\n"
                "القاعدة التالتة: قسم رأس المال والجهد بين الاستقرار والتجربة المنضبطة. "
                "حافظ دايماً على ٨٠٪ من طاقة الشركة وكاش التشغيل في النشاط الأساسي اللي بيدخل ربح مضمون النهاردة، "
                "وخصص ٢٠٪ لاختبارات ميدانية سريعة ومحدودة التكلفة قدام أي تحول جديد في السوق أو المنافسين. "
                "بكده تضمن إن لو اختبار فشل في أسبوعين متتأثرش ميزانية الرواتب أو التزامات البنوك، "
                "ولو التجربة سمعت مع الزباين وبدأت تبيع فعلاً، تقدر تنقلها فوراً للخطة الرئيسية وتكبرها قبل ما المنافسين يصحوا من النوم ويقلدوا نفس الفكرة في السوق ويسحبوا منك العميل. المعادلة في الآخر واضحة لكل مدير تنفيذي: التخطيط ضروري للبداية، لكن المرونة الميدانية السريعة هي اللي بتخلي شركتك تكمل وتكسب على المدى الطويل."
            )
            s1_cta = (
                f"لو عايز تشوف إزاي الأزمة دي اتفككت بالأرقام والوثائق الرسمية في ملف {topic_clean}.. "
                "شوف الحلقة الكاملة على قناة Business حواديت على يوتيوب، اللينك قدامك على الشاشة!"
            )

            s2_hook = (
                f"تفتكر أزمة {topic_clean} خلصت في الكتب القديمة؟ بالعكس! اللي بيحصل النهاردة في أسواق التكنولوجيا والذكاء الاصطناعي وتجارة التجزئة "
                "بيثبت إن الشركات اللي بتنسى قواعد تخصيص رأس المال والمرونة الميدانية بتدفع نفس الفاتورة بالمليارات النهاردة!"
            )
            s2_body = (
                f"بص حواليك على التحولات العنيفة اللي بتهز الشركات العالمية والمحلية اليومين دول، وهتلاقي نفس الصراع اللي فككناه في قصة {topic_clean} "
                f"ونظرية {framework_clean} بيتكرر بالظبط قدام عينينا، بس بأرقام أضخم وبسرعة أضعاف اللي حصل زمان في المجالس المغلقة.\n\n"
                "النموذج الأول اللي بنشوفه النهاردة في سباق المنصات السريعة وأدوات الذكاء الاصطناعي: الشركات اللي بتستمع لإشارات المستخدمين الحقيقيين "
                "وتفتح باب التجربة السريعة والانتشار من القاعدة بتاخد حصة الأسد في السوق قبل ما العمالقة التقليديين يخلصوا اجتماعات الموافقات في الغرف المكيفة. "
                "المستخدم النهاردة في أي قطاع مبقاش مستني وعود تسويقية في إعلانات كبيرة؛ هو بيدور على الأداة أو الخدمة اللي بتحل أزمته الحقيقية في دقايق وبأقل احتكاك ممكن، "
                "وأول شركة بتلقط الإشارة دي من غير عناد إداري وتوجه لها السيرفرات والميزانية والمواهب بتركب الموجة بالكامل وتكتب قواعد اللعبة من جديد.\n\n"
                "على الناحية التانية تماماً، بنشوف النموذج التاني في قرارات وقف النزيف وقتل المشاريع الخسرانة: "
                "كتير من المديرين التنفيذيين في العالم بيقعوا في فخ التكلفة الغارقة أو الغرور المؤسسي، ويفضلوا يضخوا مليارات الدولارات من الكاش في مشاريع لبست في الحيط "
                "عشان بس ميعترفوش قدام المساهمين والموظفين إن السوق اتغير أو إن المنافسة اتنقلت لملعب تاني خالص. "
                "الفرق الحقيقي بين شركة بتعيش وتكمل عشرات السنين وشركة بتتبخر من السوق في كام سنة "
                "هو شجاعة مجلس الإدارة والقيادة التنفيذية إنهم يعترفوا بدري إن الفرضية الأولية انتهت، ويقتلوا المشروع الغلط في اللحظة الصح، "
                f"ويحولوا كل رأس المال والمواهب للفرصة اللي السوق رايح لها فعلاً، زي ما درس {topic_clean} أثبت لنا إن حماية الكاش والمرونة الاستراتيجية أهم مليون مرة من الدفاع عن ورق قديم.\n\n"
                "لو بتدير شركة أو فريق النهاردة، اسأل نفسك في اجتماع الصبح: إيه المشروع أو الميزانية اللي بنصرف عليها لمجرد إننا مكسوفين نوقفها مع إن الأرقام بتقول إن الزبون مشي؟ القرار ده هو اللي بيفرق بين قائد بيدافع عن أخطاء الماضي، وقائد بيبني مستقبل الشركة في السوق الجديد؛ لأن السوق عمره ما بيرحم الشركة اللي بتصرف كاشها في معارك خلصت من زمان وبتنسى تسمع لصوت العميل النهاردة قبل بكرة وتتحرك بسرعة قبل فوات الأوان في المنافسة."
            )
            s2_cta = (
                f"التاريخ في البيزنس بيعيد نفسه بنفس التفاصيل.. عشان تعرف القصة الكاملة لـ {topic_clean} وكواليس القرار الحاسم، "
                "اتفرج على الحلقة الكاملة من Business حواديت على يوتيوب دلوقتي!"
            )

            short1_meta = {
                "short_number": 1,
                "release_day": "Saturday",
                "pillar": "التطبيق العملي في شركتك (Actionable Framework & Takeaways)",
                "title_ar": f"٣ قواعد عملية من درس {topic_clean} تطبقها في شركتك هذا الأسبوع",
                "vertical_hook_9_16": "٣ قواعد تنقذ شركتك!",
                "trending_connection": framework_clean,
                "hook_00_00_to_00_20": s1_hook,
                "core_body_00_20_to_02_20": s1_body,
                "cta_02_20_to_02_50": s1_cta,
                "sections": [
                    {"timestamp": "00:00-00:20", "label": "Hook", "text": s1_hook},
                    {"timestamp": "00:20-02:20", "label": "Core Body (3 Rules)", "text": s1_body},
                    {"timestamp": "02:20-02:50", "label": "CTA", "text": s1_cta},
                    {"timestamp": "02:50-02:54", "label": "Branded End-Screen (4.0s)", "text": f"End-screen visual: {main_thumbnail_path}"},
                ],
            }
            short2_meta = {
                "short_number": 2,
                "release_day": "Tuesday",
                "pillar": "إسقاط على الواقع النهاردة (Current Trending Market Reflection)",
                "title_ar": f"إزاي درس {topic_clean} بيتكرر النهاردة في أسواق التكنولوجيا والبيزنس!",
                "vertical_hook_9_16": "إسقاط على الواقع النهاردة!",
                "trending_connection": f"Current Global AI & Tech Strategy Reflection on {topic_clean}",
                "hook_00_00_to_00_25": s2_hook,
                "core_body_00_25_to_02_25": s2_body,
                "cta_02_25_to_02_55": s2_cta,
                "sections": [
                    {"timestamp": "00:00-00:25", "label": "Hook", "text": s2_hook},
                    {"timestamp": "00:25-02:25", "label": "Core Body (Current Market Reflection)", "text": s2_body},
                    {"timestamp": "02:25-02:55", "label": "CTA", "text": s2_cta},
                    {"timestamp": "02:55-02:59", "label": "Branded End-Screen (4.0s)", "text": f"End-screen visual: {main_thumbnail_path}"},
                ],
            }

        shorts_out: List[Dict[str, Any]] = []
        for idx_s, sh in enumerate((short1_meta, short2_meta), start=1):
            hook_t = self.linter.upgrade_to_boardroom_ammiya(
                sh["hook_00_00_to_00_20"] if idx_s == 1 else sh["hook_00_00_to_00_25"]
            )
            body_t = self.linter.upgrade_to_boardroom_ammiya(
                sh["core_body_00_20_to_02_20"] if idx_s == 1 else sh["core_body_00_25_to_02_25"]
            )
            cta_t = self.linter.upgrade_to_boardroom_ammiya(
                sh["cta_02_20_to_02_50"] if idx_s == 1 else sh["cta_02_25_to_02_55"]
            )
            full_script = f"{hook_t}\n\n{body_t}\n\n{cta_t}"
            if self.linter.scan_text(full_script):
                raise ValueError(f"DialectLinter flagged weekly Short #{idx_s}: {self.linter.scan_text(full_script)}")
            wc = len(full_script.split())
            est_spoken_sec = max(150, min(180, int(round((wc / 140.0) * 60.0))))
            item = dict(sh)
            item["full_script_ar"] = full_script
            item["word_count"] = wc
            item["estimated_duration_sec"] = est_spoken_sec
            item["endscreen_duration_sec"] = 4.0
            item["total_duration_with_endscreen_sec"] = est_spoken_sec + 4
            item["endscreen_thumbnail_path"] = main_thumbnail_path
            item["endscreen_mp4_path"] = endscreen_mp4_path
            shorts_out.append(item)

        return {
            "episode_topic": topic_clean,
            "core_framework": framework_clean,
            "voice_style": "Egyptian Boardroom Ammiya (لغة القعدة التنفيذية) | 100% Content, 0% Self-Intro",
            "endscreen_thumbnail_path": main_thumbnail_path,
            "endscreen_mp4_path": endscreen_mp4_path,
            "shorts": shorts_out,
        }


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
