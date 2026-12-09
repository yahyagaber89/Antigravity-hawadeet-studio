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
import ssl
import time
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
        self._creds = None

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
                self._creds = creds
                self._service = build("youtube", "v3", credentials=creds)
                return self._service
        except Exception as e:
            logger.warning(f"Could not initialize YouTube API client: {e}. Falling back to simulation mode.")

        return None

    @staticmethod
    def _fit_youtube_tags(tags: List[str], max_chars: int = 460) -> List[str]:
        """Keep comma-joined tag payload safely under YouTube's 500-character limit."""
        kept: List[str] = []
        seen = set()
        total = 0
        for raw in tags or []:
            t = str(raw).strip()
            if not t or t.lower() in seen:
                continue
            cost = len(t) + (1 if kept else 0)
            if total + cost > max_chars:
                continue
            kept.append(t)
            seen.add(t.lower())
            total += cost
        return kept

    def _reset_http_connections(self, request: Any) -> None:
        """Close cached httplib2 connections so a broken TLS socket cannot be reused."""
        http_obj = getattr(request, "http", None)
        for target in (http_obj, getattr(http_obj, "http", None)):
            conns = getattr(target, "connections", None)
            if isinstance(conns, dict):
                for conn in list(conns.values()):
                    try:
                        conn.close()
                    except Exception:
                        pass
                conns.clear()

    def _next_chunk_with_retry(self, request: Any, label: str, max_attempts: int = 12):
        """Advance a resumable YouTube upload chunk, recovering from transient socket resets and 401/5xx."""
        import http.client
        from google.auth.transport.requests import Request  # type: ignore
        from googleapiclient.errors import HttpError  # type: ignore
        import httplib2  # type: ignore

        for attempt in range(max_attempts):
            try:
                return request.next_chunk(num_retries=3)
            except HttpError as exc:
                status_code = getattr(exc.resp, "status", None)
                if status_code == 401 and self._creds and self._creds.refresh_token:
                    self._creds.refresh(Request())
                    if self.token_file.exists():
                        self.token_file.write_text(self._creds.to_json(), encoding="utf-8")
                elif status_code not in (500, 502, 503, 504):
                    raise
                if attempt == max_attempts - 1:
                    raise
                self._reset_http_connections(request)
                sleep_sec = min(60, 2 ** min(attempt + 1, 5))
                print(
                    f"    [YouTube retry] {label}: HttpError {status_code} "
                    f"(attempt {attempt + 1}/{max_attempts}, sleeping {sleep_sec}s)",
                    flush=True,
                )
                time.sleep(sleep_sec)
            except (
                ConnectionResetError,
                BrokenPipeError,
                TimeoutError,
                ssl.SSLError,
                http.client.HTTPException,
                httplib2.HttpLib2Error,
                OSError,
            ) as exc:
                if attempt == max_attempts - 1:
                    raise
                self._reset_http_connections(request)
                sleep_sec = min(60, 2 ** min(attempt + 1, 5))
                print(
                    f"    [YouTube retry] {label}: {type(exc).__name__}: {exc} "
                    f"(attempt {attempt + 1}/{max_attempts}, sleeping {sleep_sec}s)",
                    flush=True,
                )
                time.sleep(sleep_sec)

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

        title = (title or "").strip()
        description = (description or "").strip()
        if is_short and "#Shorts" not in title and "#Shorts" not in description:
            if len(title) + 8 <= 100:
                title = f"{title} #Shorts"
            else:
                description = f"{description}\n\n#Shorts".strip()
        if len(title) > 100:
            title = title[:97].rstrip() + "..."

        fitted_tags = self._fit_youtube_tags(tags)
        body: Dict[str, Any] = {
            "snippet": {
                "title": title,
                "description": description,
                "tags": fitted_tags,
                "categoryId": category_id,
                "defaultLanguage": "ar",
                "defaultAudioLanguage": "ar",
            },
            "status": {
                "privacyStatus": "private" if publish_at else "public",
                "selfDeclaredMadeForKids": False,
            },
        }

        if publish_at:
            if publish_at.tzinfo is not None:
                utc_dt = publish_at.astimezone(datetime.timezone.utc)
            else:
                utc_dt = publish_at.replace(tzinfo=datetime.timezone.utc)
            body["status"]["publishAt"] = utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

        service = self.get_service()
        if service:
            try:
                from googleapiclient.http import MediaFileUpload  # type: ignore

                media = MediaFileUpload(str(video_file), chunksize=4 * 1024 * 1024, resumable=True)
                request = service.videos().insert(
                    part=",".join(body.keys()),
                    body=body,
                    media_body=media,
                )

                response = None
                last_bucket = -1
                while response is None:
                    status, response = self._next_chunk_with_retry(request, video_file.name)
                    if status:
                        pct = int(status.progress() * 100)
                        bucket = pct // 5
                        if bucket > last_bucket:
                            last_bucket = bucket
                            print(f"    [YouTube upload] {video_file.name}: {pct}%", flush=True)
                            logger.info(f"Uploaded {pct}%")

                video_id = response.get("id")
                print(f"    [YouTube upload] {video_file.name}: 100% -> https://youtu.be/{video_id}", flush=True)
                logger.info(f"Video uploaded successfully. Video ID: {video_id}")

                thumb_status = "none"
                thumb_error = None
                if thumbnail_path and thumbnail_path.exists() and video_id:
                    try:
                        service.thumbnails().set(
                            videoId=video_id,
                            media_body=MediaFileUpload(str(thumbnail_path)),
                        ).execute()
                        thumb_status = "uploaded"
                    except Exception as texc:
                        thumb_status = "error"
                        thumb_error = str(texc)
                        logger.warning(f"Thumbnail upload failed for {video_id}: {texc}")

                out_res: Dict[str, Any] = {
                    "video_id": video_id,
                    "title": title,
                    "status": "UPLOADED",
                    "url": f"https://youtu.be/{video_id}",
                    "published_at": body["status"].get("publishAt", "IMMEDIATE"),
                    "thumbnail_status": thumb_status,
                }
                if thumb_error:
                    out_res["thumbnail_error"] = thumb_error
                return out_res
            except Exception as e:
                logger.error(f"Live YouTube upload failed: {e}")
                return {
                    "video_id": None,
                    "title": title,
                    "status": "ERROR",
                    "error": str(e),
                    "published_at": body["status"].get("publishAt", "IMMEDIATE"),
                    "is_short": is_short,
                }

        # Deterministic simulation payload only when client_secret/token is unconfigured
        sim_id = f"YOUTUBE_SIM_{abs(hash(title)) % 1000000:06d}"
        logger.info(f"[SIMULATED YOUTUBE UPLOAD] {title} -> {sim_id}")
        return {
            "video_id": sim_id,
            "title": title,
            "status": "SIMULATED_UPLOAD",
            "url": f"https://youtu.be/{sim_id}",
            "published_at": body["status"].get("publishAt", "IMMEDIATE"),
            "is_short": is_short,
        }
