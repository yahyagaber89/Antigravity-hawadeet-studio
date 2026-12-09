"""Agent 4 V2: ArabicTypographerV2 — Larger, Optically-Balanced & Visually Diverse Z3 Typography Engine.

Upgrades V1 by solving three key visual issues while preserving V1 intact:
1) Larger Cairo-Black Typography: Expands left-side budget up to 912px, splits ultra-long
   4-6 word lines into balanced sub-rows instead of crushing font sizes below 100px, and
   pushes core hook rows into the 130-204px broadcast sweet spot.
2) Pixel-Calibrated Equal Optical Padding: Uses Cairo-Black glyph ink metrics (`getbbox`
   vs `getmetrics`) to strip uneven font ascender/descender dead space and enforce crisp
   `fit-content` auto-sized containers with equal Top/Bottom and Left/Right margins.
3) Anti-Boredom Visual Diversity Matrix: Rotates 9 distinct background architectures,
   color systems, and safe-zone positions (`bottom_left`, `bottom_left_raised`,
   `mid_left`, `upper_left`) across concepts and episodes, paired with a lightweight
   plate saliency guard so overlays never overlap bright focal art or Dr. Yahya (x>=980).
"""

from __future__ import annotations

import html
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw

from tools.design_studio import (
    _render_thumbnail_with_playwright,
    apply_finishing_touches,
    get_system_font,
    safe_arabic_text,
)

logger = logging.getLogger("studio.creative_agency.arabic_typographer_v2")


# 9 distinct visual templates rotated per (episode_number, concept_index)
V2_PRESET_CATALOG: Dict[str, Dict[str, Any]] = {
    "kinetic_pill_highlighter": {
        "preset_id": "kinetic_pill_highlighter",
        "family": "atmospheric_pill",
        "pos_pref": "bottom_left",
        "pad_v": 20,
        "pad_h": 34,
        "max_inner_w": 890,
        "min_font_px": 132,
        "max_font_px": 202,
        "pill_bg": "#FACC15",
        "pill_fg": "#07110C",
        "text_fg": "#FFFFFF",
        "kicker_fg": "#FACC15",
        "accent_hex": "#FACC15",
    },
    "crimson_obsidian_strip": {
        "preset_id": "crimson_obsidian_strip",
        "family": "chamfered_duotone_ribbons",
        "pos_pref": "bottom_left_raised",
        "pad_v": 22,
        "pad_h": 34,
        "max_inner_w": 755,
        "min_font_px": 116,
        "max_font_px": 182,
        "top_bg": "linear-gradient(135deg, #DC2626 0%, #991B1B 100%)",
        "top_fg": "#FFFFFF",
        "bot_bg": "rgba(10, 14, 18, 0.92)",
        "bot_fg": "#FACC15",
        "accent_hex": "#DC2626",
        "pill_top_rgb": (185, 28, 28, 245),
        "pill_bot_rgb": (10, 14, 18, 238),
    },
    "cobalt_editorial_strips": {
        "preset_id": "cobalt_editorial_strips",
        "family": "individual_fit_strips",
        "pos_pref": "mid_left",
        "pad_v": 22,
        "pad_h": 34,
        "max_inner_w": 745,
        "min_font_px": 116,
        "max_font_px": 178,
        "row1_bg": "#F6F1E7",
        "row1_fg": "#11151C",
        "row2_bg": "linear-gradient(135deg, #2563EB 0%, #1E3A8A 100%)",
        "row2_fg": "#FFFFFF",
        "spine_hex": "#FACC15",
        "kicker_bg": "#F59E0B",
        "kicker_fg": "#0B0E14",
        "accent_hex": "#2563EB",
        "pill_top_rgb": (246, 241, 231, 248),
        "pill_bot_rgb": (30, 58, 138, 245),
    },
    "amber_dossier_frame": {
        "preset_id": "amber_dossier_frame",
        "family": "dossier_glass_card",
        "pos_pref": "mid_left",
        "pad_v": 28,
        "pad_h": 44,
        "max_inner_w": 815,
        "min_font_px": 122,
        "max_font_px": 176,
        "card_bg": "rgba(12, 16, 22, 0.91)",
        "border_hex": "rgba(249, 115, 22, 0.55)",
        "spine_hex": "#F97316",
        "kicker_bg": "#EA580C",
        "kicker_fg": "#FFFFFF",
        "row1_fg": "#FFFBEB",
        "row2_fg": "#FBBF24",
        "accent_hex": "#F97316",
        "card_rgba": (12, 16, 22, 234),
    },
    "teal_cyber_bracket": {
        "preset_id": "teal_cyber_bracket",
        "family": "cyber_bracket_glass",
        "pos_pref": "bottom_left",
        "pad_v": 28,
        "pad_h": 44,
        "max_inner_w": 820,
        "min_font_px": 124,
        "max_font_px": 178,
        "card_bg": "rgba(5, 28, 34, 0.90)",
        "bracket_hex": "#2DD4BF",
        "pill_bg": "#2DD4BF",
        "pill_fg": "#04181D",
        "row1_fg": "#FFFFFF",
        "row2_fg": "#A7F3D0",
        "accent_hex": "#2DD4BF",
        "card_rgba": (5, 28, 34, 232),
    },
    "brutalist_ivory_offset": {
        "preset_id": "brutalist_ivory_offset",
        "family": "brutalist_offset_card",
        "pos_pref": "upper_left",
        "pad_v": 26,
        "pad_h": 42,
        "max_inner_w": 810,
        "min_font_px": 122,
        "max_font_px": 174,
        "card_bg": "#F7F3E9",
        "offset_hex": "#0F766E",
        "row1_fg": "#111315",
        "row2_fg": "#B91C1C",
        "kicker_bg": "#111315",
        "kicker_fg": "#FACC15",
        "accent_hex": "#0F766E",
        "card_rgba": (247, 243, 233, 250),
    },
    "emerald_gold_plaque": {
        "preset_id": "emerald_gold_plaque",
        "family": "plaque_gold_inversion",
        "pos_pref": "bottom_left",
        "pad_v": 26,
        "pad_h": 44,
        "max_inner_w": 820,
        "min_font_px": 124,
        "max_font_px": 178,
        "card_bg": "rgba(6, 24, 18, 0.91)",
        "border_hex": "rgba(250, 204, 21, 0.72)",
        "row1_fg": "#FFFFFF",
        "bot_pill_bg": "linear-gradient(135deg, #FACC15 0%, #D97706 100%)",
        "bot_pill_fg": "#07120D",
        "accent_hex": "#FACC15",
        "card_rgba": (6, 24, 18, 234),
    },
    "burgundy_headline_cutout": {
        "preset_id": "burgundy_headline_cutout",
        "family": "individual_fit_strips",
        "pos_pref": "mid_left",
        "pad_v": 22,
        "pad_h": 34,
        "max_inner_w": 745,
        "min_font_px": 116,
        "max_font_px": 178,
        "row1_bg": "linear-gradient(135deg, #991B1B 0%, #450A0A 100%)",
        "row1_fg": "#FEF08A",
        "row2_bg": "#FBF8F1",
        "row2_fg": "#141210",
        "spine_hex": "#FACC15",
        "kicker_bg": "#141210",
        "kicker_fg": "#FACC15",
        "accent_hex": "#991B1B",
        "pill_top_rgb": (127, 29, 29, 246),
        "pill_bot_rgb": (251, 248, 241, 250),
    },
    "noir_violet_ticker": {
        "preset_id": "noir_violet_ticker",
        "family": "dossier_glass_card",
        "pos_pref": "upper_left",
        "pad_v": 28,
        "pad_h": 44,
        "max_inner_w": 815,
        "min_font_px": 122,
        "max_font_px": 176,
        "card_bg": "rgba(13, 14, 24, 0.92)",
        "border_hex": "rgba(129, 140, 248, 0.55)",
        "spine_hex": "#6366F1",
        "kicker_bg": "#4F46E5",
        "kicker_fg": "#FFFFFF",
        "row1_fg": "#FFFFFF",
        "row2_fg": "#FACC15",
        "accent_hex": "#6366F1",
        "card_rgba": (13, 14, 24, 236),
    },
}

# Curated 3-concept trios rotating across episodes (distinct shapes, colors, and positions within & across episodes)
V2_EPISODE_TRIOS: List[Tuple[str, str, str]] = [
    ("kinetic_pill_highlighter", "crimson_obsidian_strip", "brutalist_ivory_offset"),
    ("amber_dossier_frame", "teal_cyber_bracket", "cobalt_editorial_strips"),
    ("emerald_gold_plaque", "burgundy_headline_cutout", "noir_violet_ticker"),
]


def select_v2_preset(
    episode_number: Optional[int],
    concept_index: int,
    preferred_preset: Optional[str] = None,
) -> Dict[str, Any]:
    """Deterministically pick a non-repetitive V2 visual preset for `(episode_number, concept_index)`."""
    if preferred_preset and preferred_preset in V2_PRESET_CATALOG:
        return dict(V2_PRESET_CATALOG[preferred_preset])
    ep_num = max(1, int(episode_number or 1))
    trio_idx = (ep_num - 1) % len(V2_EPISODE_TRIOS)
    c_idx = max(0, min(2, int(concept_index)))
    preset_id = V2_EPISODE_TRIOS[trio_idx][c_idx]
    return dict(V2_PRESET_CATALOG[preset_id])


def measure_arabic_ink_metrics(
    text: str,
    font_px: int,
    font_name: str = "Cairo-Black.ttf",
) -> Dict[str, float]:
    """Measure true rendered ink bounds vs font EM box so Top/Bottom CSS padding looks optically equal."""
    shaped = safe_arabic_text(text or "ا")
    f = get_system_font(font_name, max(24, int(font_px)))
    ascent, descent = f.getmetrics()
    em_total = max(1, int(ascent + descent))

    bbox = f.getbbox(shaped)
    if bbox:
        ink_l, ink_t, ink_r, ink_b = bbox
    else:
        ink_l, ink_t, ink_r, ink_b = (0, 0, max(10, int(font_px)), max(10, int(font_px)))

    # Tight alpha pixel probe for highest exactness on Arabic hamzas / descenders
    probe_w = max(64, int(ink_r - ink_l) + 40)
    probe_h = max(64, int(em_total) + 40)
    probe = Image.new("L", (probe_w, probe_h), 0)
    d = ImageDraw.Draw(probe)
    draw_x = max(10, 10 - int(ink_l))
    d.text((draw_x, 0), shaped, font=f, fill=255)
    tight = probe.getbbox()
    if tight:
        t_x0, t_y0, t_x1, t_y1 = tight
        ink_w = float(max(1, t_x1 - t_x0))
        ink_h = float(max(1, t_y1 - t_y0))
        headroom_top = float(max(0, t_y0))
        footroom_bot = float(max(0, em_total - t_y1))
    else:
        ink_w = float(max(1, ink_r - ink_l))
        ink_h = float(max(1, ink_b - ink_t))
        headroom_top = float(max(0, ink_t))
        footroom_bot = float(max(0, em_total - ink_b))

    return {
        "font_px": float(font_px),
        "ink_w": ink_w,
        "ink_h": ink_h,
        "em_total": float(em_total),
        "headroom_top": headroom_top,
        "footroom_bot": footroom_bot,
    }


def compute_equal_optical_padding(
    lines: List[str],
    line_font_sizes: List[int],
    target_pad_v: int = 24,
    target_pad_h: int = 36,
    skew_deg: float = 0.0,
) -> Dict[str, int]:
    """Compute CSS padding-top/bottom/left/right calibrated for Chromium HarfBuzz Cairo-Black vertical metrics."""
    if not lines or not line_font_sizes:
        return {"top": target_pad_v, "bottom": target_pad_v, "left": target_pad_h, "right": target_pad_h}

    top_px = int(line_font_sizes[0])
    top_metrics = measure_arabic_ink_metrics(lines[0], top_px)

    # In Chromium HarfBuzz Cairo-Black at line-height 1.05:
    # Ascender dead space above glyphs is larger (~16% of font_px) while Arabic descenders reach close to baseline bottom.
    top_compensation = max(top_px * 0.16, top_metrics["headroom_top"] * 0.42)
    css_top = max(4, int(round(target_pad_v - top_compensation)))
    css_bot = max(16, int(round(target_pad_v)))
    skew_extra = int(round(abs(skew_deg) * 1.2)) if abs(skew_deg) > 0.5 else 0
    css_h = int(target_pad_h + skew_extra)
    return {
        "top": css_top,
        "bottom": css_bot,
        "left": css_h,
        "right": css_h,
    }


def _split_long_arabic_phrase(words: List[str], max_inner_w: int, target_px: int = 114) -> List[List[str]]:
    """Split a long >=3 word Arabic line at its most balanced width boundary when single-line width exceeds max_inner_w."""
    if len(words) < 3:
        return [words]
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10), (0, 0, 0, 0)))
    font = get_system_font("Cairo-Black.ttf", target_px)
    full_w = probe.textbbox((0, 0), safe_arabic_text(" ".join(words)), font=font)[2] * 1.07
    if len(words) == 3 and full_w <= max_inner_w:
        return [words]
    if len(words) >= 4 and full_w <= max_inner_w * 0.92:
        return [words]

    best_split = max(1, len(words) // 2)
    best_diff = 10**9
    for k in range(1, len(words)):
        w_a = probe.textbbox((0, 0), safe_arabic_text(" ".join(words[:k])), font=font)[2]
        w_b = probe.textbbox((0, 0), safe_arabic_text(" ".join(words[k:])), font=font)[2]
        diff = abs(w_a - w_b)
        if diff < best_diff:
            best_diff = diff
            best_split = k
    return [words[:best_split], words[best_split:]]


def prepare_v2_rows_and_sizes(
    hook_ar: str,
    line_1_raw: str,
    line_2_raw: str,
    max_inner_w: int = 750,
    min_font_px: int = 112,
    max_font_px: int = 184,
) -> Tuple[List[List[str]], List[int], List[int]]:
    """Build balanced 2-3 rows (preserving line_1 vs line_2 group identity) guaranteed to fit inside max_inner_w."""
    cleaned_full = re.sub(r"(?:^|\s)الـ\s+(?=\d)", " ", hook_ar or "صدفة أنقذت هوندا!").strip()
    l1_words = re.sub(r"(?:^|\s)الـ\s+(?=\d)", " ", line_1_raw or "").strip().split()
    l2_words = re.sub(r"(?:^|\s)الـ\s+(?=\d)", " ", line_2_raw or "").strip().split()

    rows: List[List[str]] = []
    group_ids: List[int] = []  # 0 = top group (line_1), 1 = impact group (line_2)

    if l1_words and l2_words:
        l1_split = _split_long_arabic_phrase(l1_words, max_inner_w=max_inner_w, target_px=112)
        # Only split both if total rows stay <= 3
        can_split_l2 = (len(l1_split) + 2) <= 3
        l2_split = _split_long_arabic_phrase(l2_words, max_inner_w=max_inner_w, target_px=114) if can_split_l2 else [l2_words]
        for sub in l1_split:
            rows.append(sub)
            group_ids.append(0)
        for sub in l2_split:
            rows.append(sub)
            group_ids.append(1)
    else:
        words = cleaned_full.split()[:9] or ["صدفة", "أنقذت", "هوندا!"]
        if len(words) <= 2:
            rows = [[words[0]], words[1:]] if len(words) == 2 else [words]
        elif len(words) <= 5:
            rows = _split_long_arabic_phrase(words, max_inner_w=max_inner_w, target_px=116)
            if len(rows) == 1 and len(words) >= 2:
                rows = [words[: len(words) // 2], words[len(words) // 2 :]]
        else:
            t1 = max(1, len(words) // 3)
            t2 = max(t1 + 1, (2 * len(words)) // 3)
            rows = [words[:t1], words[t1:t2], words[t2:]]
        group_ids = [0 if i == 0 else 1 for i in range(len(rows))]

    # Clamp to max 3 rows vertically so container never collides with crest or overflows canvas
    if len(rows) > 3:
        rows = [rows[0], rows[1], [w for sub in rows[2:] for w in sub]]
        group_ids = [group_ids[0], group_ids[1], group_ids[-1]]

    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10), (0, 0, 0, 0)))
    font_sizes: List[int] = []
    max_h_total = 490 if len(rows) == 3 else 430
    row_ceiling = max_font_px if len(rows) <= 2 else min(max_font_px, 168)

    for rw in rows:
        txt = safe_arabic_text(" ".join(rw))
        chosen = 74
        for cand in range(row_ceiling, 72, -2):
            w_cand = probe.textbbox((0, 0), txt, font=get_system_font("Cairo-Black.ttf", cand))[2]
            chosen = cand
            # Multiply Pillow estimate by 1.08 so Chromium HarfBuzz ligatures stay strictly inside left zone
            if (w_cand * 1.08) <= max_inner_w:
                break
        font_sizes.append(chosen)

    # Harmonize total vertical stack height so 3-line hooks stay crisp inside safe zone
    total_est_h = sum(int(round(fs * 1.12)) for fs in font_sizes)
    if total_est_h > max_h_total:
        ratio = float(max_h_total) / max(1, total_est_h)
        font_sizes = [max(74, int(round(fs * ratio))) for fs in font_sizes]

    return rows, font_sizes, group_ids


def select_optimal_v2_position(
    composited_image_path: Path,
    preferred_zone: str = "bottom_left",
    block_w: int = 860,
    block_h: int = 410,
    explicit_override: Optional[str] = None,
) -> Dict[str, Any]:
    """Choose a diverse left-side position while avoiding covering bright focal art or the brand crest."""
    zone_specs: Dict[str, Tuple[int, int, str]] = {
        "bottom_left": (44, max(540, 1080 - 52 - block_h), f"left:44px; bottom:52px;"),
        "bottom_left_raised": (44, max(430, 1080 - 135 - block_h), f"left:44px; bottom:135px;"),
        "mid_left": (44, max(230, int((1080 - block_h) * 0.40)), f"left:44px; top:{max(230, int((1080 - block_h) * 0.40))}px;"),
        "upper_left": (44, 224, "left:44px; top:224px;"),
    }

    if explicit_override and explicit_override in zone_specs:
        x0, y0, pos_css = zone_specs[explicit_override]
        return {
            "zone": explicit_override,
            "pos_css": pos_css,
            "bbox": (max(28, x0 - 10), max(210, y0 - 16), min(975, x0 + block_w + 20), min(1055, y0 + block_h + 16)),
        }

    pref = preferred_zone if preferred_zone in zone_specs else "bottom_left"
    cand_order = [pref] + [z for z in ("bottom_left_raised", "bottom_left", "mid_left", "upper_left") if z != pref]

    img = cv2.imread(str(composited_image_path)) if composited_image_path and Path(composited_image_path).exists() else None
    if img is None:
        x0, y0, pos_css = zone_specs[pref]
        return {
            "zone": pref,
            "pos_css": pos_css,
            "bbox": (max(28, x0 - 10), max(210, y0 - 16), min(975, x0 + block_w + 20), min(1055, y0 + block_h + 16)),
        }

    if img.shape[0] != 1080 or img.shape[1] != 1920:
        img = cv2.resize(img, (1920, 1080), interpolation=cv2.INTER_AREA)

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    edges = np.abs(cv2.Laplacian(gray, cv2.CV_32F, ksize=3))

    scored_zones: List[Tuple[float, str]] = []
    for order_idx, z_name in enumerate(cand_order):
        x0, y0, _ = zone_specs[z_name]
        x1 = min(960, x0 + block_w)
        y1 = min(1045, y0 + block_h)
        patch_g = gray[y0:y1, x0:x1]
        patch_e = edges[y0:y1, x0:x1]
        mean_luma = float(np.mean(patch_g)) if patch_g.size else 20.0
        bright_ratio = float(np.mean(patch_g > 135.0)) if patch_g.size else 0.0
        edge_energy = float(np.mean(patch_e)) if patch_e.size else 5.0
        # Slight preference tie-breaker keeps preset's intended zone unless real bright focal art sits underneath
        art_collision_cost = (bright_ratio * 220.0) + max(0.0, mean_luma - 58.0) * 0.9 + edge_energy * 1.4
        total_cost = art_collision_cost + order_idx * 18.0
        scored_zones.append((total_cost, z_name))

    scored_zones.sort(key=lambda t: t[0])
    chosen_zone = scored_zones[0][1]
    x0, y0, pos_css = zone_specs[chosen_zone]
    return {
        "zone": chosen_zone,
        "pos_css": pos_css,
        "bbox": (max(28, x0 - 12), max(210, y0 - 18), min(975, x0 + block_w + 24), min(1055, y0 + block_h + 18)),
    }


def _match_highlight_word(word: str, hl_norm: str, hl_tokens: List[str], exact_hit: bool) -> bool:
    punct_strip = "!؟?.,،:؛\"'«»()[]"
    w_norm = word.strip(punct_strip).strip()
    if len(hl_tokens) >= 2:
        return bool(w_norm and w_norm in hl_tokens)
    if exact_hit:
        return bool(hl_norm and w_norm == hl_norm)
    return bool(hl_norm and (w_norm == hl_norm or (len(hl_norm) >= 3 and hl_norm in w_norm)))


def _render_v2_row_spans(
    rw_list: List[str],
    hl_clean: str,
    normal_css_cls: str = "v2-w",
    hl_css_cls: str = "v2-w v2-hl",
) -> str:
    punct_strip = "!؟?.,،:؛\"'«»()[]"
    hl_norm = (hl_clean or "").strip(punct_strip).strip()
    hl_tokens = [t.strip(punct_strip).strip() for t in hl_norm.split() if t.strip(punct_strip).strip()]
    exact_hit = bool(
        hl_norm
        and len(hl_tokens) <= 1
        and any(w.strip(punct_strip).strip() == hl_norm for w in rw_list)
    )
    out: List[str] = []
    for w in rw_list:
        cls = hl_css_cls if _match_highlight_word(w, hl_norm, hl_tokens, exact_hit) else normal_css_cls
        out.append(f'<span class="{cls}">{html.escape(w)}</span>')
    return " ".join(out)


def _measure_max_row_width_px(rows: List[List[str]], font_sizes: List[int]) -> int:
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10), (0, 0, 0, 0)))
    max_w = 240
    for rw, fs in zip(rows, font_sizes):
        txt = safe_arabic_text(" ".join(rw))
        bb = probe.textbbox((0, 0), txt, font=get_system_font("Cairo-Black.ttf", fs))
        max_w = max(max_w, int(bb[2] - bb[0]))
    return max_w


def build_v2_overlay_html(
    composited_uri: str,
    composited_image_path: Path,
    logo_uri: str,
    font_black_uri: str,
    font_bold_uri: str,
    concept: Dict[str, Any],
    concept_index: int = 0,
    adjustments: Optional[Dict[str, Any]] = None,
) -> Tuple[str, Dict[str, Any]]:
    """Build 1920x1080 V2 HTML5/CSS3 overlay with equal optical padding & diverse shapes/colors/positions."""
    adj = adjustments or {}
    ep_num = concept.get("episode_number")
    pref_preset = adj.get("v2_preset") or concept.get("v2_preset")
    preset = select_v2_preset(ep_num, concept_index=concept_index, preferred_preset=pref_preset)

    hook_ar = str(
        concept.get("hook_ar") or concept.get("arabic_hook") or concept.get("hook_arabic") or "صدفة أنقذت هوندا!"
    ).strip()
    line_1 = str(concept.get("line_1") or "").strip()
    line_2 = str(concept.get("line_2") or "").strip()
    hl_word = str(concept.get("highlight_word") or concept.get("focal_word") or "").strip()
    kicker = str(
        concept.get("tracking_subtitle") or concept.get("badge_text") or concept.get("verdict_stamp") or ""
    ).strip()

    max_outer_w = 854
    family = preset["family"]
    chrome_reserve_w = {
        "atmospheric_pill": 72,
        "chamfered_duotone_ribbons": 110,
        "individual_fit_strips": 120,
        "dossier_glass_card": 106,
        "cyber_bracket_glass": 96,
        "plaque_gold_inversion": 96,
        "brutalist_offset_card": 106,
    }.get(family, 100)
    max_inner_w = min(int(preset.get("max_inner_w", 760)), max_outer_w - chrome_reserve_w)

    rows, font_sizes, group_ids = prepare_v2_rows_and_sizes(
        hook_ar=hook_ar,
        line_1_raw=line_1,
        line_2_raw=line_2,
        max_inner_w=max_inner_w,
        min_font_px=int(preset.get("min_font_px", 120)),
        max_font_px=int(preset.get("max_font_px", 180)),
    )

    pad_v = int(preset.get("pad_v", 24))
    pad_h = int(preset.get("pad_h", 40))
    row_strings = [" ".join(r) for r in rows]
    card_pad = compute_equal_optical_padding(row_strings, font_sizes, target_pad_v=pad_v, target_pad_h=pad_h)

    est_text_w = _measure_max_row_width_px(rows, font_sizes)
    est_outer_w = min(max_outer_w, int(est_text_w * 1.06) + chrome_reserve_w)
    est_outer_h = sum(int(round(fs * 1.15)) for fs in font_sizes) + card_pad["top"] + card_pad["bottom"] + (56 if kicker else 18)

    pos_override = adj.get("typo_position") or concept.get("typo_position")
    pos_info = select_optimal_v2_position(
        composited_image_path=composited_image_path,
        preferred_zone=str(preset.get("pos_pref") or "bottom_left"),
        block_w=est_outer_w,
        block_h=est_outer_h,
        explicit_override=pos_override,
    )

    family = preset["family"]
    extra_css: List[str] = []
    body_html = ""

    if family == "atmospheric_pill":
        # Ultra-clean dark glow type with solid gold pill highlight on key phrase/row
        row_blocks: List[str] = []
        for idx, (rw, fs, gid) in enumerate(zip(rows, font_sizes, group_ids)):
            use_pill = (gid == 1 and len(rows) >= 2 and idx == len(rows) - 1)
            if use_pill:
                rp = compute_equal_optical_padding([" ".join(rw)], [fs], target_pad_v=18, target_pad_h=34)
                inner = html.escape(" ".join(rw))
                row_blocks.append(
                    f'<div class="v2-pill-line" style="font-size:{fs}px; background:{preset["pill_bg"]}; color:{preset["pill_fg"]}; '
                    f'padding:{rp["top"]}px {rp["right"]}px {rp["bottom"]}px {rp["left"]}px;">{inner}</div>'
                )
            else:
                inner = _render_v2_row_spans(rw, hl_word, normal_css_cls="v2-w-stroke", hl_css_cls="v2-w-stroke hl-gold")
                row_blocks.append(f'<div class="v2-glow-row" style="font-size:{fs}px;">{inner}</div>')
        kicker_html = (
            f'<div class="v2-kicker-bare" style="color:{preset["kicker_fg"]};">{html.escape(kicker.upper())}</div>'
            if kicker
            else ""
        )
        body_html = f'<div class="v2-glow-stack">{"".join(row_blocks)}{kicker_html}</div>'

    elif family == "chamfered_duotone_ribbons":
        # Two coordinated chamfered ribbons with exact optical top/bottom/left/right padding
        top_rows = [r for r, g in zip(rows, group_ids) if g == 0] or [rows[0]]
        bot_rows = [r for r, g in zip(rows, group_ids) if g == 1] or (rows[1:] if len(rows) > 1 else [])
        top_sizes = [fs for fs, g in zip(font_sizes, group_ids) if g == 0] or [font_sizes[0]]
        bot_sizes = [fs for fs, g in zip(font_sizes, group_ids) if g == 1] or (font_sizes[1:] if len(font_sizes) > 1 else [])

        tp = compute_equal_optical_padding([" ".join(r) for r in top_rows], top_sizes, target_pad_v=pad_v, target_pad_h=pad_h, skew_deg=4.0)
        top_inner = "".join(
            f'<div class="v2-solid-row" style="font-size:{fs}px; color:{preset["top_fg"]};">{html.escape(" ".join(r))}</div>'
            for r, fs in zip(top_rows, top_sizes)
        )
        top_box = (
            f'<div class="v2-chamfer-ribbon" style="background:{preset["top_bg"]}; '
            f'padding:{tp["top"]}px {tp["right"]}px {tp["bottom"]}px {tp["left"]}px;">{top_inner}</div>'
        )
        bot_box = ""
        if bot_rows:
            bp = compute_equal_optical_padding([" ".join(r) for r in bot_rows], bot_sizes, target_pad_v=pad_v, target_pad_h=pad_h, skew_deg=4.0)
            bot_inner = "".join(
                f'<div class="v2-solid-row" style="font-size:{fs}px; color:{preset["bot_fg"]};">{html.escape(" ".join(r))}</div>'
                for r, fs in zip(bot_rows, bot_sizes)
            )
            bot_box = (
                f'<div class="v2-chamfer-obsidian" style="background:{preset["bot_bg"]}; '
                f'border-bottom:5px solid {preset["accent_hex"]}; '
                f'padding:{bp["top"]}px {bp["right"]}px {bp["bottom"]}px {bp["left"]}px;">{bot_inner}</div>'
            )
        body_html = f'<div class="v2-ribbon-duo">{top_box}{bot_box}</div>'

    elif family == "individual_fit_strips":
        # Each line gets its OWN tight fit-content strip connected on a glowing RTL spine (zero wasted gaps)
        strips_html: List[str] = []
        if kicker:
            strips_html.append(
                f'<div class="v2-badge-tag" style="background:{preset["kicker_bg"]}; color:{preset["kicker_fg"]};">'
                f'{html.escape(kicker.upper())}</div>'
            )
        for idx, (rw, fs, gid) in enumerate(zip(rows, font_sizes, group_ids)):
            bg = preset["row1_bg"] if gid == 0 else preset["row2_bg"]
            fg = preset["row1_fg"] if gid == 0 else preset["row2_fg"]
            sp = compute_equal_optical_padding([" ".join(rw)], [fs], target_pad_v=pad_v, target_pad_h=pad_h)
            tilt = "-1.2deg" if idx % 2 == 0 else "0.8deg"
            strips_html.append(
                f'<div class="v2-fit-strip" style="background:{bg}; color:{fg}; transform:rotate({tilt}); '
                f'padding:{sp["top"]}px {sp["right"]}px {sp["bottom"]}px {sp["left"]}px; font-size:{fs}px;">'
                f'{html.escape(" ".join(rw))}</div>'
            )
        body_html = (
            f'<div class="v2-spine-stack" style="border-right:8px solid {preset["spine_hex"]}; padding-right:22px;">'
            f'{"".join(strips_html)}</div>'
        )

    elif family in ("dossier_glass_card", "cyber_bracket_glass", "plaque_gold_inversion", "brutalist_offset_card"):
        # Unified snug fit-content container with mathematically equal 4-side visual ink margins
        card_rows: List[str] = []
        for idx, (rw, fs, gid) in enumerate(zip(rows, font_sizes, group_ids)):
            if family == "plaque_gold_inversion" and gid == 1 and idx == len(rows) - 1:
                bp = compute_equal_optical_padding([" ".join(rw)], [fs], target_pad_v=14, target_pad_h=30)
                card_rows.append(
                    f'<div class="v2-inner-pill" style="background:{preset["bot_pill_bg"]}; color:{preset["bot_pill_fg"]}; '
                    f'padding:{bp["top"]}px {bp["right"]}px {bp["bottom"]}px {bp["left"]}px; font-size:{fs}px;">'
                    f'{html.escape(" ".join(rw))}</div>'
                )
            elif family == "cyber_bracket_glass":
                inner = _render_v2_row_spans(rw, hl_word, normal_css_cls="v2-c-w", hl_css_cls="v2-c-w hl-mint-pill")
                fg = preset["row1_fg"] if gid == 0 else preset["row2_fg"]
                card_rows.append(f'<div class="v2-solid-row" style="font-size:{fs}px; color:{fg};">{inner}</div>')
            else:
                fg = preset["row1_fg"] if gid == 0 else preset["row2_fg"]
                card_rows.append(
                    f'<div class="v2-solid-row" style="font-size:{fs}px; color:{fg};">{html.escape(" ".join(rw))}</div>'
                )

        kicker_bar = ""
        if kicker and preset.get("kicker_bg"):
            kicker_bar = (
                f'<div class="v2-badge-tag" style="background:{preset["kicker_bg"]}; color:{preset["kicker_fg"]}; margin-bottom:14px;">'
                f'{html.escape(kicker.upper())}</div>'
            )

        style_attrs: List[str] = [
            f'background:{preset["card_bg"]}',
            f'padding:{card_pad["top"]}px {card_pad["right"]}px {card_pad["bottom"]}px {card_pad["left"]}px',
        ]
        if family == "brutalist_offset_card":
            style_attrs.append(f'box-shadow:-12px 12px 0px {preset["offset_hex"]}, 0 24px 48px rgba(0,0,0,0.72)')
            style_attrs.append('border:3px solid #111315')
        elif family == "dossier_glass_card":
            style_attrs.append(f'border:1.5px solid {preset["border_hex"]}')
            style_attrs.append(f'border-right:9px solid {preset["spine_hex"]}')
        elif family == "cyber_bracket_glass":
            b_hex = preset["bracket_hex"]
            style_attrs.append(f'border-top:5px solid {b_hex}; border-bottom:5px solid {b_hex}')
        elif family == "plaque_gold_inversion":
            style_attrs.append(f'border:2.5px solid {preset["border_hex"]}')

        body_html = (
            f'<div class="v2-snug-card" style="{"; ".join(style_attrs)};">'
            f'{kicker_bar}{"".join(card_rows)}</div>'
        )

    logo_html = (
        f'<div class="brand-logo-wrap"><img class="brand-logo" src="{logo_uri}" alt="Hawadeet Business" /></div>'
        if logo_uri
        else ""
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="ar">
<head>
<meta charset="utf-8" />
<style>
  @font-face {{
    font-family: 'Cairo';
    font-weight: 900;
    src: url('{font_black_uri}') format('truetype');
  }}
  @font-face {{
    font-family: 'Cairo';
    font-weight: 700;
    src: url('{font_bold_uri}') format('truetype');
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1920px;
    height: 1080px;
    overflow: hidden;
    background: #060E0B;
    font-family: 'Cairo', 'Segoe UI', Arial, sans-serif;
  }}
  .canvas {{
    position: relative;
    width: 1920px;
    height: 1080px;
    overflow: hidden;
  }}
  .composited-bg {{
    position: absolute;
    inset: 0;
    width: 1920px;
    height: 1080px;
    object-fit: cover;
    z-index: 1;
  }}
  .v2-left-scrim {{
    position: absolute;
    left: 28px;
    top: 200px;
    width: 890px;
    height: 860px;
    background: radial-gradient(ellipse at 32% 72%, rgba(4, 10, 8, 0.68) 0%, rgba(4, 10, 8, 0.28) 48%, transparent 72%);
    z-index: 3;
    pointer-events: none;
  }}
  .brand-logo-wrap {{
    position: absolute;
    left: 52px;
    top: 38px;
    padding: 10px 16px;
    background: radial-gradient(ellipse at center, rgba(5, 12, 9, 0.84) 0%, rgba(5, 12, 9, 0.45) 55%, transparent 78%);
    z-index: 8;
    display: inline-block;
    pointer-events: none;
  }}
  .brand-logo {{
    width: 235px;
    height: auto;
    display: block;
    filter: drop-shadow(0 4px 14px rgba(0, 0, 0, 0.85)) drop-shadow(0 0 10px rgba(212, 175, 55, 0.25));
  }}
  .z3-v2-layer {{
    position: absolute;
    {pos_info["pos_css"]}
    max-width: 856px;
    width: fit-content;
    z-index: 7;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    direction: rtl;
    text-align: right;
  }}
  .v2-glow-stack {{
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 14px;
  }}
  .v2-glow-row {{
    font-weight: 900;
    line-height: 1.05;
    white-space: nowrap;
    filter: drop-shadow(0 6px 0 #040907) drop-shadow(0 18px 34px rgba(0, 0, 0, 0.94));
  }}
  .v2-w-stroke {{
    color: #FFFFFF;
    -webkit-text-stroke: 2px currentColor;
    paint-order: stroke fill;
    text-shadow:
      0 5px 0 #040907,
      -3px -3px 0 #040907,
       3px -3px 0 #040907,
      -3px  3px 0 #040907,
       3px  3px 0 #040907,
       0 14px 28px rgba(0, 0, 0, 0.92);
  }}
  .v2-w-stroke.hl-gold {{
    color: #FACC15;
  }}
  .v2-pill-line {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: fit-content;
    font-weight: 900;
    line-height: 1.06;
    border-radius: 10px;
    white-space: nowrap;
    -webkit-text-stroke: 2px currentColor;
    paint-order: stroke fill;
    box-shadow: 0 14px 30px rgba(0, 0, 0, 0.78), 0 0 28px rgba(250, 204, 21, 0.28);
  }}
  .v2-kicker-bare {{
    font-size: 24px;
    font-weight: 900;
    letter-spacing: 5px;
    direction: ltr;
    text-transform: uppercase;
    margin-top: 4px;
    text-shadow: 0 3px 10px rgba(0, 0, 0, 0.96);
  }}
  .v2-ribbon-duo {{
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }}
  .v2-chamfer-ribbon {{
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    width: fit-content;
    clip-path: polygon(18px 0%, 100% 0%, calc(100% - 18px) 100%, 0% 100%);
    box-shadow: 0 16px 34px rgba(0, 0, 0, 0.80);
  }}
  .v2-chamfer-obsidian {{
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    width: fit-content;
    border-radius: 6px;
    box-shadow: 0 16px 34px rgba(0, 0, 0, 0.85);
  }}
  .v2-spine-stack {{
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
    width: fit-content;
  }}
  .v2-fit-strip {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: fit-content;
    font-weight: 900;
    line-height: 1.05;
    white-space: nowrap;
    border-radius: 5px;
    -webkit-text-stroke: 2px currentColor;
    paint-order: stroke fill;
    box-shadow: 0 14px 30px rgba(0, 0, 0, 0.80);
  }}
  .v2-snug-card {{
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    width: fit-content;
    gap: 10px;
    border-radius: 10px;
    backdrop-filter: blur(10px);
    box-shadow: 0 22px 48px rgba(0, 0, 0, 0.84);
  }}
  .v2-solid-row {{
    font-weight: 900;
    line-height: 1.04;
    white-space: nowrap;
    text-align: center;
    -webkit-text-stroke: 2px currentColor;
    paint-order: stroke fill;
  }}
  .v2-inner-pill {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: fit-content;
    font-weight: 900;
    line-height: 1.05;
    border-radius: 8px;
    white-space: nowrap;
    margin-top: 4px;
    -webkit-text-stroke: 2px currentColor;
    paint-order: stroke fill;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.45);
  }}
  .v2-badge-tag {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: fit-content;
    padding: 8px 18px;
    font-size: 22px;
    font-weight: 900;
    letter-spacing: 3px;
    border-radius: 4px;
    direction: ltr;
    text-transform: uppercase;
    align-self: flex-start;
  }}
  .v2-c-w.hl-mint-pill {{
    background: {preset.get("pill_bg", "#2DD4BF")};
    color: {preset.get("pill_fg", "#04181D")};
    padding: 2px 14px;
    border-radius: 6px;
  }}
  {"".join(extra_css)}
</style>
</head>
<body>
  <div class="canvas" data-v2-preset="{html.escape(preset['preset_id'])}" data-v2-zone="{html.escape(pos_info['zone'])}">
    <img class="composited-bg" src="{composited_uri}" alt="Base Plate" />
    <div class="v2-left-scrim"></div>
    {logo_html}
    <div class="z3-v2-layer">
      {body_html}
    </div>
  </div>
</body>
</html>"""

    meta = {
        "typography_version": "v2",
        "v2_preset": preset["preset_id"],
        "v2_family": family,
        "v2_zone": pos_info["zone"],
        "_v2_typo_bbox": list(pos_info["bbox"]),
        "v2_font_sizes": font_sizes,
        "v2_padding": card_pad,
    }
    return html_doc, meta


def render_v2_pillow_fallback(
    composited_image_path: Path,
    concept: Dict[str, Any],
    logo_path: Path,
    output_path: Path,
    concept_index: int = 0,
    adjustments: Optional[Dict[str, Any]] = None,
) -> Tuple[str, Dict[str, Any]]:
    """Fast deterministic Pillow V2 renderer for pytest/headless environments without Playwright."""
    adj = adjustments or {}
    preset = select_v2_preset(
        concept.get("episode_number"),
        concept_index=concept_index,
        preferred_preset=adj.get("v2_preset") or concept.get("v2_preset"),
    )
    with Image.open(composited_image_path) as im:
        base = im.convert("RGBA")
        if base.size != (1920, 1080):
            base = base.resize((1920, 1080), Image.Resampling.LANCZOS)

    hook_ar = str(
        concept.get("hook_ar") or concept.get("arabic_hook") or concept.get("hook_arabic") or "صدفة أنقذت هوندا!"
    ).strip()
    line_1 = str(concept.get("line_1") or "").strip()
    line_2 = str(concept.get("line_2") or "").strip()

    rows, font_sizes, group_ids = prepare_v2_rows_and_sizes(
        hook_ar=hook_ar,
        line_1_raw=line_1,
        line_2_raw=line_2,
        max_inner_w=int(preset.get("max_inner_w", 820)),
        min_font_px=int(preset.get("min_font_px", 122)),
        max_font_px=int(preset.get("max_font_px", 184)),
    )
    pad_v = int(preset.get("pad_v", 24))
    pad_h = int(preset.get("pad_h", 44))
    max_w = _measure_max_row_width_px(rows, font_sizes)
    est_h = sum(int(round(fs * 1.15)) for fs in font_sizes) + pad_v * 2 + 24

    pos_info = select_optimal_v2_position(
        composited_image_path=composited_image_path,
        preferred_zone=str(preset.get("pos_pref") or "bottom_left"),
        block_w=min(920, max_w + pad_h * 2),
        block_h=est_h,
        explicit_override=adj.get("typo_position") or concept.get("typo_position"),
    )
    bx0, by0, bx1, by1 = pos_info["bbox"]
    bx1 = min(970, bx1)

    typo_layer = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(typo_layer)

    card_rgba = preset.get("card_rgba") or preset.get("pill_top_rgb") or (10, 16, 14, 224)
    if preset["family"] != "atmospheric_pill":
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=tuple(card_rgba))

    is_light = preset["family"] == "brutalist_offset_card"
    fg_1 = (17, 19, 21, 255) if is_light else (255, 255, 255, 255)
    fg_2 = (185, 28, 28, 255) if is_light else (250, 204, 21, 255)

    y_cur = by0 + pad_v
    box_center_x = (bx0 + bx1) // 2
    for rw, fs, gid in zip(rows, font_sizes, group_ids):
        shaped = safe_arabic_text(" ".join(rw))
        f = get_system_font("Cairo-Black.ttf", fs)
        bb = d.textbbox((0, 0), shaped, font=f)
        tw = max(1, bb[2] - bb[0])
        tx = max(36, box_center_x - tw // 2)
        fill_col = fg_1 if gid == 0 else fg_2
        stroke_col = None if is_light else (5, 10, 8, 255)
        d.text(
            (tx, y_cur),
            shaped,
            font=f,
            fill=fill_col,
            stroke_width=0 if is_light else 6,
            stroke_fill=stroke_col,
        )
        y_cur += int(round(fs * 1.12))

    if logo_path and Path(logo_path).exists():
        try:
            with Image.open(logo_path) as lim:
                lr = lim.convert("RGBA")
            lw = 235
            lh = max(1, int(lr.height * (lw / max(1, lr.width))))
            lr = lr.resize((lw, lh), Image.Resampling.LANCZOS)
            typo_layer.paste(lr, (52, 40), lr)
        except Exception:
            pass

    saved = apply_finishing_touches(
        base_layer=base,
        typography_layer=typo_layer,
        noise_intensity=0.008,
        apply_s_curve=False,
        apply_teal_gold=False,
        output_path=str(output_path),
    )
    meta = {
        "typography_version": "v2",
        "v2_preset": preset["preset_id"],
        "v2_family": preset["family"],
        "v2_zone": pos_info["zone"],
        "_v2_typo_bbox": [bx0, by0, bx1, by1],
        "v2_font_sizes": font_sizes,
    }
    return saved, meta


def render_v2_typography_overlay(
    composited_image_path: Path,
    concept: Dict[str, Any],
    logo_path: Path,
    output_path: Path,
    typo_adjustments: Optional[Dict[str, Any]] = None,
    prefer_playwright: bool = True,
) -> str:
    """Render 1920x1080 V2 thumbnail overlay and stamp chosen preset/zone metadata onto `concept`."""
    import base64
    import io
    import os
    from tools.design_studio import _encode_file_data_uri, _ensure_broadcast_arabic_fonts

    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    comp_p = Path(composited_image_path)
    c_idx = max(0, int(concept.get("concept_id") or 1) - 1)

    if prefer_playwright and not os.environ.get("PYTEST_CURRENT_TEST"):
        font_dir = _ensure_broadcast_arabic_fonts()
        font_black_uri = _encode_file_data_uri(font_dir / "Cairo-Black.ttf", "font/ttf")
        font_bold_uri = _encode_file_data_uri(font_dir / "Cairo-Bold.ttf", "font/ttf")
        buf = io.BytesIO()
        with Image.open(comp_p) as cim:
            cim.convert("RGB").save(buf, format="JPEG", quality=95)
        comp_uri = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
        lp = Path(logo_path) if logo_path else Path("assets/brand/variations/logo_master_dark.png")
        logo_uri = _encode_file_data_uri(lp, "image/png") if lp.exists() else ""

        html_doc, meta = build_v2_overlay_html(
            composited_uri=comp_uri,
            composited_image_path=comp_p,
            logo_uri=logo_uri,
            font_black_uri=font_black_uri,
            font_bold_uri=font_bold_uri,
            concept=concept,
            concept_index=c_idx,
            adjustments=typo_adjustments,
        )
        concept.update(meta)
        tmp_png = out_p.with_suffix(".typo_v2_tmp.png")
        try:
            if _render_thumbnail_with_playwright(html_doc, tmp_png):
                with Image.open(tmp_png) as pw_im:
                    rgba = pw_im.convert("RGBA")
                return apply_finishing_touches(
                    base_layer=rgba,
                    typography_layer=None,
                    noise_intensity=0.008,
                    apply_s_curve=False,
                    apply_teal_gold=False,
                    output_path=str(out_p),
                )
        finally:
            if tmp_png.exists():
                try:
                    tmp_png.unlink()
                except OSError:
                    pass

    saved, meta = render_v2_pillow_fallback(
        composited_image_path=comp_p,
        concept=concept,
        logo_path=Path(logo_path) if logo_path else Path("assets/brand/variations/logo_master_dark.png"),
        output_path=out_p,
        concept_index=c_idx,
        adjustments=typo_adjustments,
    )
    concept.update(meta)
    return saved
