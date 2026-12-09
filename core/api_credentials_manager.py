"""8-Platform API Credential Audit & Interactive Setup Wizard for Hawadeet Business."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List, Optional


class APICredentialsManager:
    """Inspects .env and config/ for all 8 studio API integrations and manages interactive setup."""

    PLATFORM_SPECS: List[Dict[str, Any]] = [
        {
            "id": "gemini",
            "platform": "Google Gemini API",
            "env_keys": ["GEMINI_API_KEY"],
            "config_files": [],
            "capabilities": "Live ModelTier.PRO + Nano Banana / Imagen thumbnail generation",
            "setup_hint": "Get API key from Google AI Studio (aistudio.google.com) -> set GEMINI_API_KEY in .env",
        },
        {
            "id": "elevenlabs",
            "platform": "ElevenLabs Voice Clone API",
            "env_keys": ["ELEVENLABS_API_KEY", "ELEVENLABS_VOICE_ID"],
            "config_files": [],
            "capabilities": "Cloned Dr. Yahya voice-over for 'شوف الحدوتة كاملة على اليوتيوب'",
            "setup_hint": "Get xi-api-key from elevenlabs.io (ELEVENLABS_VOICE_ID auto-clones from yahya_voice_ref.wav if blank)",
        },
        {
            "id": "youtube",
            "platform": "YouTube Data API v3",
            "env_keys": [],
            "config_files": ["client_secret.json", "youtube_token.json"],
            "capabilities": "Main 16:9 Episode + YouTube 9:16 Shorts + Pinned Comment + Live Comment Moderation",
            "setup_hint": "Place Google Cloud OAuth Desktop JSON at config/client_secret.json, then run --setup for OAuth login",
        },
        {
            "id": "meta",
            "platform": "Meta Graph API",
            "env_keys": ["META_ACCESS_TOKEN", "FACEBOOK_PAGE_ID", "INSTAGRAM_BUSINESS_ACCOUNT_ID"],
            "config_files": [],
            "capabilities": "Facebook Reels (9:16), Facebook Long-Form Post, Instagram Reels (9:16)",
            "setup_hint": "Generate Page/IG User Token in Meta Developers Graph Explorer with pages_manage_posts & instagram_content_publish",
        },
        {
            "id": "tiktok",
            "platform": "TikTok Content Posting API",
            "env_keys": ["TIKTOK_ACCESS_TOKEN"],
            "config_files": [],
            "capabilities": "TikTok 9:16 Shorts auto-publishing",
            "setup_hint": "Create TikTok Developer app with video.publish scope -> set TIKTOK_ACCESS_TOKEN in .env",
        },
        {
            "id": "linkedin",
            "platform": "LinkedIn API",
            "env_keys": ["LINKEDIN_ACCESS_TOKEN", "LINKEDIN_AUTHOR_URN"],
            "config_files": [],
            "capabilities": "LinkedIn Written Post (AR/EN), 7-Slide PDF Carousel, LinkedIn 9:16 Short Videos",
            "setup_hint": "OAuth 2.0 token with w_member_social + urn:li:person:... (or urn:li:organization:...)",
        },
        {
            "id": "x_twitter",
            "platform": "X / Twitter API v2",
            "env_keys": ["X_API_KEY", "X_API_SECRET", "X_ACCESS_TOKEN", "X_ACCESS_TOKEN_SECRET"],
            "config_files": [],
            "capabilities": "X 6-Post Viral Documentary Thread",
            "setup_hint": "Create Project & App in developer.x.com with Read+Write OAuth 1.0a keys",
        },
        {
            "id": "telegram",
            "platform": "Telegram Bot API",
            "env_keys": ["TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"],
            "config_files": [],
            "capabilities": "DidaAgent mobile approvals & Golden Hour comment moderation",
            "setup_hint": "Create bot via @BotFather -> set TELEGRAM_BOT_TOKEN and your TELEGRAM_CHAT_ID",
        },
    ]

    def __init__(
        self,
        env_path: Optional[Path] = None,
        config_dir: Optional[Path] = None,
    ):
        repo_root = Path(__file__).resolve().parent.parent
        self.env_path = Path(env_path) if env_path else (repo_root / ".env")
        self.config_dir = Path(config_dir) if config_dir else (repo_root / "config")

    def _read_env_dict(self) -> Dict[str, str]:
        """Parse .env file and merge with current process environment."""
        values: Dict[str, str] = {}
        if self.env_path.exists():
            for line in self.env_path.read_text(encoding="utf-8").splitlines():
                stripped = line.strip()
                if not stripped or stripped.startswith("#") or "=" not in stripped:
                    continue
                k, v = stripped.split("=", 1)
                values[k.strip()] = v.strip().strip('"').strip("'")
        for k, v in os.environ.items():
            if v and k not in values:
                values[k] = v
        return values

    def _upsert_env_keys(self, updates: Dict[str, str]) -> None:
        """Persist non-empty key updates into .env while preserving existing entries."""
        if not updates:
            return
        lines: List[str] = []
        if self.env_path.exists():
            lines = self.env_path.read_text(encoding="utf-8").splitlines()

        remaining = dict(updates)
        new_lines: List[str] = []
        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith("#") and "=" in stripped:
                k = stripped.split("=", 1)[0].strip()
                if k in remaining:
                    new_lines.append(f"{k}={remaining.pop(k)}")
                    continue
            new_lines.append(line)
        for k, v in remaining.items():
            new_lines.append(f"{k}={v}")

        self.env_path.parent.mkdir(parents=True, exist_ok=True)
        self.env_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
        for k, v in updates.items():
            os.environ[k] = v

    def get_readiness_matrix(self) -> List[Dict[str, Any]]:
        """Evaluate readiness across all 8 studio API platforms."""
        env_vals = self._read_env_dict()
        matrix: List[Dict[str, Any]] = []
        for spec in self.PLATFORM_SPECS:
            present: List[str] = []
            missing: List[str] = []
            for k in spec["env_keys"]:
                if str(env_vals.get(k) or "").strip():
                    present.append(k)
                else:
                    missing.append(k)
            for cf in spec["config_files"]:
                if (self.config_dir / cf).exists():
                    present.append(f"config/{cf}")
                else:
                    missing.append(f"config/{cf}")

            if not missing:
                status = "READY"
            elif present:
                status = "PARTIAL"
            else:
                status = "NEEDS_KEY"

            matrix.append({
                "id": spec["id"],
                "platform": spec["platform"],
                "status": status,
                "present_keys": present,
                "missing_keys": missing,
                "capabilities": spec["capabilities"],
                "setup_hint": spec["setup_hint"],
            })
        return matrix

    def format_markdown_readiness_table(self) -> str:
        """Render the 8-Platform API Readiness Table as Markdown."""
        rows = [
            "| Platform | Status | Missing Keys / Files | Studio Capabilities |",
            "| :--- | :---: | :--- | :--- |",
        ]
        for item in self.get_readiness_matrix():
            miss = ", ".join(f"`{m}`" for m in item["missing_keys"]) if item["missing_keys"] else "None"
            rows.append(
                f"| **{item['platform']}** | `{item['status']}` | {miss} | {item['capabilities']} |"
            )
        return "\n".join(rows)

    def print_api_readiness_report(self) -> None:
        """Print formatted 8-Platform API Readiness Report to stdout."""
        print("\n=== HAWADEET OS v5 — 8-PLATFORM API READINESS MATRIX ===")
        for item in self.get_readiness_matrix():
            miss = ", ".join(item["missing_keys"]) if item["missing_keys"] else "All set"
            print(f"  [{item['status']:<9}] {item['platform']:<28} | Missing: {miss}")
            if item["missing_keys"]:
                print(f"             Hint: {item['setup_hint']}")

    def prompt_and_save_missing_keys(self) -> Dict[str, str]:
        """Interactive CLI wizard prompting for missing .env API keys and saving them."""
        updates: Dict[str, str] = {}
        print("\n=== INTERACTIVE API CREDENTIAL SETUP WIZARD ===")
        print("Press Enter to skip any key you want to configure later.\n")
        for item in self.get_readiness_matrix():
            env_missing = [m for m in item["missing_keys"] if not m.startswith("config/")]
            if not env_missing:
                continue
            print(f"[{item['platform']}] {item['capabilities']}")
            print(f"  Guide: {item['setup_hint']}")
            for key in env_missing:
                val = input(f"  Enter {key}: ").strip()
                if val:
                    updates[key] = val
        if updates:
            self._upsert_env_keys(updates)
            print(f"\nSaved {len(updates)} key(s) into {self.env_path}.")
        else:
            print("\nNo new keys entered.")
        return updates
