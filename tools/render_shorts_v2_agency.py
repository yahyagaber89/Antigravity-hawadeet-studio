"""Agency-Grade Motion Graphics & Rec.709 Visual Pipeline for 'Business حواديت' Weekly Shorts.

Keeps the exact approved cut/montage timelines, micro-crossfades, and A/V sync offsets from
`media/season0_launch/ep1_honda/shorts/phase1_audit_data.json` while delivering:
  1. Native 4K camera A-roll cleanly graded in Rec.709 (obsidian-emerald shadows, protected
     natural skin tones, elliptical spotlight vignette, bottom editorial darken, and smooth
     sub-pixel cubic micro-zoom — zero per-frame masking/cutouts and zero edge outlines).
  2. Top-left transparent PNG logo mark (`logo_horizontal_dark_4k.png`) over a feathered dark
     radial scrim for consistent contrast on both studio walls and dark graphic cutaways.
  3. True 30fps HTML/SVG/JS motion graphics via headless Chromium CDP (6 concurrent pages):
     - Layer A: Frameless Cairo-Black kinetic captions (y=77%-83%, max 3-4 words/beat,
       Bullion Gold #FACC15 / Crimson #DC2626 active keyword spring pop, unbroken English runs).
     - Layer B: Animated chapter stingers snapped strictly to rule phrase boundaries (IN -> OUT).
     - Layer C: Full-screen 30fps motion graphic cutaways & bespoke 1959 Honda warehouse plates
       (zero spoilers) for both Short #1 (AMB_S1_01 Option A) and Short #2 (AMB_S2_01 Option B).
  4. Broadcast audio mix (-14.0 LUFS voice + -28.0 LUFS doc bed + -18.0 dBFS synced SFX,
     peak <= -1.5 dBFS) + crisp 4.0s `branded_endscreen.mp4` concat.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
from collections import OrderedDict
import html
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import wave
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from scipy import signal

ROOT_DIR = Path(__file__).resolve().parent.parent
SHORTS_DIR = ROOT_DIR / "media" / "season0_launch" / "ep1_honda" / "shorts"
RAW_DIR = SHORTS_DIR / "Raw shorts"
AUDIT_JSON = SHORTS_DIR / "phase1_audit_data.json"
ENDSCREEN_MP4 = SHORTS_DIR / "branded_endscreen.mp4"
LOGO_DARK_PNG = ROOT_DIR / "assets" / "brand" / "identity" / "4k" / "masters" / "logo_horizontal_dark_4k.png"
HONDA_CLEAN_PLATE = ROOT_DIR / "assets" / "archival" / "honda_1959_warehouse_305cc_clean.png"
FONT_BLACK = ROOT_DIR / "assets" / "fonts" / "Cairo-Black.ttf"
FONT_BOLD = ROOT_DIR / "assets" / "fonts" / "Cairo-Bold.ttf"

SCRATCH_V2_PROOF = Path(
    r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\scratch\phase2_v2_proof"
)
SCRATCH_V2_RENDER = Path(
    r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\scratch\phase2_v2_render"
)
LEGACY_VOICE_ROOT = Path(
    r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\scratch\phase2_render"
)

PROOF_MP4 = SHORTS_DIR / "phase2_fx_proof_30s.mp4"

OUT_W, OUT_H, FPS = 1080, 1920, 30
SRC_W, SRC_H = 2160, 3840
SR = 44100

LEGACY_REMBG_SEC_PER_SEC = 1460.8 / 171.9667

SHORT_CONFIGS: Dict[str, Dict[str, Any]] = {
    "short_1": {
        "video_file": RAW_DIR / "Ep1_sh1.MOV",
        "audio_file": RAW_DIR / "Ep1_sh1.mp4",
        "legacy_voice_wav": LEGACY_VOICE_ROOT / "short_1" / "short_1_master.wav",
        "output_mp4": SHORTS_DIR / "weekly_short_1_practical.mp4",
    },
    "short_2": {
        "video_file": RAW_DIR / "Ep2_sh2.MOV",
        "audio_file": RAW_DIR / "Ep1_sh2.mp4",
        "legacy_voice_wav": LEGACY_VOICE_ROOT / "short_2" / "short_2_master.wav",
        "output_mp4": SHORTS_DIR / "weekly_short_2_trending.mp4",
    },
}

PROOF_WINDOWS: List[Tuple[str, float, float]] = [
    ("Clip A: Clean Grade + Frameless Captions (00:00-00:10)", 0.0, 10.0),
    ("Clip B: Rule 1 Stinger + Cracked Slide Cutaway (00:52-01:02)", 52.0, 62.0),
    ("Clip C: Rule 3 Stinger + 80/20 SVG Ring Chart (02:13-02:23)", 133.0, 143.0),
]

ENGLISH_KEEP_PHRASES = [
    "B2B Service Provider",
    "Secondary Product",
    "Deliberate Strategy",
    "Emergent Strategy",
    "Resources",
    "Solutions",
    "ChatGPT",
    "OpenAI",
    "Google",
    "80/20",
    "80 20",
    "APIs",
    "R&D",
    "B2B",
    "100M",
    "1M",
    "$0",
]

CAPTION_TEXT_OVERRIDES: Dict[str, str] = {
    "short_2_c01": "عارف إن ChatGPT اللي قلب كوكب الأرض وغير شغلنا كلنا مكنش أصلاً في خطة OpenAI؟",
}

CRIMSON_WORDS = {
    "غلطة", "غلط", "الكارثة", "كارثة", "سجن", "لسجن", "بتلبس", "الحيطة", "فخ",
    "بيخافوا", "تفضى", "تضغطش", "بيتحرق", "يتحرق", "خسارة", "خسران", "قافل", "مشكلة",
    "وقعوا", "قافلة", "خايفين", "خايف", "تضحك", "تقع", "الطوارئ", "متطلعش", "الأخطاء",
}

GOLD_WORDS = {
    "مدير", "شركة", "فلوس", "خطة", "البرزنتيشن", "المقدسة", "المتعمدة", "الطارئة",
    "مينتزبرج", "الزبون", "الشارع", "سماوي", "الاستراتيجية", "التيم", "البادجت",
    "الأفكار", "النجاة", "طوق", "أسبوعين", "هوندا", "١٩٥٩", "كومنت", "اليوتيوب",
    "مليون", "مليارات", "البشرية", "الترابيزة", "جوجل", "مايكروسوفت", "الميزانية", "المستثمرين",
    "80/20", "80 20", "80%", "20%", "Resources", "Solutions", "APIs", "R&D", "B2B",
    "ChatGPT", "OpenAI", "Google", "100M", "1M", "$0", "٢٠٢٢", "٥",
    "B2B Service Provider", "Secondary Product", "Deliberate Strategy", "Emergent Strategy",
}

STOP_WORDS = {
    "لو", "مع", "أي", "أو", "في", "من", "على", "إيه", "إن", "إنك", "دي", "ده",
    "دا", "اللي", "هو", "هي", "ما", "كل", "عن", "بس", "لما", "عشان", "يكون",
    "الـ", "و", "به", "بيها", "بتاعتك", "بتاعك", "أوي", "قوي", "جداً", "تبقى",
    "كانت", "كان", "كده", "إنهم", "بس", "إحنا", "إنت", "حتى", "ولا", "عليها",
}


def _find_ffmpeg() -> str:
    if str(ROOT_DIR) not in sys.path:
        sys.path.insert(0, str(ROOT_DIR))
    from tools.asset_engine import find_ffmpeg_executable

    p = find_ffmpeg_executable()
    if p and Path(p).exists():
        return str(p)
    p2 = shutil.which("ffmpeg")
    if p2:
        return p2
    raise FileNotFoundError("ffmpeg executable not found")


def _find_browser_exe() -> Optional[Path]:
    for cand in (
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    ):
        if cand.exists():
            return cand
    return None


def _file_to_data_uri(path: Path, mime: str = "font/ttf") -> str:
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def _probe_ebur128(ffmpeg_exe: str, audio_path: Path) -> Tuple[float, float]:
    res = subprocess.run(
        [ffmpeg_exe, "-hide_banner", "-i", str(audio_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    lufs_vals = re.findall(r"I:\s*([-\d.]+)\s*LUFS", res.stderr)
    tp_vals = re.findall(r"Peak:\s*([-\d.]+)\s*dBFS", res.stderr)
    return (float(lufs_vals[-1]) if lufs_vals else -70.0), (float(tp_vals[-1]) if tp_vals else -90.0)


# ---------------------------------------------------------------------------
# 1. Exact Approved Phase 1 Timeline & Rule-Snapped FX Schedules
# ---------------------------------------------------------------------------

def _load_timeline(short_key: str) -> Tuple[List[Dict[str, Any]], float, float]:
    """Load exact locked Phase 1 cuts & sync offset untouched from phase1_audit_data.json."""
    data = json.loads(AUDIT_JSON.read_text(encoding="utf-8"))
    edl = data["selected_edl"][short_key]
    sync_offset = float(data["shorts"][short_key]["sync"]["audio_to_video_offset_sec"])
    cuts = edl["cuts"]

    seams: List[float] = [0.0]
    audio_t_starts: List[float] = []
    t_aud = 0.0
    for i, c in enumerate(cuts):
        xf = (c["audio_xfade_ms"] / 1000.0) if i > 0 else 0.0
        a_in_tl = max(0.0, t_aud - xf)
        a_out_tl = a_in_tl + c["dur_sec"]
        if i > 0:
            seams.append(round((t_aud - xf / 2.0) * FPS) / float(FPS))
        audio_t_starts.append(a_in_tl)
        t_aud = a_out_tl
    seams.append(round(t_aud * FPS) / float(FPS))

    planned: List[Dict[str, Any]] = []
    f_cursor = 0
    for i, c in enumerate(cuts):
        tl_v_start = seams[i]
        tl_v_end = seams[i + 1]
        n_frames = max(1, int(round((tl_v_end - tl_v_start) * FPS)))
        a_tl_start = audio_t_starts[i]
        v_src_start = max(0.0, c["audio_in_sec"] + sync_offset + (tl_v_start - a_tl_start))
        planned.append({
            **c,
            "tl_v_start": round(tl_v_start, 4),
            "tl_v_end": round(tl_v_end, 4),
            "tl_f_start": f_cursor,
            "tl_f_end": f_cursor + n_frames,
            "n_frames": n_frames,
            "a_tl_start": round(a_tl_start, 4),
            "v_src_start": round(v_src_start, 4),
        })
        f_cursor += n_frames
    spoken_total = round(f_cursor / float(FPS), 4)
    return planned, spoken_total, sync_offset


def _snap_cut_start(cut: Dict[str, Any]) -> float:
    """Snap chapter stinger entry cleanly past prior sentence's audio crossfade tail."""
    return round(cut["tl_v_start"] + (cut["audio_xfade_ms"] / 2000.0) + 0.06, 3)


def _get_specs(
    short_key: str,
    planned_cuts: List[Dict[str, Any]],
    proof_mode: bool,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Return rule-snapped chapter stingers, full-screen cutaways, and synced SFX events."""
    by_id = {c["cut_id"]: c for c in planned_cuts}

    if short_key == "short_1":
        t_r1 = _snap_cut_start(by_id["short_1_c21"])  # ~52.48s ("أول حاجة: اكسر فخ الخطة المقدسة")
        t_r2 = _snap_cut_start(by_id["short_1_c36"])  # ~97.51s ("تاني حاجة: ارصد إشارات الزبون")
        t_r3 = _snap_cut_start(by_id["short_1_c46"])  # ~133.08s ("تالت حاجة وهي الأهم")

        stingers = [
            {
                "id": "stinger_rule1",
                "t_start": t_r1,
                "t_end": round(t_r1 + 2.50, 3),
                "num": "01",
                "kicker_en": "RULE 01",
                "kicker_ar": "القاعدة الأولى",
                "title": "اكسر فخ الخطة المقدسة",
                "accent": "#FACC15",
            },
            {
                "id": "stinger_rule2",
                "t_start": t_r2,
                "t_end": round(t_r2 + 2.50, 3),
                "num": "02",
                "kicker_en": "RULE 02",
                "kicker_ar": "القاعدة الثانية",
                "title": "ارصد إشارات الزبون",
                "accent": "#FACC15",
            },
            {
                "id": "stinger_rule3",
                "t_start": t_r3,
                "t_end": round(t_r3 + 2.20, 3),
                "num": "03",
                "kicker_en": "RULE 03",
                "kicker_ar": "القاعدة الثالثة",
                "title": "قاعدة 80 / 20 للتجارب",
                "accent": "#10B981",
            },
        ]

        cw_ring_start = round(t_r3 + 2.25, 3)  # ~135.33s cleanly after Rule 3 stinger exits
        cutaways = [
            {"id": "cw_cracked_plan", "kind": "cracked_slide", "t_start": 56.45, "t_end": 59.45},
            {"id": "cw_polish_numbers", "kind": "polish_numbers", "t_start": 63.80, "t_end": 67.10},
            {"id": "cw_cash_burn", "kind": "cash_burn", "t_start": 72.85, "t_end": 76.10},
            {"id": "cw_ring_8020", "kind": "ring_8020", "t_start": cw_ring_start, "t_end": round(cw_ring_start + 3.50, 3)},
            {"id": "cw_honda_1959", "kind": "honda_plate", "t_start": 164.15, "t_end": 168.45},
        ]

        if proof_mode:
            stingers = [s for s in stingers if s["id"] in ("stinger_rule1", "stinger_rule3")]
            cutaways = [c for c in cutaways if c["id"] in ("cw_cracked_plan", "cw_ring_8020")]

        sfx_events: List[Dict[str, Any]] = []
        for s in stingers:
            sfx_events.append({"t": s["t_start"], "kind": "whoosh"})
            sfx_events.append({"t": round(s["t_end"] - 0.30, 3), "kind": "pop"})
        for cw in cutaways:
            sfx_events.append({"t": cw["t_start"], "kind": "whoosh"})
            if cw["kind"] in ("cracked_slide", "polish_numbers"):
                sfx_events.append({"t": round(cw["t_start"] + 0.85, 3), "kind": "impact"})
            elif cw["kind"] == "ring_8020":
                sfx_events.append({"t": round(cw["t_start"] + 1.50, 3), "kind": "pop"})
                sfx_events.append({"t": cw["t_end"], "kind": "pop"})
        return stingers, cutaways, sfx_events

    # --- Short #2 (AMB_S2_01 Option B) ---
    t_s1 = _snap_cut_start(by_id["short_2_c07"])  # ~20.65s ("في ٢٠٢٢ كانت أوبن إيه آي خطتها الرسمية...")
    t_s2 = _snap_cut_start(by_id["short_2_c19"])  # ~70.02s ("وفي نفس اللحظة دي... كان جوجل")
    t_s3 = _snap_cut_start(by_id["short_2_c33"])  # ~105.25s ("إدارة OpenAI معندتش")

    stingers = [
        {
            "id": "stinger_s2_b2b",
            "t_start": t_s1,
            "t_end": round(t_s1 + 2.50, 3),
            "num": "01",
            "kicker_en": "NOV 2022",
            "kicker_ar": "خطة OpenAI الرسمية",
            "title": "شركة B2B APIs فقط",
            "accent": "#FACC15",
        },
        {
            "id": "stinger_s2_google",
            "t_start": t_s2,
            "t_end": round(t_s2 + 2.50, 3),
            "num": "02",
            "kicker_en": "GOOGLE PARALYSIS",
            "kicker_ar": "على الناحية التانية",
            "title": "خوف جوجل قفل على التكنولوجيا",
            "accent": "#DC2626",
        },
        {
            "id": "stinger_s2_pivot",
            "t_start": t_s3,
            "t_end": round(t_s3 + 2.50, 3),
            "num": "03",
            "kicker_en": "EMERGENT PIVOT",
            "kicker_ar": "نقطة التحول",
            "title": "قلبوا الترابيزة للسوق",
            "accent": "#10B981",
        },
    ]

    cutaways = [
        {"id": "cw_s2_zero_marketing", "kind": "s2_zero_marketing", "t_start": 16.05, "t_end": 19.35},
        {"id": "cw_s2_google_vault", "kind": "s2_google_vault", "t_start": 83.10, "t_end": 86.50},
        # Bridges short_2_c28 -> short_2_c29 (96.30s AMB_S2_01 Option B) over '5 DAYS: 1M -> 2 MONTHS: 100M'
        {"id": "cw_s2_stat_bridge", "kind": "s2_stat_bridge", "t_start": 93.20, "t_end": 98.20},
        {"id": "cw_s2_honda_1959", "kind": "honda_plate", "t_start": 140.55, "t_end": 143.95},
    ]

    sfx_events = []
    for s in stingers:
        sfx_events.append({"t": s["t_start"], "kind": "whoosh"})
        sfx_events.append({"t": round(s["t_end"] - 0.30, 3), "kind": "pop"})
    for cw in cutaways:
        sfx_events.append({"t": cw["t_start"], "kind": "whoosh"})
        if cw["kind"] == "s2_google_vault":
            sfx_events.append({"t": round(cw["t_start"] + 0.70, 3), "kind": "impact"})
        elif cw["kind"] == "s2_stat_bridge":
            sfx_events.append({"t": round(cw["t_start"] + 1.85, 3), "kind": "pop"})
            sfx_events.append({"t": round(cw["t_start"] + 3.10, 3), "kind": "pop"})
    return stingers, cutaways, sfx_events


# ---------------------------------------------------------------------------
# 2. Native 4K Camera A-Roll Rec.709 Grade + Vignette + Watermark + Streaming
# ---------------------------------------------------------------------------

def _build_rec709_documentary_lut(pose_luma: float) -> np.ndarray:
    luma_gain = max(0.94, min(1.06, 129.0 / max(80.0, pose_luma)))
    v = np.arange(256, dtype=np.float32)
    x = np.clip((v * luma_gain) / 255.0, 0.0, 1.0)
    k = 1.12
    s = 0.5 + 0.5 * np.tanh(k * (2.0 * x - 1.0)) / math.tanh(k)
    base = 6.0 + 244.0 * s
    base = np.where(base > 226.0, 226.0 + (base - 226.0) * 0.62, base)

    w_sh = np.clip((88.0 - v) / 88.0, 0.0, 1.0) ** 1.75
    w_sk = np.exp(-((v - 155.0) / 55.0) ** 2)

    b_ch = np.clip(base + w_sh * 0.6 - w_sk * 1.8, 0.0, 255.0).astype(np.uint8)
    g_ch = np.clip(base + w_sh * 1.8 + w_sk * 0.4, 0.0, 255.0).astype(np.uint8)
    r_ch = np.clip(base - w_sh * 2.4 + w_sk * 2.2, 0.0, 255.0).astype(np.uint8)

    lut = np.zeros((256, 1, 3), dtype=np.uint8)
    lut[:, 0, 0] = b_ch
    lut[:, 0, 1] = g_ch
    lut[:, 0, 2] = r_ch
    return lut


_VIGN_CACHE: Optional[Tuple[np.ndarray, np.ndarray, np.ndarray]] = None


def _get_vignette_weights() -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    global _VIGN_CACHE
    if _VIGN_CACHE is None:
        yy, xx = np.ogrid[:OUT_H, :OUT_W]
        ny = yy.astype(np.float32) / float(OUT_H)
        nx = xx.astype(np.float32) / float(OUT_W)
        rad = np.sqrt(((nx - 0.50) / 0.56) ** 2 + ((ny - 0.55) / 0.56) ** 2)
        radial_darken = np.clip((rad - 0.50) / 0.72, 0.0, 0.48)
        bottom_darken = np.clip((ny - 0.76) / 0.16, 0.0, 0.86)
        w2 = np.ascontiguousarray(np.clip(np.maximum(radial_darken, bottom_darken), 0.0, 0.86), dtype=np.float32)
        w1 = np.ascontiguousarray(1.0 - w2, dtype=np.float32)
        obs_plate = np.full((OUT_H, OUT_W, 3), (10, 16, 7), dtype=np.uint8)
        _VIGN_CACHE = (w1, w2, obs_plate)
    return _VIGN_CACHE


def _compute_crop_params(cut: Dict[str, Any]) -> Tuple[int, int, int, int]:
    scale = float(cut["scale_factor"])
    cw = int(round(SRC_W / scale)) & ~1
    ch = int(round(SRC_H / scale)) & ~1
    pose_cx = float((cut.get("pose_in") or {}).get("face_cx_pct", 47.0))
    cx_px = int(round(SRC_W * ((pose_cx * 0.55 + 48.0 * 0.45) / 100.0)))
    x0 = max(0, min(SRC_W - cw, cx_px - cw // 2)) & ~1
    y_shift = int(round((abs(float(cut.get("crop_focus_y_offset_pct", -3.5))) / 100.0) * SRC_H))
    y0 = max(0, min(SRC_H - ch, (SRC_H - ch) // 2 - y_shift)) & ~1
    return cw, ch, x0, y0


def _iter_aroll_graded_frames(
    ffmpeg_exe: str,
    video_src: Path,
    cut: Dict[str, Any],
    sub_f_start: int,
    sub_f_end: int,
):
    if sub_f_end <= sub_f_start:
        return
    cw, ch, x0, y0 = _compute_crop_params(cut)
    rel_start = sub_f_start - cut["tl_f_start"]
    n_want = sub_f_end - sub_f_start
    seek_t = cut["v_src_start"] + (rel_start / float(FPS))
    dur_probe = (n_want / float(FPS)) + 0.14

    cmd = [
        ffmpeg_exe, "-v", "error",
        "-ss", f"{seek_t:.4f}",
        "-t", f"{dur_probe:.4f}",
        "-i", str(video_src),
        "-vf", f"fps={FPS},crop={cw}:{ch}:{x0}:{y0},scale={OUT_W}:{OUT_H}:flags=bilinear",
        "-frames:v", str(n_want),
        "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1",
    ]
    dec_proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    assert dec_proc.stdout is not None
    fb = OUT_W * OUT_H * 3

    lut = _build_rec709_documentary_lut(float((cut.get("pose_in") or {}).get("mean_luma", 129.0)))
    v_w1, v_w2, obs_plate = _get_vignette_weights()
    total_cut_frames = max(1, cut["n_frames"] - 1)
    prev_img: Optional[np.ndarray] = None

    try:
        for k in range(n_want):
            raw = dec_proc.stdout.read(fb)
            if len(raw) == fb:
                src_img = np.frombuffer(raw, dtype=np.uint8).reshape(OUT_H, OUT_W, 3)
                prev_img = src_img
            elif prev_img is not None:
                src_img = prev_img
            else:
                raise RuntimeError(f"FFmpeg decoded 0 frames for {cut['cut_id']} at seek={seek_t:.3f}s")

            p = (rel_start + k) / float(total_cut_frames)
            e = 4 * p * p * p if p < 0.5 else 1.0 - ((-2 * p + 2) ** 3) / 2.0
            z = 1.0 + 0.030 * e
            if z > 1.0005:
                mat = np.array([[z, 0.0, 540.0 * (1.0 - z)], [0.0, z, 960.0 * (1.0 - z)]], dtype=np.float32)
                zoomed = cv2.warpAffine(src_img, mat, (OUT_W, OUT_H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            else:
                zoomed = src_img
            graded = cv2.LUT(zoomed, lut)
            yield sub_f_start + k, cv2.blendLinear(graded, obs_plate, v_w1, v_w2)
    finally:
        dec_proc.stdout.close()
        dec_proc.wait()


def _load_brand_watermark() -> Tuple[int, int, np.ndarray, np.ndarray, np.ndarray]:
    """Build top-left PNG logo mark over a feathered dark radial scrim (zero box edges)."""
    raw = cv2.imread(str(LOGO_DARK_PNG), cv2.IMREAD_UNCHANGED)
    if raw is None or raw.shape[2] < 4:
        raise FileNotFoundError(f"Logo PNG missing or lacks alpha: {LOGO_DARK_PNG}")
    ys, xs = np.where(raw[:, :, 3] > 8)
    cropped = raw[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]

    target_w = 248
    target_h = int(round(cropped.shape[0] * (target_w / cropped.shape[1])))
    resized = cv2.resize(cropped, (target_w, target_h), interpolation=cv2.INTER_AREA)

    pad_x, pad_y = 58, 48
    cw = target_w + pad_x * 2
    ch = target_h + pad_y * 2
    yy, xx = np.ogrid[:ch, :cw]
    cx, cy = cw * 0.5, ch * 0.5
    dist_ell = np.sqrt(((xx - cx) / (cw * 0.48)) ** 2 + ((yy - cy) / (ch * 0.48)) ** 2)
    scrim_raw = np.where(dist_ell < 1.0, (0.5 * (1.0 + np.cos(math.pi * dist_ell))) ** 1.35, 0.0).astype(np.float32)
    scrim_a = cv2.GaussianBlur(scrim_raw * 0.56, (31, 31), 9.0)

    logo_rgba = np.zeros((ch, cw, 4), dtype=np.float32)
    logo_rgba[pad_y : pad_y + target_h, pad_x : pad_x + target_w] = resized.astype(np.float32)
    logo_sh_a = np.clip(cv2.GaussianBlur(logo_rgba[:, :, 3] / 255.0, (17, 17), 4.0) * 0.55, 0.0, 1.0)
    fg_a = (logo_rgba[:, :, 3] / 255.0) * 0.78

    # Composite scrim + soft drop shadow + foreground logo over Porter-Duff alpha
    scrim_bgr = np.array([[[10.0, 13.0, 5.0]]], dtype=np.float32)
    mid_a = scrim_a + logo_sh_a * (1.0 - scrim_a)
    comp_bgr = scrim_bgr * scrim_a[:, :, None] + scrim_bgr * (logo_sh_a * (1.0 - scrim_a))[:, :, None]
    out_a = np.clip(fg_a + mid_a * (1.0 - fg_a), 0.0, 1.0)
    comp_bgr = logo_rgba[:, :, :3] * fg_a[:, :, None] + comp_bgr * (1.0 - fg_a)[:, :, None]
    straight_bgr = np.clip(comp_bgr / np.maximum(out_a[:, :, None], 1e-4), 0.0, 255.0).astype(np.uint8)

    w2 = np.ascontiguousarray(out_a, dtype=np.float32)
    w1 = np.ascontiguousarray(1.0 - w2, dtype=np.float32)
    # Anchor ROI at top-left (18, 28) -> visual artwork cleanly spans (~76, ~76) with silky scrim
    return 18, 28, straight_bgr, w1, w2


# ---------------------------------------------------------------------------
# 3. Caption Chunking + Word-Level Timing + Keyword Color Classifier
# ---------------------------------------------------------------------------

def _classify_word_style(tok: str) -> str:
    clean = re.sub(r"[\u060C\u061B\u061F.,!?:;\"'«»()\[\]\-]", "", tok)
    if any(k in clean for k in CRIMSON_WORDS):
        return "crimson"
    if clean in GOLD_WORDS or any(clean.startswith(g) for g in ("80", "20", "100M", "1M", "١٩٥٩", "$0")):
        return "gold"
    return "neutral"


_PUNCT_EDGE_RE = re.compile(
    r"^([\u060C\u061B\u061F.,!?:;\"'«»()\[\]\-]*)(.+?)([\u060C\u061B\u061F.,!?:;\"'«»()\[\]\-]*)$"
)


def _tokenize_preserving_english(text: str) -> List[Tuple[str, bool]]:
    s = re.sub(r"\s+", " ", text.strip())
    placeholders: Dict[str, str] = {}
    for idx, phr in sorted(enumerate(ENGLISH_KEEP_PHRASES), key=lambda x: -len(x[1])):
        if phr in s:
            key = f"__ENKEEP_{idx}__"
            placeholders[key] = phr
            s = s.replace(phr, key)

    out: List[Tuple[str, bool]] = []
    for raw_tok in s.split(" "):
        if not raw_tok:
            continue
        if "__ENKEEP_" in raw_tok:
            resolved = re.sub(r"__ENKEEP_(\d+)__", lambda m: placeholders[m.group(0)], raw_tok)
            assert "__ENKEEP_" not in resolved, f"Leaked ENKEEP placeholder in caption token: {resolved!r}"
            out.append((resolved, True))
        else:
            assert "__ENKEEP_" not in raw_tok, f"Leaked ENKEEP placeholder in caption token: {raw_tok!r}"
            is_en = bool(re.search(r"[A-Za-z0-9]", raw_tok) and not re.search(r"[\u0600-\u06FF]", raw_tok))
            out.append((raw_tok, is_en))
    return out


def _format_word_html(text: str, is_en: bool) -> str:
    if not is_en:
        return html.escape(text)
    m = _PUNCT_EDGE_RE.match(text)
    if not m:
        return f'<span class="en-keep" dir="ltr">{html.escape(text)}</span>'
    lead, core, trail = m.groups()
    return f'{html.escape(lead)}<span class="en-keep" dir="ltr">{html.escape(core)}</span>{html.escape(trail)}'


def _build_caption_chunks(planned_cuts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    chunks: List[Dict[str, Any]] = []
    for cut in planned_cuts:
        raw_text = CAPTION_TEXT_OVERRIDES.get(cut["cut_id"], cut["verbatim_text"])
        toks = _tokenize_preserving_english(raw_text)
        if not toks:
            continue
        groups: List[List[Tuple[str, bool]]] = []
        i = 0
        n = len(toks)
        while i < n:
            rem = n - i
            if rem <= 4:
                take = rem
            elif rem in (5, 6):
                take = 3
            else:
                take = 4
            if take == 4 and i + 3 < n:
                last_clean = re.sub(r"[،.؟!:]", "", toks[i + 3][0])
                if last_clean in ("أو", "مع", "في", "من", "على", "إن", "الـ"):
                    take = 3
            groups.append(toks[i : i + take])
            i += take

        weights = [sum(max(2, len(t[0])) for t in g) for g in groups]
        tot_w = max(1, sum(weights))
        t_cur = cut["tl_v_start"]
        dur_cut = cut["n_frames"] / float(FPS)

        for gi, g in enumerate(groups):
            g_dur = dur_cut * (weights[gi] / tot_w)
            g_end = (cut["tl_v_start"] + dur_cut) if gi == len(groups) - 1 else (t_cur + g_dur)
            w_weights = [max(2, len(t[0])) for t in g]
            tot_ww = max(1, sum(w_weights))

            word_specs = []
            wt = t_cur
            explicit_styles = [_classify_word_style(t[0]) for t in g]
            is_kws = [s != "neutral" for s in explicit_styles]
            active_styles = []
            for k, (tok_str, is_en) in enumerate(g):
                if explicit_styles[k] != "neutral":
                    active_styles.append(explicit_styles[k])
                else:
                    clean_tok = re.sub(r"[\u060C\u061B\u061F.,!?:;\"'«»()\[\]\-]", "", tok_str)
                    active_styles.append("gold" if (is_en or (clean_tok and clean_tok not in STOP_WORDS)) else "neutral")

            if all(s == "neutral" for s in active_styles):
                best_idx = max(range(len(g)), key=lambda k: len(g[k][0]))
                active_styles[best_idx] = "gold"

            for wi, (tok, is_en) in enumerate(g):
                wdur = (g_end - t_cur) * (w_weights[wi] / tot_ww)
                wend = g_end if wi == len(g) - 1 else (wt + wdur)
                word_specs.append({
                    "text": tok,
                    "is_en": is_en,
                    "style": active_styles[wi],
                    "is_kw": is_kws[wi],
                    "t0": wt,
                    "t1": wend,
                })
                wt = wend

            chunks.append({
                "chunk_id": f"{cut['cut_id']}_k{gi}",
                "t_start": t_cur,
                "t_end": g_end,
                "words": word_specs,
            })
            t_cur = g_end
    return chunks


# ---------------------------------------------------------------------------
# 4. 30fps Chromium HTML/SVG/JS Templates (Clean HarfBuzz Arabic Shaping)
# ---------------------------------------------------------------------------

def _common_head_css(font_css: str, w: int, h: int, transparent: bool = True) -> str:
    bg = "transparent" if transparent else "#050D0A"
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8" />
<style>
{font_css}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: {w}px; height: {h}px; background: {bg};
  overflow: hidden; font-family: 'HawadeetCairo', sans-serif;
  -webkit-font-smoothing: antialiased;
}}
.ar {{
  direction: rtl;
  unicode-bidi: isolate;
  letter-spacing: 0 !important;
  word-spacing: normal;
  font-feature-settings: "liga" 1, "calt" 1, "kern" 1;
  text-rendering: optimizeLegibility;
}}
.en-track {{
  display: inline-block;
  direction: ltr;
  unicode-bidi: isolate;
  letter-spacing: 0.10em;
  white-space: nowrap;
}}
</style>
<script>
function clamp01(v) {{ return v < 0 ? 0 : (v > 1 ? 1 : v); }}
function easeOutCubic(t) {{ t = clamp01(t); return 1 - Math.pow(1 - t, 3); }}
function easeInOutCubic(t) {{ t = clamp01(t); return t < 0.5 ? 4*t*t*t : 1 - Math.pow(-2*t+2, 3)/2; }}
function easeOutBack(t) {{
  t = clamp01(t);
  const c1 = 1.70158, c3 = c1 + 1;
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
}}
</script>
"""


def _build_caption_html(font_css: str) -> str:
    return _common_head_css(font_css, 1080, 320, transparent=True) + """
<style>
#stage {
  width: 1080px; height: 320px;
  display: flex; align-items: center; justify-content: center;
  padding: 0 72px;
}
#line {
  text-align: center;
  font-size: 62px;
  font-weight: 900;
  line-height: 1.32;
  color: #FFFFFF;
  direction: rtl;
  letter-spacing: 0 !important;
  font-feature-settings: "liga" 1, "calt" 1, "kern" 1;
  text-rendering: optimizeLegibility;
  will-change: transform, opacity;
  text-shadow:
    0 5px 16px rgba(5, 13, 10, 0.98),
    0 2px 5px rgba(0, 0, 0, 1.0),
    0 0 28px rgba(5, 13, 10, 0.85);
  -webkit-text-stroke: 1.6px rgba(5, 13, 10, 0.58);
}
.w {
  display: inline-block;
  margin: 0 7px;
  transform-origin: center center;
  letter-spacing: 0 !important;
}
.en-keep {
  display: inline-block;
  white-space: nowrap;
  unicode-bidi: isolate;
  direction: ltr;
  font-weight: 900;
  letter-spacing: 0.01em;
}
</style>
</head>
<body>
<div id="stage"><div id="line" class="ar"></div></div>
<script>
window.__setWords = function(wordsJson) {
  const words = JSON.parse(wordsJson);
  const box = document.getElementById('line');
  box.innerHTML = words.map((w, idx) => {
    return `<span class="w" id="w_${idx}">${w.html}</span>`;
  }).join(' ');
  window.__nWords = words.length;
};
window.__seek = function(entP, activeIdx, activePopP, styles, isKws) {
  const line = document.getElementById('line');
  const sEnt = 0.88 + 0.12 * easeOutBack(entP);
  const tyEnt = 22 * (1 - easeOutCubic(entP));
  const opEnt = clamp01(entP * 3.5);
  line.style.transform = `translateY(${tyEnt.toFixed(2)}px) scale(${sEnt.toFixed(4)})`;
  line.style.opacity = opEnt.toFixed(3);

  for (let i = 0; i < (window.__nWords || 0); i++) {
    const el = document.getElementById(`w_${i}`);
    if (!el) continue;
    const isAct = (i === activeIdx);
    const st = styles[i];
    const kw = isKws[i];
    if (isAct && st !== 'neutral') {
      const pop = easeOutBack(activePopP);
      const ws = 1.0 + 0.11 * pop;
      const wy = -4 * pop;
      el.style.transform = `translateY(${wy.toFixed(2)}px) scale(${ws.toFixed(4)})`;
      if (st === 'crimson') {
        el.style.color = '#FF3B3B';
        el.style.textShadow = '0 5px 16px rgba(5,13,10,0.98), 0 0 26px rgba(220,38,38,0.72)';
      } else {
        el.style.color = '#FACC15';
        el.style.textShadow = '0 5px 16px rgba(5,13,10,0.98), 0 0 26px rgba(250,204,21,0.65)';
      }
    } else if (i < activeIdx && kw && st !== 'neutral') {
      el.style.transform = 'translateY(0px) scale(1)';
      el.style.color = (st === 'crimson') ? '#FCA5A5' : '#FDE047';
      el.style.textShadow = '';
    } else {
      el.style.transform = 'translateY(0px) scale(1)';
      el.style.color = '#FFFFFF';
      el.style.textShadow = '';
    }
  }
};
</script>
</body></html>"""


def _build_stinger_html(font_css: str) -> str:
    return _common_head_css(font_css, 1080, 400, transparent=True) + """
<style>
#wrap {
  width: 1080px; height: 400px;
  display: flex; align-items: center; justify-content: center;
  padding: 20px 64px;
}
#card {
  position: relative;
  width: 920px;
  background: linear-gradient(135deg, rgba(8,28,21,0.93), rgba(5,13,10,0.95));
  border: 1.5px solid rgba(250,204,21,0.45);
  border-radius: 22px;
  padding: 24px 34px;
  box-shadow: 0 20px 50px rgba(0,0,0,0.68), inset 0 1px 0 rgba(250,204,21,0.22);
  display: flex; align-items: center; justify-content: space-between; gap: 26px;
  overflow: hidden;
  opacity: 0;
}
#rail {
  position: absolute; top: 0; right: 0; bottom: 0; width: 8px;
  background: #FACC15; transform-origin: top center;
}
#shimmer {
  position: absolute; top: -40%; bottom: -40%; width: 160px;
  background: linear-gradient(90deg, transparent, rgba(250,204,21,0.16), transparent);
  transform: skewX(-22deg);
}
#badge {
  min-width: 96px; height: 96px; border-radius: 18px;
  background: rgba(250,204,21,0.14);
  border: 2px solid #FACC15;
  display: flex; align-items: center; justify-content: center;
  font-size: 46px; font-weight: 900; color: #FACC15; direction: ltr;
}
#txt { flex: 1; text-align: right; }
#kicker {
  font-size: 22px; font-weight: 900;
  color: #FACC15; text-align: right; margin-bottom: 6px;
}
#title {
  font-size: 44px; font-weight: 900; color: #FFFFFF; line-height: 1.22;
}
</style>
</head>
<body>
<div id="wrap">
  <div id="card">
    <div id="shimmer"></div>
    <div id="rail"></div>
    <div id="txt">
      <div id="kicker"></div>
      <div id="title" class="ar"></div>
    </div>
    <div id="badge">01</div>
  </div>
</div>
<script>
window.__setStinger = function(specJson) {
  const s = JSON.parse(specJson);
  document.getElementById('kicker').innerHTML =
    `<span class="ar" dir="rtl">${s.kicker_ar}</span><span style="opacity:0.45;margin:0 12px;">•</span><span class="en-track" dir="ltr">${s.kicker_en}</span>`;
  document.getElementById('title').textContent = s.title;
  document.getElementById('badge').textContent = s.num;
  document.getElementById('rail').style.background = s.accent;
  document.getElementById('badge').style.borderColor = s.accent;
  document.getElementById('badge').style.color = s.accent;
  document.getElementById('kicker').style.color = s.accent;
};
window.__seek = function(t, dur) {
  const card = document.getElementById('card');
  const rail = document.getElementById('rail');
  const shim = document.getElementById('shimmer');
  const tIn = Math.min(0.42, dur * 0.28);
  const tOut = Math.min(0.42, dur * 0.28);
  let op = 1, ty = 0, sc = 1, railScale = 1;
  if (t < tIn) {
    const p = easeOutBack(t / tIn);
    op = clamp01((t / tIn) * 1.5);
    ty = -38 * (1 - p);
    sc = 0.92 + 0.08 * p;
    railScale = clamp01(t / (tIn * 0.9));
  } else if (t > dur - tOut) {
    const q = easeInOutCubic((t - (dur - tOut)) / tOut);
    op = 1 - q;
    ty = -44 * q;
    sc = 1 - 0.06 * q;
    railScale = 1 - q;
  }
  const shP = clamp01((t - 0.25) / Math.max(0.5, dur - 0.5));
  shim.style.left = `${-240 + shP * 1350}px`;
  card.style.opacity = op.toFixed(3);
  card.style.transform = `translateY(${ty.toFixed(2)}px) scale(${sc.toFixed(4)})`;
  rail.style.transform = `scaleY(${railScale.toFixed(3)})`;
};
</script>
</body></html>"""


def _build_cutaway_cracked_slide_html(font_css: str) -> str:
    return _common_head_css(font_css, 1080, 1920, transparent=False) + """
<style>
#bg {
  position: relative; width: 1080px; height: 1920px; overflow: hidden;
  background: radial-gradient(circle at 50% 42%, #0D2E22 0%, #050D0A 68%, #020504 100%);
}
.grid {
  position: absolute; inset: 0;
  background-image:
    linear-gradient(rgba(250,204,21,0.045) 1px, transparent 1px),
    linear-gradient(90deg, rgba(250,204,21,0.045) 1px, transparent 1px);
  background-size: 72px 72px;
}
#camera {
  position: absolute; inset: 0;
  display: flex; flex-direction: column; align-items: center;
  padding-top: 235px;
}
.meta-tag { font-size: 22px; font-weight: 900; color: #FACC15; margin-bottom: 18px; }
.headline { font-size: 64px; font-weight: 900; color: #FFFFFF; text-align: center; margin-bottom: 42px; text-shadow: 0 8px 28px rgba(0,0,0,0.85); }
#slide-wrap { position: relative; width: 920px; height: 740px; }
.half {
  position: absolute; inset: 0;
  background: linear-gradient(160deg, #0D241C 0%, #07130F 100%);
  border: 2px solid rgba(250,204,21,0.38); border-radius: 28px;
  box-shadow: 0 32px 80px rgba(0,0,0,0.78); padding: 36px 42px;
}
#half-l { clip-path: polygon(0 0, 56% 0, 48% 35%, 54% 62%, 44% 100%, 0 100%); }
#half-r { clip-path: polygon(56% 0, 100% 0, 100% 100%, 44% 100%, 54% 62%, 48% 35%); }
.slide-head { display: flex; justify-content: space-between; align-items: center; border-bottom: 1.5px solid rgba(255,255,255,0.10); padding-bottom: 20px; margin-bottom: 24px; }
.slide-title { font-size: 32px; font-weight: 900; color: #FACC15; direction: ltr; }
.status-pill { padding: 8px 20px; border-radius: 999px; font-size: 22px; font-weight: 900; direction: ltr; background: rgba(16,185,129,0.18); border: 1.5px solid #10B981; color: #6EE7B7; }
.status-pill.crash { background: rgba(220,38,38,0.24); border-color: #DC2626; color: #FCA5A5; }
.quarters { display: flex; justify-content: space-between; margin-top: 12px; direction: ltr; font-size: 22px; font-weight: 700; color: rgba(255,255,255,0.5); }
#crack-svg { position: absolute; inset: 0; pointer-events: none; z-index: 8; }
#impact-badge {
  position: absolute; bottom: -28px; left: 50%; transform: translateX(-50%) scale(0.8);
  background: #DC2626; color: #FFFFFF; padding: 14px 36px; border-radius: 16px;
  font-size: 34px; font-weight: 900; box-shadow: 0 18px 42px rgba(220,38,38,0.55);
  z-index: 12; opacity: 0; white-space: nowrap;
}
</style>
</head>
<body>
<div id="bg"><div class="grid"></div><div id="camera">
  <div class="meta-tag" id="mtag"><span class="en-track" dir="ltr">ANNUAL MASTERPLAN • Q1–Q4</span></div>
  <div class="headline ar" id="hdline">الخطة المثالية على الورق</div>
  <div id="slide-wrap">
    <div class="half" id="half-l"></div><div class="half" id="half-r"></div>
    <svg id="crack-svg" width="920" height="740" viewBox="0 0 920 740">
      <path id="crack-glow" d="M 515 6 L 472 175 L 510 245 L 446 390 L 496 475 L 420 620 L 404 734" fill="none" stroke="rgba(220,38,38,0.48)" stroke-width="18" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="920" stroke-dashoffset="920"/>
      <path id="crack-core" d="M 515 6 L 472 175 L 510 245 L 446 390 L 496 475 L 420 620 L 404 734" fill="none" stroke="#FF4444" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="920" stroke-dashoffset="920"/>
      <path id="crack-br1" d="M 472 175 L 355 215 L 290 250" fill="none" stroke="#FF4444" stroke-width="3.5" stroke-dasharray="220" stroke-dashoffset="220"/>
      <path id="crack-br2" d="M 446 390 L 580 352 L 665 385" fill="none" stroke="#FF4444" stroke-width="3.5" stroke-dasharray="250" stroke-dashoffset="250"/>
    </svg>
    <div id="impact-badge"><span class="ar" dir="rtl">اصطدام بالواقع</span><span style="opacity:0.55;margin:0 14px;">•</span><span class="en-track" dir="ltr">REALITY CRASH</span></div>
  </div>
</div></div>
<script>
const innerTemplate = (crashed, goldLen, redLen) => `
  <div class="slide-head"><div class="slide-title">ANNUAL STRATEGY DECK</div><div class="status-pill ${crashed ? 'crash' : ''}">${crashed ? 'PLAN BROKEN' : 'ON TRACK'}</div></div>
  <svg width="836" height="440" viewBox="0 0 836 440">
    <line x1="20" y1="380" x2="816" y2="380" stroke="rgba(255,255,255,0.16)" stroke-width="2"/>
    <line x1="20" y1="260" x2="816" y2="260" stroke="rgba(255,255,255,0.08)" stroke-width="1.5" stroke-dasharray="6 8"/>
    <line x1="20" y1="140" x2="816" y2="140" stroke="rgba(255,255,255,0.08)" stroke-width="1.5" stroke-dasharray="6 8"/>
    <path d="M 40 350 C 210 310, 390 205, 800 58" fill="none" stroke="#FACC15" stroke-width="8" stroke-linecap="round" stroke-dasharray="880" stroke-dashoffset="${880 * (1 - goldLen)}"/>
    <path d="M 380 220 C 460 225, 535 305, 795 395" fill="none" stroke="#DC2626" stroke-width="9" stroke-linecap="round" stroke-dasharray="560" stroke-dashoffset="${560 * (1 - redLen)}"/>
    ${goldLen > 0.9 ? '<circle cx="800" cy="58" r="10" fill="#FACC15"/>' : ''}
    ${redLen > 0.85 ? '<circle cx="795" cy="395" r="12" fill="#DC2626"/>' : ''}
  </svg>
  <div class="quarters"><span>Q1 PLAN</span><span>Q2 TARGET</span><span>Q3 REALITY</span><span>Q4 DROP</span></div>
`;
window.__seek = function(t, dur) {
  const cam = document.getElementById('camera'), hl = document.getElementById('half-l'), hr = document.getElementById('half-r');
  const mtag = document.getElementById('mtag'), hdl = document.getElementById('hdline'), ib = document.getElementById('impact-badge');
  const zoom = 1.0 + 0.045 * easeInOutCubic(t / dur), tImpact = 0.80;
  let sx = 0, sy = 0;
  if (t >= tImpact && t < tImpact + 0.38) {
    const dt = t - tImpact, damp = Math.exp(-dt * 7.5);
    sx = Math.sin(dt * 58) * damp * 13; sy = Math.cos(dt * 44) * damp * 9;
  }
  cam.style.transform = `translate(${sx.toFixed(1)}px, ${sy.toFixed(1)}px) scale(${zoom.toFixed(4)})`;
  const goldLen = easeOutCubic(clamp01(t / 0.72)), crashed = t >= tImpact;
  const redLen = crashed ? easeOutCubic(clamp01((t - tImpact) / 0.55)) : 0;
  const htmlStr = innerTemplate(crashed, goldLen, redLen);
  hl.innerHTML = htmlStr; hr.innerHTML = htmlStr;
  const splitP = crashed ? easeOutBack(clamp01((t - tImpact) / 0.34)) : 0;
  hl.style.transform = `translate(${(-10 * splitP).toFixed(2)}px, ${(6 * splitP).toFixed(2)}px) rotate(${(-2.0 * splitP).toFixed(2)}deg)`;
  hr.style.transform = `translate(${(10 * splitP).toFixed(2)}px, ${(-4 * splitP).toFixed(2)}px) rotate(${(2.0 * splitP).toFixed(2)}deg)`;
  const crackP = crashed ? easeOutCubic(clamp01((t - tImpact) / 0.30)) : 0;
  const brP = crashed ? easeOutCubic(clamp01((t - (tImpact + 0.10)) / 0.28)) : 0;
  document.getElementById('crack-glow').setAttribute('stroke-dashoffset', (920 * (1 - crackP)).toFixed(1));
  document.getElementById('crack-core').setAttribute('stroke-dashoffset', (920 * (1 - crackP)).toFixed(1));
  document.getElementById('crack-br1').setAttribute('stroke-dashoffset', (220 * (1 - brP)).toFixed(1));
  document.getElementById('crack-br2').setAttribute('stroke-dashoffset', (250 * (1 - brP)).toFixed(1));
  if (crashed) {
    mtag.innerHTML = '<span class="ar" dir="rtl">اصطدام بالواقع</span><span style="opacity:0.55;margin:0 10px;">•</span><span class="en-track" dir="ltr">MARKET COLLISION</span>';
    mtag.style.color = '#F87171'; hdl.textContent = 'الخطة بتلبس في الحيطة!';
    const bp = easeOutBack(clamp01((t - (tImpact + 0.08)) / 0.30));
    ib.style.opacity = clamp01(bp * 1.4).toFixed(3);
    ib.style.transform = `translateX(-50%) scale(${(0.75 + 0.25 * bp).toFixed(3)})`;
  } else {
    mtag.innerHTML = '<span class="en-track" dir="ltr">ANNUAL MASTERPLAN • Q1–Q4</span>';
    mtag.style.color = '#FACC15'; hdl.textContent = 'الخطة شكلها حلو في البرزنتيشن'; ib.style.opacity = '0';
  }
};
</script>
</body></html>"""


def _build_cutaway_ring8020_html(font_css: str) -> str:
    """1080x1920 full-screen animated SVG 80/20 ring chart with 100% connected HarfBuzz Arabic."""
    return _common_head_css(font_css, 1080, 1920, transparent=False) + """
<style>
#bg {
  position: relative; width: 1080px; height: 1920px; overflow: hidden;
  background: radial-gradient(circle at 50% 42%, #0C2D21 0%, #050D0A 72%, #020504 100%);
}
.grid {
  position: absolute; inset: 0;
  background-image:
    linear-gradient(rgba(16,185,129,0.05) 1px, transparent 1px),
    linear-gradient(90deg, rgba(16,185,129,0.05) 1px, transparent 1px);
  background-size: 68px 68px;
}
#camera {
  position: absolute; inset: 0;
  display: flex; flex-direction: column; align-items: center;
  padding-top: 205px;
}
.kicker { font-size: 22px; font-weight: 900; color: #10B981; margin-bottom: 14px; }
.hdline { font-size: 66px; font-weight: 900; color: #FFFFFF; margin-bottom: 34px; text-shadow: 0 8px 28px rgba(0,0,0,0.85); }
.ring-box { position: relative; width: 640px; height: 640px; display: flex; align-items: center; justify-content: center; }
#center-stats { position: absolute; text-align: center; }
.pct-big { font-size: 110px; font-weight: 900; line-height: 1.0; color: #FACC15; direction: ltr; }
.pct-lbl { font-size: 30px; font-weight: 900; color: #E2E8F0; margin-top: 8px; }
.cards-row { width: 920px; display: grid; grid-template-columns: 1fr 1fr; gap: 22px; margin-top: 38px; }
.alloc-card {
  background: rgba(5,13,10,0.88); border-radius: 22px; padding: 26px 26px;
  border: 2px solid rgba(250,204,21,0.45);
  box-shadow: 0 20px 44px rgba(0,0,0,0.65); text-align: center;
}
.alloc-card.lab { border-color: rgba(16,185,129,0.85); background: rgba(8,28,21,0.92); }
.ac-num { font-size: 58px; font-weight: 900; direction: ltr; line-height: 1.05; }
.ac-name { font-size: 34px; font-weight: 900; color: #FFFFFF; margin-top: 8px; }
.ac-sub { font-size: 26px; font-weight: 700; color: #E2E8F0; margin-top: 8px; }
</style>
</head>
<body>
<div id="bg"><div class="grid"></div><div id="camera">
  <div class="kicker"><span class="en-track" dir="ltr">CAPITAL ALLOCATION MODEL • RULE 03</span></div>
  <div class="hdline ar">توزيع البادجت 80 / 20</div>
  <div class="ring-box">
    <svg width="640" height="640" viewBox="0 0 640 640" style="overflow:visible;">
      <circle cx="320" cy="320" r="235" fill="none" stroke="rgba(255,255,255,0.08)" stroke-width="52"/>
      <circle id="arc80" cx="320" cy="320" r="235" fill="none" stroke="#FACC15" stroke-width="52"
        stroke-linecap="butt" transform="rotate(-90 320 320)"
        stroke-dasharray="1181.24 1476.55" stroke-dashoffset="1181.24"/>
      <g id="wedge20-g">
        <circle id="arc20" cx="320" cy="320" r="235" fill="none" stroke="#10B981" stroke-width="58"
          stroke-linecap="butt" transform="rotate(198 320 320)"
          stroke-dasharray="295.31 1476.55" stroke-dashoffset="295.31"
          style="filter: drop-shadow(0 0 18px rgba(16,185,129,0.7));"/>
      </g>
    </svg>
    <div id="center-stats">
      <div class="pct-big" id="big-pct">0%</div>
      <div class="pct-lbl ar" id="big-lbl">الخطة الأساسية</div>
    </div>
  </div>
  <div class="cards-row">
    <div class="alloc-card" id="card80">
      <div class="ac-num" id="n80" style="color:#FACC15;">0%</div>
      <div class="ac-name ar">الخطة الأساسية</div>
      <div class="ac-sub"><span class="en-track" dir="ltr">CORE EXECUTION</span></div>
    </div>
    <div class="alloc-card lab" id="card20">
      <div class="ac-num" id="n20" style="color:#10B981;">0%</div>
      <div class="ac-name ar">تجارب السوق</div>
      <div class="ac-sub ar">اختبار السيناريو بأقل تكلفة</div>
    </div>
  </div>
</div></div>
<script>
window.__seek = function(t, dur) {
  const cam = document.getElementById('camera');
  const z = 1.0 + 0.036 * easeInOutCubic(t / dur);
  cam.style.transform = `scale(${z.toFixed(4)})`;
  const p80 = easeOutCubic(clamp01((t - 0.10) / 1.35));
  document.getElementById('arc80').setAttribute('stroke-dashoffset', (1181.24 * (1 - p80)).toFixed(2));
  const v80 = Math.round(80 * p80);
  document.getElementById('n80').textContent = `${v80}%`;
  const p20 = easeOutCubic(clamp01((t - 1.45) / 0.72));
  const pop20 = easeOutBack(clamp01((t - 1.75) / 0.55));
  document.getElementById('arc20').setAttribute('stroke-dashoffset', (295.31 * (1 - p20)).toFixed(2));
  document.getElementById('wedge20-g').setAttribute('transform', `translate(${(-18 * pop20).toFixed(2)}, ${(-22 * pop20).toFixed(2)})`);
  const v20 = Math.round(20 * p20);
  document.getElementById('n20').textContent = `${v20}%`;
  const bp = document.getElementById('big-pct'), bl = document.getElementById('big-lbl');
  if (t >= 1.50) { bp.textContent = `${v20}%`; bp.style.color = '#10B981'; bl.textContent = 'أفكار وتجارب جديدة'; }
  else { bp.textContent = `${v80}%`; bp.style.color = '#FACC15'; bl.textContent = 'الخطة الأساسية'; }
  const c80Op = clamp01((t - 0.08) / 0.30), c20Op = clamp01((t - 1.42) / 0.35);
  document.getElementById('card80').style.opacity = c80Op.toFixed(3);
  document.getElementById('card20').style.opacity = (0.28 + 0.72 * c20Op).toFixed(3);
  document.getElementById('card20').style.transform = `scale(${(0.95 + 0.05 * c20Op).toFixed(4)})`;
};
</script>
</body></html>"""


def _build_cutaway_polish_numbers_html(font_css: str) -> str:
    """Short #1 Cutaway: Fake green PowerPoint bars peel away revealing real crimson deficit."""
    return _common_head_css(font_css, 1080, 1920, transparent=False) + """
<style>
#bg { position: relative; width: 1080px; height: 1920px; background: radial-gradient(circle at 50% 42%, #0D291F 0%, #050D0A 72%); padding-top: 230px; display: flex; flex-direction: column; align-items: center; }
.kicker { font-size: 22px; font-weight: 900; color: #FACC15; margin-bottom: 16px; }
.hdline { font-size: 62px; font-weight: 900; color: #FFFFFF; margin-bottom: 44px; text-align: center; }
.deck { position: relative; width: 900px; height: 680px; background: linear-gradient(160deg, #0D221A, #06100C); border: 2px solid rgba(250,204,21,0.35); border-radius: 26px; padding: 38px 44px; display: flex; flex-direction: column; justify-content: space-between; overflow: hidden; }
.bars { height: 440px; display: flex; align-items: flex-end; justify-content: space-around; padding-bottom: 16px; border-bottom: 2px solid rgba(255,255,255,0.16); }
.bar-col { width: 130px; display: flex; flex-direction: column; align-items: center; height: 100%; justify-content: flex-end; position: relative; }
.bar-fake { width: 100%; background: linear-gradient(180deg, #10B981, #065F46); border-radius: 14px 14px 4px 4px; position: relative; }
.bar-real { position: absolute; bottom: 0; width: 100%; background: linear-gradient(180deg, #EF4444, #7F1D1D); border-radius: 14px 14px 4px 4px; opacity: 0; }
.q-lbl { font-size: 24px; font-weight: 900; color: #CBD5E1; margin-top: 12px; direction: ltr; }
#stamp { position: absolute; top: 44px; left: 50%; transform: translateX(-50%) rotate(-5deg) scale(1.6); padding: 12px 34px; border: 4px solid #DC2626; background: rgba(127,29,29,0.88); border-radius: 16px; color: #FFFFFF; font-size: 38px; font-weight: 900; opacity: 0; white-space: nowrap; }
</style>
</head>
<body>
<div id="bg">
  <div class="kicker"><span class="ar" dir="rtl">تجميل الأرقام</span><span style="opacity:0.5;margin:0 12px;">•</span><span class="en-track" dir="ltr">WEEKLY KPI REPORT</span></div>
  <div class="hdline ar" id="hdl">أرقام شكلها مظبوط في الباوربوينت</div>
  <div class="deck">
    <div id="stamp" class="ar">أرقام متجملة • الواقع بينزف</div>
    <div class="bars">
      <div class="bar-col"><div class="bar-fake" id="bf0" style="height:55%;"></div><div class="bar-real" id="br0" style="height:26%;"></div><div class="q-lbl">W1</div></div>
      <div class="bar-col"><div class="bar-fake" id="bf1" style="height:68%;"></div><div class="bar-real" id="br1" style="height:20%;"></div><div class="q-lbl">W2</div></div>
      <div class="bar-col"><div class="bar-fake" id="bf2" style="height:82%;"></div><div class="bar-real" id="br2" style="height:14%;"></div><div class="q-lbl">W3</div></div>
      <div class="bar-col"><div class="bar-fake" id="bf3" style="height:94%;"></div><div class="bar-real" id="br3" style="height:9%;"></div><div class="q-lbl">W4</div></div>
    </div>
  </div>
</div>
<script>
window.__seek = function(t, dur) {
  const revP = clamp01((t - 0.85) / 0.55);
  const st = document.getElementById('stamp'), hdl = document.getElementById('hdl');
  for (let i = 0; i < 4; i++) {
    const f = document.getElementById(`bf${i}`), r = document.getElementById(`br${i}`);
    f.style.opacity = (1 - 0.82 * easeOutCubic(revP)).toFixed(3);
    r.style.opacity = easeOutCubic(revP).toFixed(3);
  }
  const sp = easeOutBack(clamp01((t - 0.85) / 0.28));
  st.style.opacity = revP > 0 ? clamp01(sp * 1.4).toFixed(3) : '0';
  st.style.transform = `translateX(-50%) rotate(-5deg) scale(${(1.5 - 0.5 * sp).toFixed(3)})`;
  if (revP > 0.2) hdl.textContent = 'الحقيقة مستخبية ورا الشرائح';
  else hdl.textContent = 'أرقام شكلها مظبوط في الباوربوينت';
};
</script>
</body></html>"""


def _build_cutaway_cash_burn_html(font_css: str) -> str:
    return _common_head_css(font_css, 1080, 1920, transparent=False) + """
<style>
#bg {
  width: 1080px; height: 1920px; background: radial-gradient(circle at 50% 44%, #240D10 0%, #050D0A 72%);
  display: flex; flex-direction: column; align-items: center; padding-top: 240px;
}
.kicker { font-size: 22px; font-weight: 900; color: #F87171; margin-bottom: 14px; }
.hdline { font-size: 66px; font-weight: 900; color: #FFFFFF; margin-bottom: 60px; }
.burn-num { font-size: 96px; font-weight: 900; color: #DC2626; direction: ltr; margin-top: 24px; }
.burn-sub { font-size: 34px; font-weight: 900; color: #FACC15; margin-top: 12px; }
</style>
</head>
<body>
<div id="bg">
  <div class="kicker"><span class="en-track" dir="ltr">TREASURY TELEMETRY • CASH BURN</span></div>
  <div class="hdline ar">العداد بيعد والكاش بيتحرق</div>
  <svg width="760" height="440" viewBox="0 0 760 440">
    <path d="M 80 370 A 300 300 0 0 1 680 370" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="44" stroke-linecap="round"/>
    <path id="gauge-arc" d="M 80 370 A 300 300 0 0 1 680 370" fill="none" stroke="#DC2626" stroke-width="44" stroke-linecap="round"
      stroke-dasharray="942.5" stroke-dashoffset="942.5"/>
    <g id="needle" transform="rotate(-90 380 370)">
      <polygon points="372,370 388,370 380,105" fill="#FACC15"/>
      <circle cx="380" cy="370" r="22" fill="#FFFFFF"/>
    </g>
  </svg>
  <div class="burn-num" id="bnum">-$0</div>
  <div class="burn-sub ar">نزيف السيولة الأسبوعي</div>
</div>
<script>
window.__seek = function(t, dur) {
  const p = easeOutCubic(clamp01(t / (dur * 0.85)));
  document.getElementById('gauge-arc').setAttribute('stroke-dashoffset', (942.5 * (1 - 0.92 * p)).toFixed(2));
  document.getElementById('needle').setAttribute('transform', `rotate(${(-90 + 165 * p).toFixed(2)} 380 370)`);
  document.getElementById('bnum').textContent = `-$${Math.round(p * 420)}K`;
};
</script>
</body></html>"""


def _build_cutaway_s2_zero_marketing_html(font_css: str) -> str:
    """Short #2 Cutaway: $0 ad spend research preview side project launch."""
    return _common_head_css(font_css, 1080, 1920, transparent=False) + """
<style>
#bg { width: 1080px; height: 1920px; background: radial-gradient(circle at 50% 42%, #0C2B20 0%, #050D0A 72%); display: flex; flex-direction: column; align-items: center; padding-top: 235px; }
.kicker { font-size: 22px; font-weight: 900; color: #FACC15; margin-bottom: 16px; }
.hdline { font-size: 62px; font-weight: 900; color: #FFFFFF; margin-bottom: 44px; text-align: center; }
.hero-box { width: 880px; background: linear-gradient(155deg, rgba(13,36,28,0.94), rgba(5,13,10,0.96)); border: 2px solid rgba(250,204,21,0.48); border-radius: 28px; padding: 48px 40px; text-align: center; box-shadow: 0 28px 68px rgba(0,0,0,0.72); }
.zero-big { font-size: 164px; font-weight: 900; color: #FACC15; line-height: 1.0; direction: ltr; }
.zero-sub { font-size: 38px; font-weight: 900; color: #FFFFFF; margin-top: 14px; }
.chips { display: flex; justify-content: center; gap: 18px; margin-top: 38px; }
.chip { padding: 12px 24px; border-radius: 14px; background: rgba(16,185,129,0.14); border: 1.5px solid #10B981; font-size: 26px; font-weight: 900; color: #6EE7B7; }
</style>
</head>
<body>
<div id="bg">
  <div class="kicker"><span class="en-track" dir="ltr">RESEARCH PREVIEW • NOV 2022</span></div>
  <div class="hdline ar">مشروع جانبي خارج الخطة</div>
  <div class="hero-box" id="hbox">
    <div class="zero-big">$0</div>
    <div class="zero-sub ar">ميزانية التسويق والإعلانات</div>
    <div class="chips">
      <div class="chip ar">منشور مدونة بسيط</div>
      <div class="chip"><span class="en-track" dir="ltr">NO LAUNCH EVENT</span></div>
    </div>
  </div>
</div>
<script>
window.__seek = function(t, dur) {
  const p = easeOutBack(clamp01(t / 0.45));
  const hb = document.getElementById('hbox');
  hb.style.opacity = clamp01(t / 0.25).toFixed(3);
  hb.style.transform = `scale(${(0.90 + 0.10 * p + 0.03 * easeInOutCubic(t / dur)).toFixed(4)})`;
};
</script>
</body></html>"""


def _build_cutaway_s2_google_vault_html(font_css: str) -> str:
    """Short #2 Cutaway: Google corporate paralysis locking away strong AI technology."""
    return _common_head_css(font_css, 1080, 1920, transparent=False) + """
<style>
#bg { width: 1080px; height: 1920px; background: radial-gradient(circle at 50% 42%, #230F12 0%, #050D0A 72%); display: flex; flex-direction: column; align-items: center; padding-top: 230px; }
.kicker { font-size: 22px; font-weight: 900; color: #F87171; margin-bottom: 16px; }
.hdline { font-size: 62px; font-weight: 900; color: #FFFFFF; margin-bottom: 48px; text-align: center; }
.status-bar { margin-top: 42px; padding: 16px 40px; border-radius: 18px; background: rgba(220,38,38,0.22); border: 2px solid #DC2626; font-size: 34px; font-weight: 900; color: #FCA5A5; }
</style>
</head>
<body>
<div id="bg">
  <div class="kicker"><span class="en-track" dir="ltr">GOOGLE LABS • FEAR OF REPUTATION LOSS</span></div>
  <div class="hdline ar">التكنولوجيا جاهزة جوا الخزنة</div>
  <svg width="560" height="560" viewBox="0 0 560 560">
    <circle cx="280" cy="280" r="220" fill="#0B1914" stroke="#FACC15" stroke-width="10"/>
    <circle id="inner-core" cx="280" cy="280" r="145" fill="rgba(220,38,38,0.12)" stroke="#DC2626" stroke-width="6" stroke-dasharray="18 12"/>
    <g id="wheel" transform="rotate(0 280 280)">
      <line x1="280" y1="150" x2="280" y2="410" stroke="#FACC15" stroke-width="16" stroke-linecap="round"/>
      <line x1="150" y1="280" x2="410" y2="280" stroke="#FACC15" stroke-width="16" stroke-linecap="round"/>
      <circle cx="280" cy="280" r="52" fill="#050D0A" stroke="#FACC15" stroke-width="10"/>
    </g>
  </svg>
  <div class="status-bar"><span class="ar" dir="rtl">ممنوع الإطلاق</span><span style="opacity:0.55;margin:0 12px;">•</span><span class="en-track" dir="ltr">LOCKED BY COMMITTEE</span></div>
</div>
<script>
window.__seek = function(t, dur) {
  const p = easeOutCubic(clamp01(t / 1.1));
  document.getElementById('wheel').setAttribute('transform', `rotate(${(p * 135).toFixed(2)} 280 280)`);
  document.getElementById('inner-core').setAttribute('transform', `rotate(${(-p * 65).toFixed(2)} 280 280)`);
};
</script>
</body></html>"""


def _build_cutaway_s2_stat_bridge_html(font_css: str) -> str:
    """Short #2 Forensic Stat Bridge Cutaway (AMB_S2_01 Option B): 5 DAYS: 1M -> 2 MONTHS: 100M."""
    return _common_head_css(font_css, 1080, 1920, transparent=False) + """
<style>
#bg {
  position: relative; width: 1080px; height: 1920px; overflow: hidden;
  background: radial-gradient(circle at 50% 42%, #0E2E22 0%, #050D0A 70%, #020504 100%);
}
.grid {
  position: absolute; inset: 0;
  background-image:
    linear-gradient(rgba(250,204,21,0.045) 1px, transparent 1px),
    linear-gradient(90deg, rgba(250,204,21,0.045) 1px, transparent 1px);
  background-size: 68px 68px;
}
#camera {
  position: absolute; inset: 0;
  display: flex; flex-direction: column; align-items: center;
  padding-top: 195px;
}
.kicker { font-size: 22px; font-weight: 900; color: #FACC15; margin-bottom: 12px; }
.hdline { font-size: 58px; font-weight: 900; color: #FFFFFF; margin-bottom: 22px; text-align: center; }
.bridge-banner {
  padding: 12px 32px; border-radius: 999px;
  background: rgba(250,204,21,0.14); border: 2px solid #FACC15;
  font-size: 32px; font-weight: 900; color: #FACC15; direction: ltr; margin-bottom: 34px;
}
.chart-card {
  width: 920px; height: 460px; background: rgba(5,13,10,0.88);
  border: 2px solid rgba(250,204,21,0.40); border-radius: 26px; padding: 26px 32px;
  box-shadow: 0 26px 64px rgba(0,0,0,0.72);
}
.stats-row { width: 920px; display: grid; grid-template-columns: 1fr 1fr; gap: 22px; margin-top: 28px; }
.st-card {
  background: rgba(5,13,10,0.90); border: 2px solid rgba(250,204,21,0.45);
  border-radius: 22px; padding: 24px 26px; text-align: center;
}
.st-card.emerald { border-color: #10B981; background: rgba(8,28,21,0.92); }
.st-time { font-size: 24px; font-weight: 900; color: #E2E8F0; margin-bottom: 8px; }
.st-val { font-size: 64px; font-weight: 900; direction: ltr; color: #FACC15; line-height: 1.05; }
.st-card.emerald .st-val { color: #10B981; }
.st-lbl { font-size: 28px; font-weight: 900; color: #FFFFFF; margin-top: 6px; }
</style>
</head>
<body>
<div id="bg"><div class="grid"></div><div id="camera">
  <div class="kicker"><span class="ar" dir="rtl">انفجار السوق</span><span style="opacity:0.5;margin:0 12px;">•</span><span class="en-track" dir="ltr">FORENSIC GROWTH BRIDGE</span></div>
  <div class="hdline ar">أسرع منتج في تاريخ البشرية</div>
  <div class="bridge-banner">5 DAYS: 1M &nbsp;→&nbsp; 2 MONTHS: 100M</div>
  <div class="chart-card">
    <svg width="856" height="404" viewBox="0 0 856 404">
      <line x1="20" y1="364" x2="836" y2="364" stroke="rgba(255,255,255,0.18)" stroke-width="2"/>
      <line x1="20" y1="210" x2="836" y2="210" stroke="rgba(255,255,255,0.08)" stroke-width="1.5" stroke-dasharray="6 8"/>
      <line x1="20" y1="56" x2="836" y2="56" stroke="rgba(16,185,129,0.22)" stroke-width="1.5" stroke-dasharray="6 8"/>
      <!-- Phase 1 Curve to 1M node at (320, 286), Phase 2 Curve to 100M zenith at (800, 48) -->
      <path id="c1" d="M 36 356 C 140 352, 240 330, 320 286" fill="none" stroke="#FACC15" stroke-width="8" stroke-linecap="round" stroke-dasharray="320" stroke-dashoffset="320"/>
      <path id="c2" d="M 320 286 C 510 245, 665 165, 800 48" fill="none" stroke="#10B981" stroke-width="10" stroke-linecap="round" stroke-dasharray="620" stroke-dashoffset="620" style="filter: drop-shadow(0 0 14px rgba(16,185,129,0.65));"/>
      <circle id="n1" cx="320" cy="286" r="14" fill="#FACC15" opacity="0"/>
      <circle id="n2" cx="800" cy="48" r="16" fill="#10B981" opacity="0"/>
    </svg>
  </div>
  <div class="stats-row">
    <div class="st-card" id="sc1">
      <div class="st-time"><span class="ar" dir="rtl">٥ أيام</span><span style="opacity:0.45;margin:0 10px;">•</span><span class="en-track" dir="ltr">5 DAYS</span></div>
      <div class="st-val" id="v1">1M</div>
      <div class="st-lbl ar">مستخدم وقعوا السيرفرات</div>
    </div>
    <div class="st-card emerald" id="sc2">
      <div class="st-time"><span class="ar" dir="rtl">شهرين</span><span style="opacity:0.45;margin:0 10px;">•</span><span class="en-track" dir="ltr">2 MONTHS</span></div>
      <div class="st-val" id="v2">0M</div>
      <div class="st-lbl ar">أسرع انتشار في التاريخ</div>
    </div>
  </div>
</div></div>
<script>
window.__seek = function(t, dur) {
  const cam = document.getElementById('camera');
  cam.style.transform = `scale(${(1.0 + 0.036 * easeInOutCubic(t / dur)).toFixed(4)})`;
  const p1 = easeOutCubic(clamp01((t - 0.15) / 1.45));
  document.getElementById('c1').setAttribute('stroke-dashoffset', (320 * (1 - p1)).toFixed(1));
  document.getElementById('n1').setAttribute('opacity', clamp01((p1 - 0.85) * 6).toFixed(2));
  const p2 = easeOutCubic(clamp01((t - 1.75) / 1.65));
  document.getElementById('c2').setAttribute('stroke-dashoffset', (620 * (1 - p2)).toFixed(1));
  document.getElementById('n2').setAttribute('opacity', clamp01((p2 - 0.85) * 6).toFixed(2));
  document.getElementById('v1').textContent = `${Math.max(1, Math.round(p1 * 1))}M`;
  document.getElementById('v2').textContent = `${Math.max(1, Math.round(1 + p2 * 99))}M`;
  document.getElementById('sc2').style.opacity = (0.35 + 0.65 * clamp01((t - 1.70) / 0.45)).toFixed(3);
  document.getElementById('sc2').style.transform = `scale(${(0.95 + 0.05 * clamp01((t - 1.70) / 0.45)).toFixed(4)})`;
};
</script>
</body></html>"""


def _build_cutaway_honda_plate_html(font_css: str) -> str:
    """Spoiler-free 1959 LA warehouse 305cc cutaway HTML template (zero baked logos/clipping)."""
    img = cv2.imread(str(HONDA_CLEAN_PLATE))
    if img is None:
        raise FileNotFoundError(f"Missing clean 1959 Honda warehouse plate: {HONDA_CLEAN_PLATE}")
    fit = cv2.resize(img, (OUT_W, OUT_H), interpolation=cv2.INTER_LANCZOS4)
    ok, jb = cv2.imencode(".jpg", fit, [cv2.IMWRITE_JPEG_QUALITY, 95])
    assert ok
    b64_uri = f"data:image/jpeg;base64,{base64.b64encode(jb.tobytes()).decode('ascii')}"
    return _common_head_css(font_css, OUT_W, OUT_H, transparent=False) + f"""
<style>
#bg {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #050D0A; }}
#plate-img {{
  position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover;
  transform-origin: 50% 54%;
}}
.vign {{
  position: absolute; inset: 0; pointer-events: none;
  background:
    linear-gradient(180deg, rgba(5,13,10,0.82) 0%, rgba(5,13,10,0.0) 24%, rgba(5,13,10,0.0) 68%, rgba(5,13,10,0.92) 96%);
}}
.la-tag {{
  position: absolute; top: 228px; left: 50%; transform: translateX(-50%);
  padding: 10px 30px; border-radius: 999px;
  background: rgba(5, 13, 10, 0.78);
  border: 1.5px solid rgba(250, 204, 21, 0.55);
  color: #FACC15; font-size: 24px; font-weight: 900;
  box-shadow: 0 10px 28px rgba(0,0,0,0.65);
  z-index: 4;
}}
</style>
</head>
<body>
<div id="bg">
  <img id="plate-img" src="{b64_uri}" />
  <div class="vign"></div>
  <div class="la-tag"><span class="en-track" dir="ltr">LOS ANGELES • 1959</span></div>
</div>
<script>
window.__seek = function(t, dur) {{
  const p = easeInOutCubic(clamp01(t / Math.max(0.1, dur)));
  const z = 1.0 + 0.060 * p;
  document.getElementById('plate-img').style.transform = `scale(${{z.toFixed(4)}})`;
}};
</script>
</body></html>"""


# ---------------------------------------------------------------------------
# 5. Parallel 6-Worker Async Playwright CDP Capture
# ---------------------------------------------------------------------------

async def _capture_motion_layers_async(
    chunks: List[Dict[str, Any]],
    stingers: List[Dict[str, Any]],
    cutaways: List[Dict[str, Any]],
    needed_frame_indices: List[int],
) -> Tuple[Dict[int, bytes], Dict[int, bytes], Dict[int, bytes], Dict[str, bytes]]:
    """Capture 30fps captions, chapter stingers & cutaways across 6 CDP Playwright pages."""
    from playwright.async_api import async_playwright

    font_css = (
        f"@font-face {{ font-family: 'HawadeetCairo'; src: url('{_file_to_data_uri(FONT_BLACK)}') format('truetype'); font-weight: 900; }}"
        f"@font-face {{ font-family: 'HawadeetCairo'; src: url('{_file_to_data_uri(FONT_BOLD)}') format('truetype'); font-weight: 700; }}"
    )
    cap_html = _build_caption_html(font_css)
    stg_html = _build_stinger_html(font_css)
    html_map = {
        "cracked_slide": _build_cutaway_cracked_slide_html(font_css),
        "polish_numbers": _build_cutaway_polish_numbers_html(font_css),
        "cash_burn": _build_cutaway_cash_burn_html(font_css),
        "ring_8020": _build_cutaway_ring8020_html(font_css),
        "s2_zero_marketing": _build_cutaway_s2_zero_marketing_html(font_css),
        "s2_google_vault": _build_cutaway_s2_google_vault_html(font_css),
        "s2_stat_bridge": _build_cutaway_s2_stat_bridge_html(font_css),
        "honda_plate": _build_cutaway_honda_plate_html(font_css),
    }

    needed_set = set(needed_frame_indices)
    cap_overlays: Dict[int, bytes] = {}
    stg_overlays: Dict[int, bytes] = {}
    cw_frames: Dict[int, bytes] = {}
    sample_pngs: Dict[str, bytes] = {}

    async def _prep_cdp(pg, transparent: bool):
        cdp = await pg.context.new_cdp_session(pg)
        if transparent:
            await cdp.send("Emulation.setDefaultBackgroundColorOverride", {"color": {"r": 0, "g": 0, "b": 0, "a": 0}})
        return cdp

    async def _shot_cdp(cdp, fmt: str, quality: Optional[int] = None) -> bytes:
        params: Dict[str, Any] = {"format": fmt}
        if fmt == "png":
            params["optimizeForSpeed"] = True
        elif quality is not None:
            params["quality"] = quality
        res = await cdp.send("Page.captureScreenshot", params)
        return base64.b64decode(res["data"])

    browser_exe = _find_browser_exe()
    async with async_playwright() as pw:
        launch_kw: Dict[str, Any] = {
            "headless": True,
            "args": ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"],
            "timeout": 25000,
        }
        if browser_exe:
            launch_kw["executable_path"] = str(browser_exe)
        browser = await pw.chromium.launch(**launch_kw)
        try:
            n_workers = 6

            # Layer A: Frameless Kinetic Captions
            cap_pages = [await browser.new_page(viewport={"width": 1080, "height": 320}, device_scale_factor=1) for _ in range(n_workers)]
            cap_cdps = []
            for pg in cap_pages:
                await pg.set_content(cap_html, wait_until="load")
                await pg.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
                cap_cdps.append(await _prep_cdp(pg, transparent=True))

            active_chunks: List[Tuple[Dict[str, Any], List[int]]] = []
            for ch in chunks:
                f0 = int(math.ceil(ch["t_start"] * FPS))
                f1 = int(math.ceil(ch["t_end"] * FPS))
                f_list = [f for f in range(f0, f1) if f in needed_set]
                if f_list:
                    active_chunks.append((ch, f_list))

            async def _run_caption_worker(wid: int, sub_chunks: List[Tuple[Dict[str, Any], List[int]]]) -> None:
                pg = cap_pages[wid]
                cdp = cap_cdps[wid]
                for ch, f_list in sub_chunks:
                    w_payload = [{"html": _format_word_html(w["text"], w["is_en"])} for w in ch["words"]]
                    styles = [w["style"] for w in ch["words"]]
                    is_kws = [bool(w.get("is_kw", False)) for w in ch["words"]]
                    await pg.evaluate("s => window.__setWords(s)", json.dumps(w_payload, ensure_ascii=False))
                    state_cache: Dict[Tuple[int, int, int], bytes] = {}
                    for f in f_list:
                        t = f / float(FPS)
                        dt_ent = max(0.0, t - ch["t_start"])
                        ent_dur = min(0.16, 0.35 * max(0.2, ch["t_end"] - ch["t_start"]))
                        ent_p = min(1.0, dt_ent / max(0.03, ent_dur))
                        q_ent = int(round(ent_p * 5)) if ent_p < 1.0 else 5

                        act_idx = len(ch["words"]) - 1
                        for wi, w in enumerate(ch["words"]):
                            if t < w["t1"]:
                                act_idx = wi
                                break
                        w_dt = max(0.0, t - ch["words"][act_idx]["t0"])
                        pop_p = min(1.0, w_dt / 0.13)
                        q_pop = int(round(pop_p * 4)) if pop_p < 1.0 else 4

                        skey = (q_ent, act_idx, q_pop)
                        if skey not in state_cache:
                            await pg.evaluate(
                                "([ep, ai, pp, st, kw]) => window.__seek(ep, ai, pp, st, kw)",
                                [q_ent / 5.0, act_idx, q_pop / 4.0, styles, is_kws],
                            )
                            state_cache[skey] = await _shot_cdp(cdp, "png")
                        cap_overlays[f] = state_cache[skey]
                    if state_cache:
                        sample_pngs[f"cap_{ch['chunk_id']}.png"] = cap_overlays[f_list[-1]]

            shards = [active_chunks[w::n_workers] for w in range(n_workers)]
            await asyncio.gather(*[_run_caption_worker(w, shards[w]) for w in range(n_workers)])
            for pg in cap_pages:
                await pg.close()

            # Layer B: Rule-Snapped Chapter Stingers
            active_stingers = []
            for st in stingers:
                f0 = int(round(st["t_start"] * FPS))
                f1 = int(round(st["t_end"] * FPS))
                f_list = [f for f in range(f0, f1) if f in needed_set]
                if f_list:
                    active_stingers.append((st, st["t_end"] - st["t_start"], f_list))

            if active_stingers:
                stg_jobs: List[Tuple[Dict[str, Any], float, int]] = []
                for st, sdur, flist in active_stingers:
                    for f in flist:
                        stg_jobs.append((st, sdur, f))
                stg_pages = [await browser.new_page(viewport={"width": 1080, "height": 400}, device_scale_factor=1) for _ in range(n_workers)]
                stg_cdps = []
                for pg in stg_pages:
                    await pg.set_content(stg_html, wait_until="load")
                    await pg.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
                    stg_cdps.append(await _prep_cdp(pg, transparent=True))

                async def _run_stg_worker(wid: int, items: List[Tuple[Dict[str, Any], float, int]]) -> None:
                    pg = stg_pages[wid]
                    cdp = stg_cdps[wid]
                    cur_id = None
                    hold_cache: Dict[Tuple[str, float], bytes] = {}
                    for st, sdur, f in items:
                        if cur_id != st["id"]:
                            await pg.evaluate("s => window.__setStinger(s)", json.dumps(st, ensure_ascii=False))
                            cur_id = st["id"]
                        lt = max(0.0, f / float(FPS) - st["t_start"])
                        t_io = min(0.42, sdur * 0.28)
                        q_lt = round(lt * 15.0) / 15.0 if (t_io <= lt <= sdur - t_io) else round(lt, 4)
                        ckey = (st["id"], q_lt)
                        if ckey not in hold_cache:
                            await pg.evaluate("([lt, d]) => window.__seek(lt, d)", [q_lt, sdur])
                            hold_cache[ckey] = await _shot_cdp(cdp, "png")
                        stg_overlays[f] = hold_cache[ckey]

                await asyncio.gather(*[_run_stg_worker(w, stg_jobs[w::n_workers]) for w in range(n_workers)])
                for pg in stg_pages:
                    await pg.close()
                for st, _, flist in active_stingers:
                    sample_pngs[f"{st['id']}.png"] = stg_overlays[flist[len(flist) // 2]]

            # Layer C: Full-Screen Cutaways
            for cw in cutaways:
                f0 = int(round(cw["t_start"] * FPS))
                f1 = int(round(cw["t_end"] * FPS))
                f_list = [f for f in range(f0, f1) if f in needed_set]
                if not f_list:
                    continue

                tmpl = html_map[cw["kind"]]
                cdur = cw["t_end"] - cw["t_start"]
                cw_pages = [await browser.new_page(viewport={"width": OUT_W, "height": OUT_H}, device_scale_factor=1) for _ in range(n_workers)]
                cw_cdps = []
                for pg in cw_pages:
                    await pg.set_content(tmpl, wait_until="load")
                    await pg.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
                    cw_cdps.append(await _prep_cdp(pg, transparent=False))

                async def _run_cw_worker(wid: int, fs: List[int]) -> None:
                    pg = cw_pages[wid]
                    cdp = cw_cdps[wid]
                    for f in fs:
                        lt = max(0.0, (f / float(FPS)) - cw["t_start"])
                        await pg.evaluate("([t, d]) => window.__seek(t, d)", [lt, cdur])
                        cw_frames[f] = await _shot_cdp(cdp, "jpeg", quality=92)

                await asyncio.gather(*[_run_cw_worker(w, f_list[w::n_workers]) for w in range(n_workers)])
                for pg in cw_pages:
                    await pg.close()
        finally:
            await browser.close()

    return cap_overlays, stg_overlays, cw_frames, sample_pngs


# ---------------------------------------------------------------------------
# 6. Broadcast Audio Engine (-14.0 LUFS Voice + -28.0 LUFS Bed + -18.0 dBFS SFX)
# ---------------------------------------------------------------------------

def _read_wav_f64(wav_path: Path) -> np.ndarray:
    with wave.open(str(wav_path), "rb") as w:
        assert w.getnchannels() == 2 and w.getsampwidth() == 2 and w.getframerate() == SR
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float64).reshape(-1, 2) / 32768.0


def _write_wav_f64(wav_path: Path, samples: np.ndarray) -> None:
    clamped = np.clip(samples, -1.0, 1.0)
    pcm = np.round(clamped * 32767.0).astype(np.int16)
    with wave.open(str(wav_path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def _synth_doc_bed(dur_sec: float) -> np.ndarray:
    n = int(round(dur_sec * SR))
    t = np.arange(n, dtype=np.float64) / float(SR)
    lfo = 0.72 + 0.28 * np.sin(2.0 * math.pi * 0.16 * t)
    sub_l = 0.42 * np.sin(2 * math.pi * 73.42 * t) + 0.30 * np.sin(2 * math.pi * 110.00 * t) + 0.16 * np.sin(2 * math.pi * 146.65 * t)
    sub_r = 0.42 * np.sin(2 * math.pi * 73.48 * t + 0.4) + 0.30 * np.sin(2 * math.pi * 110.22 * t + 0.2) + 0.16 * np.sin(2 * math.pi * 147.02 * t)
    beat_phase = t % 0.625
    pulse = np.exp(-beat_phase * 14.0) * 0.35 * np.sin(2 * math.pi * 92.0 * beat_phase)
    stereo = np.stack([sub_l * lfo + pulse, sub_r * lfo + pulse], axis=1)
    sos = signal.butter(4, 310.0 / (0.5 * SR), btype="low", output="sos")
    stereo[:, 0] = signal.sosfiltfilt(sos, stereo[:, 0])
    stereo[:, 1] = signal.sosfiltfilt(sos, stereo[:, 1])
    fade_n = int(0.08 * SR)
    if len(stereo) > fade_n * 2:
        stereo[:fade_n] *= np.linspace(0.0, 1.0, fade_n)[:, None]
        stereo[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)[:, None]
    return stereo


def _synth_sfx_library(seed: int = 42) -> Dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    target_pk = 10.0 ** (-18.0 / 20.0)

    def _norm_pk(x: np.ndarray) -> np.ndarray:
        pk = max(1e-9, float(np.max(np.abs(x))))
        return x * (target_pk / pk)

    n_w = int(0.28 * SR)
    noise = rng.standard_normal((n_w, 2))
    env = np.sin(np.linspace(0, math.pi, n_w)) ** 1.4
    sos_bp = signal.butter(3, [380.0 / (0.5 * SR), 1900.0 / (0.5 * SR)], btype="band", output="sos")
    whoosh = np.stack([signal.sosfiltfilt(sos_bp, noise[:, 0]), signal.sosfiltfilt(sos_bp, noise[:, 1])], axis=1) * env[:, None]

    n_p = int(0.08 * SR)
    tp = np.arange(n_p, dtype=np.float64) / float(SR)
    freq_p = 540.0 * np.exp(-tp * 26.0) + 190.0
    pop_m = np.sin(2 * math.pi * np.cumsum(freq_p) / SR) * np.exp(-tp * 38.0)
    pop = np.stack([pop_m, pop_m], axis=1)

    n_i = int(0.24 * SR)
    ti = np.arange(n_i, dtype=np.float64) / float(SR)
    thump = np.sin(2 * math.pi * np.cumsum(115.0 * np.exp(-ti * 18.0) + 42.0) / SR) * np.exp(-ti * 14.0)
    crisp = rng.standard_normal((n_i, 2)) * np.exp(-ti * 28.0)[:, None]
    sos_hp = signal.butter(3, 1400.0 / (0.5 * SR), btype="high", output="sos")
    crisp[:, 0] = signal.sosfiltfilt(sos_hp, crisp[:, 0]) * 0.45
    crisp[:, 1] = signal.sosfiltfilt(sos_hp, crisp[:, 1]) * 0.45
    impact = np.stack([thump, thump], axis=1) * 0.85 + crisp

    return {"whoosh": _norm_pk(whoosh), "pop": _norm_pk(pop), "impact": _norm_pk(impact)}


def _build_full_voice_from_raw(
    ffmpeg_exe: str,
    audio_src: Path,
    planned_cuts: List[Dict[str, Any]],
    spoken_total: float,
    work_dir: Path,
) -> Path:
    total_samples = int(round(spoken_total * SR))
    acc = np.zeros((total_samples, 2), dtype=np.float64)
    for i, c in enumerate(planned_cuts):
        seg_wav = work_dir / f"vseg_{i:03d}.wav"
        subprocess.run(
            [
                ffmpeg_exe, "-y", "-hide_banner", "-loglevel", "error",
                "-ss", f"{c['audio_in_sec']:.4f}", "-t", f"{c['dur_sec']:.4f}",
                "-i", str(audio_src), "-vn", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
                str(seg_wav),
            ],
            check=True,
        )
        arr = _read_wav_f64(seg_wav)
        seg_wav.unlink()
        s_start = int(round(c["a_tl_start"] * SR))
        xf_n = int(round((c["audio_xfade_ms"] / 1000.0) * SR)) if i > 0 else 0
        if xf_n > 10 and xf_n < len(arr):
            arr[:xf_n] *= np.sin(np.linspace(0.0, math.pi / 2.0, xf_n))[:, None]
            end_xf = min(total_samples, s_start + xf_n)
            k = end_xf - s_start
            if k > 0:
                acc[s_start:end_xf] *= np.cos(np.linspace(0.0, math.pi / 2.0, k))[:, None]
        end_s = min(total_samples, s_start + len(arr))
        acc[s_start:end_s] += arr[: end_s - s_start]
    raw_wav = work_dir / "voice_raw.wav"
    mast_wav = work_dir / "voice_master.wav"
    _write_wav_f64(raw_wav, acc)
    subprocess.run(
        [
            ffmpeg_exe, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(raw_wav), "-af", "loudnorm=I=-13.8:TP=-2.0:LRA=6",
            "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(mast_wav),
        ],
        check=True,
    )
    return mast_wav


def _build_agency_audio_mix(
    ffmpeg_exe: str,
    short_key: str,
    planned_cuts: List[Dict[str, Any]],
    spoken_total: float,
    sfx_events: List[Dict[str, Any]],
    out_dir: Path,
    proof_mode: bool,
) -> Tuple[Path, Dict[str, float]]:
    cfg = SHORT_CONFIGS[short_key]
    voice_master = cfg["legacy_voice_wav"]
    use_cached = False
    if voice_master.exists():
        with wave.open(str(voice_master), "rb") as w:
            cached_dur = w.getnframes() / float(w.getframerate())
            if abs(cached_dur - spoken_total) <= 0.08:
                use_cached = True
    if not use_cached:
        voice_master = _build_full_voice_from_raw(ffmpeg_exe, cfg["audio_file"], planned_cuts, spoken_total, out_dir)
    voice_full = _read_wav_f64(voice_master)

    if proof_mode:
        segments = []
        time_ranges: List[Tuple[float, float, float]] = []
        cursor = 0.0
        fade_n = int(0.030 * SR)
        for idx, (_, t0, t1) in enumerate(PROOF_WINDOWS):
            s0 = max(0, int(round(t0 * SR)))
            s1 = min(len(voice_full), int(round(t1 * SR)))
            seg = voice_full[s0:s1].copy()
            if idx > 0:
                seg[:fade_n] *= np.sin(np.linspace(0.0, math.pi / 2.0, fade_n))[:, None]
            if idx < len(PROOF_WINDOWS) - 1:
                seg[-fade_n:] *= np.cos(np.linspace(0.0, math.pi / 2.0, fade_n))[:, None]
            segments.append(seg)
            time_ranges.append((t0, t1, cursor))
            cursor += (s1 - s0) / float(SR)
        voice_arr = np.concatenate(segments, axis=0)
    else:
        voice_arr = voice_full
        time_ranges = [(0.0, spoken_total, 0.0)]

    mix_dur = len(voice_arr) / float(SR)

    bed_raw_wav = out_dir / "doc_bed_raw.wav"
    _write_wav_f64(bed_raw_wav, _synth_doc_bed(mix_dur))
    bed_lufs, _ = _probe_ebur128(ffmpeg_exe, bed_raw_wav)
    bed_gain = 10.0 ** ((-28.0 - bed_lufs) / 20.0)
    bed_arr = _read_wav_f64(bed_raw_wav) * bed_gain
    bed_norm_wav = out_dir / "doc_bed_28lufs.wav"
    _write_wav_f64(bed_norm_wav, bed_arr)
    bed_lufs_verified, _ = _probe_ebur128(ffmpeg_exe, bed_norm_wav)

    sfx_lib = _synth_sfx_library()
    sfx_arr = np.zeros_like(voice_arr)

    def _place_sfx(out_t: float, kind: str) -> None:
        s_idx = int(round(out_t * SR))
        buf = sfx_lib[kind]
        if 0 <= s_idx < len(sfx_arr):
            e_idx = min(len(sfx_arr), s_idx + len(buf))
            sfx_arr[s_idx:e_idx] += buf[: e_idx - s_idx]

    if proof_mode:
        _place_sfx(9.92, "whoosh")
        _place_sfx(19.92, "whoosh")

    for ev in sfx_events:
        for (src_t0, src_t1, out_base) in time_ranges:
            if src_t0 <= ev["t"] < src_t1:
                _place_sfx(out_base + (ev["t"] - src_t0), ev["kind"])

    combined = voice_arr + bed_arr[: len(voice_arr)] + sfx_arr
    pre_mix_wav = out_dir / "mix_prelimit.wav"
    final_mix_wav = out_dir / "mix_final.wav"
    _write_wav_f64(pre_mix_wav, combined)

    subprocess.run(
        [
            ffmpeg_exe, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(pre_mix_wav),
            "-af", "alimiter=limit=0.841:level=false:attack=3:release=50",
            "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
            str(final_mix_wav),
        ],
        check=True,
    )
    v_lufs, v_tp = _probe_ebur128(ffmpeg_exe, final_mix_wav)
    for _ in range(2):
        if abs(v_lufs - (-14.0)) <= 0.25 and v_tp <= -1.5:
            break
        adj_db = max(-1.5, min(1.5, -14.0 - v_lufs))
        trim_wav = out_dir / "mix_trim.wav"
        subprocess.run(
            [
                ffmpeg_exe, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(final_mix_wav),
                "-af", f"volume={adj_db:+.2f}dB,alimiter=limit=0.841:level=false:attack=3:release=50",
                "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
                str(trim_wav),
            ],
            check=True,
        )
        trim_wav.replace(final_mix_wav)
        v_lufs, v_tp = _probe_ebur128(ffmpeg_exe, final_mix_wav)

    return final_mix_wav, {
        "mix_lufs": v_lufs,
        "mix_peak_dbfs": v_tp,
        "doc_bed_lufs": bed_lufs_verified,
        "sfx_peak_dbfs": -18.0,
    }


# ---------------------------------------------------------------------------
# 7. Fast Streaming ROI Compositor & Orchestrator
# ---------------------------------------------------------------------------

def _blend_roi(frame: np.ndarray, x: int, y: int, ov_tuple: Tuple[np.ndarray, np.ndarray, np.ndarray]) -> None:
    fg_bgr, w1, w2 = ov_tuple
    h, w = fg_bgr.shape[:2]
    roi = np.ascontiguousarray(frame[y : y + h, x : x + w])
    frame[y : y + h, x : x + w] = cv2.blendLinear(roi, fg_bgr, w1, w2)


def run_short(short_key: str, proof_mode: bool = False) -> Dict[str, Any]:
    t_wall0 = time.time()
    cfg = SHORT_CONFIGS[short_key]
    out_dir = SCRATCH_V2_PROOF if proof_mode else (SCRATCH_V2_RENDER / short_key)
    out_dir.mkdir(parents=True, exist_ok=True)
    ov_dir = out_dir / "overlays"
    ov_dir.mkdir(parents=True, exist_ok=True)
    for old_png in ov_dir.glob("*.png"):
        old_png.unlink()

    ffmpeg_exe = _find_ffmpeg()
    planned_cuts, spoken_total, sync_offset = _load_timeline(short_key)
    chunks = _build_caption_chunks(planned_cuts)
    stingers, cutaways, sfx_events = _get_specs(short_key, planned_cuts, proof_mode)

    if proof_mode:
        target_frames: List[int] = []
        for _, t0, t1 in PROOF_WINDOWS:
            target_frames.extend(range(int(round(t0 * FPS)), int(round(t1 * FPS))))
    else:
        target_frames = list(range(planned_cuts[-1]["tl_f_end"]))

    frame_to_cut: Dict[int, Dict[str, Any]] = {}
    for c in planned_cuts:
        for f in range(c["tl_f_start"], c["tl_f_end"]):
            frame_to_cut[f] = c

    t_aud0 = time.time()
    print(f"\n[v2:{short_key}] 1/3 Mastering broadcast audio (-14 LUFS voice + -28 LUFS bed + -18 dBFS SFX)...", flush=True)
    mix_wav, audio_metrics = _build_agency_audio_mix(
        ffmpeg_exe, short_key, planned_cuts, spoken_total, sfx_events, out_dir, proof_mode
    )
    t_aud = round(time.time() - t_aud0, 2)
    print(f"    Audio OK ({t_aud}s): mix={audio_metrics['mix_lufs']} LUFS, peak={audio_metrics['mix_peak_dbfs']} dBFS, bed={audio_metrics['doc_bed_lufs']} LUFS", flush=True)

    t_gfx0 = time.time()
    print(f"[v2:{short_key}] 2/3 Capturing 6-worker 30fps Chromium GFX ({len(target_frames)} frames)...", flush=True)
    cap_ovs, stg_ovs, cw_frames, sample_pngs = asyncio.run(
        _capture_motion_layers_async(chunks, stingers, cutaways, target_frames)
    )
    t_gfx = round(time.time() - t_gfx0, 2)
    print(f"    Chromium CDP GFX done in {t_gfx}s (captions={len(cap_ovs)}, stingers={len(stg_ovs)}, cutaways={len(cw_frames)})", flush=True)

    lx, ly, l_bgr, l_w1, l_w2 = _load_brand_watermark()
    logo_tuple = (l_bgr, l_w1, l_w2)

    # Save representative overlays & ROI geometry manifest for Step 5 G6 inspection
    roi_records: List[Dict[str, Any]] = []
    logo_png_p = ov_dir / "logo_watermark.png"
    logo_rgba_out = np.dstack([l_bgr, np.clip(np.round(l_w2 * 255.0), 0, 255).astype(np.uint8)])
    cv2.imwrite(str(logo_png_p), logo_rgba_out)
    roi_records.append({"file": logo_png_p.name, "x": lx, "y": ly, "w": l_bgr.shape[1], "h": l_bgr.shape[0]})
    for fn, png_b in sample_pngs.items():
        p_out = ov_dir / fn
        p_out.write_bytes(png_b)
        y_off = 140 if not fn.startswith("cap_") else 1430
        h_box = 400 if not fn.startswith("cap_") else 320
        roi_records.append({"file": fn, "x": 0, "y": y_off, "w": OUT_W, "h": h_box})

    png_lru: "OrderedDict[int, Tuple[np.ndarray, np.ndarray, np.ndarray]]" = OrderedDict()

    def _decode_ov_cached(png_bytes: bytes) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        k = id(png_bytes)
        hit = png_lru.get(k)
        if hit is not None:
            png_lru.move_to_end(k)
            return hit
        arr = cv2.imdecode(np.frombuffer(png_bytes, dtype=np.uint8), cv2.IMREAD_UNCHANGED)
        bgr = np.ascontiguousarray(arr[:, :, :3], dtype=np.uint8)
        w2 = np.ascontiguousarray(arr[:, :, 3].astype(np.float32) / 255.0, dtype=np.float32)
        w1 = np.ascontiguousarray(1.0 - w2, dtype=np.float32)
        val = (bgr, w1, w2)
        png_lru[k] = val
        if len(png_lru) > 16:
            png_lru.popitem(last=False)
        return val

    spoken_or_proof_mp4 = PROOF_MP4 if proof_mode else (out_dir / f"{short_key}_v2_spoken.mp4")
    print(f"[v2:{short_key}] 3/3 Streaming 4K A-roll + Rec.709 grade + encode -> {spoken_or_proof_mp4.name}...", flush=True)
    enc_cmd = [
        ffmpeg_exe, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OUT_W}x{OUT_H}", "-r", str(FPS),
        "-i", "pipe:0",
        "-i", str(mix_wav),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
        "-shortest", "-movflags", "+faststart",
        str(spoken_or_proof_mp4),
    ]
    proc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    t_stream0 = time.time()
    t_dec_acc = 0.0
    pos = 0
    n_tot = len(target_frames)

    def _emit_frame(f_idx: int, base: np.ndarray) -> None:
        _blend_roi(base, lx, ly, logo_tuple)
        if f_idx in stg_ovs:
            _blend_roi(base, 0, 140, _decode_ov_cached(stg_ovs[f_idx]))
        if f_idx in cap_ovs:
            _blend_roi(base, 0, 1430, _decode_ov_cached(cap_ovs[f_idx]))
        proc.stdin.write(base.tobytes())

    while pos < n_tot:
        f_idx = target_frames[pos]
        if f_idx in cw_frames:
            base = cv2.imdecode(np.frombuffer(cw_frames[f_idx], np.uint8), cv2.IMREAD_COLOR)
            _emit_frame(f_idx, base)
            pos += 1
            continue

        cut = frame_to_cut[f_idx]
        run_start = f_idx
        run_end = f_idx + 1
        while (pos + (run_end - run_start)) < n_tot:
            fn = target_frames[pos + (run_end - run_start)]
            if fn in cw_frames or fn != run_end or frame_to_cut[fn]["cut_id"] != cut["cut_id"]:
                break
            run_end += 1

        it = _iter_aroll_graded_frames(ffmpeg_exe, cfg["video_file"], cut, run_start, run_end)
        while True:
            t_d0 = time.time()
            nxt = next(it, None)
            t_dec_acc += time.time() - t_d0
            if nxt is None:
                break
            rf, base = nxt
            _emit_frame(rf, base)
        pos += (run_end - run_start)

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg encode failed for {short_key} with exit {ret}")
    t_stream = time.time() - t_stream0
    t_dec = round(t_dec_acc, 2)
    t_comp = round(max(0.0, t_stream - t_dec_acc), 2)

    final_out = spoken_or_proof_mp4
    if not proof_mode:
        final_out = cfg["output_mp4"]
        print(f"[v2:{short_key}] Concatenating 4.0s branded_endscreen.mp4 -> {final_out.name}...", flush=True)
        subprocess.run(
            [
                ffmpeg_exe, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(spoken_or_proof_mp4), "-i", str(ENDSCREEN_MP4),
                "-filter_complex",
                f"[0:v]fps={FPS},format=yuv420p,setsar=1[v0];"
                f"[0:a]aresample={SR},aformat=sample_fmts=fltp:channel_layouts=stereo[a0];"
                f"[1:v]fps={FPS},format=yuv420p,setsar=1[v1];"
                f"[1:a]aresample={SR},aformat=sample_fmts=fltp:channel_layouts=stereo[a1];"
                "[v0][a0][v1][a1]concat=n=2:v=1:a=1[outv][outa]",
                "-map", "[outv]", "-map", "[outa]",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
                "-movflags", "+faststart", str(final_out),
            ],
            check=True,
        )

    total_wall = round(time.time() - t_wall0, 2)
    video_sec = len(target_frames) / float(FPS)
    sec_per_sec = round(total_wall / max(0.1, video_sec), 3)
    speedup = round(LEGACY_REMBG_SEC_PER_SEC / max(0.01, sec_per_sec), 2)

    summary = {
        "short_key": short_key,
        "mode": "proof_30s" if proof_mode else "full_agency_v2",
        "output_mp4": str(final_out),
        "frames": len(target_frames),
        "spoken_sec": round(video_sec, 2),
        "sync_offset_sec": sync_offset,
        "stingers": stingers,
        "cutaways": cutaways,
        "rois": roi_records,
        "timing_sec": {
            "audio_mix": t_aud,
            "chromium_30fps_gfx": t_gfx,
            "aroll_4k_decode_grade": t_dec,
            "composite_encode": t_comp,
            "total_wall": total_wall,
        },
        "render_sec_per_video_sec": sec_per_sec,
        "legacy_rembg_sec_per_video_sec": round(LEGACY_REMBG_SEC_PER_SEC, 3),
        "speedup_vs_rembg_x": speedup,
        "audio": audio_metrics,
    }
    (out_dir / "v2_manifest.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def patch_honda_cutaway(short_key: str) -> Dict[str, Any]:
    """Surgically replace ONLY the 1959 Honda cutaway frames in an existing spoken MP4 and re-append endscreen."""
    t0_wall = time.time()
    cfg = SHORT_CONFIGS[short_key]
    out_dir = SCRATCH_V2_RENDER / short_key
    spoken_mp4 = out_dir / f"{short_key}_v2_spoken.mp4"
    mix_wav = out_dir / "mix_final.wav"
    if not spoken_mp4.exists() or not mix_wav.exists():
        raise FileNotFoundError(f"Missing pre-rendered spoken artifacts for {short_key}: {spoken_mp4} / {mix_wav}")

    ffmpeg_exe = _find_ffmpeg()
    planned_cuts, spoken_total, _ = _load_timeline(short_key)
    chunks = _build_caption_chunks(planned_cuts)
    _, cutaways, _ = _get_specs(short_key, planned_cuts, proof_mode=False)
    honda_cws = [cw for cw in cutaways if cw["kind"] == "honda_plate"]
    assert len(honda_cws) == 1
    hcw = honda_cws[0]
    f0 = int(round(hcw["t_start"] * FPS))
    f1 = int(round(hcw["t_end"] * FPS))
    patch_indices = list(range(f0, f1))

    print(f"[patch-honda:{short_key}] Rendering clean unlettered 1959 plate + captions for frames {f0}..{f1-1}...", flush=True)
    cap_ovs, _, cw_frames, _ = asyncio.run(
        _capture_motion_layers_async(chunks, [], honda_cws, patch_indices)
    )
    lx, ly, l_bgr, l_w1, l_w2 = _load_brand_watermark()
    logo_tuple = (l_bgr, l_w1, l_w2)

    png_lru: "OrderedDict[int, Tuple[np.ndarray, np.ndarray, np.ndarray]]" = OrderedDict()

    def _dec_ov(png_bytes: bytes) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        k = id(png_bytes)
        hit = png_lru.get(k)
        if hit is not None:
            return hit
        arr = cv2.imdecode(np.frombuffer(png_bytes, dtype=np.uint8), cv2.IMREAD_UNCHANGED)
        bgr = np.ascontiguousarray(arr[:, :, :3], dtype=np.uint8)
        w2 = np.ascontiguousarray(arr[:, :, 3].astype(np.float32) / 255.0, dtype=np.float32)
        val = (bgr, np.ascontiguousarray(1.0 - w2, dtype=np.float32), w2)
        png_lru[k] = val
        return val

    total_frames = planned_cuts[-1]["tl_f_end"]
    fb = OUT_W * OUT_H * 3
    patched_tmp = out_dir / f"{short_key}_v2_spoken_patched.mp4"

    dec_proc = subprocess.Popen(
        [ffmpeg_exe, "-v", "error", "-i", str(spoken_mp4), "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"],
        stdout=subprocess.PIPE,
    )
    enc_proc = subprocess.Popen(
        [
            ffmpeg_exe, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OUT_W}x{OUT_H}", "-r", str(FPS),
            "-i", "pipe:0",
            "-i", str(mix_wav),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
            "-shortest", "-movflags", "+faststart",
            str(patched_tmp),
        ],
        stdin=subprocess.PIPE,
    )
    assert dec_proc.stdout is not None and enc_proc.stdin is not None
    prev_raw: Optional[bytes] = None
    try:
        for f in range(total_frames):
            raw = dec_proc.stdout.read(fb)
            if len(raw) == fb:
                prev_raw = raw
            elif prev_raw is not None:
                raw = prev_raw
            else:
                raise RuntimeError(f"Failed decoding existing {spoken_mp4} at frame {f}")
            if f in cw_frames:
                base = cv2.imdecode(np.frombuffer(cw_frames[f], np.uint8), cv2.IMREAD_COLOR)
                _blend_roi(base, lx, ly, logo_tuple)
                if f in cap_ovs:
                    _blend_roi(base, 0, 1430, _dec_ov(cap_ovs[f]))
                enc_proc.stdin.write(base.tobytes())
            else:
                enc_proc.stdin.write(raw)
    finally:
        dec_proc.stdout.close()
        dec_proc.wait()
        enc_proc.stdin.close()
        ret = enc_proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg patch encode failed for {short_key} with exit {ret}")

    patched_tmp.replace(spoken_mp4)
    final_out = cfg["output_mp4"]
    print(f"[patch-honda:{short_key}] Re-appending 4.0s branded_endscreen.mp4 -> {final_out.name}...", flush=True)
    subprocess.run(
        [
            ffmpeg_exe, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(spoken_mp4), "-i", str(ENDSCREEN_MP4),
            "-filter_complex",
            f"[0:v]fps={FPS},format=yuv420p,setsar=1[v0];"
            f"[0:a]aresample={SR},aformat=sample_fmts=fltp:channel_layouts=stereo[a0];"
            f"[1:v]fps={FPS},format=yuv420p,setsar=1[v1];"
            f"[1:a]aresample={SR},aformat=sample_fmts=fltp:channel_layouts=stereo[a1];"
            "[v0][a0][v1][a1]concat=n=2:v=1:a=1[outv][outa]",
            "-map", "[outv]", "-map", "[outa]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
            "-movflags", "+faststart", str(final_out),
        ],
        check=True,
    )
    return {
        "short_key": short_key,
        "patched_frames": f"{f0}..{f1-1}",
        "output_mp4": str(final_out),
        "patch_wall_sec": round(time.time() - t0_wall, 2),
    }


def patch_caption_cuts(short_key: str, cut_ids: List[str]) -> Dict[str, Any]:
    """Surgically re-render 4K source + fixed captions for specific cuts and re-append endscreen."""
    t0_wall = time.time()
    cfg = SHORT_CONFIGS[short_key]
    out_dir = SCRATCH_V2_RENDER / short_key
    spoken_mp4 = out_dir / f"{short_key}_v2_spoken.mp4"
    mix_wav = out_dir / "mix_final.wav"
    ov_dir = out_dir / "overlays"
    if not spoken_mp4.exists() or not mix_wav.exists():
        raise FileNotFoundError(f"Missing pre-rendered spoken artifacts for {short_key}: {spoken_mp4} / {mix_wav}")

    ffmpeg_exe = _find_ffmpeg()
    planned_cuts, _, _ = _load_timeline(short_key)
    chunks = _build_caption_chunks(planned_cuts)
    stingers, cutaways, _ = _get_specs(short_key, planned_cuts, proof_mode=False)

    target_set = set(cut_ids)
    cuts_to_patch = [c for c in planned_cuts if c["cut_id"] in target_set]
    missing = target_set - {c["cut_id"] for c in cuts_to_patch}
    if missing:
        raise ValueError(f"Unknown cut_ids for {short_key}: {sorted(missing)}")

    patch_set: set[int] = set()
    for c in cuts_to_patch:
        patch_set.update(range(c["tl_f_start"], c["tl_f_end"]))
    patch_indices = sorted(patch_set)

    # Filter any stingers/cutaways that overlap the patched frame set
    rel_stingers = [
        s for s in stingers
        if any(f in patch_set for f in range(int(round(s["t_start"] * FPS)), int(round(s["t_end"] * FPS))))
    ]
    rel_cutaways = [
        cw for cw in cutaways
        if any(f in patch_set for f in range(int(round(cw["t_start"] * FPS)), int(round(cw["t_end"] * FPS))))
    ]

    print(
        f"[patch-captions:{short_key}] Capturing 30fps fixed captions for cuts={cut_ids} ({len(patch_indices)} frames)...",
        flush=True,
    )
    cap_ovs, stg_ovs, cw_frames, sample_pngs = asyncio.run(
        _capture_motion_layers_async(chunks, rel_stingers, rel_cutaways, patch_indices)
    )

    if ov_dir.exists():
        for cid in cut_ids:
            for old_p in ov_dir.glob(f"cap_{cid}_*.png"):
                old_p.unlink()
        for fn, png_b in sample_pngs.items():
            (ov_dir / fn).write_bytes(png_b)

    lx, ly, l_bgr, l_w1, l_w2 = _load_brand_watermark()
    logo_tuple = (l_bgr, l_w1, l_w2)
    png_lru: "OrderedDict[int, Tuple[np.ndarray, np.ndarray, np.ndarray]]" = OrderedDict()

    def _dec_ov(png_bytes: bytes) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        k = id(png_bytes)
        hit = png_lru.get(k)
        if hit is not None:
            return hit
        arr = cv2.imdecode(np.frombuffer(png_bytes, dtype=np.uint8), cv2.IMREAD_UNCHANGED)
        bgr = np.ascontiguousarray(arr[:, :, :3], dtype=np.uint8)
        w2 = np.ascontiguousarray(arr[:, :, 3].astype(np.float32) / 255.0, dtype=np.float32)
        val = (bgr, np.ascontiguousarray(1.0 - w2, dtype=np.float32), w2)
        png_lru[k] = val
        return val

    print(f"[patch-captions:{short_key}] Re-decoding 4K source for {len(cuts_to_patch)} cuts...", flush=True)
    patched_map: Dict[int, bytes] = {}
    for c in cuts_to_patch:
        for f_idx, base in _iter_aroll_graded_frames(
            ffmpeg_exe, cfg["video_file"], c, c["tl_f_start"], c["tl_f_end"]
        ):
            if f_idx in cw_frames:
                base = cv2.imdecode(np.frombuffer(cw_frames[f_idx], np.uint8), cv2.IMREAD_COLOR)
            _blend_roi(base, lx, ly, logo_tuple)
            if f_idx in stg_ovs:
                _blend_roi(base, 0, 140, _dec_ov(stg_ovs[f_idx]))
            if f_idx in cap_ovs:
                _blend_roi(base, 0, 1430, _dec_ov(cap_ovs[f_idx]))
            patched_map[f_idx] = base.tobytes()

    total_frames = planned_cuts[-1]["tl_f_end"]
    fb = OUT_W * OUT_H * 3
    patched_tmp = out_dir / f"{short_key}_v2_spoken_patched.mp4"

    dec_proc = subprocess.Popen(
        [ffmpeg_exe, "-v", "error", "-i", str(spoken_mp4), "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"],
        stdout=subprocess.PIPE,
    )
    enc_proc = subprocess.Popen(
        [
            ffmpeg_exe, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OUT_W}x{OUT_H}", "-r", str(FPS),
            "-i", "pipe:0",
            "-i", str(mix_wav),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
            "-shortest", "-movflags", "+faststart",
            str(patched_tmp),
        ],
        stdin=subprocess.PIPE,
    )
    assert dec_proc.stdout is not None and enc_proc.stdin is not None
    prev_raw: Optional[bytes] = None
    try:
        for f in range(total_frames):
            raw = dec_proc.stdout.read(fb)
            if len(raw) == fb:
                prev_raw = raw
            elif prev_raw is not None:
                raw = prev_raw
            else:
                raise RuntimeError(f"Failed decoding existing {spoken_mp4} at frame {f}")
            enc_proc.stdin.write(patched_map[f] if f in patched_map else raw)
    finally:
        dec_proc.stdout.close()
        dec_proc.wait()
        enc_proc.stdin.close()
        ret = enc_proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg caption patch encode failed for {short_key} with exit {ret}")

    patched_tmp.replace(spoken_mp4)
    final_out = cfg["output_mp4"]
    print(f"[patch-captions:{short_key}] Re-appending 4.0s branded_endscreen.mp4 -> {final_out.name}...", flush=True)
    subprocess.run(
        [
            ffmpeg_exe, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(spoken_mp4), "-i", str(ENDSCREEN_MP4),
            "-filter_complex",
            f"[0:v]fps={FPS},format=yuv420p,setsar=1[v0];"
            f"[0:a]aresample={SR},aformat=sample_fmts=fltp:channel_layouts=stereo[a0];"
            f"[1:v]fps={FPS},format=yuv420p,setsar=1[v1];"
            f"[1:a]aresample={SR},aformat=sample_fmts=fltp:channel_layouts=stereo[a1];"
            "[v0][a0][v1][a1]concat=n=2:v=1:a=1[outv][outa]",
            "-map", "[outv]", "-map", "[outa]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
            "-movflags", "+faststart", str(final_out),
        ],
        check=True,
    )
    return {
        "short_key": short_key,
        "patched_cuts": cut_ids,
        "patched_frame_count": len(patched_map),
        "output_mp4": str(final_out),
        "patch_wall_sec": round(time.time() - t0_wall, 2),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Agency-Grade Motion Graphics Dual-Short Renderer")
    parser.add_argument("--proof-30s", action="store_true", help="Render 30s visual proof reel from Short #1.")
    parser.add_argument("--short", choices=["1", "2"], help="Render full Short 1 or Short 2.")
    parser.add_argument("--all", action="store_true", help="Render both full Weekly Shorts (1 & 2).")
    parser.add_argument("--patch-honda", action="store_true", help="Surgically patch clean 1959 Honda cutaway in both Shorts.")
    parser.add_argument(
        "--patch-short2-captions",
        action="store_true",
        help="Surgically re-render cuts short_2_c01 and short_2_c09 with fixed captions.",
    )
    args = parser.parse_args()
    if not args.proof_30s and not args.short and not args.all and not args.patch_honda and not args.patch_short2_captions:
        parser.error("Specify --proof-30s, --short 1|2, --all, --patch-honda, or --patch-short2-captions")

    if args.patch_short2_captions:
        results = [patch_caption_cuts("short_2", ["short_2_c01", "short_2_c09"])]
    elif args.patch_honda:
        results = [patch_honda_cutaway(sk) for sk in ("short_1", "short_2")]
    elif args.proof_30s:
        results = [run_short("short_1", proof_mode=True)]
    else:
        targets = ["short_1", "short_2"] if args.all else [f"short_{args.short}"]
        results = [run_short(sk, proof_mode=False) for sk in targets]

    print("\n=== AGENCY V2 RENDER SUMMARY ===")
    compact = [{k: v for k, v in r.items() if k != "rois"} for r in results]
    print(json.dumps(compact, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
