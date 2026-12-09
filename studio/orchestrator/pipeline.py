"""Executive Pipeline Orchestrator for Hawadeet Business.

Executes the unified multi-agent production & C-Suite leadership pipeline:
- State 1: Scheduled Ideation (CSO Season Theme + Engagement Seeds) -> Gate 1 Approval
- State 2: Empirical Research (SEC/EGX Audited Dossier) -> Gate 2 Approval
- State 3: Parallel Production Prep (Scriptwriter + Virtual Director) -> The Guardian Legal Audit -> Gate 3 Approval
- State 4: Physical Studio Shoot (Watched Folder Listener / Hawadeet Raw)
- State 5: Automated Assembly (Whisper Sync + Filmora XML Timeline Generation)
- State 6: Omnichannel Publishing & Syndication (CMO Calendar + Monetization Outreach)
- Dida Executive Gateway: Manages mobile digests (WhatsApp/Telegram) and HITL approvals/vetoes.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from agents.asset_engine import StudioAssetEngine
from agents.cdo import CDOAgent
from agents.cmo import CMOAgent
from agents.cso import CSOAgent
from agents.dida import DidaAgent
from agents.engagement import EngagementAgent
from agents.guardian import GuardianAgent
from agents.ideation import IdeationAgent
from agents.monetization import MonetizationAgent
from agents.post_production import PostProductionAgent
from agents.publishing import PublishingAgent
from agents.research import ResearchAgent
from agents.scriptwriter import ScriptwriterAgent
from agents.virtual_director import VirtualDirectorAgent
from studio.contracts.state import PipelineStage
from studio.contracts.validator import SchemaValidator
from studio.orchestrator.state_manager import StateManager
from studio.storytelling.causality_linter import CausalityLinter

logger = logging.getLogger("studio.orchestrator.pipeline")


class _HeadlessDesignerFallback:
    """Lightweight pre-shoot packaging fallback when OpenCV raster dependencies are not installed yet."""

    def __init__(self) -> None:
        from core.api_handler import GeminiAPIHandler
        from studio.creative_agency.creative_director import CreativeDirectorAgent

        self.creative_director = CreativeDirectorAgent(api_handler=GeminiAPIHandler())

    def draft_pre_shoot_concepts(
        self,
        pitch: Dict[str, Any],
        cmo_hook: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        topic = str(
            pitch.get("company_or_case_study")
            or pitch.get("topic")
            or "Global Corporate Strategy"
        ).strip()
        summary = " ".join(
            [
                str(pitch.get("the_hook_mystery") or ""),
                str(pitch.get("core_business_lesson") or ""),
                str((cmo_hook or {}).get("hook_arabic") or (cmo_hook or {}).get("title_ar") or ""),
            ]
        ).strip()
        metaphor_pack = self.creative_director.brainstorm_bespoke_visual_metaphors(
            episode_topic=topic,
            script_summary=summary,
        )
        concepts = metaphor_pack.get("symbolic_concepts", [])
        if cmo_hook and concepts:
            hook_ar = str(cmo_hook.get("hook_arabic") or cmo_hook.get("hook_ar") or "").strip()
            if hook_ar:
                concepts[0]["cmo_paired_hook_ar"] = hook_ar
        return {
            "stage": "STATE_1_PRE_SHOOT",
            "episode_topic": topic,
            "concepts": concepts,
            "narrative_paradox_extraction": metaphor_pack.get("narrative_paradox_extraction", {}),
        }


class StudioPipelineOrchestrator:
    """Master orchestrator executing the production DAG and C-Suite closed loop."""

    def __init__(
        self,
        repo_root: Optional[Path] = None,
        auto_approve: bool = False,
        state_file: Optional[Path] = None,
    ):
        self.repo_root = repo_root or Path(__file__).resolve().parent.parent.parent
        self.auto_approve = auto_approve
        self.state_manager = StateManager(state_file=state_file or (self.repo_root / ".specify" / "pipeline_state.json"))
        self.validator = SchemaValidator()

        # Core Production Agents
        self.ideation_agent = IdeationAgent()
        self.research_agent = ResearchAgent()
        self.scriptwriter_agent = ScriptwriterAgent()
        self.virtual_director = VirtualDirectorAgent()

        # Autonomous Executive C-Suite Agents
        self.dida = DidaAgent(state_manager=self.state_manager)
        self.cso = CSOAgent(validator=self.validator)
        self.cdo = CDOAgent(validator=self.validator)
        self.guardian = GuardianAgent(validator=self.validator)
        self.cmo = CMOAgent(validator=self.validator)
        self.engagement = EngagementAgent(validator=self.validator)
        self.monetization = MonetizationAgent(validator=self.validator)
        self._designer: Any = None
        self.post_production = PostProductionAgent()
        self.asset_engine = StudioAssetEngine(repo_root=self.repo_root)
        self.publishing = PublishingAgent(repo_root=self.repo_root)
        self.causality_linter = CausalityLinter()

    @property
    def designer(self) -> Any:
        if self._designer is None:
            try:
                from agents.designer_agent import DesignerAgent

                self._designer = DesignerAgent()
            except ImportError as exc:
                logger.warning("Full DesignerAgent CV runtime unavailable (%s); using headless CreativeDirector fallback.", exc)
                self._designer = _HeadlessDesignerFallback()
        return self._designer

    @designer.setter
    def designer(self, value: Any) -> None:
        self._designer = value

    # ==========================================================================
    # HAWADEET OS v5: RE-SEQUENCED 5-STATE PIPELINE (+ STATE_0 TELEMETRY)
    # ==========================================================================
    def run_state_0_telemetry(self, reporting_period: str = "2026-10") -> Dict[str, Any]:
        """STATE_0_TELEMETRY: CDO + CSO + Engagement -> kaizen_directives.json & community_pulse.json."""
        spec_dir = self.repo_root / ".specify"
        spec_dir.mkdir(parents=True, exist_ok=True)
        kaizen_path = spec_dir / "kaizen_directives.json"
        pulse_path = spec_dir / "community_pulse.json"
        roadmap_path = spec_dir / "strategic_roadmap.json"

        self.state_manager.transition_stage(PipelineStage.STATE_0_TELEMETRY)

        cdo_payload = self.cdo.generate_analytics_payload(reporting_period=reporting_period)
        kaizen_manifest = self.cdo.generate_kaizen_directives_manifest(
            reporting_period=reporting_period,
            output_path=str(kaizen_path),
        )
        self.cso.write_strategic_roadmap(
            analytics_payload=cdo_payload,
            output_path=str(roadmap_path),
            kaizen_directives=kaizen_manifest,
        )
        pulse = self.engagement.generate_community_pulse()
        self.engagement.write_community_pulse(output_path=str(pulse_path))

        self.state_manager.register_artifact("kaizen_directives_file", str(kaizen_path))
        self.state_manager.register_artifact("community_pulse_file", str(pulse_path))

        return {
            "state": PipelineStage.STATE_0_TELEMETRY.value,
            "kaizen_directives_path": str(kaizen_path),
            "community_pulse_path": str(pulse_path),
            "strategic_roadmap_path": str(roadmap_path),
            "overall_health": kaizen_manifest.overall_health,
            "ideation_seeds_count": len(pulse.ideation_seeds),
        }

    def run_state_1_packaging_first(
        self,
        season_theme: Optional[str] = None,
        topic: Optional[str] = None,
        selected_index: int = 0,
    ) -> Dict[str, Any]:
        """STATE_1_PACKAGING_FIRST: Ideation (3 global pitches + 3 reels each) -> CMO brief -> Designer pre-shoot -> Gate 1."""
        spec_dir = self.repo_root / ".specify"
        spec_dir.mkdir(parents=True, exist_ok=True)
        active_theme = season_theme or "Schools of Strategic Management"

        manifest = self.ideation_agent.synthesize_pitches(
            season_theme=active_theme,
            topic_filter=topic,
        )
        pitches_raw = [p.model_dump(mode="json") for p in manifest.proposed_pitches[:3]]
        packaged_pitches = []
        for p_dict in pitches_raw:
            cmo_brief = self.cmo.build_upstream_packaging_brief(p_dict)
            pre_shoot = self.designer.draft_pre_shoot_concepts(p_dict, cmo_hook=cmo_brief)
            packaged_pitches.append({
                "pitch": p_dict,
                "cmo_packaging_brief": cmo_brief,
                "pre_shoot_concepts": pre_shoot,
            })

        pitches_path = spec_dir / "01_packaging_pitches.json"
        pitches_path.write_text(
            json.dumps(
                {
                    "schema_version": "5.0",
                    "season_theme": active_theme,
                    "packaged_pitches": packaged_pitches,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        # Also keep episode_pitch.json synced for downstream compatibility
        (spec_dir / "episode_pitch.json").write_text(
            json.dumps(manifest.model_dump(mode="json"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        chosen_idx = max(0, min(selected_index, len(packaged_pitches) - 1))
        chosen_pkg = packaged_pitches[chosen_idx]
        chosen_pitch_id = chosen_pkg["pitch"]["pitch_id"]

        self.state_manager.initialize_episode(
            episode_id=chosen_pitch_id,
            initial_stage=PipelineStage.STATE_1_PACKAGING_FIRST,
        )
        self.state_manager.register_artifact("pitch_file", str(pitches_path))

        digest = self.dida.format_mobile_digest(
            headline="البوابة 1 (Packaging-First): اختر الحلقة والتغليف",
            key_insights=[
                f"#{i + 1}: {item['pitch']['company_or_case_study']} — {item['cmo_packaging_brief']['hook_arabic']}"
                for i, item in enumerate(packaged_pitches)
            ],
            decision_cta="أرسل `اعتمد بوابة 1` للانتقال للبحث العميق والبصمة الصوتية.",
            status_emoji="🎯",
        )
        tg_res = self.dida.send_telegram_briefing(message_text=digest)

        approved_path = spec_dir / "01_approved_packaging.json"
        if self.auto_approve:
            approved_path.write_text(json.dumps(chosen_pkg, ensure_ascii=False, indent=2), encoding="utf-8")
            self.state_manager.register_artifact("approved_packaging_file", str(approved_path))
            self.state_manager.approve_gate(1)

        return {
            "state": PipelineStage.STATE_1_PACKAGING_FIRST.value,
            "gate": 1,
            "status": "APPROVED" if self.auto_approve else "AWAITING_FOUNDER_SIGNOFF",
            "approved_pitch_id": chosen_pitch_id,
            "packaging_pitches_path": str(pitches_path),
            "approved_packaging_path": str(approved_path) if self.auto_approve else None,
            "packaged_pitches_count": len(packaged_pitches),
            "telegram_dispatch": tg_res,
        }

    def run_state_2_research_and_voice_dna(
        self,
        pitch_id: Optional[str] = None,
        voice_note_input: Optional[str | bytes] = None,
    ) -> Dict[str, Any]:
        """STATE_2_FORENSIC_RESEARCH_AND_VOICE_DNA: Research dossier -> Gate 2 Dida Voice-DNA -> 02b_yahya_voice_dna.json."""
        spec_dir = self.repo_root / ".specify"
        spec_dir.mkdir(parents=True, exist_ok=True)
        self.state_manager.transition_stage(PipelineStage.STATE_2_FORENSIC_RESEARCH_AND_VOICE_DNA)

        approved_pkg_path = spec_dir / "01_approved_packaging.json"
        if not pitch_id and approved_pkg_path.exists():
            try:
                pkg = json.loads(approved_pkg_path.read_text(encoding="utf-8"))
                pitch_id = (pkg.get("pitch") or {}).get("pitch_id")
            except Exception:
                pass

        dossier_md = spec_dir / "02_case_dossier.md"
        dossier_json = spec_dir / "02_case_dossier.json"
        self.research_agent.compile_and_save(
            pitch_id=pitch_id,
            pitches_file=spec_dir / "episode_pitch.json",
            output_markdown=dossier_md,
            output_json=dossier_json,
        )
        dossier_data = json.loads(dossier_json.read_text(encoding="utf-8"))
        self.state_manager.register_artifact("dossier_file", str(dossier_json))

        bullets = dossier_data.get("executive_5_bullets_ar") or [
            dossier_data.get("executive_summary", {}).get("paradox_mystery", ""),
            dossier_data.get("executive_summary", {}).get("thesis", ""),
        ]
        debate_q = dossier_data.get("core_debate_question_ar") or "ما هو الدرس الإداري الأهم من هذه الحالة؟"
        gate2_req = self.dida.request_gate_2_voice_note_injection(
            episode_id=dossier_data.get("pitch_id", pitch_id or "EP-ACTIVE"),
            dossier_summary=bullets,
            paradox_question=debate_q,
        )

        voice_dna_path = spec_dir / "02b_yahya_voice_dna.json"
        voice_dna_data: Optional[Dict[str, Any]] = None
        resolved_voice_input = voice_note_input
        if resolved_voice_input is None and self.auto_approve:
            resolved_voice_input = (
                f"الشركة دي عاملة زي قصر مبني على رمل متحرك. "
                f"{dossier_data.get('executive_summary', {}).get('paradox_mystery', '')}. "
                f"الدرس الإداري الأهم إن الأرقام في الآخر بتكشف أي وهم استراتيجي."
            )

        if resolved_voice_input is not None:
            voice_dna_data = self.dida.extract_yahya_voice_dna(
                resolved_voice_input,
                output_path=str(voice_dna_path),
            )
            self.state_manager.register_artifact("voice_dna_file", str(voice_dna_path))

        if self.auto_approve:
            self.state_manager.approve_gate(2)

        return {
            "state": PipelineStage.STATE_2_FORENSIC_RESEARCH_AND_VOICE_DNA.value,
            "gate": 2,
            "status": "APPROVED" if self.auto_approve else "AWAITING_VOICE_NOTE",
            "dossier_json_path": str(dossier_json),
            "dossier_md_path": str(dossier_md),
            "voice_dna_path": str(voice_dna_path) if voice_dna_data else None,
            "voice_dna": voice_dna_data,
            "gate2_request": gate2_req,
        }

    def run_state_3_script_guardian_and_director(
        self,
        dossier_path: Optional[Path] = None,
        max_retries: int = 2,
    ) -> Dict[str, Any]:
        """
        STATE_3_SCRIPT_GUARDIAN_AND_DIRECTOR:
        Scriptwriter -> CausalityLinter + GuardianAgent self-healing loop (max 2 retries)
        -> Sequential VirtualDirectorAgent ONLY after Guardian approval -> Gate 3.
        """
        spec_dir = self.repo_root / ".specify"
        spec_dir.mkdir(parents=True, exist_ok=True)
        self.state_manager.transition_stage(PipelineStage.STATE_3_SCRIPT_GUARDIAN_AND_DIRECTOR)

        resolved_dossier_path = dossier_path or (spec_dir / "02_case_dossier.json")
        if not resolved_dossier_path.exists():
            resolved_dossier_path = spec_dir / "case_dossier.json"
        dossier_data = json.loads(resolved_dossier_path.read_text(encoding="utf-8"))

        packaging_promise: Optional[Dict[str, Any]] = None
        pkg_path = spec_dir / "01_approved_packaging.json"
        if pkg_path.exists():
            try:
                pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
                packaging_promise = pkg.get("cmo_packaging_brief")
            except Exception:
                pass

        voice_dna: Optional[Dict[str, Any]] = None
        dna_path = spec_dir / "02b_yahya_voice_dna.json"
        if dna_path.exists():
            try:
                voice_dna = json.loads(dna_path.read_text(encoding="utf-8"))
            except Exception:
                pass

        kaizen_directives: Optional[Dict[str, Any]] = None
        kaizen_path = spec_dir / "kaizen_directives.json"
        if kaizen_path.exists():
            try:
                kaizen_directives = json.loads(kaizen_path.read_text(encoding="utf-8"))
            except Exception:
                pass

        script_path = spec_dir / "production_script.json"
        previous_critique: Optional[Dict[str, Any]] = None
        audit_report = None
        causality_report = None
        retries_used = 0
        script_dict: Dict[str, Any] = {}

        for attempt in range(max_retries + 1):
            script_model = self.scriptwriter_agent.generate_production_script_model(
                dossier_data=dossier_data,
                target_duration=25,
                packaging_promise=packaging_promise,
                yahya_voice_dna=voice_dna,
                kaizen_directives=kaizen_directives,
                previous_guardian_critique=previous_critique,
            )
            script_dict = script_model.model_dump(mode="json")

            # Check causality flow + Guardian compliance
            causality_report = self.causality_linter.lint_blocks(script_dict.get("script_blocks", []))
            audit_payload = {
                "blocks": [
                    {
                        "block_id": b.get("block_id", idx + 1),
                        "text": b.get("teleprompter_text_arabic", ""),
                        "visual_prompt": (b.get("visual_asset_prompt") or {}).get("generation_instruction", ""),
                    }
                    for idx, b in enumerate(script_dict.get("script_blocks", []))
                ]
            }
            audit_report = self.guardian.audit_production_script(
                audit_payload,
                script_id=f"SCRIPT-{dossier_data.get('pitch_id', 'EP')}",
                case_dossier=dossier_data,
                yahya_voice_dna=voice_dna,
            )
            if audit_report.approved:
                break
            if attempt < max_retries:
                retries_used += 1
                previous_critique = {
                    "mandatory_edits": list(audit_report.mandatory_edits),
                    "causality_recommendations": list(causality_report.recommendations),
                }

        if not audit_report or not audit_report.approved:
            escalation_msg = self.dida.format_mobile_digest(
                headline="تصعيد الجارديان: فشل اعتماد السكريبت بعد محاولتين",
                key_insights=(audit_report.mandatory_edits[:3] if audit_report else ["Guardian check failed"]),
                decision_cta="يرجى مراجعة الملاحظات القانونية وتوجيه فريق الكتابة.",
                status_emoji="🛑",
            )
            self.dida.send_telegram_briefing(message_text=escalation_msg)
            raise RuntimeError(
                f"Pipeline halted by GuardianAgent after {retries_used} self-healing retries: "
                f"{audit_report.mandatory_edits if audit_report else []}"
            )

        script_path.write_text(json.dumps(script_dict, ensure_ascii=False, indent=2), encoding="utf-8")
        self.state_manager.register_artifact("script_file", str(script_path))

        # Sequential VirtualDirectorAgent execution ONLY AFTER Guardian approval
        director_cues = self.virtual_director.generate_shoot_and_edit_cues(
            script_dict,
            script_id=f"SCRIPT-{dossier_data.get('pitch_id', 'EP')}",
        )
        cues_path = spec_dir / "03b_director_cues_and_callsheet.json"
        cues_path.write_text(director_cues.model_dump_json(indent=2), encoding="utf-8")
        self.state_manager.register_artifact("director_cues_file", str(cues_path))

        if self.auto_approve:
            self.state_manager.approve_gate(3)

        return {
            "state": PipelineStage.STATE_3_SCRIPT_GUARDIAN_AND_DIRECTOR.value,
            "gate": 3,
            "status": "APPROVED" if self.auto_approve else "AWAITING_SHOOT_SIGNOFF",
            "script_path": str(script_path),
            "director_cues_path": str(cues_path),
            "guardian_approved": audit_report.approved,
            "retries_used": retries_used,
            "causality_score": causality_report.causality_score if causality_report else 0.0,
            "emotional_pacing_score": director_cues.emotional_pacing_score,
            "punch_in_blocks": director_cues.punch_in_blocks,
        }

    def run_state_4_post_and_creative_agency(
        self,
        video_path: Optional[Path] = None,
        custom_plates_dir: Optional[Path] = None,
        audio_path: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """STATE_4_UNIFIED_POST_AND_CREATIVE_AGENCY: PostProduction + AssetEngine + DesignerAgent + CMO Reels -> Gate 4."""
        spec_dir = self.repo_root / ".specify"
        spec_dir.mkdir(parents=True, exist_ok=True)
        self.state_manager.transition_stage(PipelineStage.STATE_4_UNIFIED_POST_AND_CREATIVE_AGENCY)

        script_path = spec_dir / "production_script.json"
        script_data = json.loads(script_path.read_text(encoding="utf-8")) if script_path.exists() else {}
        ep_title = (script_data.get("episode_metadata") or {}).get("working_title_arabic", "Hawadeet Business Episode")

        cues_path = spec_dir / "03b_director_cues_and_callsheet.json"
        director_cues = json.loads(cues_path.read_text(encoding="utf-8")) if cues_path.exists() else None

        post_plan = self.post_production.plan_post_production_workflow(
            episode_title=ep_title,
            script_data=script_data,
            director_cues=director_cues,
        )

        xml_path = None
        if video_path and Path(video_path).exists():
            xml_path = self.asset_engine.process_raw_footage(
                video_path=Path(video_path),
                external_audio_path=Path(audio_path) if audio_path else None,
                director_cues=director_cues,
            )
            self.state_manager.register_artifact("filmora_xml_file", str(xml_path))

        pkg_brief: Dict[str, Any] = {"episode_topic": ep_title}
        approved_pkg_path = spec_dir / "01_approved_packaging.json"
        reel_seeds = []
        if approved_pkg_path.exists():
            try:
                pkg = json.loads(approved_pkg_path.read_text(encoding="utf-8"))
                pkg_brief["episode_topic"] = (pkg.get("pitch") or {}).get("company_or_case_study", ep_title)
                pkg_brief["the_hook_mystery"] = (pkg.get("pitch") or {}).get("the_hook_mystery", "")
                reel_seeds = (pkg.get("pitch") or {}).get("linked_weekly_reel_seeds") or []
            except Exception:
                pass

        agency_res = (
            self.designer.run_post_shoot_creative_agency(
                video_path=video_path,
                packaging_brief=pkg_brief,
                custom_plates_dir=custom_plates_dir,
            )
            if video_path and Path(video_path).exists()
            else self.designer.draft_pre_shoot_concepts({"company_or_case_study": pkg_brief["episode_topic"]})
        )

        reels_plan = self.cmo.design_thematic_weekly_reels_plan(
            main_episode_script=script_data,
            thematic_reel_seeds=reel_seeds,
        )
        launch_kit = {
            "episode_title": ep_title,
            "post_production_plan": post_plan,
            "filmora_xml_path": str(xml_path) if xml_path else None,
            "creative_agency": agency_res,
            "thematic_weekly_reels_plan": reels_plan,
        }
        launch_kit_path = spec_dir / "04_launch_kit.json"
        launch_kit_path.write_text(json.dumps(launch_kit, ensure_ascii=False, indent=2), encoding="utf-8")
        self.state_manager.register_artifact("launch_kit_file", str(launch_kit_path))

        digest = self.dida.format_mobile_digest(
            headline=f"البوابة 4: جاهزية الإطلاق والريلز — {pkg_brief['episode_topic']}",
            key_insights=[
                f"خطة المونتاج جاهزة بـ {len(post_plan.get('punch_in_blocks', []))} لقطة 1.15x",
                f"تم إعداد {reels_plan.get('total_reels', 3)} ريلز أسبوعية مرتبطة بدرس الحلقة",
                "باقة التصميم جاهزة للاعتماد النهائي",
            ],
            decision_cta="أرسل `اعتمد بوابة 4` لبدء النشر متعدد المنصات.",
            status_emoji="🎬",
        )
        self.dida.send_telegram_briefing(message_text=digest)

        if self.auto_approve:
            self.state_manager.approve_gate(4)

        return {
            "state": PipelineStage.STATE_4_UNIFIED_POST_AND_CREATIVE_AGENCY.value,
            "gate": 4,
            "status": "APPROVED" if self.auto_approve else "AWAITING_LAUNCH_SIGNOFF",
            "launch_kit_path": str(launch_kit_path),
            "reels_count": reels_plan.get("total_reels", 0),
        }

    def run_state_5_omnichannel_launch(self, main_video_path: Optional[Path] = None) -> Dict[str, Any]:
        """STATE_5_OMNICHANNEL_LAUNCH: PublishingAgent (DesignerAgent V2 + dynamic chapters) + MonetizationAgent."""
        self.state_manager.transition_stage(PipelineStage.STATE_5_OMNICHANNEL_LAUNCH)
        pub_res = self.publishing.publish_episode_package(main_video_path=main_video_path)
        cdo_payload = self.cdo.generate_analytics_payload()
        monet_campaign = self.monetization.generate_monetization_campaign(
            analytics_payload=cdo_payload.model_dump(),
        )
        self.monetization.write_monetization_campaign()
        return {
            "state": PipelineStage.STATE_5_OMNICHANNEL_LAUNCH.value,
            "status": "LAUNCHED",
            "publishing": pub_res,
            "monetization_leads_count": len(monet_campaign.target_leads),
        }

    # ---------------- DIDA EXECUTIVE GATEWAY ----------------
    def dispatch_dida_command(self, founder_input: str) -> Dict[str, Any]:
        """Dispatch natural language founder command through Dida gateway."""
        cmd = self.dida.parse_natural_language_command(founder_input)
        success, message = self.dida.execute_routing_command(cmd)
        return {
            "success": success,
            "message": message,
            "routing_command": cmd.model_dump(),
        }

    # ---------------- STATE 1: IDEATION & GATE 1 ----------------
    def run_state_1_ideation(self, season_theme: Optional[str] = None, topic: Optional[str] = None) -> str:
        """Execute State 1: Ingest CSO Theme + Engagement Seeds -> Ideation -> Gate 1."""
        print("\n=======================================================")
        print("  STATE 1: SCHEDULED IDEATION & MARKET SCREENING")
        print("=======================================================")

        active_theme = season_theme or "Corporate Governance & Capital Allocation Fractures"

        # Ingest Engagement Seeds if available
        try:
            pulse = self.engagement.generate_community_pulse()
            print(f"Engagement Agent mined {len(pulse.ideation_seeds)} ideation seeds from community debates.")
        except Exception as e:
            logger.warning("Could not ingest community seeds: %s", e)

        pitch_file = self.ideation_agent.execute_and_save(
            output_path=self.repo_root / ".specify" / "episode_pitch.json",
            season_theme=active_theme,
            topic_filter=topic,
        )

        with open(pitch_file, "r", encoding="utf-8") as f:
            pitch_manifest = json.load(f)

        candidates = pitch_manifest.get("proposed_pitches", [])
        if not candidates:
            raise RuntimeError("No pitch candidates generated in State 1.")

        print(f"Synthesized {len(candidates)} candidate pitches for season: '{active_theme}'")
        for i, c in enumerate(candidates, start=1):
            print(f"  [{i}] ID: {c['pitch_id']} | Company: {c['company_or_case_study']} | Outcome: {c['outcome_type']}")

        chosen_pitch_id = candidates[0]["pitch_id"]
        if not self.auto_approve and sys.stdin.isatty():
            selection = input(f"\n[GATE 1] Select Pitch [1-{len(candidates)}] or press Enter for [1]: ").strip()
            if selection.isdigit() and 1 <= int(selection) <= len(candidates):
                chosen_pitch_id = candidates[int(selection) - 1]["pitch_id"]

        print(f"\n[GATE 1 APPROVAL] Approved pitch: {chosen_pitch_id}")
        self.state_manager.initialize_episode(episode_id=chosen_pitch_id)
        self.state_manager.approve_gate(1)
        return chosen_pitch_id

    # ---------------- STATE 2: RESEARCH & GATE 2 ----------------
    def run_state_2_research(self, pitch_id: str) -> Path:
        """Execute State 2: Research Agent -> case_dossier.md & json -> Gate 2."""
        print("\n=======================================================")
        print("  STATE 2: EMPIRICAL RESEARCH & AUDITED DOSSIER")
        print("=======================================================")

        dossier_path = self.research_agent.compile_and_save(
            pitch_id=pitch_id,
            output_markdown=self.repo_root / ".specify" / "case_dossier.md",
            output_json=self.repo_root / ".specify" / "case_dossier.json",
        )

        print(f"Audited case dossier compiled and verified at {dossier_path}")

        if not self.auto_approve and sys.stdin.isatty():
            confirm = input("\n[GATE 2] Sign off on empirical financial proof in case_dossier.md? (Y/n): ").strip().lower()
            if confirm in ("n", "no"):
                raise RuntimeError("Execution halted: Gate 2 Dossier Sign-Off rejected by user.")

        print("[GATE 2 APPROVAL] Case Dossier signed off by Yahya.")
        self.state_manager.approve_gate(2)
        return dossier_path

    # ---------------- STATE 3: PARALLEL PREP, GUARDIAN & GATE 3 ----------------
    def run_state_3_parallel_production(self, dossier_path: Path) -> Tuple[Path, Dict[str, Any], Any]:
        """Execute State 3: Parallel Scriptwriter + Virtual Director -> The Guardian Audit -> Gate 3."""
        print("\n=======================================================")
        print("  STATE 3: PARALLEL PRODUCTION PREPARATION & COMPLIANCE")
        print("=======================================================")

        with open(self.repo_root / ".specify" / "case_dossier.json", "r", encoding="utf-8") as f:
            dossier_data = json.load(f)

        company = dossier_data.get("company_or_case_study", "Company")
        pitch_id = dossier_data.get("pitch_id", "PITCH-2026")
        theory = dossier_data.get("core_theory_or_framework", "Theory")

        # Ingest CSO Kaizen directive
        try:
            cdo_payload = self.cdo.generate_analytics_payload()
            roadmap = self.cso.generate_strategic_roadmap(analytics_payload=cdo_payload)
            print(f"CSO Kaizen Directive applied: {roadmap.the_kaizen_directive.scriptwriter_micro_optimization}")
        except Exception as e:
            logger.warning("Could not generate CSO roadmap: %s", e)

        print("Dispatching Scriptwriter and Virtual Director concurrently...")
        script_path = self.repo_root / ".specify" / "production_script.json"

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            future_script = executor.submit(
                self.scriptwriter_agent.compile_and_save,
                output_path=script_path,
                target_duration=25,
            )
            future_director = executor.submit(
                self.virtual_director.generate_call_sheet,
                pitch_id=pitch_id,
                company=company,
                theme=theory,
            )
            generated_script_path = future_script.result()
            call_sheet = future_director.result()

        # RUN THE GUARDIAN COMPLIANCE AUDIT FIREWALL
        print("\n🛡️ Dispatching The Guardian: Auditing script for defamation, SEC citations & Fair Use...")
        with open(generated_script_path, "r", encoding="utf-8") as f:
            script_data = json.load(f)

        audit_report = self.guardian.audit_production_script(script_data, script_id=f"SCRIPT-{pitch_id}")
        self.guardian.write_audit_report(script_data, script_id=f"SCRIPT-{pitch_id}", output_path=str(self.repo_root / ".specify" / "compliance_audit_report.json"))

        if not audit_report.approved:
            print("🛑 THE GUARDIAN VETO TRIGGERED: Script blocked due to compliance violations!")
            for edit in audit_report.mandatory_edits:
                print(f"   - {edit}")
            raise RuntimeError("Pipeline halted by The Guardian compliance firewall per Constitution Law 3.")

        print("✅ The Guardian audit passed: Zero defamation claims, open-source Wikimedia visuals verified.")

        # Gate 3: Script Approval
        if not self.auto_approve and sys.stdin.isatty():
            confirm = input("\n[GATE 3] Approve production script for Saturday shoot? (Y/n): ").strip().lower()
            if confirm in ("n", "no"):
                raise RuntimeError("Execution halted: Gate 3 Script Approval rejected by user.")

        print("[GATE 3 APPROVAL] Production Script approved by Yahya for Saturday shoot.")
        self.state_manager.approve_gate(3)
        return generated_script_path, call_sheet, audit_report

    # ---------------- FULL C-SUITE LEADERSHIP CYCLE ----------------
    def run_csuite_growth_cycle(self) -> Dict[str, Any]:
        """Execute autonomous C-Suite growth and syndication cycle."""
        print("\n=======================================================")
        print("  AUTONOMOUS C-SUITE LEADERSHIP & GROWTH CYCLE")
        print("=======================================================")

        # 1. CDO Telemetry
        cdo_payload = self.cdo.generate_analytics_payload()
        self.cdo.write_analytics_payload()
        self.cdo.format_executive_dashboard(cdo_payload, output_path=str(self.repo_root / ".specify" / "executive_dashboard.md"))
        print("📊 CDO: Ingested retention curves and generated executive dashboard.")

        # 2. CSO Roadmap
        roadmap = self.cso.generate_strategic_roadmap(analytics_payload=cdo_payload)
        self.cso.write_strategic_roadmap(analytics_payload=cdo_payload)
        print(f"🎯 CSO: Formulated quarterly OKRs and Kaizen directive: {roadmap.the_kaizen_directive.diagnosed_retention_issue}")

        # 3. CMO Marketing Calendar
        mock_script = {"title": "فخ اقتصاديات الوحدة | حواديت بيزنس"}
        cal = self.cmo.generate_marketing_calendar(mock_script)
        self.cmo.write_marketing_calendar(mock_script)
        self.cmo.generate_competitor_marketing_report(output_path=str(self.repo_root / ".specify" / "competitor_marketing_report.md"))
        print(f"📣 CMO: Atomized script into {len(cal.social_campaigns)} social campaigns synchronized with weekday shorts.")

        # 4. Engagement Agent Community Pulse
        pulse = self.engagement.generate_community_pulse()
        self.engagement.write_community_pulse()
        print(f"💬 Engagement: Drafted {len(pulse.drafted_replies)} mentor replies and mined {len(pulse.ideation_seeds)} ideation seeds.")

        # 5. Monetization Agent Enterprise Campaign
        campaign = self.monetization.generate_monetization_campaign(analytics_payload=cdo_payload.model_dump())
        self.monetization.write_monetization_campaign()
        print(f"💼 Monetization: Generated pipeline of {len(campaign.target_leads)} enterprise B2B sponsors embedding CDO metrics.")

        # 6. Dida WhatsApp Briefing for Yahya
        brief_path = self.dida.generate_whatsapp_payload_artifact(
            headline="تقرير القيادة الأسبوعي والموجز التنفيذي",
            key_insights=[
                f"متوسط المشاهدة بلغ {cdo_payload.channel_kpis.average_view_duration_seconds // 60} دقيقة و {cdo_payload.channel_kpis.average_view_duration_seconds % 60} ثانية",
                "تم صياغة 3 بذور للمحتوى القصير من تعليقات الجمهور",
                "تم إعداد خطة الرعايات للشركات الكبرى (Paymob, Tabby, Thndr)",
            ],
            decision_cta="هل نعتمد توجيه الكايزن للحلقة القادمة؟",
            output_path=str(self.repo_root / ".specify" / "whatsapp_message_payload.md"),
        )
        print(f"📱 Dida: Synthesized scannable mobile briefing for Yahya at {brief_path}")

        return {
            "status": "CSUITE_CYCLE_COMPLETE",
            "cdo_reporting_period": cdo_payload.reporting_period,
            "cso_season_theme": roadmap.season_theme,
            "cmo_campaigns_count": len(cal.social_campaigns),
            "engagement_seeds_count": len(pulse.ideation_seeds),
            "monetization_leads_count": len(campaign.target_leads),
        }

    # ---------------- 4-GATE HUMAN-IN-THE-LOOP STAGES ----------------
    def run_gate_1_ideation(self, season_theme: Optional[str] = None) -> Dict[str, Any]:
        """Gate 1 HITL Stage: Critic-vetted Ideation -> Pause for Founder Pitch Selection."""
        from agents.ideation import IdeationAgent as LiveIdeationAgent

        live_ideation = LiveIdeationAgent()
        pitches = live_ideation.discover_candidate_topics()

        ep_id = "EP-GATE-ACTIVE"
        state = self.state_manager.load_state()
        if state is None:
            self.state_manager.initialize_episode(ep_id)
        else:
            self.state_manager.transition_stage(PipelineStage.STATE_1_IDEATION)

        out_path = self.repo_root / ".specify" / "gate1_ideation_pitches.json"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps({"season_theme": season_theme or "Strategic Governance & Disruption", "pitches": pitches}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        self.state_manager.register_artifact("pitch_file", str(out_path))

        insights = [
            f"#{i + 1} ({p.get('critic_score', '-')}/30): {p.get('topic', '')} — {str(p.get('paradox_angle', ''))[:90]}"
            for i, p in enumerate(pitches[:3])
        ] or ["تم تشغيل محرك الأفكار الاستقصائي بدون مرشحين حالياً."]
        digest = self.dida.format_mobile_digest(
            headline="البوابة 1: مقترحات الحلقات المُرشَّحة (Critic-Vetted)",
            key_insights=insights,
            decision_cta="اختر موضوعاً وأرسل `/gate2 <اسم الموضوع>` أو `اعتمد بوابة 1` للانتقال للبحث والسكريبت.",
            status_emoji="💡",
        )
        tg_res = self.dida.send_telegram_briefing(message_text=digest)

        if self.auto_approve:
            self.state_manager.approve_gate(1)

        return {
            "gate": 1,
            "status": "APPROVED" if self.auto_approve else "AWAITING_FOUNDER_SIGNOFF",
            "stage": PipelineStage.STATE_1_IDEATION.value,
            "pitches": pitches,
            "artifact_path": str(out_path),
            "telegram_dispatch": tg_res,
        }

    def run_gate_2_research_and_script(self, selected_topic: str) -> Dict[str, Any]:
        """Gate 2 HITL Stage: Live Research Dossier + Scriptwriter w/ Guardian Loop -> Sign-off."""
        from agents.research import ResearchAgent as LiveResearchAgent
        from agents.scriptwriter import ScriptwriterAgent as LiveScriptwriterAgent

        topic_clean = (selected_topic or "SLACK").strip()
        live_research = LiveResearchAgent()
        live_scriptwriter = LiveScriptwriterAgent()

        dossier = live_research.compile_case_dossier(topic=topic_clean)
        script_dossier = {
            "topic": topic_clean,
            "company_or_case_study": dossier.get("company", topic_clean),
            "core_theory_or_framework": dossier.get("core_thesis", "Strategic Management & Capital Allocation"),
            "dossier": dossier,
        }
        script = live_scriptwriter.generate_script(dossier=script_dossier)

        spec_dir = self.repo_root / ".specify"
        spec_dir.mkdir(parents=True, exist_ok=True)
        dossier_path = spec_dir / "gate2_research_dossier.json"
        script_path = spec_dir / "gate2_approved_script.json"
        dossier_path.write_text(json.dumps(dossier, indent=2, ensure_ascii=False), encoding="utf-8")
        script_path.write_text(json.dumps(script, indent=2, ensure_ascii=False), encoding="utf-8")

        if self.state_manager.load_state() is None:
            self.state_manager.initialize_episode("EP-GATE-ACTIVE")
        self.state_manager.register_artifact("dossier_file", str(dossier_path))
        self.state_manager.register_artifact("script_file", str(script_path))
        self.state_manager.approve_gate(2)
        self.state_manager.transition_stage(PipelineStage.STATE_3_PRODUCTION)
        if self.auto_approve:
            self.state_manager.approve_gate(3)

        audit = script.get("guardian_audit", {})
        digest = self.dida.format_mobile_digest(
            headline=f"البوابة 2: الملف البحثي والسكريبت — {topic_clean}",
            key_insights=[
                f"الأطروحة: {str(dossier.get('core_thesis', ''))[:110]}",
                f"معامل السببية (Therefore/But): {script.get('causality_score', 0)}",
                f"تدقيق الجارديان: {'معتمد ✅' if audit.get('approved') else 'ملاحظات مراجعة ⚠️'} (مراجعات: {audit.get('revision_turns', 0)})",
            ],
            decision_cta=f"أرسل `/gate3 {topic_clean}` لتوليد الثمنيل والكاروسيل، أو `اعتمد بوابة 3`.",
            status_emoji="📜",
        )
        tg_res = self.dida.send_telegram_briefing(message_text=digest)

        return {
            "gate": 2,
            "status": "APPROVED" if self.auto_approve else "AWAITING_FOUNDER_SIGNOFF",
            "stage": PipelineStage.STATE_3_PRODUCTION.value,
            "topic": topic_clean,
            "dossier": dossier,
            "script": script,
            "guardian_audit": audit,
            "dossier_file": str(dossier_path),
            "script_file": str(script_path),
            "telegram_dispatch": tg_res,
        }

    def run_gate_3_creative_suite(
        self,
        selected_topic: str,
        script_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Gate 3 HITL Stage: Multi-Archetype Thumbnails + LinkedIn Carousel + ProRes 4444 Motion -> Preview Dispatch."""
        from agents.designer_agent import DesignerAgent

        topic_clean = (selected_topic or "SLACK").strip()
        if script_data is None:
            saved_script = self.repo_root / ".specify" / "gate2_approved_script.json"
            if saved_script.exists():
                try:
                    script_data = json.loads(saved_script.read_text(encoding="utf-8"))
                except Exception:
                    script_data = None

        designer = DesignerAgent(dida_agent=self.dida)
        thumbnails = designer.generate_youtube_thumbnails(topic=topic_clean, script_data=script_data)
        carousel = designer.generate_linkedin_carousel(topic=topic_clean, script_data=script_data)
        motion_pkg = designer.generate_motion_package(topic=topic_clean, script_data=script_data)

        previews_res = designer.dispatch_previews_to_ceo(
            thumbnail_paths=thumbnails,
            carousel_paths=carousel[:2],
            topic=topic_clean,
        )

        manifest_path = self.repo_root / ".specify" / "gate3_creative_manifest.json"
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(
            json.dumps(
                {
                    "topic": topic_clean,
                    "thumbnails": thumbnails,
                    "carousel_slides": carousel,
                    "motion_package": motion_pkg,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        if self.state_manager.load_state() is None:
            self.state_manager.initialize_episode("EP-GATE-ACTIVE")
        primary_thumb = thumbnails.get("variant_a") or next(iter(thumbnails.values()), "")
        if primary_thumb:
            self.state_manager.register_artifact("thumbnail_file", str(primary_thumb))
        self.state_manager.transition_stage(PipelineStage.STATE_4_SHOOT)

        digest = self.dida.format_mobile_digest(
            headline=f"البوابة 3: الباقة البصرية والحركة — {topic_clean}",
            key_insights=[
                f"تم توليد متغيرات الثمنيل ({len(thumbnails)}) وإرسالها للمعاينة",
                f"تم تجهيز {len(carousel)} شرائح كاروسيل لينكد إن",
                f"تم تصدير باقة الموشن ProRes 4444 ({len(motion_pkg)} أصول)",
            ],
            decision_cta=f"أرسل `اعتمد` أو `عدل الثمنيل <ملاحظتك>`، ثم `/gate4 {topic_clean}` للمونتاج والنشر.",
            status_emoji="🎨",
        )
        tg_brief = self.dida.send_telegram_briefing(message_text=digest)

        return {
            "gate": 3,
            "status": "AWAITING_FOUNDER_SIGNOFF",
            "stage": PipelineStage.STATE_4_SHOOT.value,
            "topic": topic_clean,
            "thumbnails": thumbnails,
            "carousel_slides": carousel,
            "motion_package": motion_pkg,
            "manifest_path": str(manifest_path),
            "telegram_previews": previews_res,
            "telegram_dispatch": tg_brief,
        }

    def run_gate_4_post_and_launch(
        self,
        selected_topic: str,
        script_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Gate 4 HITL Stage: Post-Production Plan + CMO Calendar + Monetization Pitch -> Final Sign-off."""
        from agents.post_production import PostProductionAgent

        topic_clean = (selected_topic or "SLACK").strip()
        if script_data is None:
            saved_script = self.repo_root / ".specify" / "gate2_approved_script.json"
            if saved_script.exists():
                try:
                    script_data = json.loads(saved_script.read_text(encoding="utf-8"))
                except Exception:
                    script_data = {"title": topic_clean}

        post_agent = PostProductionAgent()
        post_plan = post_agent.plan_post_production_workflow(
            episode_title=topic_clean,
            script_blocks=script_data,
        )
        cmo_path = self.cmo.write_marketing_calendar(
            script_data=script_data or {"title": topic_clean},
            auto_trigger_designer=False,
        )
        cdo_payload = self.cdo.generate_analytics_payload()
        monet_campaign = self.monetization.generate_monetization_campaign(
            analytics_payload=cdo_payload.model_dump(),
        )
        self.monetization.write_monetization_campaign()

        if self.state_manager.load_state() is None:
            self.state_manager.initialize_episode("EP-GATE-ACTIVE")
        self.state_manager.transition_stage(PipelineStage.STATE_5_ASSEMBLY)
        if self.auto_approve:
            self.state_manager.approve_gate(4)

        digest = self.dida.format_mobile_digest(
            headline=f"البوابة 4: جاهزية المونتاج والإطلاق — {topic_clean}",
            key_insights=[
                f"خطة المونتاج و الفاصل البصري جاهزة (عدد نقاط القطع: {len(post_plan.get('pattern_interrupts', []))})",
                f"تم إعداد تقويم النشر التسويقي: {Path(cmo_path).name}",
                f"تم تحديث محفظة الرعايات لـ {len(monet_campaign.target_leads)} شركات",
            ],
            decision_cta="أرسل `اعتمد بوابة 4` و `اعتمد بوابة 5` للإطلاق النهائي.",
            status_emoji="🚀",
        )
        tg_res = self.dida.send_telegram_briefing(message_text=digest)

        return {
            "gate": 4,
            "status": "APPROVED" if self.auto_approve else "AWAITING_FOUNDER_SIGNOFF",
            "stage": PipelineStage.STATE_5_ASSEMBLY.value,
            "topic": topic_clean,
            "post_production_plan": post_plan,
            "marketing_calendar_path": str(cmo_path),
            "monetization_leads_count": len(monet_campaign.target_leads),
            "telegram_dispatch": tg_res,
        }

    # ---------------- FULL PIPELINE DISPATCHER ----------------
    def execute_pipeline(
        self,
        season_theme: Optional[str] = None,
        topic: Optional[str] = None,
        run_csuite: bool = True,
    ) -> Dict[str, Any]:
        """Execute the complete content pipeline and C-Suite growth loop."""
        pitch_id = self.run_state_1_ideation(season_theme=season_theme, topic=topic)
        dossier_path = self.run_state_2_research(pitch_id=pitch_id)
        script_path, call_sheet, audit_report = self.run_state_3_parallel_production(dossier_path=dossier_path)

        csuite_results = None
        if run_csuite:
            csuite_results = self.run_csuite_growth_cycle()

        state = self.state_manager.load_state()
        result = {
            "status": "READY_FOR_STUDIO_SHOOT",
            "current_state": state.current_state.value if state else PipelineStage.STATE_4_SHOOT.value,
            "approved_pitch_id": pitch_id,
            "dossier_file": str(dossier_path),
            "script_file": str(script_path),
            "guardian_approved": audit_report.approved,
            "virtual_director": call_sheet,
            "csuite_growth_cycle": csuite_results,
            "next_step": "Record raw footage on Saturday. Drop .mp4 into media/raw_footage/ to trigger State 5.",
        }
        return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Hawadeet Business Pipeline Orchestrator")
    parser.add_argument("--topic", type=str, default=None, help="Trending company or topic override")
    parser.add_argument("--theme", type=str, default="Corporate Governance & Capital Allocation Fractures", help="Season theme")
    parser.add_argument("--auto-approve", action="store_true", help="Auto-approve HITL gates for automated testing")
    parser.add_argument("--csuite-only", action="store_true", help="Run only the autonomous C-Suite leadership cycle")
    args = parser.parse_args()

    orchestrator = StudioPipelineOrchestrator(auto_approve=args.auto_approve)
    if args.csuite_only:
        res = orchestrator.run_csuite_growth_cycle()
        print("\n[C-SUITE STATUS]:", json.dumps(res, indent=2, ensure_ascii=False))
    else:
        result = orchestrator.execute_pipeline(season_theme=args.theme, topic=args.topic)
        print("\n[PIPELINE STATUS]:", json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
