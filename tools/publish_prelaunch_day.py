"""Publish Day 1 (Wed Nov 18) or Day 2 (Thu Nov 19) Pre-Launch Campaign across connected social APIs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from core.api_credentials_manager import APICredentialsManager
from core.social_publishers import LinkedInPublisher, MetaGraphPublisher, XTwitterPublisher
from core.youtube_client import YouTubeClient


def _detect_youtube_channel_url() -> str:
    try:
        yt = YouTubeClient()
        svc = yt._get_youtube_service() if hasattr(yt, "_get_youtube_service") else None
        if svc is not None:
            resp = svc.channels().list(part="snippet", mine=True).execute()
            items = resp.get("items") or []
            if items:
                custom = (items[0].get("snippet") or {}).get("customUrl")
                cid = items[0].get("id")
                if custom:
                    handle = custom if custom.startswith("@") else f"@{custom}"
                    return f"https://www.youtube.com/{handle}"
                if cid:
                    return f"https://www.youtube.com/channel/{cid}"
    except Exception:
        pass
    return "https://www.youtube.com/@7awadeetbusiness"


def publish_prelaunch_day(
    day: int,
    linkedin_lang: str = "ar",
    youtube_url: Optional[str] = None,
    dry_run: bool = False,
) -> Dict[str, Any]:
    APICredentialsManager()
    kit_path = ROOT_DIR / "media" / "season0_launch" / "prelaunch_campaign" / "prelaunch_intro_and_teaser_kit.json"
    kit = json.loads(kit_path.read_text(encoding="utf-8"))

    day_key = "day_1_wednesday_nov_18_who_we_are" if day == 1 else "day_2_thursday_nov_19_season0_teaser"
    day_data = kit[day_key]
    card_path = Path(str(day_data["visual_card"]))
    yt_link = youtube_url or (_detect_youtube_channel_url() if not dry_run else "https://www.youtube.com/@7awadeetbusiness")
    if day == 2:
        first_comment_ar = f"اشترك في قناة Business حواديت على يوتيوب وفعل الجرس لمتابعة الحلقة الأولى النهاردة الساعة ٨ مساءً:\n{yt_link}"
    else:
        first_comment_ar = f"اشترك في قناة Business حواديت على يوتيوب وفعل الجرس لمتابعة الحلقة الأولى يوم الجمعة ٨ مساءً:\n{yt_link}"

    fb_text = str(day_data["facebook_post_ar"]).strip()
    ig_text = str(day_data["instagram_caption_ar"]).strip()
    li_ar = str(day_data["linkedin_post_ar"]).strip()
    li_en = str(day_data["linkedin_post_en"]).strip()
    x_thread = [str(t).strip() for t in (day_data.get("x_thread_ar") or []) if str(t).strip()]

    if dry_run:
        return {
            "mode": "dry_run",
            "day": day,
            "card_exists": card_path.exists(),
            "card_path": str(card_path),
            "youtube_url": yt_link,
            "facebook_chars": len(fb_text),
            "instagram_chars": len(ig_text),
            "linkedin_lang": linkedin_lang,
            "linkedin_ar_chars": len(li_ar),
            "linkedin_en_chars": len(li_en),
            "x_thread_tweets": len(x_thread),
        }

    meta = MetaGraphPublisher()
    li = LinkedInPublisher()
    x_pub = XTwitterPublisher()

    results: Dict[str, Any] = {
        "day": day,
        "card_path": str(card_path),
        "youtube_url": yt_link,
        "facebook": None,
        "facebook_first_comment": None,
        "instagram": None,
        "linkedin": {},
        "x_thread": None,
    }

    # 1. Facebook Photo + First Comment
    fb_res = meta.publish_facebook_photo(card_path, fb_text)
    results["facebook"] = fb_res
    if fb_res.get("status") == "published" and fb_res.get("post_id"):
        results["facebook_first_comment"] = meta.comment_on_post(str(fb_res["post_id"]), first_comment_ar)

    # 2. Instagram Image (reuses public Facebook CDN URL from step 1)
    pub_img_url = fb_res.get("public_image_url")
    if pub_img_url:
        results["instagram"] = meta.publish_instagram_image(str(pub_img_url), ig_text)
    else:
        results["instagram"] = {"status": "skipped_no_public_url", "reason": "Facebook photo upload did not return a public CDN URL."}

    # 3. LinkedIn Photo Post
    if linkedin_lang in ("ar", "both"):
        results["linkedin"]["ar"] = li.publish_linkedin_image_post(card_path, li_ar)
    if linkedin_lang in ("en", "both"):
        results["linkedin"]["en"] = li.publish_linkedin_image_post(card_path, li_en)

    # 4. X / Twitter Thread (with cover image attached to tweet 1)
    results["x_thread"] = x_pub.publish_x_thread(x_thread, media_path=card_path)

    report_path = kit_path.parent / f"day{day}_publish_report.json"
    report_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    results["report_path"] = str(report_path)
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish Day 1 or Day 2 Season 0 Pre-Launch Posts.")
    parser.add_argument("--day", type=int, choices=[1, 2], default=1, help="Pre-launch day (1=Wed Nov 18, 2=Thu Nov 19).")
    parser.add_argument("--linkedin-lang", choices=["ar", "en", "both"], default="ar", help="Which LinkedIn version to publish.")
    parser.add_argument("--youtube-url", type=str, default=None, help="Optional override YouTube channel URL for first comment.")
    parser.add_argument("--dry-run", action="store_true", help="Validate assets and payloads without posting.")
    args = parser.parse_args()

    out = publish_prelaunch_day(
        day=args.day,
        linkedin_lang=args.linkedin_lang,
        youtube_url=args.youtube_url,
        dry_run=args.dry_run,
    )
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
