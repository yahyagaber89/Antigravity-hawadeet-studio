"""Season 0 Episode Discovery & Upstream YouTube/Social Launch Packaging CLI.

Discovers finished renders inside 'Ready For Upload', extracts transcripts via
ffmpeg + Gemini multimodal audio (and/or companion .docx/.txt/.srt notes),
runs CMOAgent upstream packaging ideation, and renders 3 distinct benchmark
concept thumbnails plus a 7-slide English LinkedIn executive carousel.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from agents.cmo import CMOAgent
from agents.designer_agent import DesignerAgent
from agents.ideation import IdeationAgent
from agents.post_production import PostProductionAgent
from core.api_credentials_manager import APICredentialsManager
from studio.creative_agency.scene_painter import ScenePainterAgent
from studio.orchestrator.pipeline import StudioPipelineOrchestrator
import tools.skills as skills
from tools.asset_engine import (
    DEFAULT_READY_FOR_UPLOAD_DIR,
    extract_episode_transcript,
    scan_ready_for_upload,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("season0_packager")


def format_inventory_report(inventory: Dict[str, Any]) -> str:
    """Render a readable Season 0 Ready For Upload inventory table."""
    lines = [
        f"Ready For Upload Folder: {inventory.get('ready_dir')}",
        f"Exists: {inventory.get('exists')} | Episodes Found: {inventory.get('episode_count', 0)}",
        "-" * 96,
    ]
    for idx, ep in enumerate(inventory.get("episodes") or []):
        scripts = ", ".join(Path(p).name for p in (ep.get("companion_scripts") or [])) or "None"
        inserts_cnt = len(ep.get("archival_inserts") or [])
        lines.append(
            f"[{idx}] {ep.get('filename')} | Topic: {ep.get('topic_hint')} | "
            f"{ep.get('size_mb')} MB | {ep.get('resolution')} @ {ep.get('fps')}fps | "
            f"{ep.get('duration_formatted')} ({ep.get('duration_sec')}s)"
        )
        lines.append(
            f"     Sibling Folder: {ep.get('sibling_folder') or 'None'} | "
            f"Companion Scripts: {scripts} | Archival Inserts: {inserts_cnt}"
        )
    if inventory.get("in_folder_companion_files"):
        lines.append(
            "In-folder Companion Files: "
            + ", ".join(Path(p).name for p in inventory["in_folder_companion_files"])
        )
    lines.append("-" * 96)
    return "\n".join(lines)


def build_7day_launch_calendar(
    episode: Dict[str, Any],
    blueprint: Dict[str, Any],
) -> List[Dict[str, str]]:
    """Build a synchronized 7-Day Multi-Platform Launch Calendar for Season 0 episodes."""
    topic = str(blueprint.get("episode_topic") or episode.get("topic_hint") or "Episode").strip()
    titles = blueprint.get("youtube_titles") or []
    lead_title = titles[0] if titles else topic
    shorts = blueprint.get("shorts_extraction_plan") or []
    s1 = shorts[0] if len(shorts) > 0 else {"start_time": "00:45", "end_time": "01:35", "vertical_hook_9_16": topic}
    s2 = shorts[1] if len(shorts) > 1 else {"start_time": "05:30", "end_time": "06:20", "vertical_hook_9_16": topic}
    dual_3min = (blueprint.get("weekly_dual_3min_shorts") or {}).get("shorts") or []
    d1_title = dual_3min[0].get("title_ar", f"Actionable Framework ({topic})") if len(dual_3min) > 0 else f"Actionable Framework ({topic})"
    d2_title = dual_3min[1].get("title_ar", f"Trending Market Reflection ({topic})") if len(dual_3min) > 1 else f"Trending Market Reflection ({topic})"

    return [
        {
            "day": "Day 1 (Launch Friday — Nov 20, 8:00 PM)",
            "platform": "YouTube Main Premiere + Spoiler-Free Launch Post + Community Tab",
            "deliverable": f"Publish 16:9 documentary ({lead_title[:55]}) + A/B/C Thumbnail test (Concepts 1-3), pinned non-spoiler comment & spoiler-free Launch Post routing 100% of Golden Hour traffic to YouTube",
        },
        {
            "day": "Day 2 (Saturday — Nov 21)",
            "platform": "YouTube Shorts + Instagram/Facebook Reels + TikTok (3-Min Short #1)",
            "deliverable": f"Publish standalone 3-min Short #1 'التطبيق العملي في شركتك' ({d1_title[:65]}) + 4.0s Ep 1 end-screen",
        },
        {
            "day": "Day 3 (Sunday — Nov 22)",
            "platform": "LinkedIn 7-Slide Tactical Playbook Carousel + X / Twitter 6-Post Thread",
            "deliverable": f"Publish 7-Slide LinkedIn Tactical Playbook Carousel (linkedin_carousel_deck.pdf) + LinkedIn Executive Post ({topic}) + 6-Post Arabic X Thread",
        },
        {
            "day": "Day 4 (Monday — Nov 23)",
            "platform": "TikTok + Facebook/Instagram Reels (Turning-Point Cut)",
            "deliverable": f"Repurpose turning-point highlight ({s1.get('start_time')} -> {s1.get('end_time')} & {s2.get('start_time')} -> {s2.get('end_time')}) driving viewers to main YouTube episode",
        },
        {
            "day": "Day 5 (Tuesday — Nov 24)",
            "platform": "YouTube Shorts + LinkedIn Video (3-Min Short #2) + Executive Tear-Sheet",
            "deliverable": f"Publish standalone 3-min Short #2 'إسقاط على الواقع النهاردة' ({d2_title[:65]}) + 04b_executive_tear_sheet.md",
        },
        {
            "day": "Day 6 (Wednesday — Nov 25)",
            "platform": "YouTube Studio Analytics Audit",
            "deliverable": "Lock winning thumbnail by CTR/AVD (5-day window) & prepare next episode dossier",
        },
        {
            "day": "Day 7 (Thursday — Nov 26)",
            "platform": "Next Episode Pre-Launch Magazine Cover Teaser",
            "deliverable": "Publish spoiler-free cliffhanger magazine cover & binary poll for Friday's next Season 0 episode",
        },
    ]


def build_launch_kit_markdown(
    episode: Dict[str, Any],
    transcript_info: Dict[str, Any],
    blueprint: Dict[str, Any],
    rendered_thumbs: Dict[str, str],
    carousel_paths: List[str],
    rendered_shorts: Optional[List[Dict[str, Any]]] = None,
) -> str:
    """Format the complete YouTube & Social Launch Kit as Markdown."""
    titles = blueprint.get("youtube_titles") or []
    concepts = blueprint.get("thumbnail_concepts") or []
    tags = blueprint.get("youtube_tags") or []
    shorts = blueprint.get("shorts_extraction_plan") or []
    slides = blueprint.get("linkedin_carousel_slides") or []
    x_posts = blueprint.get("x_thread_posts") or []
    cal_7day = blueprint.get("launch_calendar_7day") or build_7day_launch_calendar(episode, blueprint)

    ep_slug = str(episode.get("episode_slug") or "ep_season0")
    md: List[str] = [
        f"# Business حواديت — Season 0 Launch Kit: {blueprint.get('episode_topic', episode.get('topic_hint'))}",
        "",
        "## 0. Nano Banana Pro HITL Bridge Prompts (Copy-Paste into Google AI Pro Gemini)",
        (
            f"> To upgrade any thumbnail's left Z0 visual plate with a custom Google AI Pro **Nano Banana Pro** render, "
            f"copy a prompt below into Gemini, save the 16:9 image into "
            f"`media/season0_launch/{ep_slug}/custom_plates/` as `plate_1.png`, `plate_2.png`, or `plate_3.png`, "
            f"and re-run `package_season0_episode.py`."
        ),
    ]
    for idx, c in enumerate(concepts, 1):
        nb_prompt = str(c.get("nano_banana_pro_prompt") or c.get("scene_environment_prompt") or "").strip()
        md.extend(
            [
                f"### Plate {idx}: `{c.get('layout_geometry', '')}` (Active Z0 Source: `{c.get('z0_source', 'free_flux_engine')}`)",
                f"- **Custom Drop Path**: `media/season0_launch/{ep_slug}/custom_plates/plate_{idx}.png`",
                "```text",
                nb_prompt,
                "```",
            ]
        )

    md.extend(
        [
            "",
            "## 1. Master Video Telemetry",
            f"- **Source Video**: `{episode.get('video_path')}`",
            f"- **File Size**: {episode.get('size_mb')} MB",
            f"- **Resolution / FPS**: {episode.get('resolution')} @ {episode.get('fps')} fps",
            f"- **Duration**: {episode.get('duration_formatted')} ({episode.get('duration_sec')}s)",
            f"- **Transcript Source**: `{transcript_info.get('source')}`",
            f"- **Transcript File**: `{transcript_info.get('transcript_path')}`",
            "",
            "## 2. Top 5 High-CTR Arabic YouTube Titles",
        ]
    )
    for i, t in enumerate(titles, 1):
        md.append(f"{i}. **{t}** _({len(t)} chars)_")

    pinned_comment_ar = str(blueprint.get("pinned_comment_ar") or "").strip()
    if pinned_comment_ar:
        md.extend([
            "",
            "### Pinned YouTube Comment (Zero Spoilers)",
            f"> {pinned_comment_ar}",
        ])

    md.extend(["", "## 3. 3 Divergent Benchmark Thumbnail Concepts"])
    for idx, c in enumerate(concepts, 1):
        geom = c.get("layout_geometry", "")
        img_path = rendered_thumbs.get(geom, rendered_thumbs.get(f"concept_{idx}", ""))
        pal = c.get("color_palette") or {}
        mg = c.get("midground_element") or {}
        paired_idx = int(c.get("paired_title_index", 0))
        paired_title = titles[paired_idx] if 0 <= paired_idx < len(titles) else (titles[0] if titles else "")
        reflexion = c.get("art_director_reflexion") or {}
        md.extend(
            [
                f"### Concept {idx}: `{geom}` (Visual Lens: `{c.get('visual_lens', 'autonomous')}` | Variant: `{c.get('layout_variant', c.get('typography_style', 'cinematic_glow'))}`)",
                f"- **Rendered File**: `{img_path}`",
                f"- **Visual Metaphor**: {c.get('visual_metaphor', 'N/A')}",
                f"- **Z0 Scene Plate**: `{c.get('subject_photo_path', 'Procedural Studio')}`",
                f"- **Host Cutout (Stylized)**: `{c.get('stylized_host_cutout_path', 'Studio Cutout')}` (Raw: `{c.get('raw_host_cutout_path', 'N/A')}`)",
                f"- **Arabic Hook**: **{c.get('hook_ar') or c.get('hook_arabic')}** (Highlight Word: `{c.get('highlight_word')}`)",
                f"- **Paired YouTube Title #{paired_idx + 1}**: {paired_title}",
                f"- **Art Director Vision & Mobile Squint Audit**: Score `{reflexion.get('average_score', 'N/A')}/10` (168x94 Contrast: `{reflexion.get('mobile_typo_contrast', 'N/A')}:1`, Rerendered Draft 2: `{reflexion.get('rerendered', False)}`) — {reflexion.get('critique', '')}",
                f"- **Psychological Rationale**: {c.get('concept_rationale')}",
                "",
            ]
        )

    md.extend(
        [
            "## 4. SEO YouTube Description & Timestamped Chapters",
            "```markdown",
            str(blueprint.get("youtube_description") or "").strip(),
            "```",
            "",
        ]
    )
    refs_block = str(blueprint.get("academic_references_block") or "").strip()
    if refs_block:
        md.extend(
            [
                "### 📚 المراجع العلمية والتاريخية للحلقة (Academic & Historical References & Video End-Roll)",
                "```text",
                refs_block,
                "```",
                "",
            ]
        )
    md.extend(
        [
            "## 5. High-Intent YouTube Tags (25)",
            f"`{', '.join(tags)}`",
            "",
            "## 6. 3 Vertical Shorts / Reels Extraction Plan (9:16)",
        ]
    )
    rendered_shorts_map = {int(rs.get("short_index", 0)): rs for rs in (rendered_shorts or [])}
    for i, sh in enumerate(shorts, 1):
        rs = rendered_shorts_map.get(i, {})
        plat_meta = sh.get("platform_metadata") or {}
        md.extend(
            [
                f"### Short {i}: `{sh.get('start_time')} -> {sh.get('end_time')}`",
                f"- **9:16 Big Header Hook**: **{sh.get('vertical_hook_9_16')}**",
                f"- **Caption**: {sh.get('caption')}",
                f"- **Why It Retains**: {sh.get('rationale')}",
            ]
        )
        if rs.get("mp4_path"):
            md.append(
                f"- **Rendered 9:16 MP4**: `{rs.get('mp4_path')}` "
                f"(Total Duration: `{rs.get('total_duration_sec')}s` incl. `{rs.get('endscreen_duration_sec', 3.2)}s` Branded End-Screen)"
            )
        if plat_meta:
            md.append("- **5-Platform Copy & Hashtags**:")
            for p_name in ("youtube_shorts", "facebook_reels", "tiktok", "instagram_reels", "linkedin_vertical_video"):
                pm = plat_meta.get(p_name) or {}
                if pm:
                    tags_str = " ".join(pm.get("hashtags") or [])
                    md.append(f"  - `{p_name}`: {pm.get('hook_caption', '')} {tags_str}".strip())
        md.append("")

    dual_shorts_pack = blueprint.get("weekly_dual_3min_shorts") or {}
    dual_shorts = dual_shorts_pack.get("shorts") or []
    if dual_shorts:
        md.extend([
            "## 6B. Weekly Dual 3-Minute Standalone Shorts (Egyptian Boardroom Ammiya — 380-420 Words Each)",
            f"- **Voice Standard**: `{dual_shorts_pack.get('voice_style', 'Egyptian Boardroom Ammiya')}`",
            f"- **Teleprompter File**: `{dual_shorts_pack.get('scripts_md_path', f'media/season0_launch/{ep_slug}/weekly_dual_3min_shorts_scripts.md')}`",
            f"- **Branded 4.0s End-Screen Video**: `{dual_shorts_pack.get('endscreen_mp4_path', '')}` (Card: `{dual_shorts_pack.get('endscreen_card_path', '')}` | Thumbnail: `{dual_shorts_pack.get('endscreen_thumbnail_path', '')}`)",
            "",
        ])
        for dsh in dual_shorts:
            md.extend([
                f"### Weekly Short #{dsh.get('short_number')} ({dsh.get('release_day')}): {dsh.get('pillar')}",
                f"- **Arabic Title**: {dsh.get('title_ar')}",
                f"- **9:16 Header Hook**: **{dsh.get('vertical_hook_9_16')}**",
                f"- **Trending / Framework Link**: {dsh.get('trending_connection')}",
                f"- **Script Length**: `{dsh.get('word_count')} words` (~`{dsh.get('estimated_duration_sec')}s` spoken + `{dsh.get('endscreen_duration_sec', 4.0)}s` End-Screen)",
                "",
            ])
            for sec in dsh.get("sections") or []:
                md.extend([
                    f"**[{sec.get('timestamp')}] {sec.get('label')}**",
                    str(sec.get("text") or ""),
                    "",
                ])
            d_plat = dsh.get("platform_metadata") or {}
            if d_plat:
                md.append("- **5-Platform Copy & Hashtags**:")
                for p_name in ("youtube_shorts", "facebook_reels", "tiktok", "instagram_reels", "linkedin_vertical_video"):
                    pm = d_plat.get(p_name) or {}
                    if pm:
                        tags_str = " ".join(pm.get("hashtags") or [])
                        md.append(f"  - `{p_name}`: {pm.get('hook_caption', '')} {tags_str}".strip())
            md.append("")

    fb_post_ar = str(blueprint.get("facebook_post_ar") or "").strip()
    li_post_ar = str(blueprint.get("linkedin_post_ar") or "").strip()
    li_post_en = str(blueprint.get("linkedin_post_en") or blueprint.get("linkedin_executive_post") or "").strip()
    carousel_pdf = ""
    if carousel_paths:
        cand_pdf = Path(carousel_paths[0]).parent / "linkedin_carousel_deck.pdf"
        if cand_pdf.exists():
            carousel_pdf = str(cand_pdf)

    md.extend(
        [
            "## 7. Omnichannel Written Posts (Facebook & LinkedIn AR/EN)",
            "### Facebook Viral Storytelling Post (Arabic)",
            fb_post_ar or "_Pending generation_",
            "",
            "### LinkedIn Executive Post (Arabic)",
            li_post_ar or "_Pending generation_",
            "",
            "### LinkedIn Executive Post (English)",
            li_post_en,
            "",
            "## 8. 7-Slide English Executive Strategy Playbook Carousel",
            f"- **LinkedIn Native PDF Carousel**: `{carousel_pdf or 'linkedin_carousel_deck.pdf'}`",
        ]
    )
    for idx, sl in enumerate(slides):
        slide_img = carousel_paths[idx] if idx < len(carousel_paths) else ""
        sl_type = str(sl.get("slide_type") or f"slide_{idx + 1}").strip()
        kicker = str(sl.get("kicker") or "").strip()
        subtitle = str(sl.get("subtitle") or sl.get("body") or "").strip()
        summary_parts: List[str] = []
        if sl.get("left_column") and sl.get("right_column"):
            lc, rc = sl["left_column"], sl["right_column"]
            summary_parts.append(f"{lc.get('title')}: {', '.join(lc.get('points', [])[:2])}")
            summary_parts.append(f"{rc.get('title')}: {', '.join(rc.get('points', [])[:2])}")
        elif sl.get("kpi_cards"):
            summary_parts = [f"{k.get('metric')} — {k.get('label')}" for k in sl["kpi_cards"][:3]]
        elif sl.get("timeline"):
            summary_parts = [f"{t.get('step')}. {t.get('title')}" for t in sl["timeline"][:3]]
        elif sl.get("nodes"):
            summary_parts = [f"{k}: {v}" for k, v in sl["nodes"].items()]
        elif sl.get("takeaways"):
            summary_parts = [f"{t.get('num')}. {t.get('title')}" for t in sl["takeaways"][:3]]
        elif sl.get("cta_title"):
            summary_parts = [f"{sl.get('cta_title')} — {sl.get('cta_subtitle', '')}"]
        structured_line = " | ".join(summary_parts) if summary_parts else subtitle
        action_box_line = (
            f"- **Founder's Action Box**: {sl.get('founder_action_box')}"
            if sl.get("founder_action_box")
            else ""
        )
        md.extend(
            [
                f"### Slide {sl.get('slide_num', idx + 1)} ({sl_type}): {sl.get('headline')}",
                f"- **Kicker**: {kicker}" if kicker else "- **Kicker**: Executive Strategy Playbook",
                f"- **Subtitle**: {subtitle}" if subtitle else "",
                f"- **Structured Summary**: {structured_line}",
                action_box_line,
                f"- **Rendered PNG**: `{slide_img}`",
                "",
            ]
        )
    md = [line for line in md if line != ""]
    # Re-add blank lines before section headings cleanly if stripped
    cleaned_md: List[str] = []
    for line in md:
        if line.startswith("## ") or line.startswith("### "):
            if cleaned_md and cleaned_md[-1] != "":
                cleaned_md.append("")
        cleaned_md.append(line)
    md = cleaned_md

    md.extend(["## 9. X / Twitter 6-Post Documentary Thread"])
    for i, tw in enumerate(x_posts, 1):
        md.append(f"{i}. {tw}")

    md.extend(["", "## 10. 7-Day Multi-Platform Launch Calendar"])
    for entry in cal_7day:
        md.append(f"- **{entry.get('day')}** | `{entry.get('platform')}`: {entry.get('deliverable')}")

    readiness_table = APICredentialsManager().format_markdown_readiness_table()
    md.extend(
        [
            "",
            "## 11. Live 8-Platform API Publishing & Moderation Readiness Table",
            readiness_table,
            "",
            "### CLI Publishing & Moderation Commands",
            "```bash",
            "python tools/setup_and_publish_apis.py --check",
            "python tools/setup_and_publish_apis.py --setup",
            f"python tools/setup_and_publish_apis.py --publish-episode media/season0_launch/{ep_slug}",
            "python tools/setup_and_publish_apis.py --moderate-comments <YOUTUBE_VIDEO_ID>",
            "```",
            "",
        ]
    )
    return "\n".join(md)


def _refresh_cached_blueprint_hooks(
    blueprint: Dict[str, Any],
    topic_label: str,
    transcript_text: str,
) -> bool:
    """Normalize and upgrade cached thumbnail hooks and episode carousels so banned clichés or cross-episode leaks never ship."""
    concepts = list(blueprint.get("thumbnail_concepts") or [])
    if not concepts:
        return False
    ideation = IdeationAgent()
    fallback_hooks = ideation.generate_thumbnail_hooks(
        episode_topic=topic_label,
        transcript_or_script=transcript_text,
        allow_live_llm=False,
    )
    default_variants = ("cinematic_glow", "crimson_trapezoid", "archival_newspaper")
    combined_ctx = f"{topic_label} {(transcript_text or '')[:2000]}".lower()
    is_honda = any(k in combined_ctx for k in ("honda", "هوندا", "super cub", "kawashima"))
    is_nokia = any(k in combined_ctx for k in ("nokia", "نوكيا", "symbian", "elop"))
    is_southwest = any(k in combined_ctx for k in ("southwest", "ساوث ويست", "kelleher", "porter", "737", "napkin"))
    is_slack = any(k in combined_ctx for k in ("slack", "سلاك", "glitch", "butterfield"))
    for idx, c in enumerate(concepts[:3]):
        if not isinstance(c, dict):
            continue
        fb = fallback_hooks[idx] if idx < len(fallback_hooks) else {}
        cand_raw = str(c.get("hook_arabic") or c.get("hook_ar") or c.get("arabic_hook") or "").strip()
        focal_raw = str(c.get("focal_word") or c.get("highlight_word") or "").strip()
        if (is_honda or is_nokia or is_southwest or is_slack) and fb:
            clean_hook = fb.get("hook_arabic", cand_raw or "صدفة أنقذت هوندا!")
            clean_focal = fb.get("focal_word", focal_raw or clean_hook.split()[-1])
            c["line_1"] = fb.get("line_1", "")
            c["line_2"] = fb.get("line_2", "")
            c["tracking_subtitle"] = fb.get("tracking_subtitle", "")
            c["verdict_stamp"] = fb.get("verdict_stamp", "CLASSIFIED")
            c["layout_variant"] = fb.get("layout_variant", default_variants[idx])
            c["typography_style"] = fb.get("layout_variant", default_variants[idx])
        elif ideation.is_banned_textbook_hook(cand_raw):
            clean_hook = fb.get("hook_arabic", "صدفة أنقذت هوندا!")
            clean_focal = fb.get("focal_word", clean_hook.split()[-1])
            if fb.get("line_1") and fb.get("line_2"):
                c["line_1"] = fb["line_1"]
                c["line_2"] = fb["line_2"]
        else:
            clean_hook, clean_focal = ideation.sanitize_thumbnail_hook(cand_raw, focal_raw)
            if not clean_hook:
                clean_hook = fb.get("hook_arabic", "صدفة أنقذت هوندا!")
                clean_focal = fb.get("focal_word", clean_hook.split()[-1])
                if fb.get("line_1") and fb.get("line_2"):
                    c["line_1"] = fb["line_1"]
                    c["line_2"] = fb["line_2"]

        variant = str(
            c.get("typography_style") or c.get("layout_variant") or fb.get("layout_variant") or default_variants[idx]
        ).strip()
        if variant not in default_variants:
            variant = default_variants[idx]

        c["hook_arabic"] = clean_hook
        c["hook_ar"] = clean_hook
        c["arabic_hook"] = clean_hook
        c["focal_word"] = clean_focal
        c["highlight_word"] = clean_focal
        c["layout_variant"] = variant
        c["typography_style"] = variant
        if not c.get("verdict_stamp") or c.get("verdict_stamp") in ("اختراق تاريخي", "ملف الأزمة"):
            c["verdict_stamp"] = fb.get("verdict_stamp", "CLASSIFIED")
        if "tracking_subtitle" not in c or c.get("tracking_subtitle") is None:
            c["tracking_subtitle"] = fb.get("tracking_subtitle", "")
        if not c.get("paired_title_index") and c.get("paired_title_index") != 0:
            c["paired_title_index"] = idx
        if is_honda and idx == 0:
            c["paired_title_index"] = 0
    blueprint["thumbnail_concepts"] = concepts

    if is_honda:
        primary_friday_title = "من شقة بـ 80 دولار ومواتير بتنفجر.. إزاي غلطة هوندا ابتلعت 50% من سوق أمريكا؟ | Business حواديت"
        raw_titles = [
            str(t).strip()
            for t in (blueprint.get("youtube_titles") or [])
            if str(t).strip() and "لعبة" not in str(t) and "غزت" not in str(t)
        ]
        fallback_honda_titles = [
            primary_friday_title,
            "خطة هوندا المثالية كانت هتعلن إفلاسها في أمريكا.. إزاي غلطة غير مقصودة أنقذت الشركة؟ | حدوتة Honda",
            "الوثيقة السرية اللي خدعت كبرى شركات الاستشارات: ما لم تفهمه BCG عن غزو هوندا لأمريكا!",
            "المواتير بتسيح والوكلاء بيطردوهم.. اللحظة اللي حولت أكبر فضيحة يابانية لإمبراطورية بمليارات!",
            "إزاي خطة طوكيو لبست في الحيط قبل ما هوندا تقلب السوق الأمريكي؟ | قصة صعود Honda",
        ]
        merged_titles = [primary_friday_title] + [t for t in raw_titles if t != primary_friday_title]
        for ft in fallback_honda_titles:
            if len(merged_titles) >= 5:
                break
            if ft not in merged_titles:
                merged_titles.append(ft)
        blueprint["youtube_titles"] = merged_titles[:5]
        blueprint["pinned_comment_ar"] = (
            "لو إنت مكان مدير هوندا في يونيو ١٩٥٩ والمحركات الرئيسية بتنفجر على الطريق والكاش في البنك قرب يخلص: "
            "كنت هتاخد قرار الانسحاب فوراً، ولا تكمل في السوق إزاي؟ شاركنا قرارك قبل ما تكمل الحلقة 👇"
        )
        honda_exact_shorts = [
            ("00:00.00", "00:55.58", "مدير هوندا بينام على الأرض!"),
            ("07:16.96", "08:36.88", "كبرياء المدير كاد يدمر الشركة!"),
            ("10:33.92", "11:27.90", "تقرير BCG المزيف وخدعة هوندا!"),
        ]
        if isinstance(blueprint.get("shorts_extraction_plan"), list) and len(blueprint["shorts_extraction_plan"]) >= 3:
            for sh_idx, (st_ts, en_ts, hk_txt) in enumerate(honda_exact_shorts):
                sh_item = blueprint["shorts_extraction_plan"][sh_idx]
                if isinstance(sh_item, dict):
                    sh_item["start_time"] = st_ts
                    sh_item["end_time"] = en_ts
                    sh_item["vertical_hook_9_16"] = hk_txt

    def _clean_host_title(txt: str) -> str:
        return (
            txt.replace("يحيى غابر", "يحيى جابر")
            .replace("د. يحيى جابر", "يحيى جابر")
            .replace("دكتور يحيى جابر", "يحيى جابر")
            .replace("حواديت بيزنس (Hawadeet Business)", "Business حواديت")
            .replace("Hawadeet Business (حواديت بيزنس)", "Business حواديت")
            .replace("حواديت BUSINESS", "Business حواديت")
            .replace("حواديت Business", "Business حواديت")
            .replace("حواديت بيزنس", "Business حواديت")
            .replace("Hawadeet Business", "Business حواديت")
            .replace("while the mocked 50cc commuter scooter conquers America", "while an unplanned frontline street signal transforms the business")
            .replace("and a mocked 50cc commuter scooter", "and an unplanned frontline street signal")
            .replace("the mocked 50cc commuter scooter", "an unplanned frontline street signal")
        )

    def _normalize_nested_copy(val: Any) -> Any:
        if isinstance(val, str):
            return _clean_host_title(val)
        if isinstance(val, list):
            return [_normalize_nested_copy(item) for item in val]
        if isinstance(val, dict):
            return {k: _normalize_nested_copy(v) for k, v in val.items()}
        return val

    blueprint["youtube_titles"] = [_clean_host_title(str(t)) for t in (blueprint.get("youtube_titles") or [])]
    for copy_key in ("facebook_post_ar", "linkedin_post_ar", "linkedin_post_en", "linkedin_executive_post", "pinned_comment_ar"):
        if blueprint.get(copy_key):
            blueprint[copy_key] = _clean_host_title(str(blueprint[copy_key]))
    for struct_key in ("upstream_packaging_brief", "thematic_weekly_reels_plan", "shorts_extraction_plan", "thumbnail_concepts"):
        if blueprint.get(struct_key):
            blueprint[struct_key] = _normalize_nested_copy(blueprint[struct_key])

    desc = str(blueprint.get("youtube_description") or "")
    cleaned_desc = _clean_host_title(desc)
    refs_info = CMOAgent.build_academic_references_block(
        topic_clean=topic_label,
        is_honda=is_honda,
        is_nokia=is_nokia,
        is_southwest=is_southwest,
        is_slack=is_slack,
    )
    blueprint["academic_references"] = refs_info["references_list"]
    blueprint["academic_references_block"] = refs_info["formatted_block"]
    blueprint["video_end_roll_references"] = refs_info["video_end_roll_lines"]
    blueprint["youtube_description"] = CMOAgent.ensure_academic_references_in_description(
        cleaned_desc,
        topic_clean=topic_label,
        is_honda=is_honda,
        is_nokia=is_nokia,
        is_southwest=is_southwest,
        is_slack=is_slack,
    )
    tags = blueprint.get("youtube_tags") or []
    if isinstance(tags, list):
        cleaned_tags = [_clean_host_title(str(t)) for t in tags]
        # Preserve unique order after stripping 'دكتور' duplicate
        blueprint["youtube_tags"] = list(dict.fromkeys(cleaned_tags))
    for thread_key in ("x_thread_posts", "x_thread_ar"):
        if isinstance(blueprint.get(thread_key), list):
            blueprint[thread_key] = [_clean_host_title(str(tw)) for tw in blueprint[thread_key]]

    carousel_upgraded = False
    if is_honda:
        slides_blob = json.dumps(blueprint.get("linkedin_carousel_slides") or [], ensure_ascii=False)
        has_v2_playbook = 'Why 90% of "Perfect" Annual Business Plans Fail' in slides_blob
        has_spoiler_free_sub = "an unplanned frontline street signal" in slides_blob
        has_wrong_brand = any(bad in slides_blob for bad in ("حواديت BUSINESS", "حواديت بيزنس", "حواديت Business"))
        if not has_v2_playbook or not has_spoiler_free_sub or has_wrong_brand:
            blueprint["linkedin_carousel_slides"] = CMOAgent.build_honda_tactical_playbook_slides()
            carousel_upgraded = True
    elif is_nokia:
        slides_blob = json.dumps(blueprint.get("linkedin_carousel_slides") or [], ensure_ascii=False)
        slides_lower = slides_blob.lower()
        has_honda_leak = any(bad in slides_lower for bad in ("honda", "50cc", "305cc", "harley", "sears", "mintzberg"))
        has_wrong_brand = any(bad in slides_blob for bad in ("حواديت BUSINESS", "حواديت بيزنس", "حواديت Business"))
        has_dilemma = "innovator's dilemma" in slides_lower
        if has_honda_leak or not has_dilemma or has_wrong_brand:
            blueprint["linkedin_carousel_slides"] = CMOAgent.build_nokia_innovators_dilemma_slides()
            carousel_upgraded = True
    elif is_southwest:
        slides_blob = json.dumps(blueprint.get("linkedin_carousel_slides") or [], ensure_ascii=False)
        slides_lower = slides_blob.lower()
        has_cross_leak = any(
            bad in slides_lower for bad in ("honda", "50cc", "305cc", "harley", "sears", "nokia", "symbian", "whatsapp", "elop")
        )
        has_wrong_brand = any(bad in slides_blob for bad in ("حواديت BUSINESS", "حواديت بيزنس", "حواديت Business"))
        has_porter = "strategic fit" in slides_lower and "porter" in slides_lower
        if has_cross_leak or not has_porter or has_wrong_brand:
            blueprint["linkedin_carousel_slides"] = CMOAgent.build_southwest_strategic_fit_slides()
            carousel_upgraded = True
    elif is_slack:
        slides_blob = json.dumps(blueprint.get("linkedin_carousel_slides") or [], ensure_ascii=False)
        slides_lower = slides_blob.lower()
        has_cross_leak = any(
            bad in slides_lower for bad in ("honda", "50cc", "305cc", "harley", "sears", "nokia", "symbian", "southwest", "737", "kelleher", "napkin", "sunken sunk-cost")
        )
        has_wrong_brand = any(bad in slides_blob for bad in ("حواديت BUSINESS", "حواديت بيزنس", "حواديت Business"))
        has_slack_learning = "learning school" in slides_lower and ("glitch" in slides_lower or "slack" in slides_lower)
        if has_cross_leak or not has_slack_learning or has_wrong_brand:
            blueprint["linkedin_carousel_slides"] = CMOAgent.build_slack_learning_school_slides()
            carousel_upgraded = True

    if not isinstance(blueprint.get("weekly_dual_3min_shorts"), dict) or len((blueprint.get("weekly_dual_3min_shorts") or {}).get("shorts") or []) < 2:
        core_fw = (
            "Mintzberg's Deliberate vs. Emergent Strategy"
            if is_honda
            else (
                "Christensen's Innovator's Dilemma"
                if is_nokia
                else (
                    "Porter's Strategic Fit & Trade-Offs"
                    if is_southwest
                    else (
                        "Mintzberg's Learning School & Pivot"
                        if is_slack
                        else "Strategic Management & Competitive Advantage"
                    )
                )
            )
        )
        blueprint["weekly_dual_3min_shorts"] = CMOAgent().build_weekly_dual_3min_shorts_plan(
            episode_topic=topic_label,
            core_framework=core_fw,
        )
    else:
        blueprint["weekly_dual_3min_shorts"] = _normalize_nested_copy(blueprint["weekly_dual_3min_shorts"])
    return carousel_upgraded


def package_episode(
    episode_index: int = 0,
    ready_dir: Optional[str] = None,
    output_root: str = "media/season0_launch",
    render_carousel: bool = True,
    typography_only: bool = False,
    typo_version: str = "v1",
    skip_shorts_render: bool = False,
) -> Dict[str, Any]:
    """Run discovery, CMO ideation, and unified typography/benchmark rendering for one episode."""
    inventory = scan_ready_for_upload(ready_dir or DEFAULT_READY_FOR_UPLOAD_DIR)
    print(format_inventory_report(inventory))

    episodes = inventory.get("episodes") or []
    if not episodes:
        raise FileNotFoundError(f"No video files found in {inventory.get('ready_dir')}")
    if episode_index < 0 or episode_index >= len(episodes):
        raise IndexError(f"episode_index={episode_index} out of range (0..{len(episodes)-1})")

    ep = episodes[episode_index]
    out_dir = Path(output_root) / ep["episode_slug"]
    out_dir.mkdir(parents=True, exist_ok=True)
    topic_label = str(ep.get("topic_hint") or ep.get("filename"))

    has_custom_plate_1 = ScenePainterAgent.find_custom_plate(out_dir, 1) is not None
    effective_typography_only = bool(typography_only or has_custom_plate_1)

    cached_bp_path = (
        out_dir / "packaging_blueprint_v2.json"
        if (str(typo_version or "").strip().lower() == "v2" and (out_dir / "packaging_blueprint_v2.json").exists())
        else (out_dir / "packaging_blueprint.json")
    )
    blueprint: Optional[Dict[str, Any]] = None
    transcript_info: Optional[Dict[str, Any]] = None
    transcript_text = ""
    carousel_paths: List[str] = []
    carousel_needs_render = False

    if effective_typography_only and cached_bp_path.exists():
        try:
            cached_payload = json.loads(cached_bp_path.read_text(encoding="utf-8"))
            cand_bp = cached_payload.get("blueprint") if isinstance(cached_payload, dict) else None
            if isinstance(cand_bp, dict) and len(cand_bp.get("thumbnail_concepts") or []) >= 3:
                blueprint = dict(cand_bp)
                cached_meta = dict(cached_payload.get("transcript_metadata") or {})
                t_path = Path(str(cached_meta.get("transcript_path") or (out_dir / "episode_transcript.txt")))
                if t_path.exists():
                    transcript_text = t_path.read_text(encoding="utf-8", errors="ignore")
                if not transcript_text:
                    transcript_text = str(ep.get("companion_text") or f"Hawadeet Business Episode: {topic_label}")
                transcript_info = {
                    "source": cached_meta.get("source") or "cached_blueprint",
                    "transcript_path": str(t_path) if t_path.exists() else None,
                    "transcript_text": transcript_text,
                    "ffmpeg_exe": cached_meta.get("ffmpeg_exe"),
                }
                carousel_paths = list(cached_payload.get("rendered_carousel_slides") or [])
                carousel_needs_render = _refresh_cached_blueprint_hooks(blueprint, topic_label, transcript_text)
                if not carousel_paths or any(not Path(p).exists() for p in carousel_paths):
                    carousel_needs_render = True
                logger.info(
                    "Typography-Only Fast Mode: loaded cached blueprint + Ideation hooks from %s (custom_plate_1=%s, carousel_refresh=%s).",
                    cached_bp_path.name,
                    has_custom_plate_1,
                    carousel_needs_render,
                )
        except Exception as exc:
            logger.warning("Could not reuse cached blueprint (%s); regenerating upstream blueprint.", exc)
            blueprint = None

    if blueprint is None or transcript_info is None:
        logger.info("Extracting episode transcript/notes for %s...", ep["filename"])
        transcript_info = extract_episode_transcript(ep, work_dir=out_dir)
        transcript_text = transcript_info.get("transcript_text") or ""
        if transcript_info.get("source") == "ffmpeg_gemini_audio":
            import time as _time
            _time.sleep(4)
        if not transcript_text:
            transcript_text = (
                f"Hawadeet Business Season 0 Documentary Episode: {ep.get('topic_hint')} "
                f"({ep.get('filename')}, duration {ep.get('duration_formatted')})."
            )

        logger.info("Generating upstream CMO packaging blueprint for topic='%s'...", topic_label)
        cmo = CMOAgent()
        blueprint = cmo.generate_episode_packaging_blueprint(
            episode_topic=topic_label,
            transcript_or_script=transcript_text,
            duration_sec=float(ep.get("duration_sec") or 900.0),
        )

    effective_version = str(typo_version or "v1").strip().lower()
    if effective_version not in ("v1", "v2"):
        effective_version = "v1"

    blueprint["episode_number"] = ep.get("episode_number") if ep.get("episode_number") is not None else (episode_index + 1)
    blueprint["typography_only"] = effective_typography_only
    blueprint["typography_version"] = effective_version
    blueprint["has_custom_plates"] = has_custom_plate_1
    if ep.get("video_path"):
        blueprint["episode_video_path"] = ep["video_path"]
    if ep.get("inserts_dir"):
        blueprint["episode_inserts_dir"] = ep["inserts_dir"]
    if ep.get("archival_inserts"):
        blueprint["episode_archival_inserts"] = list(ep.get("archival_inserts") or [])

    designer = DesignerAgent()
    logger.info(
        "Rendering 3 thumbnails to %s (typography_only=%s, custom_plate_1=%s)...",
        out_dir,
        effective_typography_only,
        has_custom_plate_1,
    )
    rendered_thumbs = designer.render_benchmark_concepts(
        blueprint=blueprint,
        output_dir=str(out_dir),
        archival_props=ep.get("archival_inserts") or [],
        script_summary=transcript_text[:4000],
    )

    if render_carousel and (not effective_typography_only or carousel_needs_render):
        carousel_dir = out_dir / "linkedin_carousel"
        logger.info("Rendering 7-slide English LinkedIn carousel to %s...", carousel_dir)
        carousel_paths = designer.generate_linkedin_carousel(
            slides_data=blueprint.get("linkedin_carousel_slides"),
            topic=blueprint.get("episode_topic") or topic_label,
            output_dir=str(carousel_dir),
        )

    # Hawadeet OS v5 Unification: Upstream Packaging Brief + Thematic Weekly Reels + Dual 3-Min Shorts
    lead_cands = [
        out_dir / "v2" / "concept_1_forensic_banner.jpg",
        out_dir / "concept_1_forensic_banner.jpg",
    ] + [Path(p) for p in rendered_thumbs.values() if p]
    lead_thumb = next((c for c in lead_cands if c.exists()), None)
    shorts_dir = out_dir / "shorts"
    endscreen_mp4_path = shorts_dir / "branded_endscreen.mp4"

    try:
        cmo_v5 = CMOAgent()
        lead_hook = ""
        if blueprint.get("thumbnail_concepts"):
            lead_hook = str(
                blueprint["thumbnail_concepts"][0].get("hook_ar")
                or blueprint["thumbnail_concepts"][0].get("hook_arabic")
                or ""
            )
        if not (effective_typography_only and blueprint.get("upstream_packaging_brief")):
            blueprint["upstream_packaging_brief"] = cmo_v5.build_upstream_packaging_brief({
                "company_or_case_study": topic_label,
                "working_title_arabic": (blueprint.get("youtube_titles") or [topic_label])[0],
                "thumbnail_concept": {"arabic_text_hook": lead_hook},
                "the_hook_mystery": transcript_text[:280],
            })
        if not (effective_typography_only and blueprint.get("thematic_weekly_reels_plan")):
            routed_reels = skills.scan_and_route_global_business_trends().get("thematic_reel_seeds", [])
            blueprint["thematic_weekly_reels_plan"] = cmo_v5.design_thematic_weekly_reels_plan(
                main_episode_script={"title": (blueprint.get("youtube_titles") or [topic_label])[0]},
                thematic_reel_seeds=routed_reels[:3],
            )
        import re as _re_ep
        m_ep = _re_ep.search(r"(\d+)", str(ep.get("episode_slug") or ep.get("filename") or ""))
        ep_num = int(m_ep.group(1)) if m_ep else (int(episode_index) + 1)
        blueprint["weekly_prelaunch_teaser"] = cmo_v5.generate_weekly_prelaunch_teaser_kit(
            episode_number=ep_num,
            episode_topic=topic_label,
            blueprint=blueprint,
            output_dir=out_dir,
        )
        t_low = topic_label.lower()
        core_fw = (
            "Mintzberg's Deliberate vs. Emergent Strategy"
            if ("honda" in t_low or "هوندا" in topic_label)
            else (
                "Christensen's Innovator's Dilemma"
                if "nokia" in t_low
                else (
                    "Porter's Strategic Fit & Trade-Offs"
                    if "southwest" in t_low
                    else (
                        "Mintzberg's Learning School & Pivot"
                        if "slack" in t_low
                        else "Strategic Management & Competitive Advantage"
                    )
                )
            )
        )
        blueprint["weekly_dual_3min_shorts"] = cmo_v5.build_weekly_dual_3min_shorts_plan(
            episode_topic=topic_label,
            core_framework=core_fw,
            output_dir=out_dir,
            main_thumbnail_path=str(lead_thumb or (out_dir / "v2" / "concept_1_forensic_banner.jpg")),
            endscreen_mp4_path=str(endscreen_mp4_path),
        )
    except Exception as exc:
        logger.warning("v5 CMO packaging/reels enrichment skipped (%s)", exc)

    rendered_shorts: List[Dict[str, Any]] = []
    if not skip_shorts_render and (blueprint.get("shorts_extraction_plan") or []):
        try:
            pp_agent = PostProductionAgent()
            rendered_shorts = pp_agent.render_vertical_shorts_from_episode(
                source_video_path=Path(ep["video_path"]),
                shorts_plan=blueprint.get("shorts_extraction_plan") or [],
                output_dir=shorts_dir,
                main_thumbnail_path=lead_thumb,
            )
        except Exception as exc:
            logger.warning("Automated 9:16 Shorts rendering skipped (%s)", exc)
    elif skip_shorts_render:
        try:
            pp_agent = PostProductionAgent()
            vo_path = pp_agent.synthesize_yahya_outro_voiceover(Path(ep["video_path"]), shorts_dir)
            pp_agent.render_branded_short_endscreen(
                output_dir=shorts_dir,
                voiceover_audio_path=vo_path,
                main_thumbnail_path=lead_thumb,
                duration_sec=4.0,
            )
        except Exception as exc:
            logger.warning("Branded 4.0s end-screen card refresh skipped (%s)", exc)
        for idx, sh in enumerate(blueprint.get("shorts_extraction_plan") or [], start=1):
            mp4_cand = shorts_dir / f"short_{idx}.mp4"
            if mp4_cand.exists():
                rendered_shorts.append({
                    "short_index": idx,
                    "mp4_path": str(mp4_cand),
                    "total_duration_sec": sh.get("total_duration_sec") or "",
                    "endscreen_duration_sec": 4.0,
                })

    blueprint["launch_calendar_7day"] = build_7day_launch_calendar(ep, blueprint)

    # Ensure cached blueprints receive v5 Hotfix Part 1 omnichannel fields & 4-bucket SEO tags
    if not blueprint.get("facebook_post_ar") or not blueprint.get("linkedin_post_ar") or "كيهاتشيرو كواشيما" in (blueprint.get("youtube_tags") or []):
        try:
            fresh_bp = CMOAgent().generate_episode_packaging_blueprint(
                episode_topic=topic_label,
                transcript_or_script=transcript_text,
                duration_sec=float(ep.get("duration_sec") or 900.0),
            )
            for k in ("youtube_tags", "facebook_post_ar", "linkedin_post_ar", "linkedin_post_en", "x_thread_ar", "x_thread_posts"):
                if fresh_bp.get(k):
                    blueprint[k] = fresh_bp[k]
            for idx, sh in enumerate(blueprint.get("shorts_extraction_plan") or []):
                if idx < len(fresh_bp.get("shorts_extraction_plan") or []):
                    sh["platform_metadata"] = fresh_bp["shorts_extraction_plan"][idx].get("platform_metadata", {})
        except Exception as exc:
            logger.warning("Omnichannel blueprint backfill skipped (%s)", exc)

    package_payload: Dict[str, Any] = {
        "inventory_snapshot": inventory,
        "selected_episode": {k: v for k, v in ep.items() if k != "companion_text"},
        "transcript_metadata": {
            "source": transcript_info.get("source"),
            "transcript_path": transcript_info.get("transcript_path"),
            "transcript_chars": len(transcript_text),
            "ffmpeg_exe": transcript_info.get("ffmpeg_exe"),
        },
        "blueprint": blueprint,
        "rendered_thumbnails": rendered_thumbs,
        "rendered_carousel_slides": carousel_paths,
        "rendered_shorts": rendered_shorts,
    }

    json_fname = "packaging_blueprint_v2.json" if effective_version == "v2" else "packaging_blueprint.json"
    md_fname = "youtube_and_social_launch_kit_v2.md" if effective_version == "v2" else "youtube_and_social_launch_kit.md"
    json_path = out_dir / json_fname
    json_path.write_text(json.dumps(package_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    md_text = build_launch_kit_markdown(
        episode=ep,
        transcript_info=transcript_info,
        blueprint=blueprint,
        rendered_thumbs=rendered_thumbs,
        carousel_paths=carousel_paths,
        rendered_shorts=rendered_shorts,
    )
    md_path = out_dir / md_fname
    md_path.write_text(md_text, encoding="utf-8")

    package_payload["blueprint_json_path"] = str(json_path)
    package_payload["launch_kit_md_path"] = str(md_path)
    return package_payload


def run_v5_state4_packaging(
    video_path: Path,
    custom_plates_dir: Optional[Path] = None,
    auto_approve: bool = False,
) -> Dict[str, Any]:
    """Delegate Season 0 post-shoot packaging directly to Hawadeet OS v5 STATE_4."""
    orch = StudioPipelineOrchestrator(auto_approve=auto_approve)
    return orch.run_state_4_post_and_creative_agency(
        video_path=video_path,
        custom_plates_dir=custom_plates_dir,
    )


def _print_cli_summary(result: Dict[str, Any]) -> None:
    """Print complete packaging deliverables and end-to-end Season 0 readiness status table to stdout."""
    bp = result["blueprint"]
    sel_ep = result.get("selected_episode") or result.get("episode") or {}
    ep_slug = str(sel_ep.get("episode_slug") or "ep_season0")
    print("\n=== 3 NANO BANANA PRO PROMPTS (HITL BRIDGE) ===")
    print(f"  Custom Drop Folder: media/season0_launch/{ep_slug}/custom_plates/plate_{{1,2,3}}.png")
    for i, c in enumerate(bp.get("thumbnail_concepts") or [], 1):
        print(f"  [{i}] ({c.get('layout_geometry')} | Z0={c.get('z0_source', 'auto')})")
        print(f"      {c.get('nano_banana_pro_prompt') or c.get('scene_environment_prompt') or ''}")

    print("\n=== 5 YOUTUBE TITLES ===")
    for i, title in enumerate(bp.get("youtube_titles") or [], 1):
        print(f"  {i}. {title}")

    print("\n=== 3 BENCHMARK THUMBNAIL CONCEPTS ===")
    thumbs = result.get("rendered_thumbnails") or {}
    for i, c in enumerate(bp.get("thumbnail_concepts") or [], 1):
        geom = c.get("layout_geometry")
        reflexion = c.get("art_director_reflexion") or {}
        print(
            f"  [{i}] {geom} (Treatment {c.get('typography_treatment', 'A')} | Archetype #{c.get('archetype_id')}) | Hook: {c.get('hook_arabic')} "
            f"[Highlight: {c.get('highlight_word')} {c.get('color_palette', {}).get('highlight_word_hex')}] | "
            f"Photo: {c.get('subject_photo_path', 'Procedural')} | Audit: {reflexion.get('average_score', 'N/A')}/10 "
            f"(Rerendered={reflexion.get('rerendered', False)}) | File: {thumbs.get(geom, '')}"
        )

    print("\n=== 25 YOUTUBE TAGS ===")
    tags = bp.get("youtube_tags") or []
    print(f"  Count={len(tags)}: {', '.join(tags)}")

    print("\n=== 3 SHORTS TIMESTAMPS ===")
    for i, sh in enumerate(bp.get("shorts_extraction_plan") or [], 1):
        print(
            f"  [{i}] {sh.get('start_time')} -> {sh.get('end_time')} | "
            f"Hook: {sh.get('vertical_hook_9_16')} | Caption: {sh.get('caption')}"
        )

    cal_7day = bp.get("launch_calendar_7day") or []
    print("\n=== 7-DAY LAUNCH CALENDAR ===")
    for entry in cal_7day:
        print(f"  {entry.get('day')} | {entry.get('platform')}: {entry.get('deliverable')}")

    print("\n=== RENDERED ARTIFACTS ===")
    print(f"  Blueprint JSON: {result.get('blueprint_json_path')}")
    print(f"  Launch Kit MD : {result.get('launch_kit_md_path')}")
    for k, p in thumbs.items():
        print(f"  Thumbnail [{k}]: {p}")
    for i, cp in enumerate(result.get("rendered_carousel_slides") or [], 1):
        print(f"  Carousel Slide {i}: {cp}")

    # End-to-End Deliverables Status Table + Batch Readiness Check
    desc = str(bp.get("youtube_description") or "")
    has_chapters = ("00:00" in desc) or ("chapters" in desc.lower()) or (desc.count(":") >= 3)
    li_post = str(bp.get("linkedin_executive_post") or "").strip()
    x_posts = bp.get("x_thread_posts") or []
    slides = result.get("rendered_carousel_slides") or []
    thumb_ok = len(thumbs) == 3 and all(Path(p).exists() and Path(p).stat().st_size > 20000 for p in thumbs.values())
    slides_ok = len(slides) == 7 and all(Path(p).exists() and Path(p).stat().st_size > 15000 for p in slides)
    titles_ok = len(bp.get("youtube_titles") or []) >= 5
    shorts_ok = len(bp.get("shorts_extraction_plan") or []) >= 3
    tags_ok = len(tags) >= 25
    cal_ok = len(cal_7day) == 7

    print("\n=== SEASON 0 END-TO-END DELIVERABLES STATUS TABLE ===")
    rows = [
        ("3 Concept Thumbnails (1920x1080)", "READY" if thumb_ok else "INCOMPLETE", f"{len(thumbs)}/3 JPGs rendered"),
        ("7-Slide English LinkedIn Carousel", "READY" if slides_ok else "INCOMPLETE", f"{len(slides)}/7 PNGs rendered"),
        ("5 Arabic YouTube Titles", "READY" if titles_ok else "INCOMPLETE", f"{len(bp.get('youtube_titles') or [])} titles"),
        ("SEO Description + Chapters", "READY" if (desc and has_chapters) else "INCOMPLETE", f"{len(desc)} chars, chapters={'Yes' if has_chapters else 'No'}"),
        ("25 High-Intent YouTube Tags", "READY" if tags_ok else "INCOMPLETE", f"{len(tags)} tags"),
        ("3 Shorts Timestamp Hooks", "READY" if shorts_ok else "INCOMPLETE", f"{len(bp.get('shorts_extraction_plan') or [])} clips"),
        ("English LinkedIn Executive Post", "READY" if len(li_post) >= 80 else "INCOMPLETE", f"{len(li_post)} chars"),
        ("X / Twitter 6-Post Thread", "READY" if len(x_posts) >= 6 else "INCOMPLETE", f"{len(x_posts)}/6 posts"),
        ("7-Day Multi-Platform Launch Calendar", "READY" if cal_ok else "INCOMPLETE", f"{len(cal_7day)}/7 days"),
    ]
    for name, status, detail in rows:
        print(f"  [{status:<10}] {name:<38} | {detail}")

    inv = result.get("inventory_snapshot") or {}
    eps = inv.get("episodes") or []
    print("\n=== BATCH READINESS CHECK (Episodes 2, 3, 4: Nokia, Southwest, Slack) ===")
    for idx_chk in (0, 1, 2, 3):
        if idx_chk < len(eps):
            ep_i = eps[idx_chk]
            vid_ok = Path(str(ep_i.get("video_path") or "")).exists()
            scripts_cnt = len(ep_i.get("companion_scripts") or [])
            inserts_cnt = len(ep_i.get("archival_inserts") or [])
            cmd_hint = f"python tools/package_season0_episode.py --episode-index {idx_chk}"
            print(
                f"  --episode-index {idx_chk} | Topic={ep_i.get('topic_hint'):<10} | Video={'OK' if vid_ok else 'MISSING'} "
                f"| Scripts={scripts_cnt} | Inserts={inserts_cnt} | CLI: `{cmd_hint}`"
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Package a Season 0 Ready For Upload episode for YouTube & Social Launch.")
    parser.add_argument("--episode-index", type=int, default=0, help="0-based index into discovered Ready For Upload episodes.")
    parser.add_argument("--ready-dir", type=str, default=None, help="Override path to Ready For Upload folder.")
    parser.add_argument("--output-root", type=str, default="media/season0_launch", help="Root output directory.")
    parser.add_argument("--inventory-only", action="store_true", help="Print Ready For Upload inventory and exit.")
    parser.add_argument("--skip-carousel", action="store_true", help="Skip 7-slide LinkedIn carousel rendering.")
    parser.add_argument("--skip-shorts-render", action="store_true", help="Skip automated 9:16 Shorts MP4 rendering.")
    parser.add_argument(
        "--typography-only",
        action="store_true",
        help="Bypass video harvesting & AI painting; reuse cached/custom plates and render typography in <5s.",
    )
    parser.add_argument(
        "--version",
        type=str,
        choices=["v1", "v2"],
        default="v1",
        help="Typography layout version ('v1' preserves original templates; 'v2' uses larger varied V2 presets inside v2/).",
    )
    args = parser.parse_args()

    if args.inventory_only:
        inv = scan_ready_for_upload(args.ready_dir or DEFAULT_READY_FOR_UPLOAD_DIR)
        print(format_inventory_report(inv))
        return

    res = package_episode(
        episode_index=args.episode_index,
        ready_dir=args.ready_dir,
        output_root=args.output_root,
        render_carousel=not args.skip_carousel,
        typography_only=args.typography_only,
        typo_version=args.version,
        skip_shorts_render=args.skip_shorts_render,
    )
    _print_cli_summary(res)


if __name__ == "__main__":
    main()
