"""Notion Board Sync Engine for Hawadeet Business.

Synchronizes episode pipeline states, agent task assignments, gate approvals,
and the Year 1 52-episode masterplan directly into a Notion Database / Kanban board.
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests
from agents.cso import CSOAgent
from core.api_handler import load_env_file
from studio.orchestrator.state_manager import StateManager

load_env_file()
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("studio.tools.notion_sync")


class NotionBoardSync:
    def __init__(self, api_key: Optional[str] = None, database_id: Optional[str] = None):
        self.api_key = api_key or os.getenv("NOTION_API_KEY", "")
        self.database_id = database_id or os.getenv("NOTION_DATABASE_ID", "")
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Notion-Version": "2022-06-28",
            "Content-Type": "application/json",
        }
        self.state_manager = StateManager()
        self.cso = CSOAgent()

    def is_configured(self) -> bool:
        return bool(self.api_key and self.database_id)

    def sync_live_episode_status(self) -> Dict[str, Any]:
        """Sync current active episode and pipeline gate status to Notion."""
        if not self.is_configured():
            logger.warning("Notion API credentials not configured (NOTION_API_KEY / NOTION_DATABASE_ID).")
            return {"status": "skipped", "reason": "Credentials missing"}

        state = self.state_manager.load_state()
        if not state:
            return {"status": "skipped", "reason": "No active pipeline state"}

        # Build Notion page properties
        properties = {
            "Episode": {
                "title": [{"text": {"content": f"EP-01: {state.episode_id}"}}]
            },
            "Status": {
                "select": {"name": state.current_state.value}
            },
            "Gate 1 Approved": {
                "checkbox": state.gate_approvals.gate_1_pitch_approved
            },
            "Gate 2 Approved": {
                "checkbox": state.gate_approvals.gate_2_dossier_approved
            },
            "Gate 3 Approved": {
                "checkbox": state.gate_approvals.gate_3_script_approved
            },
        }

        payload = {
            "parent": {"database_id": self.database_id},
            "properties": properties,
        }

        try:
            resp = requests.post("https://api.notion.com/v1/pages", headers=self.headers, json=payload, timeout=20)
            if resp.status_code in (200, 201):
                logger.info("Successfully pushed episode %s to Notion!", state.episode_id)
                return {"status": "success", "page_id": resp.json().get("id")}
            else:
                logger.error("Notion API error: %d - %s", resp.status_code, resp.text)
                return {"status": "error", "code": resp.status_code, "detail": resp.text}
        except Exception as e:
            logger.error("Exception syncing to Notion: %s", e)
            return {"status": "error", "exception": str(e)}

    def populate_season_1_masterplan(self) -> List[Dict[str, Any]]:
        """Push all Season 1 global corporate case studies into Notion as Kanban cards."""
        if not self.is_configured():
            return []

        master_strategy = self.cso.generate_year_1_master_strategy()
        seasons = master_strategy.get("year_1_seasons", [])
        results = []

        for season in seasons:
            s_name = f"Season {season['season_number']}: {season['quarter']}"
            for ep_title in season.get("sample_episodes", []):
                payload = {
                    "parent": {"database_id": self.database_id},
                    "properties": {
                        "Episode": {"title": [{"text": {"content": ep_title}}]},
                        "Season": {"select": {"name": s_name}},
                        "Status": {"select": {"name": "Backlog"}},
                        "Assigned Agent": {"select": {"name": "CSO"}},
                    },
                }
                try:
                    resp = requests.post("https://api.notion.com/v1/pages", headers=self.headers, json=payload, timeout=15)
                    if resp.status_code in (200, 201):
                        results.append({"title": ep_title, "status": "created"})
                except Exception as e:
                    logger.error("Error creating episode card for %s: %s", ep_title, e)

        return results


def main():
    syncer = NotionBoardSync()
    if not syncer.is_configured():
        print("\n⚠️ Notion credentials not detected in .env!")
        print("To enable Notion synchronization, add:")
        print("  NOTION_API_KEY=secret_...")
        print("  NOTION_DATABASE_ID=...")
        print("Or use the official Notion Plugin in Antigravity!\n")
    else:
        print("🚀 Syncing live studio pipeline to Notion...")
        res = syncer.sync_live_episode_status()
        print(f"Result: {res}")


if __name__ == "__main__":
    main()

