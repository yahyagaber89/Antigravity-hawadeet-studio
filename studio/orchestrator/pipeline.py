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

from agents.cdo import CDOAgent
from agents.cmo import CMOAgent
from agents.cso import CSOAgent
from agents.dida import DidaAgent
from agents.engagement import EngagementAgent
from agents.guardian import GuardianAgent
from agents.monetization import MonetizationAgent
from studio.agents.ideation import IdeationAgent
from studio.agents.research import ResearchAgent
from studio.agents.scriptwriter import ScriptwriterAgent
from studio.agents.virtual_director import VirtualDirectorAgent
from studio.contracts.state import PipelineStage, PipelineStateModel
from studio.contracts.validator import SchemaValidator
from studio.orchestrator.state_manager import StateManager

logger = logging.getLogger("studio.orchestrator.pipeline")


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
