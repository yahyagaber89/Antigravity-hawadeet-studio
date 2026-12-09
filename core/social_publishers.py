"""Omnichannel Social & Video Publishers for Hawadeet Business OS v5.

Provides live REST API publishing with clean staged_simulation fallback when keys
are not yet configured in .env:
- MetaGraphPublisher (Facebook Posts, Facebook 9:16 Reels, Instagram 9:16 Reels)
- TikTokPublisher (TikTok 9:16 Shorts)
- LinkedInPublisher (LinkedIn AR/EN Posts, 7-Slide PDF Carousel, 9:16 Short Video)
- XTwitterPublisher (X / Twitter 6-Post Viral Thread)
- TelegramNotifier (DidaAgent mobile approvals & moderation alerts)
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

logger = logging.getLogger("core.social_publishers")


class MetaGraphPublisher:
    """Meta Graph API v20.0 publisher for Facebook Page Posts/Reels and Instagram Reels."""

    GRAPH_BASE = "https://graph.facebook.com/v20.0"

    def __init__(
        self,
        access_token: Optional[str] = None,
        facebook_page_id: Optional[str] = None,
        instagram_account_id: Optional[str] = None,
    ):
        self.access_token = (access_token or os.getenv("META_ACCESS_TOKEN") or "").strip()
        self.facebook_page_id = (facebook_page_id or os.getenv("FACEBOOK_PAGE_ID") or "").strip()
        self.instagram_account_id = (instagram_account_id or os.getenv("INSTAGRAM_BUSINESS_ACCOUNT_ID") or "").strip()
        self._page_token_cache: Optional[str] = None

    def _get_page_token(self) -> str:
        """Resolve the Page Access Token for facebook_page_id when META_ACCESS_TOKEN is a User token."""
        if self._page_token_cache:
            return self._page_token_cache
        if not (self.access_token and self.facebook_page_id):
            return self.access_token
        try:
            resp = requests.get(
                f"{self.GRAPH_BASE}/me/accounts",
                params={"fields": "id,access_token", "access_token": self.access_token},
                timeout=20,
            )
            if resp.ok:
                for page in resp.json().get("data") or []:
                    if str(page.get("id")) == self.facebook_page_id and page.get("access_token"):
                        self._page_token_cache = str(page["access_token"]).strip()
                        return self._page_token_cache
        except Exception:
            pass
        self._page_token_cache = self.access_token
        return self._page_token_cache

    def publish_facebook_post(self, message: str, link: Optional[str] = None) -> Dict[str, Any]:
        if not (self.access_token and self.facebook_page_id):
            return {"status": "staged_simulation", "platform": "facebook_post", "chars": len(message)}
        page_tok = self._get_page_token()
        payload: Dict[str, Any] = {"message": message, "access_token": page_tok}
        if link:
            payload["link"] = link
        resp = requests.post(f"{self.GRAPH_BASE}/{self.facebook_page_id}/feed", data=payload, timeout=30)
        return {"status": "published" if resp.ok else "error", "platform": "facebook_post", "response": resp.json()}

    def publish_facebook_photo(
        self,
        image_path: Path,
        caption: str,
        scheduled_publish_time: Optional[int] = None,
    ) -> Dict[str, Any]:
        import json as _json

        p = Path(image_path)
        if not (self.access_token and self.facebook_page_id):
            return {"status": "staged_simulation", "platform": "facebook_photo", "image_path": str(p)}
        if not p.exists():
            return {"status": "error", "platform": "facebook_photo", "error": f"Image not found: {p}"}
        page_tok = self._get_page_token()
        with p.open("rb") as fh:
            up_resp = requests.post(
                f"{self.GRAPH_BASE}/{self.facebook_page_id}/photos",
                data={"published": "false", "access_token": page_tok},
                files={"source": (p.name, fh, "image/png" if p.suffix.lower() == ".png" else "image/jpeg")},
                timeout=60,
            )
        up_data = up_resp.json() if up_resp.content else {}
        photo_id = up_data.get("id")
        if not (up_resp.ok and photo_id):
            return {
                "status": "error",
                "platform": "facebook_photo",
                "stage": "upload_unpublished",
                "photo_id": photo_id,
                "post_id": None,
                "public_image_url": None,
                "response": up_data,
            }

        public_image_url = None
        try:
            img_q = requests.get(
                f"{self.GRAPH_BASE}/{photo_id}",
                params={"fields": "images", "access_token": page_tok},
                timeout=20,
            )
            if img_q.ok:
                imgs = img_q.json().get("images") or []
                if imgs:
                    public_image_url = imgs[0].get("source")
        except Exception:
            pass

        feed_data_req: Dict[str, Any] = {
            "message": caption,
            "attached_media[0]": _json.dumps({"media_fbid": str(photo_id)}),
            "access_token": page_tok,
        }
        if scheduled_publish_time is not None:
            feed_data_req["published"] = "false"
            feed_data_req["scheduled_publish_time"] = str(int(scheduled_publish_time))

        feed_resp = requests.post(
            f"{self.GRAPH_BASE}/{self.facebook_page_id}/feed",
            data=feed_data_req,
            timeout=30,
        )
        feed_data = feed_resp.json() if feed_resp.content else {}
        post_id = feed_data.get("id")
        ok_status = "scheduled" if scheduled_publish_time is not None else "published"
        return {
            "status": ok_status if feed_resp.ok else "error",
            "platform": "facebook_photo",
            "photo_id": photo_id,
            "post_id": post_id,
            "public_image_url": public_image_url,
            "scheduled_publish_time": scheduled_publish_time,
            "response": feed_data,
        }

    def comment_on_post(self, post_id: str, message: str) -> Dict[str, Any]:
        if not (self.access_token and post_id):
            return {"status": "staged_simulation", "platform": "facebook_comment", "post_id": post_id}
        page_tok = self._get_page_token()
        resp = requests.post(
            f"{self.GRAPH_BASE}/{post_id}/comments",
            data={"message": message, "access_token": page_tok},
            timeout=30,
        )
        return {"status": "published" if resp.ok else "error", "platform": "facebook_comment", "response": resp.json()}

    def update_facebook_post_message(self, post_id: str, message: str) -> Dict[str, Any]:
        """Edit an existing Facebook Page post/feed caption in place without deleting or re-posting."""
        if not (self.access_token and post_id):
            return {"status": "staged_simulation", "platform": "facebook_post_update", "post_id": post_id}
        page_tok = self._get_page_token()
        resp = requests.post(
            f"{self.GRAPH_BASE}/{post_id}",
            data={"message": message, "access_token": page_tok},
            timeout=30,
        )
        data = resp.json() if resp.content else {}
        return {
            "status": "updated" if resp.ok else "error",
            "platform": "facebook_post_update",
            "post_id": post_id,
            "response": data,
        }

    def update_facebook_video_description(
        self,
        video_id: str,
        description: str,
        title: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Edit an existing Facebook Page video/Reel description in place."""
        if not (self.access_token and video_id):
            return {"status": "staged_simulation", "platform": "facebook_video_update", "video_id": video_id}
        page_tok = self._get_page_token()
        payload: Dict[str, Any] = {"description": description, "access_token": page_tok}
        if title:
            payload["title"] = title[:255]
        resp = requests.post(
            f"{self.GRAPH_BASE}/{video_id}",
            data=payload,
            timeout=30,
        )
        data = resp.json() if resp.content else {}
        return {
            "status": "updated" if resp.ok else "error",
            "platform": "facebook_video_update",
            "video_id": video_id,
            "response": data,
        }

    def publish_instagram_image(self, image_url: str, caption: str) -> Dict[str, Any]:
        if not (self.access_token and self.instagram_account_id):
            return {"status": "staged_simulation", "platform": "instagram_image", "image_url": image_url}
        if not str(image_url).startswith("http"):
            return {"status": "error", "platform": "instagram_image", "error": "Instagram Graph API requires a public HTTPS image_url."}
        create_resp = requests.post(
            f"{self.GRAPH_BASE}/{self.instagram_account_id}/media",
            data={"image_url": image_url, "caption": caption, "access_token": self.access_token},
            timeout=30,
        )
        if not create_resp.ok:
            return {"status": "error", "platform": "instagram_image", "response": create_resp.text}
        creation_id = create_resp.json().get("id")
        pub_resp = requests.post(
            f"{self.GRAPH_BASE}/{self.instagram_account_id}/media_publish",
            data={"creation_id": creation_id, "access_token": self.access_token},
            timeout=30,
        )
        return {
            "status": "published" if pub_resp.ok else "error",
            "platform": "instagram_image",
            "creation_id": creation_id,
            "response": pub_resp.json() if pub_resp.content else {},
        }

    def publish_facebook_reel(
        self,
        video_path: Path,
        description: str,
        scheduled_publish_time: Optional[int] = None,
    ) -> Dict[str, Any]:
        v_path = Path(video_path)
        if not (self.access_token and self.facebook_page_id):
            return {"status": "staged_simulation", "platform": "facebook_reels", "video_path": str(v_path)}
        if not v_path.exists():
            return {"status": "error", "platform": "facebook_reels", "error": f"Video not found: {v_path}"}
        page_tok = self._get_page_token()
        init_resp = requests.post(
            f"{self.GRAPH_BASE}/{self.facebook_page_id}/video_reels",
            data={"upload_phase": "start", "access_token": page_tok},
            timeout=30,
        )
        if not init_resp.ok:
            return {"status": "error", "platform": "facebook_reels", "stage": "start", "response": init_resp.text}
        data = init_resp.json()
        video_id = data.get("video_id")
        upload_url = data.get("upload_url")
        if upload_url:
            up_resp = requests.post(
                upload_url,
                headers={"Authorization": f"OAuth {page_tok}", "offset": "0", "file_size": str(v_path.stat().st_size)},
                data=v_path.read_bytes(),
                timeout=180,
            )
            if not up_resp.ok:
                return {
                    "status": "error",
                    "platform": "facebook_reels",
                    "stage": "upload_bytes",
                    "status_code": up_resp.status_code,
                    "response": up_resp.text,
                }
        finish_data: Dict[str, Any] = {
            "upload_phase": "finish",
            "video_id": video_id,
            "description": description,
            "access_token": page_tok,
        }
        if scheduled_publish_time is not None:
            finish_data["video_state"] = "SCHEDULED"
            finish_data["scheduled_publish_time"] = str(int(scheduled_publish_time))
        else:
            finish_data["video_state"] = "PUBLISHED"

        fin = requests.post(
            f"{self.GRAPH_BASE}/{self.facebook_page_id}/video_reels",
            data=finish_data,
            timeout=60,
        )
        fin_data = fin.json() if fin.content else {}
        ok_status = "scheduled" if scheduled_publish_time is not None else "published"
        return {
            "status": ok_status if fin.ok else "error",
            "platform": "facebook_reels",
            "video_id": video_id,
            "scheduled_publish_time": scheduled_publish_time,
            "response": fin_data,
        }

    def publish_facebook_video(
        self,
        video_path: Path,
        title: str,
        description: str,
        scheduled_publish_time: Optional[int] = None,
    ) -> Dict[str, Any]:
        """3-phase resumable Page video upload (supports >90s vertical videos and scheduled_publish_time)."""
        v_path = Path(video_path)
        if not (self.access_token and self.facebook_page_id):
            return {"status": "staged_simulation", "platform": "facebook_video", "video_path": str(v_path)}
        if not v_path.exists():
            return {"status": "error", "platform": "facebook_video", "error": f"Video not found: {v_path}"}

        page_tok = self._get_page_token()
        graph_video_url = f"https://graph-video.facebook.com/v20.0/{self.facebook_page_id}/videos"
        file_size = v_path.stat().st_size

        start_resp = requests.post(
            graph_video_url,
            data={"upload_phase": "start", "file_size": str(file_size), "access_token": page_tok},
            timeout=30,
        )
        start_data = start_resp.json() if start_resp.content else {}
        upload_session_id = start_data.get("upload_session_id")
        video_id = start_data.get("video_id")
        if not (start_resp.ok and upload_session_id):
            return {
                "status": "error",
                "platform": "facebook_video",
                "stage": "start",
                "status_code": start_resp.status_code,
                "response": start_data,
            }

        start_off = int(start_data.get("start_offset", 0))
        end_off = int(start_data.get("end_offset", file_size))
        with v_path.open("rb") as fh:
            while start_off < end_off:
                fh.seek(start_off)
                chunk = fh.read(end_off - start_off)
                tr_resp = requests.post(
                    graph_video_url,
                    data={
                        "upload_phase": "transfer",
                        "upload_session_id": upload_session_id,
                        "start_offset": str(start_off),
                        "access_token": page_tok,
                    },
                    files={"video_file_chunk": (v_path.name, chunk, "video/mp4")},
                    timeout=180,
                )
                tr_data = tr_resp.json() if tr_resp.content else {}
                if not tr_resp.ok:
                    return {
                        "status": "error",
                        "platform": "facebook_video",
                        "stage": "transfer",
                        "status_code": tr_resp.status_code,
                        "video_id": video_id,
                        "response": tr_data,
                    }
                start_off = int(tr_data.get("start_offset", end_off))
                end_off = int(tr_data.get("end_offset", start_off))

        fin_payload: Dict[str, Any] = {
            "upload_phase": "finish",
            "upload_session_id": upload_session_id,
            "title": (title or "")[:255],
            "description": description,
            "access_token": page_tok,
        }
        if scheduled_publish_time is not None:
            fin_payload["published"] = "false"
            fin_payload["scheduled_publish_time"] = str(int(scheduled_publish_time))

        fin_resp = requests.post(graph_video_url, data=fin_payload, timeout=60)
        fin_data = fin_resp.json() if fin_resp.content else {}
        ok_status = "scheduled" if scheduled_publish_time is not None else "published"
        return {
            "status": ok_status if fin_resp.ok else "error",
            "platform": "facebook_video",
            "video_id": video_id,
            "scheduled_publish_time": scheduled_publish_time,
            "response": fin_data,
        }

    def publish_instagram_reel(self, video_url_or_path: str, caption: str) -> Dict[str, Any]:
        if not (self.access_token and self.instagram_account_id):
            return {"status": "staged_simulation", "platform": "instagram_reels", "source": str(video_url_or_path)}
        if not str(video_url_or_path).startswith("http"):
            return {
                "status": "staged_local_file",
                "platform": "instagram_reels",
                "message": "Instagram Graph API requires a public HTTPS video_url; upload staged.",
                "local_path": str(video_url_or_path),
            }
        create_resp = requests.post(
            f"{self.GRAPH_BASE}/{self.instagram_account_id}/media",
            data={"media_type": "REELS", "video_url": video_url_or_path, "caption": caption, "access_token": self.access_token},
            timeout=30,
        )
        if not create_resp.ok:
            return {"status": "error", "platform": "instagram_reels", "response": create_resp.text}
        creation_id = create_resp.json().get("id")
        pub_resp = requests.post(
            f"{self.GRAPH_BASE}/{self.instagram_account_id}/media_publish",
            data={"creation_id": creation_id, "access_token": self.access_token},
            timeout=30,
        )
        return {"status": "published" if pub_resp.ok else "error", "platform": "instagram_reels", "creation_id": creation_id}


class TikTokPublisher:
    """TikTok Content Posting API v2 publisher for 9:16 Shorts."""

    def __init__(self, access_token: Optional[str] = None):
        self.access_token = (access_token or os.getenv("TIKTOK_ACCESS_TOKEN") or "").strip()

    def publish_tiktok_video(self, video_path: Path, caption: str) -> Dict[str, Any]:
        v_path = Path(video_path)
        if not self.access_token:
            return {"status": "staged_simulation", "platform": "tiktok", "video_path": str(v_path)}
        file_size = v_path.stat().st_size if v_path.exists() else 0
        init_resp = requests.post(
            "https://open.tiktokapis.com/v2/post/publish/video/init/",
            headers={"Authorization": f"Bearer {self.access_token}", "Content-Type": "application/json"},
            json={
                "post_info": {"title": caption[:150], "privacy_level": "PUBLIC_TO_EVERYONE"},
                "source_info": {"source": "FILE_UPLOAD", "video_size": file_size, "chunk_size": file_size, "total_chunk_count": 1},
            },
            timeout=30,
        )
        return {"status": "initialized" if init_resp.ok else "error", "platform": "tiktok", "response": init_resp.json()}


class LinkedInPublisher:
    """LinkedIn REST API publisher for Posts (AR/EN), 7-Slide PDF Carousels, and 9:16 Short Videos."""

    def __init__(self, access_token: Optional[str] = None, author_urn: Optional[str] = None):
        self.access_token = (access_token or os.getenv("LINKEDIN_ACCESS_TOKEN") or "").strip()
        self.author_urn = (author_urn or os.getenv("LINKEDIN_AUTHOR_URN") or "").strip()

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0",
            "LinkedIn-Version": "202601",
        }

    def publish_linkedin_post(self, text: str) -> Dict[str, Any]:
        if not (self.access_token and self.author_urn):
            return {"status": "staged_simulation", "platform": "linkedin_post", "chars": len(text)}
        resp = requests.post(
            "https://api.linkedin.com/rest/posts",
            headers=self._headers(),
            json={
                "author": self.author_urn,
                "commentary": text,
                "visibility": "PUBLIC",
                "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [], "thirdPartyDistributionChannels": []},
                "lifecycleState": "PUBLISHED",
            },
            timeout=30,
        )
        return {
            "status": "published" if resp.ok else "error",
            "platform": "linkedin_post",
            "status_code": resp.status_code,
            "post_urn": resp.headers.get("x-restli-id"),
            "response": resp.text if not resp.ok else "",
        }

    def publish_linkedin_image_post(self, image_path: Path, commentary: str, alt_text: str = "Business حواديت") -> Dict[str, Any]:
        p = Path(image_path)
        if not (self.access_token and self.author_urn):
            return {"status": "staged_simulation", "platform": "linkedin_image_post", "image_path": str(p)}
        if not p.exists():
            return {"status": "error", "platform": "linkedin_image_post", "error": f"Image not found: {p}"}
        init_resp = requests.post(
            "https://api.linkedin.com/rest/images?action=initializeUpload",
            headers=self._headers(),
            json={"initializeUploadRequest": {"owner": self.author_urn}},
            timeout=30,
        )
        if not init_resp.ok:
            return {"status": "error", "platform": "linkedin_image_post", "stage": "init", "response": init_resp.text}
        val = init_resp.json().get("value") or {}
        upload_url = val.get("uploadUrl")
        image_urn = val.get("image")
        put_resp = requests.put(
            upload_url,
            headers={"Authorization": f"Bearer {self.access_token}"},
            data=p.read_bytes(),
            timeout=60,
        )
        if not put_resp.ok:
            return {"status": "error", "platform": "linkedin_image_post", "stage": "upload", "status_code": put_resp.status_code}
        post_resp = requests.post(
            "https://api.linkedin.com/rest/posts",
            headers=self._headers(),
            json={
                "author": self.author_urn,
                "commentary": commentary,
                "visibility": "PUBLIC",
                "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [], "thirdPartyDistributionChannels": []},
                "content": {"media": {"altText": alt_text, "id": image_urn}},
                "lifecycleState": "PUBLISHED",
            },
            timeout=30,
        )
        return {
            "status": "published" if post_resp.ok else "error",
            "platform": "linkedin_image_post",
            "status_code": post_resp.status_code,
            "image_urn": image_urn,
            "post_urn": post_resp.headers.get("x-restli-id"),
            "response": post_resp.text if not post_resp.ok else "",
        }

    def publish_linkedin_pdf_carousel(
        self,
        pdf_path: Path,
        commentary: str,
        title: str = "Hawadeet Business Strategy Playbook",
    ) -> Dict[str, Any]:
        p = Path(pdf_path)
        if not (self.access_token and self.author_urn):
            return {"status": "staged_simulation", "platform": "linkedin_pdf_carousel", "pdf_path": str(p)}
        init_resp = requests.post(
            "https://api.linkedin.com/rest/documents?action=initializeUpload",
            headers=self._headers(),
            json={"initializeUploadRequest": {"owner": self.author_urn}},
            timeout=30,
        )
        if not init_resp.ok:
            return {"status": "error", "platform": "linkedin_pdf_carousel", "response": init_resp.text}
        val = init_resp.json().get("value") or {}
        upload_url = val.get("uploadUrl")
        doc_urn = val.get("document")
        if upload_url and p.exists():
            requests.put(upload_url, headers={"Authorization": f"Bearer {self.access_token}"}, data=p.read_bytes(), timeout=60)
        post_resp = requests.post(
            "https://api.linkedin.com/rest/posts",
            headers=self._headers(),
            json={
                "author": self.author_urn,
                "commentary": commentary,
                "visibility": "PUBLIC",
                "distribution": {"feedDistribution": "MAIN_FEED"},
                "content": {"media": {"title": title, "id": doc_urn}},
                "lifecycleState": "PUBLISHED",
            },
            timeout=30,
        )
        return {"status": "published" if post_resp.ok else "error", "platform": "linkedin_pdf_carousel", "document_urn": doc_urn}

    def publish_linkedin_short_video(self, video_path: Path, commentary: str) -> Dict[str, Any]:
        v = Path(video_path)
        if not (self.access_token and self.author_urn):
            return {"status": "staged_simulation", "platform": "linkedin_vertical_video", "video_path": str(v)}
        return {"status": "staged_ready", "platform": "linkedin_vertical_video", "video_path": str(v), "commentary_chars": len(commentary)}


class XTwitterPublisher:
    """X / Twitter API v2 thread publisher."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        access_token: Optional[str] = None,
        access_token_secret: Optional[str] = None,
    ):
        self.api_key = (api_key or os.getenv("X_API_KEY") or "").strip()
        self.api_secret = (api_secret or os.getenv("X_API_SECRET") or "").strip()
        self.access_token = (access_token or os.getenv("X_ACCESS_TOKEN") or "").strip()
        self.access_token_secret = (access_token_secret or os.getenv("X_ACCESS_TOKEN_SECRET") or "").strip()

    def publish_x_thread(self, tweets: List[str], media_path: Optional[Path] = None) -> Dict[str, Any]:
        if not (self.api_key and self.api_secret and self.access_token and self.access_token_secret):
            return {"status": "staged_simulation", "platform": "x_thread", "tweet_count": len(tweets)}
        from requests_oauthlib import OAuth1

        auth = OAuth1(self.api_key, self.api_secret, self.access_token, self.access_token_secret)
        media_id: Optional[str] = None
        if media_path and Path(media_path).exists():
            p = Path(media_path)
            with p.open("rb") as fh:
                m_resp = requests.post(
                    "https://upload.twitter.com/1.1/media/upload.json",
                    auth=auth,
                    files={"media": (p.name, fh)},
                    timeout=60,
                )
            if m_resp.ok:
                media_id = m_resp.json().get("media_id_string")

        posted_ids: List[str] = []
        prev_id: Optional[str] = None
        for idx, tw in enumerate(tweets):
            payload: Dict[str, Any] = {"text": tw}
            if idx == 0 and media_id:
                payload["media"] = {"media_ids": [media_id]}
            if prev_id:
                payload["reply"] = {"in_reply_to_tweet_id": prev_id}
            resp = requests.post("https://api.twitter.com/2/tweets", auth=auth, json=payload, timeout=30)
            if not resp.ok:
                return {
                    "status": "error",
                    "platform": "x_thread",
                    "failed_index": idx,
                    "posted_ids": posted_ids,
                    "status_code": resp.status_code,
                    "response": resp.text,
                }
            tid = (resp.json().get("data") or {}).get("id")
            if tid:
                posted_ids.append(tid)
                prev_id = tid
        return {"status": "published", "platform": "x_thread", "tweet_count": len(posted_ids), "tweet_ids": posted_ids}


class TelegramNotifier:
    """Telegram Bot API notifier for DidaAgent mobile approvals & moderation alerts."""

    def __init__(self, bot_token: Optional[str] = None, chat_id: Optional[str] = None):
        self.bot_token = (bot_token or os.getenv("TELEGRAM_BOT_TOKEN") or "").strip()
        self.chat_id = (chat_id or os.getenv("TELEGRAM_CHAT_ID") or "").strip()

    def send_message(self, text: str) -> Dict[str, Any]:
        if not (self.bot_token and self.chat_id):
            return {"status": "staged_simulation", "platform": "telegram", "chars": len(text)}
        resp = requests.post(
            f"https://api.telegram.org/bot{self.bot_token}/sendMessage",
            json={"chat_id": self.chat_id, "text": text},
            timeout=20,
        )
        return {"status": "sent" if resp.ok else "error", "platform": "telegram"}
