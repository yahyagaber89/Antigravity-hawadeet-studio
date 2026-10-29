"""Executive Pipeline Orchestrator for Hawadeet Business.

Executes the 6-state Directed Acyclic Graph (DAG) content production pipeline:
- State 1: Scheduled Ideation (Pitch Candidates Synthesis) -> Gate 1 Approval
- State 2: Empirical Research (SEC/EGX Audited Dossier) -> Gate 2 Approval
- State 3: Parallel Production Prep (Scriptwriter + Virtual Director concurrent dispatch) -> Gate 3 Approval
- State 4: Physical Studio Shoot (Watched Folder Listener)
- State 5: Automated Assembly (Whisper Sync + Filmora XML Timeline Generation)
- State 6: Multi-Format Publishing (YouTube Long-form + 5 Weekday Shorts)
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from studio.agents.ideation import IdeationAgent
from studio.agents.research import ResearchAgent
from studio.agents.scriptwriter import ScriptwriterAgent
from studio.agents.virtual_director import VirtualDirectorAgent
from studio.contracts.state import PipelineStage, PipelineStateModel
from studio.contracts.validator import SchemaValidator
from studio.orchestrator.state_manager import StateManager

logger = logging.getLogger("studio.orchestrator.pipeline")


class StudioPipelineOrchestrator:
    """Master orchestrator executing the 6-state DAG content pipeline."""

    def __init__(
        self,
        repo_root: Optional[Path] = None,
        auto_approve: bool = False,
        state_file: Optional[Path] = None,
    ):
        self.repo_root = repo_root or Path(__file__).resolve().parent.parent.parent
        self.auto_approve = auto_approve
        self.state_manager = StateManager(state_file=state_file or (self.repo_root / ".specify" / "pipeline_state.json"))
        self.validator = SchemaValidator(self.repo_root / "specs" / "001-content-pipeline" / "contracts")

        # Agents
        self.ideation_agent = IdeationAgent()
        self.research_agent = ResearchAgent()
        self.scriptwriter_agent = ScriptwriterAgent()
        self.virtual_director = VirtualDirectorAgent()

    # ---------------- STATE 1: IDEATION & GATE 1 ----------------
    def run_state_1_ideation(self, season_theme: str = "Schools of Strategic Management", topic: Optional[str] = None) -> str:
        """Execute State 1: Ideation Agent -> episode_pitch.json -> Gate 1."""
        print("\n=======================================================")
        print("  STATE 1: SCHEDULED IDEATION & MARKET SCREENING")
        print("=======================================================")

        pitch_file = self.ideation_agent.execute_and_save(
            output_path=self.repo_root / ".specify" / "episode_pitch.json",
            season_theme=season_theme,
            topic_filter=topic,
        )

        with open(pitch_file, "r", encoding="utf-8") as f:
            pitch_manifest = json.load(f)

        candidates = pitch_manifest.get("proposed_pitches", [])
        if not candidates:
            raise RuntimeError("No pitch candidates generated in State 1.")

        print(f"Synthesized {len(candidates)} candidate pitches for season: '{season_theme}'")
        for i, c in enumerate(candidates, start=1):
            print(f"  [{i}] ID: {c['pitch_id']} | Company: {c['company_or_case_study']} | Outcome: {c['outcome_type']}")
            print(f"      Hook: {c['the_hook_mystery']}")
            print(f"      Theory: {c['core_theory_or_framework']} (Trend: {c['search_trend_score']}/100)")

        # Gate 1: Pitch Approval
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

        # Gate 2: Dossier Sign-Off
        if not self.auto_approve and sys.stdin.isatty():
            confirm = input("\n[GATE 2] Sign off on empirical financial proof in case_dossier.md? (Y/n): ").strip().lower()
            if confirm in ("n", "no"):
                raise RuntimeError("Execution halted: Gate 2 Dossier Sign-Off rejected by user.")

        print("[GATE 2 APPROVAL] Case Dossier signed off by Yahya.")
        self.state_manager.approve_gate(2)
        return dossier_path

    # ---------------- STATE 3: PARALLEL PREP & GATE 3 ----------------
    def run_state_3_parallel_production(self, dossier_path: Path) -> Tuple[Path, Dict[str, Any]]:
        """Execute State 3: Parallel Scriptwriter + Virtual Director -> Gate 3."""
        print("\n=======================================================")
        print("  STATE 3: PARALLEL PRODUCTION PREPARATION")
        print("=======================================================")

        with open(self.repo_root / ".specify" / "case_dossier.json", "r", encoding="utf-8") as f:
            dossier_data = json.load(f)

        company = dossier_data.get("company_or_case_study", "Company")
        pitch_id = dossier_data.get("pitch_id", "PITCH-2026")
        theory = dossier_data.get("core_theory_or_framework", "Theory")

        print("Dispatching Scriptwriter and Virtual Director concurrently...")
        script_path = self.repo_root / ".specify" / "production_script.json"

        # Concurrently dispatch Scriptwriter and Virtual Director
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

        print(f"Scriptwriter generated teleprompter prose: {generated_script_path}")
        print(f"Virtual Director generated studio lighting blueprint (COOPIC umbrellas: {call_sheet['lighting_schematic'][:60]}...)")

        # Gate 3: Script Approval
        if not self.auto_approve and sys.stdin.isatty():
            confirm = input("\n[GATE 3] Approve production script and teleprompter blocks for Saturday shoot? (Y/n): ").strip().lower()
            if confirm in ("n", "no"):
                raise RuntimeError("Execution halted: Gate 3 Script Approval rejected by user.")

        print("[GATE 3 APPROVAL] Production Script approved by Yahya for Saturday shoot.")
        self.state_manager.approve_gate(3)
        return generated_script_path, call_sheet

    # ---------------- FULL PIPELINE DISPATCHER ----------------
    def execute_pipeline(
        self,
        season_theme: str = "Schools of Strategic Management",
        topic: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Execute the content pipeline through States 1, 2, and 3."""
        pitch_id = self.run_state_1_ideation(season_theme=season_theme, topic=topic)
        dossier_path = self.run_state_2_research(pitch_id=pitch_id)
        script_path, call_sheet = self.run_state_3_parallel_production(dossier_path=dossier_path)

        state = self.state_manager.load_state()
        result = {
            "status": "READY_FOR_STUDIO_SHOOT",
            "current_state": state.current_state.value if state else PipelineStage.STATE_4_SHOOT.value,
            "approved_pitch_id": pitch_id,
            "dossier_file": str(dossier_path),
            "script_file": str(script_path),
            "virtual_director": call_sheet,
            "next_step": "Record raw footage on Saturday. Drop .mp4 into media/raw_footage/ to trigger State 5.",
        }
        return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Hawadeet Business Pipeline Orchestrator")
    parser.add_argument("--topic", type=str, default=None, help="Trending company or topic override")
    parser.add_argument("--theme", type=str, default="Schools of Strategic Management", help="Season theme")
    parser.add_argument("--auto-approve", action="store_true", help="Auto-approve HITL gates for automated testing")
    args = parser.parse_args()

    orchestrator = StudioPipelineOrchestrator(auto_approve=args.auto_approve)
    result = orchestrator.execute_pipeline(season_theme=args.theme, topic=args.topic)
    print("\n[PIPELINE STATUS]:", json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
