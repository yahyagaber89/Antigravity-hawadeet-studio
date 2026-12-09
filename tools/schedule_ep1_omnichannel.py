"""Idempotent Omnichannel Scheduler for Episode 1 (Honda 1959) + 5 Vertical Shorts.

Locked Release Calendar (8:00 PM Cairo Time, UTC+2 -> 18:00:00Z UTC):
  1. Fri Nov 20, 2026 20:00 Cairo (18:00Z): Episode 1 Master (YouTube 16:9) + FB Launch Photo Post
  2. Sat Nov 21, 2026 20:00 Cairo (18:00Z): Extracted Short #1 (short_1.mp4)
  3. Sun Nov 22, 2026 20:00 Cairo (18:00Z): Weekly Short #1 (weekly_short_1_practical.mp4)
  4. Mon Nov 23, 2026 20:00 Cairo (18:00Z): Extracted Short #2 (short_2.mp4)
  5. Tue Nov 24, 2026 20:00 Cairo (18:00Z): Weekly Short #2 (weekly_short_2_trending.mp4)
  6. Wed Nov 25, 2026 20:00 Cairo (18:00Z): Extracted Short #3 (short_3.mp4)

Writes persistent idempotent state after EVERY upload to:
  - media/season0_launch/ep1_honda/ep1_schedule_state.json
And generates the browser/manual copy manifest at:
  - media/season0_launch/ep1_honda/browser_schedule_manifest.json
"""

from __future__ import annotations

import argparse
import datetime
import json
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from core.api_credentials_manager import APICredentialsManager
from core.social_publishers import MetaGraphPublisher
from core.youtube_client import YouTubeClient

EP1_DIR = ROOT_DIR / "media" / "season0_launch" / "ep1_honda"
SHORTS_DIR = EP1_DIR / "shorts"
BLUEPRINT_PATH = EP1_DIR / "packaging_blueprint_v2.json"
LAUNCH_KIT_MD = EP1_DIR / "youtube_and_social_launch_kit_v2.md"
STATE_PATH = EP1_DIR / "ep1_schedule_state.json"
BROWSER_MANIFEST_PATH = EP1_DIR / "browser_schedule_manifest.json"
LEAD_THUMB_PATH = EP1_DIR / "v2" / "concept_1_forensic_banner.jpg"
CAROUSEL_PDF_PATH = EP1_DIR / "linkedin_carousel" / "linkedin_carousel_deck.pdf"

EP1_MASTER_DEFAULT = Path(
    r"C:\Users\YahyaGaberTAQAHoldin\OneDrive - TAQA Arabia\AG Projects\Channel Videos\Ready For Upload\EP1- Ready for Upload-1.mp4"
)
LINKEDIN_COMPANY_URL = "https://www.linkedin.com/company/145458840"


def _utc_dt(day_nov_2026: int) -> datetime.datetime:
    return datetime.datetime(2026, 11, day_nov_2026, 18, 0, 0, tzinfo=datetime.timezone.utc)


def _safe_stat(path: Path) -> Dict[str, Any]:
    try:
        exists = path.exists()
        size_mb = round(path.stat().st_size / 1e6, 2) if exists else 0.0
        return {"exists": exists, "readable": True, "size_mb": size_mb}
    except PermissionError as exc:
        return {"exists": False, "readable": False, "size_mb": 0.0, "error": str(exc)}


def _build_clean_ep1_description(raw_desc: str) -> str:
    """Replace template placeholders with clean real links and assert zero placeholders remain."""
    out_lines: List[str] = []
    for line in (raw_desc or "").splitlines():
        if "[LINKEDIN_URL_PLACEHOLDER]" in line:
            out_lines.append(f"• LinkedIn: {LINKEDIN_COMPANY_URL}")
        elif "[X_URL_PLACEHOLDER]" in line:
            out_lines.append("• Instagram & TikTok: @7awadeetbusiness")
        elif "[RESOURCE_LINK_PLACEHOLDER]" in line or "RESOURCE_LINK" in line:
            continue
        else:
            out_lines.append(line)

    cleaned = "\n".join(out_lines).strip()
    assert "PLACEHOLDER" not in cleaned, "Placeholder leaked into Episode 1 YouTube description!"
    links_match = re.search(r"🔗.*?(?=\n\n📚|\Z)", cleaned, flags=re.DOTALL)
    if links_match and ("[" in links_match.group(0) or "]" in links_match.group(0)):
        raise AssertionError(f"Bracket placeholder remained in links block: {links_match.group(0)}")
    return cleaned


def _load_state() -> Dict[str, Any]:
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {
        "episode": "ep1_honda",
        "timezone": "Africa/Cairo (UTC+2)",
        "youtube": {},
        "youtube_pinned_comment": None,
        "facebook": {},
        "browser_scheduled": {"instagram": {}, "tiktok": {}, "linkedin_page": {}},
    }


def _save_state(state: Dict[str, Any]) -> None:
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _extract_kit_shorts_copy() -> Dict[str, Dict[str, str]]:
    """Parse Weekly Short #2 & fallback platform metadata cleanly from youtube_and_social_launch_kit_v2.md."""
    md = LAUNCH_KIT_MD.read_text(encoding="utf-8")
    parsed: Dict[str, Dict[str, str]] = {"weekly_1": {}, "weekly_2": {}}
    m1 = re.search(r"### Weekly Short #1.*?### Weekly Short #2", md, flags=re.DOTALL)
    m2 = re.search(r"### Weekly Short #2.*?\n## 7\.", md, flags=re.DOTALL)
    for key, sec in (("weekly_1", m1.group(0) if m1 else ""), ("weekly_2", m2.group(0) if m2 else "")):
        if not sec:
            continue
        plat_map = {}
        plat_names = ("youtube_shorts", "facebook_reels", "tiktok", "instagram_reels", "linkedin_vertical_video")
        for idx, pname in enumerate(plat_names):
            next_pats = [rf"- `{p}`:" for p in plat_names[idx + 1 :]] + [r"### Weekly Short #2", r"## 7\."]
            pat = rf"- `{pname}`:\s*(.*?)(?=\n(?:{'|'.join(next_pats)})|\Z)"
            mm = re.search(pat, sec, flags=re.DOTALL)
            if mm:
                plat_map[pname] = mm.group(1).strip()
        parsed[key] = plat_map
    return parsed


def _build_schedule_plan(ep1_url_placeholder: str = "<EP1_YOUTUBE_URL>") -> Dict[str, Any]:
    bp_payload = json.loads(BLUEPRINT_PATH.read_text(encoding="utf-8"))
    bp = bp_payload.get("blueprint") or {}
    sel = bp_payload.get("selected_episode") or {}
    kit_weekly = _extract_kit_shorts_copy()

    ep1_video = Path(str(sel.get("video_path") or EP1_MASTER_DEFAULT))
    ep1_title = (bp.get("youtube_titles") or [])[0].strip()
    assert len(ep1_title) <= 100, f"Ep1 title too long ({len(ep1_title)}): {ep1_title}"
    ep1_desc = _build_clean_ep1_description(str(bp.get("youtube_description") or ""))
    ep1_tags = [str(t).strip() for t in (bp.get("youtube_tags") or []) if str(t).strip()]
    pinned_comment_ar = str(bp.get("pinned_comment_ar") or "").strip()

    ext_plans = bp.get("shorts_extraction_plan") or []
    assert len(ext_plans) >= 3, "Expected 3 extracted shorts in blueprint"

    def _ext_meta(idx: int) -> Dict[str, Any]:
        pm = ext_plans[idx].get("platform_metadata") or {}
        return {
            "yt_desc": str((pm.get("youtube_shorts") or {}).get("hook_caption") or ext_plans[idx].get("caption") or "").strip(),
            "fb_desc": str((pm.get("facebook_reels") or {}).get("hook_caption") or ext_plans[idx].get("caption") or "").strip(),
            "ig_caption": str((pm.get("instagram_reels") or {}).get("hook_caption") or ext_plans[idx].get("caption") or "").strip(),
            "tt_caption": str((pm.get("tiktok") or {}).get("hook_caption") or ext_plans[idx].get("caption") or "").strip(),
            "li_caption": str((pm.get("linkedin_vertical_video") or {}).get("hook_caption") or ext_plans[idx].get("caption") or "").strip(),
        }

    ext1 = _ext_meta(0)
    ext2 = _ext_meta(1)
    ext3 = _ext_meta(2)
    wk1 = kit_weekly.get("weekly_1") or {}
    wk2 = kit_weekly.get("weekly_2") or {}

    fb_ep1_base = str(bp.get("facebook_post_ar") or "").strip()
    li_en_ep1 = str(bp.get("linkedin_post_en") or "").strip()
    li_ar_ep1 = str(bp.get("linkedin_post_ar") or "").strip()
    x_thread_ep1 = [str(x).strip() for x in (bp.get("x_thread_ar") or []) if str(x).strip()]

    items: List[Dict[str, Any]] = [
        {
            "key": "ep1_main",
            "label": "Episode 1 — Honda 1959",
            "day_cairo": "Fri Nov 20, 2026 @ 8:00 PM",
            "dt_utc": _utc_dt(20),
            "is_short": False,
            "video_path": ep1_video,
            "thumbnail_path": LEAD_THUMB_PATH,
            "yt_title": ep1_title,
            "yt_desc": ep1_desc,
            "yt_tags": ep1_tags,
            "fb_mode": "photo_post",
            "fb_image": LEAD_THUMB_PATH,
            "fb_caption_template": f"{fb_ep1_base}\n\n▶ شاهد الحلقة الأولى كاملة على يوتيوب الآن:\n{{EP1_URL}}\n\n— Business حواديت — يحيى جابر\n#حواديت_بيزنس #هوندا #إدارة_الأعمال #ريادة_الأعمال",
            "ig_mode": "image_post",
            "ig_media": LEAD_THUMB_PATH,
            "ig_caption_template": f"{fb_ep1_base}\n\n🔗 لينك الحلقة الكاملة على يوتيوب في البايو 👇\n\n— Business حواديت — يحيى جابر\n#حواديت_بيزنس #هوندا #إدارة_الأعمال #ريادة_الأعمال",
            "li_mode": "pdf_carousel",
            "li_media": CAROUSEL_PDF_PATH,
            "li_title": "7-Slide Strategic Management Playbook: Honda 1959",
            "li_caption_template": f"{li_en_ep1}\n\n▶ Watch Episode 01 on YouTube:\n{{EP1_URL}}",
            "li_ar_caption_template": f"{li_ar_ep1}\n\n▶ شاهد الحلقة كاملة على يوتيوب:\n{{EP1_URL}}",
        },
        {
            "key": "short_1_ext",
            "label": "Extracted Short #1 (Honda Sleeping on Floor / Burnt Engines)",
            "day_cairo": "Sat Nov 21, 2026 @ 8:00 PM",
            "dt_utc": _utc_dt(21),
            "is_short": True,
            "duration_sec": 60.30,
            "video_path": SHORTS_DIR / "short_1.mp4",
            "yt_title": "مدير هوندا بينام على الأرض والمواتير بتنفجر! #Shorts",
            "yt_desc_template": f"{ext1['yt_desc']}\n\n▶ شاهد الحلقة الأولى كاملة (هوندا ١٩٥٩):\n{{EP1_URL}}",
            "yt_tags": ep1_tags[:15] + ["Shorts", "Honda"],
            "fb_mode": "reel_or_video",
            "fb_title": "مدير هوندا بينام على الأرض والمواتير بتنفجر!",
            "fb_caption_template": f"{ext1['fb_desc']}\n\n▶ شاهد الحلقة الكاملة على يوتيوب:\n{{EP1_URL}}",
            "ig_mode": "reel",
            "ig_media": SHORTS_DIR / "short_1.mp4",
            "ig_caption_template": f"{ext1['ig_caption']}\n\n▶ الحلقة الكاملة على يوتيوب (الرابط في البايو)",
            "tt_media": SHORTS_DIR / "short_1.mp4",
            "tt_caption_template": ext1["tt_caption"],
            "li_mode": "video",
            "li_media": SHORTS_DIR / "short_1.mp4",
            "li_caption_template": f"{ext1['li_caption']}\n\n▶ Full Episode on YouTube: {{EP1_URL}}",
        },
        {
            "key": "weekly_1_practical",
            "label": "Weekly Short #1 (3 Practical Rules — Deliberate vs Emergent)",
            "day_cairo": "Sun Nov 22, 2026 @ 8:00 PM",
            "dt_utc": _utc_dt(22),
            "is_short": True,
            "duration_sec": 175.98,
            "video_path": SHORTS_DIR / "weekly_short_1_practical.mp4",
            "yt_title": "٣ قواعد تحمي شركتك من فخ الخطة المثالية — تطبيق عملي من أزمة هوندا ١٩٥٩ #Shorts",
            "yt_desc_template": f"{wk1.get('youtube_shorts', '')}\n\n▶ شاهد الحلقة الأولى كاملة (هوندا ١٩٥٩):\n{{EP1_URL}}".strip(),
            "yt_tags": ep1_tags[:15] + ["Shorts", "Mintzberg", "استراتيجية"],
            "fb_mode": "video_over_90s",
            "fb_title": "٣ قواعد تحمي شركتك من فخ الخطة المثالية — تطبيق عملي من أزمة هوندا ١٩٥٩",
            "fb_caption_template": f"{wk1.get('facebook_reels', '')}\n\n▶ شاهد الحلقة الكاملة على يوتيوب:\n{{EP1_URL}}".strip(),
            "ig_mode": "reel",
            "ig_media": SHORTS_DIR / "weekly_short_1_practical.mp4",
            "ig_caption_template": f"{wk1.get('instagram_reels', '')}\n\n▶ الحلقة الكاملة على يوتيوب (الرابط في البايو)".strip(),
            "tt_media": SHORTS_DIR / "weekly_short_1_practical.mp4",
            "tt_caption_template": wk1.get("tiktok", ""),
            "li_mode": "video",
            "li_media": SHORTS_DIR / "weekly_short_1_practical.mp4",
            "li_caption_template": f"{wk1.get('linkedin_vertical_video', '')}\n\n▶ Full Episode on YouTube: {{EP1_URL}}".strip(),
        },
        {
            "key": "short_2_ext",
            "label": "Extracted Short #2 (Management Pride vs Street Pull)",
            "day_cairo": "Mon Nov 23, 2026 @ 8:00 PM",
            "dt_utc": _utc_dt(23),
            "is_short": True,
            "duration_sec": 84.49,
            "video_path": SHORTS_DIR / "short_2.mp4",
            "yt_title": "كبرياء المدير كاد يدمر هوندا قبل ما الخزنة تفضى! #Shorts",
            "yt_desc_template": f"{ext2['yt_desc']}\n\n▶ شاهد الحلقة الأولى كاملة (هوندا ١٩٥٩):\n{{EP1_URL}}",
            "yt_tags": ep1_tags[:15] + ["Shorts", "Honda"],
            "fb_mode": "reel_or_video",
            "fb_title": "كبرياء المدير كاد يدمر هوندا قبل ما الخزنة تفضى!",
            "fb_caption_template": f"{ext2['fb_desc']}\n\n▶ شاهد الحلقة الكاملة على يوتيوب:\n{{EP1_URL}}",
            "ig_mode": "reel",
            "ig_media": SHORTS_DIR / "short_2.mp4",
            "ig_caption_template": f"{ext2['ig_caption']}\n\n▶ الحلقة الكاملة على يوتيوب (الرابط في البايو)",
            "tt_media": SHORTS_DIR / "short_2.mp4",
            "tt_caption_template": ext2["tt_caption"],
            "li_mode": "video",
            "li_media": SHORTS_DIR / "short_2.mp4",
            "li_caption_template": f"{ext2['li_caption']}\n\n▶ Full Episode on YouTube: {{EP1_URL}}",
        },
        {
            "key": "weekly_2_trending",
            "label": "Weekly Short #2 (ChatGPT by Accident — OpenAI vs Google)",
            "day_cairo": "Tue Nov 24, 2026 @ 8:00 PM",
            "dt_utc": _utc_dt(24),
            "is_short": True,
            "duration_sec": 156.36,
            "video_path": SHORTS_DIR / "weekly_short_2_trending.mp4",
            "yt_title": "ChatGPT طلع بالصدفة! إزاي مشروع في أسبوعين قلب OpenAI وأربك جوجل؟ #Shorts",
            "yt_desc_template": f"{wk2.get('youtube_shorts', '')}\n\n▶ شاهد الحلقة الأولى كاملة (هوندا ١٩٥٩):\n{{EP1_URL}}".strip(),
            "yt_tags": ep1_tags[:14] + ["Shorts", "OpenAI", "ChatGPT", "Google"],
            "fb_mode": "video_over_90s",
            "fb_title": "ChatGPT طلع بالصدفة! إزاي مشروع في أسبوعين قلب OpenAI وأربك جوجل؟",
            "fb_caption_template": f"{wk2.get('facebook_reels', '')}\n\n▶ شاهد الحلقة الكاملة على يوتيوب:\n{{EP1_URL}}".strip(),
            "ig_mode": "reel",
            "ig_media": SHORTS_DIR / "weekly_short_2_trending.mp4",
            "ig_caption_template": f"{wk2.get('instagram_reels', '')}\n\n▶ الحلقة الكاملة على يوتيوب (الرابط في البايو)".strip(),
            "tt_media": SHORTS_DIR / "weekly_short_2_trending.mp4",
            "tt_caption_template": wk2.get("tiktok", ""),
            "li_mode": "video",
            "li_media": SHORTS_DIR / "weekly_short_2_trending.mp4",
            "li_caption_template": f"{wk2.get('linkedin_vertical_video', '')}\n\n▶ Full Episode on YouTube: {{EP1_URL}}".strip(),
        },
        {
            "key": "short_3_ext",
            "label": "Extracted Short #3 (BCG Myth vs Mintzberg Discovery)",
            "day_cairo": "Wed Nov 25, 2026 @ 8:00 PM",
            "dt_utc": _utc_dt(25),
            "is_short": True,
            "duration_sec": 58.55,
            "video_path": SHORTS_DIR / "short_3.mp4",
            "yt_title": "تقرير BCG المزيف وخدعة هوندا اللي كشفها هنري مينتزبرج! #Shorts",
            "yt_desc_template": f"{ext3['yt_desc']}\n\n▶ شاهد الحلقة الأولى كاملة (هوندا ١٩٥٩):\n{{EP1_URL}}",
            "yt_tags": ep1_tags[:15] + ["Shorts", "Mintzberg", "BCG"],
            "fb_mode": "reel_or_video",
            "fb_title": "تقرير BCG المزيف وخدعة هوندا اللي كشفها هنري مينتزبرج!",
            "fb_caption_template": f"{ext3['fb_desc']}\n\n▶ شاهد الحلقة الكاملة على يوتيوب:\n{{EP1_URL}}",
            "ig_mode": "reel",
            "ig_media": SHORTS_DIR / "short_3.mp4",
            "ig_caption_template": f"{ext3['ig_caption']}\n\n▶ الحلقة الكاملة على يوتيوب (الرابط في البايو)",
            "tt_media": SHORTS_DIR / "short_3.mp4",
            "tt_caption_template": ext3["tt_caption"],
            "li_mode": "video",
            "li_media": SHORTS_DIR / "short_3.mp4",
            "li_caption_template": f"{ext3['li_caption']}\n\n▶ Full Episode on YouTube: {{EP1_URL}}",
        },
    ]

    for it in items:
        assert len(it["yt_title"]) <= 100, f"Title exceeds 100 chars: {it['key']} ({len(it['yt_title'])})"
        fitted = YouTubeClient._fit_youtube_tags(it["yt_tags"])
        assert len(",".join(fitted)) <= 460

    return {
        "items": items,
        "pinned_comment_ar": pinned_comment_ar,
        "x_thread_ep1": x_thread_ep1,
    }


def write_browser_manifest(plan: Dict[str, Any], ep1_url: str) -> Path:
    items = plan["items"]
    x_posts = list(plan["x_thread_ep1"])
    if x_posts and ep1_url and not ep1_url.startswith("<"):
        x_posts[-1] = f"{x_posts[-1]}\n\n▶ شاهد الحلقة كاملة على يوتيوب الآن:\n{ep1_url}"

    manifest: Dict[str, Any] = {
        "ep1_youtube_url": ep1_url,
        "pinned_comment_ar": plan["pinned_comment_ar"],
        "x_thread_6_posts": x_posts,
        "instagram_schedule": [],
        "tiktok_schedule": [],
        "linkedin_page_145458840_schedule": [],
    }

    for it in items:
        cairo_dt = it["day_cairo"]
        date_str = it["dt_utc"].strftime("%Y-%m-%d")
        manifest["instagram_schedule"].append({
            "key": it["key"],
            "day_cairo": cairo_dt,
            "date_yyyy_mm_dd": date_str,
            "time_cairo": "20:00",
            "mode": it["ig_mode"],
            "media_path": str(it["ig_media"]),
            "caption": it["ig_caption_template"].replace("{EP1_URL}", ep1_url),
        })
        if "tt_media" in it:
            manifest["tiktok_schedule"].append({
                "key": it["key"],
                "day_cairo": cairo_dt,
                "date_yyyy_mm_dd": date_str,
                "time_cairo": "20:00",
                "video_path": str(it["tt_media"]),
                "caption": it["tt_caption_template"],
            })
        li_entry: Dict[str, Any] = {
            "key": it["key"],
            "company_page_urn": "urn:li:organization:145458840",
            "company_page_url": LINKEDIN_COMPANY_URL,
            "day_cairo": cairo_dt,
            "date_yyyy_mm_dd": date_str,
            "time_cairo": "20:00",
            "mode": it["li_mode"],
            "media_path": str(it["li_media"]),
            "caption": it["li_caption_template"].replace("{EP1_URL}", ep1_url),
        }
        if "li_title" in it:
            li_entry["document_title"] = it["li_title"]
        if "li_ar_caption_template" in it:
            li_entry["arabic_companion_caption"] = it["li_ar_caption_template"].replace("{EP1_URL}", ep1_url)
        manifest["linkedin_page_145458840_schedule"].append(li_entry)

    BROWSER_MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return BROWSER_MANIFEST_PATH


def _verify_youtube_brand_channel(svc: Any, expected_handle: str = "@7awadeetbusiness") -> Dict[str, str]:
    """Fail fast unless youtube_token.json is bound to the @7awadeetbusiness Brand Account."""
    resp = svc.channels().list(part="id,snippet,status", mine=True).execute()
    items = resp.get("items") or []
    if not items:
        raise RuntimeError("Authenticated YouTube OAuth token has 0 accessible channels.")
    ch = items[0]
    snip = ch.get("snippet") or {}
    handle = str(snip.get("customUrl") or "").strip()
    title = str(snip.get("title") or "").strip()
    cid = str(ch.get("id") or "").strip()
    if handle.lower() != expected_handle.lower():
        raise RuntimeError(
            f"WRONG YOUTUBE CHANNEL CONNECTED: {title!r} ({handle!r}, id={cid}). "
            f"Expected {expected_handle!r}. Run tools/reauth_youtube_brand_channel.py first!"
        )
    print(f"[YT GUARD OK] Verified Brand Account: {title} ({handle}, id={cid})", flush=True)
    return {"channel_id": cid, "title": title, "customUrl": handle}


def update_existing_facebook_links(
    state: Dict[str, Any],
    plan: Dict[str, Any],
    new_ep1_url: str,
) -> Dict[str, Any]:
    """Edit existing Facebook Page post + scheduled videos/Reels in place with the new Episode 1 YouTube URL."""
    if not new_ep1_url or new_ep1_url.startswith("<"):
        raise ValueError(f"Invalid new_ep1_url: {new_ep1_url!r}")
    fb_state = state.get("facebook") or {}
    if not fb_state:
        return {}

    meta = MetaGraphPublisher()
    page_id = meta.facebook_page_id
    updates: Dict[str, Any] = {}
    for it in plan["items"]:
        key = it["key"]
        entry = fb_state.get(key)
        if not isinstance(entry, dict):
            continue
        new_caption = it["fb_caption_template"].replace("{EP1_URL}", new_ep1_url)
        if key == "ep1_main" and entry.get("post_id"):
            upd = meta.update_facebook_post_message(str(entry["post_id"]), new_caption)
        elif entry.get("video_id"):
            vid_id = str(entry["video_id"])
            upd = meta.update_facebook_video_description(vid_id, new_caption, title=it.get("fb_title"))
            if upd.get("status") != "updated":
                resp_post_id = (entry.get("response") or {}).get("post_id")
                if resp_post_id:
                    full_pid = str(resp_post_id) if "_" in str(resp_post_id) else f"{page_id}_{resp_post_id}"
                    upd_fb = meta.update_facebook_post_message(full_pid, new_caption)
                    if upd_fb.get("status") == "updated":
                        upd = upd_fb
                    else:
                        upd["fallback_post_update"] = upd_fb
        else:
            upd = {"status": "skipped_no_id"}

        entry["link_update"] = upd
        updates[key] = upd
        print(f"    [FB EDIT] {key}: {upd.get('status')}", flush=True)

    _save_state(state)
    return updates


def run_scheduler(mode: str, dry_run: bool) -> Dict[str, Any]:
    APICredentialsManager()
    plan = _build_schedule_plan()
    items = plan["items"]
    state = _load_state()

    if dry_run:
        dry_items = []
        for it in items:
            v_stat = _safe_stat(it["video_path"])
            fitted_tags = YouTubeClient._fit_youtube_tags(it["yt_tags"])
            dry_items.append({
                "key": it["key"],
                "day_cairo": it["day_cairo"],
                "publish_at_utc": it["dt_utc"].strftime("%Y-%m-%dT%H:%M:%SZ"),
                "fb_epoch": int(it["dt_utc"].timestamp()),
                "video_path": str(it["video_path"]),
                "video_stat": v_stat,
                "yt_title": it["yt_title"],
                "yt_title_len": len(it["yt_title"]),
                "yt_tags_count": len(fitted_tags),
                "yt_tags_chars": len(",".join(fitted_tags)),
                "fb_mode": it["fb_mode"],
                "has_placeholder": "PLACEHOLDER" in it["yt_desc"] if "yt_desc" in it else False,
            })
        manifest_p = write_browser_manifest(plan, state.get("ep1_youtube_url") or "<EP1_YOUTUBE_URL>")
        return {
            "mode": "dry_run",
            "count": len(dry_items),
            "browser_manifest": str(manifest_p),
            "items": dry_items,
        }

    if mode == "update_fb_links":
        ep1_url = str(state.get("ep1_youtube_url") or "")
        if not ep1_url:
            raise RuntimeError("Missing ep1_youtube_url in ep1_schedule_state.json")
        update_existing_facebook_links(state, plan, ep1_url)
        write_browser_manifest(plan, ep1_url)
        _save_state(state)
        return state

    # Live API Execution
    if mode in ("all", "youtube"):
        yt = YouTubeClient()
        svc = yt.get_service()
        if svc is None:
            raise RuntimeError("YouTube service could not be authenticated from config/client_secret.json + youtube_token.json")
        ch_info = _verify_youtube_brand_channel(svc, "@7awadeetbusiness")
        state["youtube_channel"] = ch_info
        _save_state(state)

        for it in items:
            key = it["key"]
            prev = (state.get("youtube") or {}).get(key) or {}
            if prev.get("status") == "UPLOADED" and prev.get("video_id"):
                print(f"[SKIP YT] {key} already uploaded -> {prev['url']}", flush=True)
                continue

            ep1_url = state.get("ep1_youtube_url") or ""
            if key != "ep1_main" and not ep1_url:
                raise RuntimeError("Cannot upload Shorts before ep1_main succeeds and provides ep1_youtube_url.")

            desc = it["yt_desc"] if "yt_desc" in it else it["yt_desc_template"].replace("{EP1_URL}", ep1_url)
            thumb = it.get("thumbnail_path")
            now_utc = datetime.datetime.now(datetime.timezone.utc)
            pub_dt = None if it["dt_utc"] <= (now_utc + datetime.timedelta(minutes=5)) else it["dt_utc"]
            sched_label = "IMMEDIATE (public)" if pub_dt is None else pub_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            print(f"\n[YT SCHEDULE] {key} ({it['day_cairo']} -> {sched_label})...", flush=True)
            res = yt.upload_video(
                video_path=it["video_path"],
                title=it["yt_title"],
                description=desc,
                tags=it["yt_tags"],
                is_short=bool(it["is_short"]),
                publish_at=pub_dt,
                thumbnail_path=thumb,
            )
            state.setdefault("youtube", {})[key] = res
            if key == "ep1_main" and res.get("status") == "UPLOADED" and res.get("video_id"):
                state["ep1_video_id"] = res["video_id"]
                state["ep1_youtube_url"] = res["url"]
            _save_state(state)

            if res.get("status") != "UPLOADED":
                raise RuntimeError(f"YouTube upload failed for {key}: {res}")

            if key == "ep1_main":
                vid_id = str(res["video_id"])
                manifest_p = write_browser_manifest(plan, str(res["url"]))
                state["browser_manifest_path"] = str(manifest_p)
                _save_state(state)
                if state.get("facebook"):
                    print("[FB EDIT] Updating existing live/scheduled Facebook posts with new Ep1 YouTube URL...", flush=True)
                    update_existing_facebook_links(state, plan, str(res["url"]))
                try:
                    c_res = yt.post_and_pin_comment(vid_id, plan["pinned_comment_ar"])
                    if c_res.get("status") == "posted":
                        state["youtube_pinned_comment"] = c_res
                    else:
                        state["youtube_pinned_comment"] = {
                            "status": "pending_until_public",
                            "video_id": vid_id,
                            "api_note": c_res,
                            "comment_text": plan["pinned_comment_ar"],
                        }
                except Exception as exc:
                    state["youtube_pinned_comment"] = {
                        "status": "pending_until_public",
                        "video_id": vid_id,
                        "api_note": str(exc),
                        "comment_text": plan["pinned_comment_ar"],
                    }
                _save_state(state)

    ep1_url = str(state.get("ep1_youtube_url") or "")
    manifest_p = write_browser_manifest(plan, ep1_url or "<EP1_YOUTUBE_URL>")
    state["browser_manifest_path"] = str(manifest_p)
    _save_state(state)

    if mode in ("all", "facebook"):
        if not ep1_url:
            raise RuntimeError("Cannot schedule Facebook Episode 1 post without real ep1_youtube_url in ep1_schedule_state.json")
        meta = MetaGraphPublisher()
        for it in items:
            key = it["key"]
            prev_fb = (state.get("facebook") or {}).get(key) or {}
            if prev_fb.get("status") in ("scheduled", "published") and (prev_fb.get("post_id") or prev_fb.get("video_id")):
                print(f"[SKIP FB] {key} already {prev_fb['status']} -> {prev_fb.get('post_id') or prev_fb.get('video_id')}", flush=True)
                continue

            epoch = int(it["dt_utc"].timestamp())
            caption = it["fb_caption_template"].replace("{EP1_URL}", ep1_url)
            print(f"\n[FB SCHEDULE] {key} ({it['day_cairo']} / epoch={epoch}) mode={it['fb_mode']}...", flush=True)
            if it["fb_mode"] == "photo_post":
                fb_res = meta.publish_facebook_photo(it["fb_image"], caption, scheduled_publish_time=epoch)
            elif it["fb_mode"] == "reel_or_video":
                fb_res = meta.publish_facebook_reel(it["video_path"], caption, scheduled_publish_time=epoch)
                if fb_res.get("status") != "scheduled":
                    print(f"    [FB REEL FALLBACK] /video_reels returned error, falling back to /videos resumable upload: {fb_res}", flush=True)
                    fb_res = meta.publish_facebook_video(
                        it["video_path"],
                        title=it["fb_title"],
                        description=caption,
                        scheduled_publish_time=epoch,
                    )
            else:
                fb_res = meta.publish_facebook_video(
                    it["video_path"],
                    title=it["fb_title"],
                    description=caption,
                    scheduled_publish_time=epoch,
                )

            state.setdefault("facebook", {})[key] = fb_res
            _save_state(state)
            print(f"    [FB RESULT] {key}: {fb_res.get('status')} id={fb_res.get('post_id') or fb_res.get('video_id')}", flush=True)
            if fb_res.get("status") not in ("scheduled", "published"):
                raise RuntimeError(f"Facebook scheduling failed for {key}: {fb_res}")

    return state


def main() -> None:
    parser = argparse.ArgumentParser(description="Schedule Episode 1 + 5 Vertical Shorts Across YouTube & Facebook APIs.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dry-run", action="store_true", help="Validate copy, files, tags, and UTC timestamps without uploading.")
    group.add_argument("--youtube-only", action="store_true", help="Schedule YouTube Episode 1 + 5 Shorts only.")
    group.add_argument("--facebook-only", action="store_true", help="Schedule Facebook Page Episode 1 post + 5 Videos/Reels only.")
    group.add_argument("--all", action="store_true", help="Schedule both YouTube + Facebook Page natively via API.")
    group.add_argument(
        "--update-facebook-links",
        action="store_true",
        help="Edit existing live/scheduled Facebook post & Shorts descriptions with current ep1_youtube_url.",
    )
    args = parser.parse_args()

    if args.update_facebook_links:
        mode = "update_fb_links"
    elif args.youtube_only:
        mode = "youtube"
    elif args.facebook_only:
        mode = "facebook"
    else:
        mode = "all"
    res = run_scheduler(mode=mode, dry_run=args.dry_run)
    print("\n=== SCHEDULE SUMMARY ===")
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
