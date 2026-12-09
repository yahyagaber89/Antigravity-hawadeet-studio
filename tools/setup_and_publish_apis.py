"""Master 8-Platform API Setup Wizard, Omnichannel Auto-Publisher & Comment Moderator CLI."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from agents.engagement import EngagementAgent
from core.api_credentials_manager import APICredentialsManager
from core.social_publishers import (
    LinkedInPublisher,
    MetaGraphPublisher,
    TelegramNotifier,
    TikTokPublisher,
    XTwitterPublisher,
)
from core.youtube_client import YouTubeClient


def run_check() -> None:
    mgr = APICredentialsManager()
    mgr.print_api_readiness_report()


def run_setup() -> None:
    mgr = APICredentialsManager()
    mgr.print_api_readiness_report()
    mgr.prompt_and_save_missing_keys()

    yt = YouTubeClient()
    if yt.client_secrets_file.exists() and not yt.token_file.exists():
        ans = input("\nFound config/client_secret.json. Launch YouTube OAuth browser login now? [y/N]: ").strip().lower()
        if ans == "y":
            res = yt.authenticate_interactive_oauth()
            print(f"YouTube OAuth result: {res}")
    elif not yt.client_secrets_file.exists():
        print(f"\n[YouTube OAuth] Place your Google Cloud OAuth Desktop JSON at {yt.client_secrets_file} and re-run --setup.")


def run_publish_episode(episode_dir: Path) -> Dict[str, Any]:
    ep_path = Path(episode_dir)
    bp_file = ep_path / "packaging_blueprint_v2.json"
    if not bp_file.exists():
        bp_file = ep_path / "packaging_blueprint.json"
    if not bp_file.exists():
        raise FileNotFoundError(f"No packaging_blueprint*.json found in {ep_path}")

    payload = json.loads(bp_file.read_text(encoding="utf-8"))
    bp = payload.get("blueprint") or {}
    sel_ep = payload.get("selected_episode") or {}
    main_video = Path(str(sel_ep.get("video_path") or ""))
    titles = bp.get("youtube_titles") or [bp.get("episode_topic") or "Hawadeet Business"]
    tags = bp.get("youtube_tags") or []
    desc = str(bp.get("youtube_description") or "")

    thumbs = payload.get("rendered_thumbnails") or {}
    lead_thumb = next((Path(p) for p in thumbs.values() if p and Path(p).exists()), None)

    yt = YouTubeClient()
    meta = MetaGraphPublisher()
    tiktok = TikTokPublisher()
    li = LinkedInPublisher()
    x_pub = XTwitterPublisher()

    results: Dict[str, Any] = {"episode_dir": str(ep_path), "main_video": None, "shorts": [], "posts": {}, "carousel": None, "pinned_comment": None}

    # 1. Main 16:9 YouTube Episode
    if main_video.exists():
        results["main_video"] = yt.upload_video(
            video_path=main_video,
            title=titles[0],
            description=desc,
            tags=tags,
            is_short=False,
            thumbnail_path=lead_thumb,
        )
    else:
        results["main_video"] = {"status": "missing_source_video", "path": str(main_video)}

    # 2. 5-Platform 9:16 Vertical Shorts
    shorts_dir = ep_path / "shorts"
    for idx, sh in enumerate(bp.get("shorts_extraction_plan") or [], start=1):
        short_mp4 = shorts_dir / f"short_{idx}.mp4"
        plat = sh.get("platform_metadata") or {}
        if not short_mp4.exists():
            continue
        yt_meta = plat.get("youtube_shorts") or {}
        fb_meta = plat.get("facebook_reels") or {}
        tt_meta = plat.get("tiktok") or {}
        ig_meta = plat.get("instagram_reels") or {}
        li_meta = plat.get("linkedin_vertical_video") or {}
        results["shorts"].append({
            "short_index": idx,
            "youtube_shorts": yt.upload_vertical_short(
                short_mp4,
                title=str(sh.get("vertical_hook_9_16") or titles[0]),
                description=str(yt_meta.get("hook_caption") or sh.get("caption") or ""),
                tags=tags[:15],
            ),
            "facebook_reels": meta.publish_facebook_reel(short_mp4, str(fb_meta.get("hook_caption") or sh.get("caption") or "")),
            "tiktok": tiktok.publish_tiktok_video(short_mp4, str(tt_meta.get("hook_caption") or sh.get("caption") or "")),
            "instagram_reels": meta.publish_instagram_reel(str(short_mp4), str(ig_meta.get("hook_caption") or sh.get("caption") or "")),
            "linkedin_vertical_video": li.publish_linkedin_short_video(short_mp4, str(li_meta.get("hook_caption") or "")),
        })

    # 3. 3-Platform Written Posts + LinkedIn Native PDF Carousel
    fb_text = str(bp.get("facebook_post_ar") or "").strip()
    li_en = str(bp.get("linkedin_post_en") or bp.get("linkedin_executive_post") or "").strip()
    li_ar = str(bp.get("linkedin_post_ar") or "").strip()
    x_thread = bp.get("x_thread_ar") or bp.get("x_thread_posts") or []

    results["posts"]["facebook"] = meta.publish_facebook_post(fb_text)
    results["posts"]["linkedin_en"] = li.publish_linkedin_post(li_en)
    if li_ar:
        results["posts"]["linkedin_ar"] = li.publish_linkedin_post(li_ar)
    results["posts"]["x_thread"] = x_pub.publish_x_thread(x_thread)

    pdf_path = ep_path / "linkedin_carousel" / "linkedin_carousel_deck.pdf"
    if pdf_path.exists():
        results["carousel"] = li.publish_linkedin_pdf_carousel(pdf_path, commentary=li_en or li_ar)

    # 4. Pinned Comment from blueprint (non-spoiler dilemma) or Executive Tear-Sheet fallback
    vid_id = str((results["main_video"] or {}).get("video_id") or "PENDING_VIDEO_ID")
    pinned_comment_text = str(bp.get("pinned_comment_ar") or "").strip()
    tear_sheet = ep_path / "04b_executive_tear_sheet.md"
    if pinned_comment_text or tear_sheet.exists():
        results["pinned_comment"] = yt.post_and_pin_comment(
            vid_id,
            comment_text=pinned_comment_text
            or "ملخص مجلس الإدارة (2-Page Executive Tear-Sheet) وسؤال المناقشة متاح الآن — شاركنا رأيك التنفيذي في التعليقات!",
        )

    out_report = ep_path / "omnichannel_publish_report.json"
    out_report.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Omnichannel publish summary saved -> {out_report}")
    return results


def run_moderate_comments(video_id: str) -> Dict[str, Any]:
    yt = YouTubeClient()
    eng = EngagementAgent()
    tg = TelegramNotifier()

    comments = yt.list_comments(video_id=video_id, max_results=40)
    if not comments:
        comments = [
            {"comment_id": "sim_1", "author": "Executive_Viewer", "text": "ممتاز، لكن ألا ترى أن ميزة الموزعين في سيزون 0 كانت أهم من المنتج؟"},
            {"comment_id": "sim_2", "author": "SpamBot", "text": "اشتركوا بقناتي اربح 1000 دولار مجانا http://spam.example"},
        ]

    triage = eng.triage_comment_stream(comments)
    actions: List[Dict[str, Any]] = []
    for item in triage.get("triaged_comments") or []:
        tier = str(item.get("tier") or "")
        cid = str(item.get("comment_id") or "")
        if "TIER_4" in tier:
            actions.append({"comment_id": cid, "tier": tier, "action": yt.moderate_comment(cid, "rejected")})
        elif "TIER_1" in tier:
            draft = str(item.get("recommended_reply") or "نقطة استراتيجية ممتازة تستحق النقاش في مجلس الإدارة.")
            tg_res = tg.send_message(f"[Tier-1 Socratic Reply Draft | {video_id}]\nComment: {item.get('text')}\nDraft: {draft}")
            yt_res = yt.reply_to_comment(cid, draft)
            actions.append({"comment_id": cid, "tier": tier, "telegram": tg_res, "youtube_reply": yt_res})

    summary = {"video_id": video_id, "total_scanned": len(comments), "actions": actions}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Hawadeet OS v5 — 8-Platform API Setup, Publisher & Comment Moderator")
    parser.add_argument("--check", action="store_true", help="Print the 8-Platform API Readiness Table.")
    parser.add_argument("--setup", action="store_true", help="Interactive wizard for missing .env keys & YouTube OAuth.")
    parser.add_argument("--publish-episode", type=str, default=None, help="Path to packaged episode directory (e.g. media/season0_launch/ep1_honda).")
    parser.add_argument("--moderate-comments", type=str, default=None, help="YouTube video ID to moderate via EngagementAgent.")
    args = parser.parse_args()

    if args.check:
        run_check()
    if args.setup:
        run_setup()
    if args.publish_episode:
        run_publish_episode(Path(args.publish_episode))
    if args.moderate_comments:
        run_moderate_comments(args.moderate_comments)
    if not any([args.check, args.setup, args.publish_episode, args.moderate_comments]):
        run_check()


if __name__ == "__main__":
    main()
