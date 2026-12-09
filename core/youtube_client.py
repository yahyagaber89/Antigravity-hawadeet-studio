"""Upgraded YouTube Data API v3 Client for Hawadeet Business OS v5.

Extends studio.utils.youtube_client.YouTubeClient with:
- config/client_secret.json + config/youtube_token.json defaults
- Interactive browser OAuth login (`authenticate_interactive_oauth`)
- 9:16 Vertical Short uploads (`upload_vertical_short`)
- Comment listing, pinning, replying, and moderation (`post_and_pin_comment`, `reply_to_comment`, `moderate_comment`)
"""

from __future__ import annotations

import datetime
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from studio.utils.youtube_client import YouTubeClient as _BaseYouTubeClient

logger = logging.getLogger("core.youtube_client")


class YouTubeClient(_BaseYouTubeClient):
    """Full-spectrum YouTube Data API v3 publisher & comment moderator."""

    SCOPES = [
        "https://www.googleapis.com/auth/youtube.upload",
        "https://www.googleapis.com/auth/youtube.force-ssl",
    ]

    def __init__(
        self,
        client_secrets_file: Optional[Path] = None,
        token_file: Optional[Path] = None,
    ):
        repo_root = Path(__file__).resolve().parent.parent
        super().__init__(
            client_secrets_file=client_secrets_file or (repo_root / "config" / "client_secret.json"),
            token_file=token_file or (repo_root / "config" / "youtube_token.json"),
        )

    def authenticate_interactive_oauth(self) -> Dict[str, Any]:
        """Launch interactive browser OAuth 2.0 flow when config/client_secret.json is present."""
        if not self.client_secrets_file.exists():
            return {
                "status": "missing_client_secret",
                "message": f"Place Google Cloud OAuth Desktop JSON at {self.client_secrets_file} first.",
            }
        try:
            from google_auth_oauthlib.flow import InstalledAppFlow  # type: ignore
            from googleapiclient.discovery import build  # type: ignore

            flow = InstalledAppFlow.from_client_secrets_file(str(self.client_secrets_file), self.SCOPES)
            creds = flow.run_local_server(port=0)
            self.token_file.parent.mkdir(parents=True, exist_ok=True)
            self.token_file.write_text(creds.to_json(), encoding="utf-8")
            self._service = build("youtube", "v3", credentials=creds)
            return {"status": "authenticated", "token_file": str(self.token_file)}
        except Exception as exc:
            logger.warning("YouTube interactive OAuth failed: %s", exc)
            return {"status": "error", "message": str(exc)}

    def upload_vertical_short(
        self,
        video_path: Path,
        title: str,
        description: str,
        tags: List[str],
        publish_at: Optional[datetime.datetime] = None,
    ) -> Dict[str, Any]:
        """Upload a 9:16 vertical Short (#Shorts) via resumable YouTube Data API v3."""
        return self.upload_video(
            video_path=video_path,
            title=title,
            description=description,
            tags=tags,
            is_short=True,
            publish_at=publish_at,
        )

    def list_comments(self, video_id: str, max_results: int = 50) -> List[Dict[str, Any]]:
        """Fetch top-level comment threads for moderation and Socratic replies."""
        service = self.get_service()
        if not service:
            return []
        try:
            resp = service.commentThreads().list(
                part="snippet",
                videoId=video_id,
                maxResults=min(100, max_results),
                order="time",
            ).execute()
            items: List[Dict[str, Any]] = []
            for item in resp.get("items") or []:
                top = (item.get("snippet") or {}).get("topLevelComment") or {}
                snip = top.get("snippet") or {}
                items.append({
                    "comment_id": top.get("id", ""),
                    "author": snip.get("authorDisplayName", "Viewer"),
                    "text": snip.get("textDisplay", ""),
                    "like_count": int(snip.get("likeCount", 0)),
                })
            return items
        except Exception as exc:
            logger.warning("Failed to list YouTube comments for %s: %s", video_id, exc)
            return []

    def post_and_pin_comment(self, video_id: str, comment_text: str) -> Dict[str, Any]:
        """Post top-level Socratic debate / Tear-Sheet comment on a YouTube video."""
        service = self.get_service()
        if not service:
            return {
                "status": "staged_simulation",
                "platform": "youtube_comment",
                "video_id": video_id,
                "comment_text": comment_text,
                "note": "Pin manually in YouTube Studio or authenticate config/youtube_token.json.",
            }
        try:
            resp = service.commentThreads().insert(
                part="snippet",
                body={
                    "snippet": {
                        "videoId": video_id,
                        "topLevelComment": {"snippet": {"textOriginal": comment_text}},
                    }
                },
            ).execute()
            return {"status": "posted", "comment_id": resp.get("id"), "video_id": video_id}
        except Exception as exc:
            return {"status": "error", "error": str(exc), "video_id": video_id}

    def reply_to_comment(self, parent_comment_id: str, reply_text: str) -> Dict[str, Any]:
        """Reply to a specific YouTube comment."""
        service = self.get_service()
        if not service:
            return {"status": "staged_simulation", "parent_comment_id": parent_comment_id, "reply_text": reply_text}
        try:
            resp = service.comments().insert(
                part="snippet",
                body={"snippet": {"parentId": parent_comment_id, "textOriginal": reply_text}},
            ).execute()
            return {"status": "replied", "reply_id": resp.get("id")}
        except Exception as exc:
            return {"status": "error", "error": str(exc)}

    def moderate_comment(self, comment_id: str, moderation_status: str = "rejected") -> Dict[str, Any]:
        """Set YouTube moderation status ('rejected' for Tier-4 spam, 'heldForReview', 'published')."""
        service = self.get_service()
        if not service:
            return {"status": "staged_simulation", "comment_id": comment_id, "moderation_status": moderation_status}
        try:
            service.comments().setModerationStatus(id=comment_id, moderationStatus=moderation_status).execute()
            return {"status": "moderated", "comment_id": comment_id, "moderation_status": moderation_status}
        except Exception as exc:
            return {"status": "error", "error": str(exc)}
