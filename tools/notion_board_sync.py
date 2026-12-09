"""Notion Board Sync Engine for Hawadeet Business.

Synchronizes episode pipeline states, agent task assignments, gate approvals,
and the Year 1 52-episode masterplan directly into a Notion Database / Kanban board.
"""

from __future__ import annotations

import json
import logging
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests
from agents.cso import CSOAgent
from core.api_handler import load_env_file
from studio.orchestrator.state_manager import StateManager

load_env_file()
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("studio.tools.notion_sync")


def normalize_notion_id(raw_id: str) -> str:
    """Extract clean 32-character Notion UUID from URL or raw string."""
    clean = raw_id.strip()
    match = re.search(r"([0-9a-fA-F]{32})", clean)
    if match:
        return match.group(1)
    # Check if already with hyphens
    match_hyphen = re.search(r"([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})", clean)
    if match_hyphen:
        return match_hyphen.group(1).replace("-", "")
    return clean


class NotionBoardSync:
    def __init__(self, api_key: Optional[str] = None, page_or_db_id: Optional[str] = None):
        self.api_key = api_key or os.getenv("NOTION_API_KEY", "")
        raw_id = page_or_db_id or os.getenv("NOTION_DATABASE_ID", "")
        self.target_id = normalize_notion_id(raw_id)
        self.database_id = self.target_id

        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Notion-Version": "2022-06-28",
            "Content-Type": "application/json",
        }
        self.state_manager = StateManager()
        self.cso = CSOAgent()

    def is_configured(self) -> bool:
        return bool(self.api_key and self.target_id)

    def test_connection(self) -> Tuple[bool, str]:
        """Test API key and check if target page/database is accessible."""
        if not self.is_configured():
            return False, "Notion credentials missing in .env"

        resp = requests.post("https://api.notion.com/v1/search", headers=self.headers, json={}, timeout=15)
        if resp.status_code != 200:
            return False, f"Notion API error {resp.status_code}: {resp.text}"

        results = resp.json().get("results", [])
        if not results:
            return False, "Integration '7Bs Studio' is authenticated, but no pages are shared with it yet. Please open your Notion page, click '...' in the top-right -> Connections -> select '7Bs Studio'."

        return True, f"Successfully connected! Accessible pages/databases: {len(results)}"

    def resolve_or_create_database(self) -> Optional[str]:
        """Ensure we have a working database ID. If target is a page, create a Kanban database inside it."""
        # 1. Check if target_id is already a database
        db_resp = requests.get(f"https://api.notion.com/v1/databases/{self.target_id}", headers=self.headers, timeout=15)
        if db_resp.status_code == 200:
            logger.info("Target ID %s is a valid database.", self.target_id)
            self.database_id = self.target_id
            return self.database_id

        # 2. Check if target_id is a page
        page_resp = requests.get(f"https://api.notion.com/v1/pages/{self.target_id}", headers=self.headers, timeout=15)
        if page_resp.status_code == 200:
            logger.info("Target ID %s is a Notion Page. Checking for child databases...", self.target_id)
            # Check child blocks
            blocks_resp = requests.get(f"https://api.notion.com/v1/blocks/{self.target_id}/children", headers=self.headers, timeout=15)
            if blocks_resp.status_code == 200:
                for block in blocks_resp.json().get("results", []):
                    if block.get("type") == "child_database":
                        self.database_id = block["id"].replace("-", "")
                        logger.info("Found existing child database in page: %s", self.database_id)
                        return self.database_id

            # Create new Kanban database inside this page
            logger.info("Creating new 'Hawadeet Business - Master Kanban' inside page %s...", self.target_id)
            create_payload = {
                "parent": {"type": "page_id", "page_id": self.target_id},
                "title": [{"type": "text", "text": {"content": "Hawadeet Business - Studio Production Kanban"}}],
                "properties": {
                    "Episode": {"title": {}},
                    "Season": {
                        "select": {
                            "options": [
                                {"name": "Season 1: Q1 Governance", "color": "blue"},
                                {"name": "Season 2: Q2 Unit Economics", "color": "orange"},
                                {"name": "Season 3: Q3 M&A", "color": "purple"},
                                {"name": "Season 4: Q4 Digital Transformation", "color": "green"},
                            ]
                        }
                    },
                    "Status": {
                        "select": {
                            "options": [
                                {"name": "Ideation", "color": "gray"},
                                {"name": "SEC Research Dossier", "color": "yellow"},
                                {"name": "Script & Legal Audit", "color": "pink"},
                                {"name": "Saturday Filming", "color": "blue"},
                                {"name": "Filmora Assembly", "color": "purple"},
                                {"name": "Published", "color": "green"},
                            ]
                        }
                    },
                    "Assigned Agent": {
                        "select": {
                            "options": [
                                {"name": "CSO", "color": "blue"},
                                {"name": "Research", "color": "orange"},
                                {"name": "Scriptwriter", "color": "pink"},
                                {"name": "Guardian", "color": "red"},
                                {"name": "Virtual Director", "color": "purple"},
                                {"name": "CMO", "color": "green"},
                                {"name": "Dida", "color": "yellow"},
                            ]
                        }
                    },
                    "Gate 1 Approved": {"checkbox": {}},
                    "Gate 2 Approved": {"checkbox": {}},
                    "Gate 3 Approved": {"checkbox": {}},
                },
            }
            create_resp = requests.post("https://api.notion.com/v1/databases", headers=self.headers, json=create_payload, timeout=20)
            if create_resp.status_code in (200, 201):
                self.database_id = create_resp.json().get("id", "").replace("-", "")
                logger.info("Successfully created Notion Database: %s", self.database_id)
                return self.database_id
            else:
                logger.error("Failed to create database inside page: %s", create_resp.text)

        logger.error("Target ID %s could not be found or accessed. Make sure page is shared with '7Bs Studio'.", self.target_id)
        return None

    def sync_live_episode_status(self) -> Dict[str, Any]:
        """Sync current active episode and pipeline gate status to Notion."""
        db_id = self.resolve_or_create_database()
        if not db_id:
            return {"status": "error", "reason": "No accessible database"}

        state = self.state_manager.load_state()
        if not state:
            return {"status": "skipped", "reason": "No active pipeline state"}

        properties = {
            "Episode": {"title": [{"text": {"content": f"EP-01: {state.episode_id}"}}]},
            "Season": {"select": {"name": "Season 1: Q1 Governance"}},
            "Status": {"select": {"name": "Ideation"}},
            "Assigned Agent": {"select": {"name": "CSO"}},
            "Gate 1 Approved": {"checkbox": state.gate_approvals.gate_1_pitch_approved},
            "Gate 2 Approved": {"checkbox": state.gate_approvals.gate_2_dossier_approved},
            "Gate 3 Approved": {"checkbox": state.gate_approvals.gate_3_script_approved},
        }

        payload = {"parent": {"database_id": db_id}, "properties": properties}
        try:
            resp = requests.post("https://api.notion.com/v1/pages", headers=self.headers, json=payload, timeout=20)
            if resp.status_code in (200, 201):
                logger.info("Successfully synced active episode to Notion!")
                return {"status": "success", "page_id": resp.json().get("id")}
            else:
                return {"status": "error", "detail": resp.text}
        except Exception as e:
            return {"status": "error", "exception": str(e)}

    def populate_season_1_masterplan(self) -> List[Dict[str, Any]]:
        """Push all Season 1 global corporate case studies into Notion as Kanban cards."""
        db_id = self.resolve_or_create_database()
        if not db_id:
            return []

        master_strategy = self.cso.generate_year_1_master_strategy()
        seasons = master_strategy.get("year_1_seasons", [])
        results = []

        season_map = {
            1: "Season 1: Q1 Governance",
            2: "Season 2: Q2 Unit Economics",
            3: "Season 3: Q3 M&A",
            4: "Season 4: Q4 Digital Transformation",
        }

        for season in seasons:
            s_num = season.get("season_number", 1)
            s_name = season_map.get(s_num, "Season 1: Q1 Governance")
            for ep_title in season.get("sample_episodes", []):
                payload = {
                    "parent": {"database_id": db_id},
                    "properties": {
                        "Episode": {"title": [{"text": {"content": ep_title}}]},
                        "Season": {"select": {"name": s_name}},
                        "Status": {"select": {"name": "Ideation"}},
                        "Assigned Agent": {"select": {"name": "CSO"}},
                    },
                }
                try:
                    resp = requests.post("https://api.notion.com/v1/pages", headers=self.headers, json=payload, timeout=15)
                    if resp.status_code in (200, 201):
                        results.append({"title": ep_title, "status": "created"})
                except Exception as e:
                    logger.error("Error creating episode card for %s: %s", ep_title, e)

        logger.info("Populated %d episodes into Notion Kanban!", len(results))
        return results


def main():
    syncer = NotionBoardSync()
    ok, msg = syncer.test_connection()
    print(f"Connection test: {ok} - {msg}")
    if ok:
        print("Syncing live state and masterplan...")
        res = syncer.sync_live_episode_status()
        print("Live state:", res)
        eps = syncer.populate_season_1_masterplan()
        print(f"Episodes created in Notion: {len(eps)}")


if __name__ == "__main__":
    main()
