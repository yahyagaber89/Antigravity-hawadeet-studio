"""YouTube Data API v3 Client for Hawadeet Business Studio.

Handles OAuth 2.0 authentication, resumable video uploads, and metadata management.
Provides clean fallback / simulation mode when client_secret.json is not present.
"""

from __future__ import annotations

import datetime
import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger("studio.utils.youtube_client")


class YouTubeClient:
    """Wrapper around YouTube Data API v3 with resumable chunked upload support."""

    SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

    def __init__(
        self,
        client_secrets_file: Optional[Path] = None,
        token_file: Optional[Path] = None,
    ):
        self.client_secrets_file = client_secrets_file or Path("client_secret.json")
        self.token_file = token_file or Path("token.json")
        self._service = None

    def get_service(self):
        """Authenticate or return mock service if credentials not provided."""
        if self._service is not None:
            return self._service

        if not self.client_secrets_file.exists() and not self.token_file.exists():
            logger.info("No client_secret.json found. Operating in simulated YouTube publishing mode.")
            return None

        try:
            from google.auth.transport.requests import Request  # type: ignore
            from google.oauth2.credentials import Credentials  # type: ignore
            from google_auth_oauthlib.flow import InstalledAppFlow  # type: ignore
            from googleapiclient.discovery import build  # type: ignore

            creds = None
            if self.token_file.exists():
                creds = Credentials.from_authorized_user_file(str(self.token_file), self.SCOPES)

            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                elif self.client_secrets_file.exists():
                    flow = InstalledAppFlow.from_client_secrets_file(str(self.client_secrets_file), self.SCOPES)
                    creds = flow.run_local_server(port=0)
                if creds:
                    with open(self.token_file, "w") as token:
                        token.write(creds.to_json())

            if creds:
                self._service = build("youtube", "v3", credentials=creds)
                return self._service
        except Exception as e:
            logger.warning(f"Could not initialize YouTube API client: {e}. Falling back to simulation mode.")

        return None

    def upload_video(
        self,
        video_path: Path,
        title: str,
        description: str,
        tags: List[str],
        category_id: str = "27",  # Education
        is_short: bool = False,
        publish_at: Optional[datetime.datetime] = None,
        thumbnail_path: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Upload video to YouTube with resumable chunking or simulation."""
        video_file = Path(video_path)
        if not video_file.exists():
            raise FileNotFoundError(f"Video file not found: {video_file}")

        if is_short and "#Shorts" not in title and "#Shorts" not in description:
            title = f"{title} #Shorts"

        body = {
            "snippet": {
                "title": title,
                "description": description,
                "tags": tags,
                "categoryId": category_id,
            },
            "status": {
                "privacyStatus": "private" if publish_at else "public",
                "selfDeclaredMadeForKids": False,
            },
        }

        if publish_at:
            body["status"]["publishAt"] = publish_at.isoformat() + "Z"

        service = self.get_service()
        if service:
            try:
                from googleapiclient.http import MediaFileUpload  # type: ignore

                media = MediaFileUpload(str(video_file), chunksize=256 * 1024, resumable=True)
                request = service.videos().insert(
                    part=",".join(body.keys()),
                    body=body,
                    media_body=media,
                )

                response = None
                while response is None:
                    status, response = request.next_chunk()
                    if status:
                        logger.info(f"Uploaded {int(status.progress() * 100)}%")

                video_id = response.get("id")
                logger.info(f"Video uploaded successfully. Video ID: {video_id}")

                # Upload custom thumbnail if provided
                if thumbnail_path and thumbnail_path.exists() and video_id:
                    service.thumbnails().set(
                        videoId=video_id,
                        media_body=MediaFileUpload(str(thumbnail_path)),
                    ).execute()

                return {
                    "video_id": video_id,
                    "title": title,
                    "status": "UPLOADED",
                    "url": f"https://youtu.be/{video_id}",
                    "published_at": publish_at.isoformat() if publish_at else "IMMEDIATE",
                }
            except Exception as e:
                logger.error(f"Live YouTube upload failed: {e}. Returning simulation payload.")

        # Deterministic simulation payload for testing
        sim_id = f"YOUTUBE_SIM_{abs(hash(title)) % 1000000:06d}"
        logger.info(f"[SIMULATED YOUTUBE UPLOAD] {title} -> {sim_id}")
        return {
            "video_id": sim_id,
            "title": title,
            "status": "SIMULATED_UPLOAD",
            "url": f"https://youtu.be/{sim_id}",
            "published_at": publish_at.isoformat() if publish_at else "IMMEDIATE",
            "is_short": is_short,
        }
