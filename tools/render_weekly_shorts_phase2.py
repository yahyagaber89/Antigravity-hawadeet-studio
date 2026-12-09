"""Phase 2 Cinema-Grade Weekly Shorts Renderer & Audio Master for 'Business حواديت'.

Reads locked Phase 1 decisions (`AMB_S2_01 Option B` & `AMB_S1_01 Option A`) from
`media/season0_launch/ep1_honda/shorts/phase1_audit_data.json`, applies calibrated A/V
sync offsets, lossless 4K zoom-crop shifts, equal-power audio crossfades, EBU R128
`-14.0 LUFS` / `<= -1.5 dBTP` mastering, cached `rembg` human segmentation + optical flow
matte propagation with `#F59E0B` / `#1B4D3E` dual-rim lighting, offline Playwright
HarfBuzz RTL overlays, and appends `branded_endscreen.mp4` (`4.0s`) into:
  - media/season0_launch/ep1_honda/shorts/weekly_short_1_practical.mp4
  - media/season0_launch/ep1_honda/shorts/weekly_short_2_trending.mp4
"""

from __future__ import annotations

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import html
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import wave
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Ensure offline rembg cache points to the verified workspace/scratch onnx model before importing rembg
_REMBG_CANDS = [
    ROOT_DIR / "assets" / ".rembg_cache",
    Path(r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\scratch\rembg_home"),
]
for _cand in _REMBG_CANDS:
    if (_cand / "models" / "u2net_human_seg" / "u2net_human_seg.onnx").exists():
        os.environ["REMBG_HOME"] = str(_cand)
        os.environ["U2NET_HOME"] = str(_cand)
        break

import onnxruntime as ort
from rembg import new_session, remove

from tools.asset_engine import find_ffmpeg_executable


SHORTS_DIR = ROOT_DIR / "media" / "season0_launch" / "ep1_honda" / "shorts"
RAW_DIR = SHORTS_DIR / "Raw shorts"
AUDIT_JSON = SHORTS_DIR / "phase1_audit_data.json"
ENDSCREEN_MP4 = SHORTS_DIR / "branded_endscreen.mp4"
SCRATCH_RENDER = Path(
    r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\scratch\phase2_render"
)

OUT_W, OUT_H, FPS = 1080, 1920, 30
SRC_W, SRC_H = 2160, 3840
SR = 44100

SHORT_CONFIGS = {
    "short_1": {
        "video_file": RAW_DIR / "Ep1_sh1.MOV",
        "audio_file": RAW_DIR / "Ep1_sh1.mp4",
        "output_mp4": SHORTS_DIR / "weekly_short_1_practical.mp4",
        "label_ar": "٣ قواعد عملية — Deliberate vs Emergent",
        "smoke_cuts": ["short_1_c01", "short_1_c13"],
    },
    "short_2": {
        "video_file": RAW_DIR / "Ep2_sh2.MOV",
        "audio_file": RAW_DIR / "Ep1_sh2.mp4",
        "output_mp4": SHORTS_DIR / "weekly_short_2_trending.mp4",
        "label_ar": "قصة ChatGPT & Google — حالة سوق",
        "smoke_cuts": ["short_2_c01", "short_2_c29"],
    },
}

BEAT_LABELS: Dict[str, str] = {
    "S1_HOOK_Q": "THE EXECUTIVE TRAP // سؤال لكل مدير",
    "S1_HOOK_TWIST": "REALITY CHECK // واقع السوق",
    "S1_MINTZBERG_INTRO": "HENRY MINTZBERG // هنري مينتزبرج",
    "S1_DELIBERATE_EMERGENT": "STRATEGY MATRIX // نوعين استراتيجية",
    "S1_THESIS_3ACTIONS": "ACTION PLAN // ٣ خطوات عملية",
    "S1_RULE1_SACRED": "RULE 01 // اكسر الخطة المقدسة",
    "S1_RULE2_SIGNALS": "RULE 02 // إشارات الزبون",
    "S1_RULE3_80_20": "RULE 03 // قاعدة 80 / 20",
    "S1_CTA_HONDA": "HONDA 1959 // الحلقة الأولى",
    "S2_HOOK_SURPRISE": "AI PLOT TWIST // حدوتة OpenAI",
    "S2_HOOK_B2B_ACCIDENT": "ORIGIN STORY // مشروع جانبي",
    "S2_DELIBERATE_NOV2022": "BOARDROOM PLAN // خطة ٢٠٢٢",
    "S2_COMPETITION_PROMPT": "THE TURNING POINT // نقطة التحول",
    "S2_ZERO_MARKETING": "$0 LAUNCH // من غير دعاية",
    "S2_GOOGLE_PARALYSIS": "GOOGLE PARALYSIS // شلل العملاق",
    "S2_VIRAL_EXPLOSION": "5 DAYS -> 2 MONTHS // انفجار السوق",
    "S2_EMERGENT_PIVOT": "EMERGENT PIVOT // قلب الترابيزة",
    "S2_MIRROR_QUESTION": "YOUR TURN // السؤال ليك",
    "S2_CTA_HONDA": "HONDA 1959 // الحلقة الأولى",
}

GOLD_KEYWORDS = {
    "Deliberate", "Emergent", "Strategy", "Henry", "Mintzberg", "ChatGPT", "OpenAI",
    "B2B", "R&D", "Google", "Secondary", "Product", "80/20", "100M", "1M", "$0",
    "المتعمدة", "الطارئة", "مينتزبرج", "الزبون", "الشارع", "المقدسة", "طوق", "النجاة",
    "سماوي", "أسبوعين", "جوجل", "هوندا", "١٩٥٩", "الترابيزة", "الكومنت", "كومنت",
    "100%", "١٠٠", "مليارات", "الكنز", "العميل",
}
CRIMSON_KEYWORDS = {
    "سجن", "غلط", "بتتحرق", "يتحرق", "كارثة", "الكارثة", "تفضى", "نخرج", "تقع",
    "الطوارئ", "قافلة", "قافل", "خايف", "تضحك", "فخ", "الحيطة", "متطلعش",
}

# Bottom Obsidian gradient keeping lower denim jeans out of frame and anchoring lower captions
_Y_NORM = np.linspace(0.0, 1.0, OUT_H, dtype=np.float32)[:, None]
_BOTTOM_OBS_ALPHA = np.clip((_Y_NORM - 0.83) / 0.14, 0.0, 0.94)[:, :, None]  # (1920, 1, 1)
_BOTTOM_OBS_BGR = np.array([[[10.0, 13.0, 5.0]]], dtype=np.float32)  # #050D0A Obsidian in BGR

STRUCTURED_CARDS: Dict[str, Dict[str, Any]] = {
    "S1_MINTZBERG_INTRO": {
        "kicker": "FRAMEWORK // هنري مينتزبرج",
        "title": "خطة المكتب vs واقع السوق",
        "col_left_lbl": "DELIBERATE",
        "col_left_val": "خطة متعمدة",
        "col_right_lbl": "EMERGENT",
        "col_right_val": "خطة طارئة",
        "accent": "gold",
    },
    "S1_DELIBERATE_EMERGENT": {
        "kicker": "MINTZBERG STRATEGY MATRIX",
        "title": "الخطة الطارئة بتصنع الفرق",
        "col_left_lbl": "في المكتب",
        "col_left_val": "ورق واجتماعات",
        "col_right_lbl": "من قلب السوق",
        "col_right_val": "فرصة أو خطر",
        "accent": "gold",
    },
    "S1_THESIS_3ACTIONS": {
        "kicker": "PROTECT YOUR TEAM // الخطة مش سجن",
        "title": "٣ قواعد عملية للشركات",
        "col_left_lbl": "القاعدة ١",
        "col_left_val": "اكسر القداسة",
        "col_right_lbl": "القاعدة ٢ و ٣",
        "col_right_val": "الزبون + 80/20",
        "accent": "crimson",
    },
    "S1_RULE1_SACRED": {
        "kicker": "RULE 01 // القاعدة الأولى",
        "title": "اكسر فخ الخطة المقدسة",
        "col_left_lbl": "المشكلة",
        "col_left_val": "تجميل الباوربوينت",
        "col_right_lbl": "الحل",
        "col_right_val": "الولاء للشركة",
        "accent": "crimson",
    },
    "S1_RULE2_SIGNALS": {
        "kicker": "RULE 02 // القاعدة الثانية",
        "title": "ارصد إشارات الزبون الغريبة",
        "col_left_lbl": "الأداة",
        "col_left_val": "قائمة أسبوعية",
        "col_right_lbl": "الهدف",
        "col_right_val": "Secondary Product",
        "accent": "gold",
    },
    "S1_RULE3_80_20": {
        "kicker": "RULE 03 // توزيع رأس المال",
        "title": "قاعدة 80 / 20 للتجارب",
        "col_left_lbl": "80% CORE",
        "col_left_val": "الخطة الأساسية",
        "col_right_lbl": "20% LAB",
        "col_right_val": "تجربة أسبوعين",
        "accent": "gold",
    },
    "S1_CTA_HONDA": {
        "kicker": "CASE STUDY // EPISODE 01",
        "title": "هوندا في أمريكا ١٩٥٩",
        "col_left_lbl": "الخطة الأصلية",
        "col_left_val": "موتوسيكلات ثقيلة",
        "col_right_lbl": "السوق اختار",
        "col_right_val": "Super Cub 50cc",
        "accent": "crimson",
    },
    "S2_HOOK_B2B_ACCIDENT": {
        "kicker": "CASE DOSSIER // NOV 2022",
        "title": "ChatGPT مكانش الخطة أصلاً",
        "col_left_lbl": "CORE BUSINESS",
        "col_left_val": "B2B APIs للشركات",
        "col_right_lbl": "MARKETING SPEND",
        "col_right_val": "$0 إعلانات",
        "accent": "gold",
    },
    "S2_DELIBERATE_NOV2022": {
        "kicker": "BOARDROOM PLAN // 2022",
        "title": "Deliberate Strategy: B2B فقط",
        "col_left_lbl": "المتفق عليه",
        "col_left_val": "APIs للمبرمجين",
        "col_right_lbl": "الجانب المهمل",
        "col_right_val": "تجربة تيم صغير",
        "accent": "gold",
    },
    "S2_ZERO_MARKETING": {
        "kicker": "LOW-EGO LAUNCH // إطلاق صامت",
        "title": "بوست صغير على Blog فقط",
        "col_left_lbl": "حفلة إطلاق",
        "col_left_val": "٠$ / لا يوجد ❌",
        "col_right_lbl": "الهدف",
        "col_right_val": "اختبار أخطاء",
        "accent": "gold",
    },
    "S2_GOOGLE_PARALYSIS": {
        "kicker": "RIVAL PARALYSIS // شلل المنافس",
        "title": "Google كان عندها الموديل وقفلته!",
        "col_left_lbl": "OPEN AI",
        "col_left_val": "نزلت تجرب في السوق",
        "col_right_lbl": "GOOGLE",
        "col_right_val": "خايفة على السمعة",
        "accent": "crimson",
    },
    "S2_VIRAL_EXPLOSION": {
        "kicker": "FORENSIC GROWTH BRIDGE // انفجار السوق",
        "title": "أسرع منتج نمواً في تاريخ البشرية",
        "col_left_lbl": "5 DAYS // ٥ أيام",
        "col_left_val": "1M USERS",
        "col_right_lbl": "2 MONTHS // شهرين",
        "col_right_val": "100M USERS",
        "accent": "crimson",
    },
    "S2_EMERGENT_PIVOT": {
        "kicker": "EMERGENT PIVOT // قلب الترابيزة",
        "title": "السوق خلق موجة بمئات المليارات",
        "col_left_lbl": "قرار الإدارة",
        "col_left_val": "تحويل الميزانية",
        "col_right_lbl": "النتيجة",
        "col_right_val": "طوارئ في Google",
        "accent": "gold",
    },
    "S2_CTA_HONDA": {
        "kicker": "HISTORY REPEATS // الحلقة الأولى",
        "title": "نفس درس هوندا ١٩٥٩",
        "col_left_lbl": "السر",
        "col_left_val": "فكرة من العميل",
        "col_right_lbl": "الحلقة الكاملة",
        "col_right_val": "اللينك في أول كومنت",
        "accent": "crimson",
    },
}


def _file_to_data_uri(path: Path) -> str:
    ext = path.suffix.lower().lstrip(".")
    mime = "font/ttf" if ext == "ttf" else f"image/{ext}"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def _split_caption_chunks(text: str, total_dur: float) -> List[Tuple[str, float, float]]:
    """Split spoken Arabic sentence into punchy 2-6 word Subtitle chunks timed proportionally."""
    words = text.strip().split()
    if len(words) <= 6 or total_dur < 2.2:
        return [(text.strip(), 0.0, total_dur)]
    n_chunks = 2 if len(words) <= 13 else 3
    per_chunk = max(3, math.ceil(len(words) / n_chunks))
    chunks: List[str] = [" ".join(words[i : i + per_chunk]) for i in range(0, len(words), per_chunk)]
    if len(chunks[-1].split()) <= 2 and len(chunks) >= 2:
        chunks[-2] = f"{chunks[-2]} {chunks[-1]}"
        chunks.pop()
    char_lens = [max(4, len(c)) for c in chunks]
    tot_chars = float(sum(char_lens))
    out: List[Tuple[str, float, float]] = []
    cur = 0.0
    for idx, (chunk, clen) in enumerate(zip(chunks, char_lens)):
        dur = (total_dur - cur) if idx == len(chunks) - 1 else round(total_dur * (clen / tot_chars), 3)
        out.append((chunk, cur, cur + dur))
        cur += dur
    return out


def _highlight_arabic_html(text: str) -> str:
    """Wrap key business/emotion tokens cleanly in gold or crimson highlight spans (RTL-safe)."""
    tokens = text.split()
    parts: List[str] = []
    highlighted = 0
    for tok in tokens:
        # Strip Arabic & Latin punctuation (\u060C=، \u061B=؛ \u061F=؟) before keyword matching
        clean = re.sub(r"[\u060C\u061B\u061F.,!?:;\"'«»()\[\]\-]", "", tok)
        esc = html.escape(tok)
        if any(k in clean for k in CRIMSON_KEYWORDS) and highlighted < 3:
            parts.append(f'<span class="hl-red">{esc}</span>')
            highlighted += 1
        elif (clean in GOLD_KEYWORDS or re.search(r"^(80|20|100M|1M|5|٥|١٩٥٩|\$0)", clean)) and highlighted < 3:
            parts.append(f'<span class="hl-gold">{esc}</span>')
            highlighted += 1
        else:
            parts.append(esc)
    return " ".join(parts)


def _compute_timeline_plan(edl: Dict[str, Any], sync_offset: float) -> Tuple[List[Dict[str, Any]], float]:
    """Lock integer 30fps hard video seams while preserving exact sample-level A/V sync."""
    cuts = edl["cuts"]
    n = len(cuts)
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
    # End seam snapped cleanly to frame grid matching spoken audio tail
    end_tl = round(t_aud * FPS) / float(FPS)
    seams.append(end_tl)

    planned: List[Dict[str, Any]] = []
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
            "orig_tl_mid": round((tl_v_start + tl_v_end) / 2.0, 4),
            "n_frames": n_frames,
            "a_tl_start": round(a_tl_start, 4),
            "v_src_start": round(v_src_start, 4),
        })
    return planned, round(sum(p["n_frames"] for p in planned) / float(FPS), 4)


def _stitch_and_master_audio(
    ffmpeg_exe: str,
    audio_src: Path,
    planned_cuts: List[Dict[str, Any]],
    spoken_total_sec: float,
    out_dir: Path,
    short_key: str,
) -> Tuple[Path, Dict[str, float]]:
    """Decode studio mic stem once, stitch cuts with equal-power crossfades, and master to -14 LUFS."""
    raw_cmd = [
        ffmpeg_exe, "-v", "error", "-i", str(audio_src),
        "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "pipe:1"
    ]
    pcm = np.frombuffer(subprocess.run(raw_cmd, capture_output=True, check=True).stdout, dtype=np.float32)

    tot_samples = max(1, int(round(spoken_total_sec * SR)))
    mix = np.zeros(tot_samples, dtype=np.float64)
    w_sum = np.zeros(tot_samples, dtype=np.float64)

    for i, c in enumerate(planned_cuts):
        s_in = max(0, min(len(pcm) - 1, int(round(c["audio_in_sec"] * SR))))
        s_out = max(s_in + 1, min(len(pcm), int(round(c["audio_out_sec"] * SR))))
        seg = pcm[s_in:s_out].astype(np.float64).copy()

        dst_0 = max(0, int(round(c["a_tl_start"] * SR)))
        if i == 0:
            fi = min(int(0.020 * SR), len(seg) // 4)
            if fi > 1:
                seg[:fi] *= np.sin(np.linspace(0.0, math.pi / 2.0, fi))

        if i > 0 and c["audio_xfade_ms"] > 0:
            xf_samp = min(int(round((c["audio_xfade_ms"] / 1000.0) * SR)), len(seg) // 2)
            if xf_samp > 4 and dst_0 + xf_samp <= tot_samples:
                t_curve = np.linspace(0.0, math.pi / 2.0, xf_samp)
                # Equal-power sine fade-in on incoming cut, cosine fade-out on existing mix tail
                mix[dst_0 : dst_0 + xf_samp] *= np.cos(t_curve)
                seg[:xf_samp] *= np.sin(t_curve)

        if i == len(planned_cuts) - 1:
            fo = min(int(0.045 * SR), len(seg) // 4)
            if fo > 1:
                seg[-fo:] *= np.cos(np.linspace(0.0, math.pi / 2.0, fo))

        dst_1 = min(tot_samples, dst_0 + len(seg))
        copy_n = max(0, dst_1 - dst_0)
        if copy_n > 0:
            mix[dst_0:dst_1] += seg[:copy_n]
            w_sum[dst_0:dst_1] = 1.0

    # Gentle soft safety headroom before loudnorm so +0.6dBTP raw peaks never clip int16
    mix = np.clip(mix * 0.85, -0.99, 0.99)
    pcm_i16 = (mix * 32767.0).astype(np.int16)

    raw_wav = out_dir / f"{short_key}_stitched_raw.wav"
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm_i16.tobytes())

    master_wav = out_dir / f"{short_key}_master.wav"
    pre_chain = "highpass=f=85,acompressor=threshold=-18dB:ratio=2.4:attack=10:release=120:makeup=1dB"
    p1 = subprocess.run(
        [
            ffmpeg_exe, "-y", "-hide_banner", "-i", str(raw_wav),
            "-af", f"{pre_chain},loudnorm=I=-13.7:TP=-1.5:LRA=7.0:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True, text=True, check=True,
    )
    m = re.search(r"\{[\s\S]*\"input_i\"[\s\S]*\}", p1.stderr)
    if not m:
        raise RuntimeError(f"loudnorm pass 1 JSON not found for {short_key}: {p1.stderr[-400:]}")
    stats = json.loads(m.group(0))

    p2_af = (
        f"{pre_chain},"
        f"loudnorm=I=-13.7:TP=-1.5:LRA=7.0:linear=true:"
        f"measured_I={stats['input_i']}:measured_LRA={stats['input_lra']}:"
        f"measured_TP={stats['input_tp']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']},"
        f"alimiter=limit=0.841:level=false:attack=3:release=50"
    )
    subprocess.run(
        [
            ffmpeg_exe, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(raw_wav), "-af", p2_af, "-ac", "2", "-ar", str(SR),
            str(master_wav),
        ],
        check=True,
    )

    eb = subprocess.run(
        [ffmpeg_exe, "-hide_banner", "-i", str(master_wav), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    lufs_vals = re.findall(r"I:\s*([-\d.]+)\s*LUFS", eb.stderr)
    tp_vals = re.findall(r"Peak:\s*([-\d.]+)\s*dBFS", eb.stderr)
    cur_lufs = float(lufs_vals[-1]) if lufs_vals else -14.0
    cur_tp = float(tp_vals[-1]) if tp_vals else -1.5

    # Closed-loop trim so integrated loudness hits -14.0 LUFS (±0.25 LU) with ceiling <= -1.5 dBFS
    for _ in range(2):
        delta_db = -14.0 - cur_lufs
        if abs(delta_db) <= 0.25 and cur_tp <= -1.5:
            break
        if cur_tp > -1.5 and delta_db > (-1.5 - cur_tp):
            delta_db = min(delta_db, -1.6 - cur_tp)
        trim_wav = master_wav.with_name(f"{master_wav.stem}_trim.wav")
        subprocess.run(
            [
                ffmpeg_exe, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(master_wav),
                "-af", f"volume={delta_db:+.2f}dB,alimiter=limit=0.841:level=false:attack=3:release=50",
                "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le",
                str(trim_wav),
            ],
            check=True,
        )
        trim_wav.replace(master_wav)
        eb = subprocess.run(
            [ffmpeg_exe, "-hide_banner", "-i", str(master_wav), "-af", "ebur128=peak=true", "-f", "null", "-"],
            capture_output=True, text=True, check=True,
        )
        lufs_vals = re.findall(r"I:\s*([-\d.]+)\s*LUFS", eb.stderr)
        tp_vals = re.findall(r"Peak:\s*([-\d.]+)\s*dBFS", eb.stderr)
        cur_lufs = float(lufs_vals[-1]) if lufs_vals else cur_lufs
        cur_tp = float(tp_vals[-1]) if tp_vals else cur_tp

    return master_wav, {
        "master_lufs": cur_lufs,
        "master_peak_dbfs": cur_tp,
    }


def _find_browser_exe() -> Optional[Path]:
    for c in (
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    ):
        if c.exists():
            return c
    return None


def _build_overlay_html(font_css: str, body_html: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8" />
<style>
{font_css}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 1080px; height: 1920px; background: transparent;
  overflow: hidden; font-family: 'HawadeetCairo', sans-serif;
  color: #F8FAFC;
}}
.brand-pill {{
  position: absolute; top: 38px; right: 56px;
  display: flex; align-items: center; gap: 10px; direction: ltr;
  background: rgba(5, 13, 10, 0.86);
  border: 2px solid #F59E0B; border-radius: 999px;
  padding: 8px 22px; font-size: 24px; font-weight: 900;
  letter-spacing: 0.04em; color: #F8FAFC;
  box-shadow: 0 8px 24px rgba(0,0,0,0.45);
}}
.brand-pill .em {{ color: #10B981; }}
.brand-pill .gd {{ color: #F59E0B; }}
.depth-box {{
  position: absolute; top: 122px; left: 54px; right: 54px; max-height: 365px;
  text-align: center;
}}
.depth-kicker {{
  display: inline-block; font-size: 23px; font-weight: 900; letter-spacing: 0.08em;
  color: #050D0A; background: #F59E0B; padding: 6px 22px; border-radius: 999px;
  margin-bottom: 14px; direction: ltr;
}}
.depth-title {{
  font-size: 76px; line-height: 1.16; font-weight: 900; color: #F8FAFC;
  text-shadow: 0 10px 30px rgba(0,0,0,0.85), 0 0 28px rgba(245,158,11,0.35);
}}
.depth-title.gold {{ color: #FACC15; }}
.card-box {{
  position: absolute; top: 112px; left: 54px; right: 54px; max-height: 375px;
  background: linear-gradient(145deg, rgba(8,28,21,0.95), rgba(5,13,10,0.96));
  border: 2.5px solid #F59E0B; border-radius: 26px;
  padding: 20px 28px; box-shadow: 0 18px 46px rgba(0,0,0,0.65);
}}
.card-box.crimson {{ border-color: #DC2626; }}
.card-kicker {{
  font-size: 21px; font-weight: 900; letter-spacing: 0.08em;
  color: #F59E0B; direction: ltr; text-align: right; margin-bottom: 4px;
}}
.card-box.crimson .card-kicker {{ color: #F87171; }}
.card-title {{
  font-size: 40px; font-weight: 900; color: #FFFFFF; line-height: 1.18;
  margin-bottom: 16px;
}}
.cols {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
.col {{
  background: rgba(5,13,10,0.72); border: 1.5px solid rgba(245,158,11,0.45);
  border-radius: 16px; padding: 12px 16px; text-align: center;
}}
.col-r {{ border-color: rgba(16,185,129,0.65); background: rgba(27,77,62,0.45); }}
.card-box.crimson .col-r {{ border-color: rgba(220,38,38,0.85); background: rgba(127,29,29,0.42); }}
.col-lbl {{ font-size: 20px; font-weight: 700; color: #94A3B8; direction: ltr; margin-bottom: 4px; }}
.col-val {{ font-size: 32px; font-weight: 900; color: #FACC15; line-height: 1.2; }}
.col-r .col-val {{ color: #FFFFFF; }}
.stamp-box {{
  position: absolute; top: 132px; left: 74px; right: 74px; max-height: 350px;
  text-align: center;
}}
.stamp-badge {{
  display: inline-block; border: 4px solid #DC2626; color: #FCA5A5;
  background: rgba(220,38,38,0.18); border-radius: 18px;
  padding: 10px 28px; font-size: 28px; font-weight: 900; letter-spacing: 0.06em;
  transform: rotate(-2deg); margin-bottom: 12px;
}}
.stamp-sub {{
  font-size: 56px; font-weight: 900; color: #FACC15;
  text-shadow: 0 8px 24px rgba(0,0,0,0.9);
}}
.cap-wrap {{
  position: absolute; top: 1300px; left: 60px; right: 120px; height: 270px;
  display: flex; flex-direction: column; justify-content: center; align-items: center;
}}
.cap-echo {{
  font-size: 46px; font-weight: 900; color: rgba(250,204,21,0.28);
  transform: translateY(10px); text-align: center; line-height: 1.2;
}}
.cap-pill {{
  background: rgba(5, 13, 10, 0.88);
  border-right: 7px solid #F59E0B;
  border-left: 1.5px solid rgba(245,158,11,0.45);
  border-top: 1.5px solid rgba(245,158,11,0.35);
  border-bottom: 1.5px solid rgba(245,158,11,0.35);
  border-radius: 20px; padding: 16px 28px;
  font-size: 46px; font-weight: 900; line-height: 1.32;
  text-align: center; color: #FFFFFF;
  box-shadow: 0 14px 36px rgba(0,0,0,0.72);
}}
.hl-gold {{
  display: inline-block; background: #FACC15; color: #050D0A;
  padding: 0 12px; border-radius: 10px; margin: 0 3px;
}}
.hl-red {{
  display: inline-block; background: #DC2626; color: #FFFFFF;
  padding: 0 12px; border-radius: 10px; margin: 0 3px;
}}
</style>
</head>
<body>
{body_html}
</body>
</html>"""


def _render_all_overlays(
    short_key: str,
    planned_cuts: List[Dict[str, Any]],
    fx_schedule: List[Dict[str, Any]],
    out_dir: Path,
    only_cut_ids: Optional[set] = None,
) -> Tuple[Dict[str, np.ndarray], Dict[str, List[Tuple[np.ndarray, float, float]]]]:
    """Render all Z1 behind-host FX PNGs and Z3 front-host Arabic caption PNGs in one browser pass."""
    from playwright.sync_api import sync_playwright

    font_path = ROOT_DIR / "assets" / "fonts" / "Cairo-Black.ttf"
    bold_path = ROOT_DIR / "assets" / "fonts" / "Cairo-Bold.ttf"
    font_css = (
        f"@font-face {{ font-family: 'HawadeetCairo'; src: url('{_file_to_data_uri(font_path)}') format('truetype'); font-weight: 900; }}"
        f"@font-face {{ font-family: 'HawadeetCairo'; src: url('{_file_to_data_uri(bold_path)}') format('truetype'); font-weight: 700; }}"
    )
    ov_dir = out_dir / "overlays"
    ov_dir.mkdir(parents=True, exist_ok=True)
    if only_cut_ids is None:
        for old_png in ov_dir.glob("*.png"):
            old_png.unlink()

    # Determine which FX blocks overlap only_cut_ids (for fast smoke test)
    needed_fx_ids: set = set()
    needed_card_tags: set = set()
    for c in planned_cuts:
        if only_cut_ids and c["cut_id"] not in only_cut_ids:
            continue
        if c["beat_tag"] in ("S2_VIRAL_EXPLOSION",):
            needed_card_tags.add(c["beat_tag"])
        for fx in fx_schedule:
            if fx["first_cut"] != "ENDSCREEN" and fx["t_start_sec"] <= c["orig_tl_mid"] <= fx["t_end_sec"]:
                needed_fx_ids.add(fx["effect_id"])

    z1_specs: List[Tuple[str, Path, str]] = []
    brand_html = '<div class="brand-pill"><span class="em">BUSINESS</span><span class="gd">حواديت</span></div>'

    def _card_html_for_tag(btag: str, mode: str, fallback_title: str) -> str:
        card = STRUCTURED_CARDS.get(btag)
        if card and (mode != "DEPTH_TYPOGRAPHY_CUTOUT" or btag == "S2_VIRAL_EXPLOSION"):
            cls = " crimson" if card.get("accent") == "crimson" else ""
            return (
                f"{brand_html}"
                f'<div class="card-box{cls}">'
                f'<div class="card-kicker">{html.escape(card["kicker"])}</div>'
                f'<div class="card-title">{html.escape(card["title"])}</div>'
                f'<div class="cols">'
                f'<div class="col"><div class="col-lbl">{html.escape(card["col_left_lbl"])}</div><div class="col-val">{html.escape(card["col_left_val"])}</div></div>'
                f'<div class="col col-r"><div class="col-lbl">{html.escape(card["col_right_lbl"])}</div><div class="col-val">{html.escape(card["col_right_val"])}</div></div>'
                f'</div></div>'
            )
        if card and mode == "DEPTH_TYPOGRAPHY_CUTOUT":
            return (
                f"{brand_html}"
                f'<div class="depth-box">'
                f'<div class="depth-kicker">{html.escape(card["kicker"])}</div>'
                f'<div class="depth-title gold">{html.escape(card["title"])}</div>'
                f'</div>'
            )
        if mode == "BRIDGE_CASE_STAMP":
            return (
                f"{brand_html}"
                f'<div class="stamp-box">'
                f'<div class="stamp-badge">CASE ARCHIVE // EPISODE 01</div>'
                f'<div class="stamp-sub">{html.escape(fallback_title)}</div>'
                f'</div>'
            )
        kicker_lbl = BEAT_LABELS.get(btag, btag)
        return (
            f"{brand_html}"
            f'<div class="depth-box">'
            f'<div class="depth-kicker">{html.escape(kicker_lbl)}</div>'
            f'<div class="depth-title">{html.escape(fallback_title)}</div>'
            f'</div>'
        )

    for fx in fx_schedule:
        if fx["first_cut"] == "ENDSCREEN":
            continue
        eid = fx["effect_id"]
        if only_cut_ids and eid not in needed_fx_ids:
            continue
        png_p = ov_dir / f"z1_{eid}.png"
        mode = fx["mode"]
        btag = fx["beat_tag"]
        short_title = fx["caption_chunk"].split("•")[0].strip()
        z1_specs.append((eid, png_p, _build_overlay_html(font_css, _card_html_for_tag(btag, mode, short_title))))

    # Also ensure dedicated forensic card overlays render for pinned beat tags (e.g. S2_VIRAL_EXPLOSION)
    for btag in sorted(needed_card_tags):
        cid_key = f"card_{btag}"
        png_p = ov_dir / f"z1_{cid_key}.png"
        z1_specs.append((cid_key, png_p, _build_overlay_html(font_css, _card_html_for_tag(btag, "SPLIT_MATRIX_CARD", ""))))

    z3_specs: List[Tuple[str, int, Path, str, float, float]] = []
    for c in planned_cuts:
        cid = c["cut_id"]
        if only_cut_ids and cid not in only_cut_ids:
            continue
        is_echo = c["effect_hint"] == "KINETIC_EMPHASIS_REPEAT"
        cut_dur = c["n_frames"] / float(FPS)
        sub_chunks = _split_caption_chunks(c["verbatim_text"], cut_dur)
        for p_idx, (chunk_txt, s_rel, e_rel) in enumerate(sub_chunks):
            png_p = ov_dir / f"z3_{cid}_p{p_idx}.png"
            echo_html = f'<div class="cap-echo">{html.escape(chunk_txt)}</div>' if is_echo else ""
            body = (
                f'<div class="cap-wrap">{echo_html}'
                f'<div class="cap-pill">{_highlight_arabic_html(chunk_txt)}</div>'
                f'</div>'
            )
            z3_specs.append((cid, p_idx, png_p, _build_overlay_html(font_css, body), s_rel, e_rel))

    browser_exe = _find_browser_exe()
    with sync_playwright() as pw:
        launch_kw: Dict[str, Any] = {
            "headless": True,
            "args": ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"],
            "timeout": 20000,
        }
        if browser_exe:
            launch_kw["executable_path"] = str(browser_exe)
        browser = pw.chromium.launch(**launch_kw)
        try:
            page = browser.new_page(viewport={"width": OUT_W, "height": OUT_H}, device_scale_factor=1)
            for _, png_p, html_str in z1_specs:
                page.set_content(html_str, wait_until="load")
                page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
                page.screenshot(path=str(png_p), type="png", omit_background=True)
            for _, _, png_p, html_str, _, _ in z3_specs:
                page.set_content(html_str, wait_until="load")
                page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
                page.screenshot(path=str(png_p), type="png", omit_background=True)
        finally:
            browser.close()

    def _prep_ov(bgra: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        return np.ascontiguousarray(bgra[:, :, :3]), (bgra[:, :, 3].astype(np.float32) / 255.0)

    z1_imgs: Dict[str, Tuple[np.ndarray, np.ndarray]] = {}
    for eid, png_p, _ in z1_specs:
        z1_imgs[eid] = _prep_ov(cv2.imread(str(png_p), cv2.IMREAD_UNCHANGED))

    z3_imgs: Dict[str, List[Tuple[Tuple[np.ndarray, np.ndarray], float, float]]] = {}
    for cid, _, png_p, _, s_rel, e_rel in z3_specs:
        prepped = _prep_ov(cv2.imread(str(png_p), cv2.IMREAD_UNCHANGED))
        z3_imgs.setdefault(cid, []).append((prepped, s_rel, e_rel))

    return z1_imgs, z3_imgs


def _compute_crop_params(cut: Dict[str, Any]) -> Tuple[int, int, int, int]:
    """Compute lossless 4K source crop box preserving top 38% clear headroom & cropping denim hem."""
    scale = float(cut["scale_factor"])
    cw = int(round(SRC_W / scale)) & ~1
    ch = int(round(SRC_H / scale)) & ~1

    pose_cx = float((cut.get("pose_in") or {}).get("face_cx_pct", 47.0))
    # Gently bias crop horizontally toward host center
    cx_px = int(round(SRC_W * ((pose_cx * 0.55 + 48.0 * 0.45) / 100.0)))
    x0 = max(0, min(SRC_W - cw, cx_px - cw // 2)) & ~1

    # Negative crop_focus_y_offset_pct lifts crop window UPWARD in source image so bottom jeans crop out
    y_shift = int(round((abs(float(cut.get("crop_focus_y_offset_pct", -3.5))) / 100.0) * SRC_H))
    y0 = max(0, min(SRC_H - ch, (SRC_H - ch) // 2 - y_shift)) & ~1
    return cw, ch, x0, y0


def _decode_cut_frames(ffmpeg_exe: str, video_src: Path, cut: Dict[str, Any]) -> List[np.ndarray]:
    cw, ch, x0, y0 = _compute_crop_params(cut)
    n_target = int(cut["n_frames"])
    # Decode with small safety duration buffer and take exact n_target frames
    dur_probe = (n_target / float(FPS)) + 0.15
    cmd = [
        ffmpeg_exe, "-v", "error",
        "-ss", f"{cut['v_src_start']:.3f}",
        "-t", f"{dur_probe:.3f}",
        "-i", str(video_src),
        "-vf", f"fps={FPS},crop={cw}:{ch}:{x0}:{y0},scale={OUT_W}:{OUT_H}:flags=bicubic",
        "-frames:v", str(n_target),
        "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1",
    ]
    buf = subprocess.run(cmd, capture_output=True, check=True).stdout
    fb = OUT_W * OUT_H * 3
    n_got = len(buf) // fb
    frames = []
    if n_got > 0:
        arr = np.frombuffer(buf[: n_got * fb], dtype=np.uint8).reshape(n_got, OUT_H, OUT_W, 3)
        frames = [arr[i].copy() for i in range(n_got)]
    while len(frames) < n_target and frames:
        frames.append(frames[-1].copy())
    return frames[:n_target]


def _locate_head_and_crown(
    frame_360: np.ndarray,
    mask_360_u8: Optional[np.ndarray] = None,
) -> Tuple[int, int]:
    """Locate host face midline cx and true bald crown row crown_y, ignoring upper-left pot."""
    sh, sw = frame_360.shape[:2]
    ycc = cv2.cvtColor(frame_360, cv2.COLOR_BGR2YCrCb)
    Cr = ycc[:, :, 1]

    # Cheek/brow band [0.46..0.56] strictly below hanging pot: find midline cx
    y_b0, y_b1 = int(sh * 0.46), int(sh * 0.56)
    x_b0, x_b1 = int(sw * 0.35), int(sw * 0.65)
    warm_face = Cr[y_b0:y_b1, x_b0:x_b1] >= 132
    if mask_360_u8 is not None:
        warm_face = warm_face & (mask_360_u8[y_b0:y_b1, x_b0:x_b1] >= 64)
    _, xs_fb = np.where(warm_face)
    cx = (x_b0 + int(np.median(xs_fb))) if len(xs_fb) > 30 else int(sw * 0.51)

    if mask_360_u8 is not None:
        # Right-of-center strip [cx : cx+32] completely avoids the upper-left woven planter
        strip_x1 = min(sw, cx + 32)
        for y in range(int(sh * 0.37), int(sh * 0.50)):
            if (mask_360_u8[y : y + 4, cx:strip_x1] >= 64).sum() >= 36:
                return cx, y
        return cx, int(sh * 0.425)

    # Fallback when called without mask: check skin density inside narrow right-of-center strip
    for y in range(int(sh * 0.38), int(sh * 0.50)):
        sub = ycc[y : y + 4, cx : min(sw, cx + 28)]
        if ((sub[:, :, 0] > 80) & (sub[:, :, 1] >= 134) & (sub[:, :, 2] <= 125)).sum() >= 40:
            return cx, y
    return cx, int(sh * 0.425)


def _clean_human_mask(mask_small_u8: np.ndarray, frame_360: np.ndarray) -> np.ndarray:
    """Prune hanging basket pot above crown, grey armchair wings, foliage & small islands."""
    sh, sw = mask_small_u8.shape[:2]
    m = mask_small_u8.copy()
    m[m < 32] = 0

    cx, crown_y = _locate_head_and_crown(frame_360, m)
    m[:crown_y, :] = 0
    if crown_y + 3 < sh:
        m[crown_y : crown_y + 3] = (
            m[crown_y : crown_y + 3].astype(np.float32)
            * np.array([[0.28], [0.64], [0.90]], dtype=np.float32)
        ).astype(np.uint8)

    # Bilateral cranium clamp over upper forehead [crown_y..crown_y+36]:
    # Right side of crown is pot-free, so mirror-clamp the pot-contaminated left side.
    for dy in range(0, 36):
        y = crown_y + dy
        if y >= sh:
            break
        r_cols = np.where(m[y, cx : min(sw, cx + 65)] >= 64)[0]
        half_w = int(r_cols.max()) + 4 if len(r_cols) else (10 + dy)
        half_w = min(half_w, int(16 + dy * 1.15))
        l_lim = max(0, cx - half_w)
        m[y, :l_lim] = 0

    # Suppress cool pale-grey armchair cushion outside inner face oval (preserves dark shirt + all warm skin)
    ycc = cv2.cvtColor(frame_360, cv2.COLOR_BGR2YCrCb)
    B = frame_360[:, :, 0].astype(np.int16)
    G = frame_360[:, :, 1].astype(np.int16)
    R = frame_360[:, :, 2].astype(np.int16)
    Y, Cr, Cb = ycc[:, :, 0], ycc[:, :, 1], ycc[:, :, 2]

    cool_chair = (Y >= 96) & ((Cr <= 130) | (B >= R - 2)) & ((Cr < 134) | (Cb >= 126))
    yy, xx = np.ogrid[:sh, :sw]
    inner_face = (
        ((xx - cx) ** 2 / max(1.0, (sw * 0.13) ** 2))
        + ((yy - (crown_y + int(sh * 0.10))) ** 2 / max(1.0, (sh * 0.11) ** 2))
    ) <= 1.0
    cool_chair[inner_face] = False
    m[cool_chair] = 0

    # Remove green plant foliage overlapping background behind ears/neck (upper 65%)
    green_leaf = ((G - R) > 4) & ((G - B) > 4)
    green_leaf[int(sh * 0.65) :, :] = False
    m[green_leaf] = 0

    bin_m = (m >= 52).astype(np.uint8)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(bin_m, connectivity=8)
    if n > 1:
        largest = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        m = (m * (labels == largest).astype(np.uint8)).astype(np.uint8)

    # Slight erosion reduces bright outline halo before soft 0.9px blur
    m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), iterations=1)
    m = cv2.GaussianBlur(m, (3, 3), 0.9)
    return m


def _new_rembg_session():
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 4
    opts.inter_op_num_threads = 1
    return new_session("u2net_human_seg", sess_options=opts, providers=["CPUExecutionProvider"])


def _compute_cut_mattes(
    frames: List[np.ndarray],
    sess,
    kf_stride: int = 20,
) -> List[np.ndarray]:
    """Run rembg on sparse keyframes (360x640) and warp across intermediate frames via fast DIS flow."""
    n = len(frames)
    if n == 0:
        return []
    sw, sh = 360, 640
    fw, fh = 135, 240

    kf_indices = sorted(set(list(range(0, n, kf_stride)) + [n - 1]))
    kf_masks: Dict[int, np.ndarray] = {}
    frames_360 = [cv2.resize(f, (sw, sh), interpolation=cv2.INTER_AREA) for f in frames]
    small_grays = [cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (fw, fh), interpolation=cv2.INTER_AREA) for f in frames_360]

    for k in kf_indices:
        small_rgb = cv2.cvtColor(frames_360[k], cv2.COLOR_BGR2RGB)
        rgba = np.array(remove(Image.fromarray(small_rgb), session=sess))
        kf_masks[k] = _clean_human_mask(rgba[:, :, 3], frames_360[k])

    out_masks: List[Optional[np.ndarray]] = [None] * n
    for k, m in kf_masks.items():
        out_masks[k] = m

    dis = getattr(cv2, "DISOpticalFlow_create", None)
    dis_inst = dis(cv2.DISOPTICAL_FLOW_PRESET_ULTRAFAST) if dis is not None else None
    grid_x, grid_y = np.meshgrid(np.arange(fw, dtype=np.float32), np.arange(fh, dtype=np.float32))

    for seg_i in range(len(kf_indices) - 1):
        k0, k1 = kf_indices[seg_i], kf_indices[seg_i + 1]
        if k1 - k0 <= 1:
            continue
        m0_f = cv2.resize(kf_masks[k0], (fw, fh), interpolation=cv2.INTER_LINEAR).astype(np.float32)
        m1_f = cv2.resize(kf_masks[k1], (fw, fh), interpolation=cv2.INTER_LINEAR).astype(np.float32)
        for idx in range(k0 + 1, k1):
            # Warp from nearest keyframe (cuts flow calls in half with crisp seated-speaker alignment)
            nearest_k, ref_m = (k0, m0_f) if (idx - k0) <= (k1 - idx) else (k1, m1_f)
            if dis_inst is not None:
                flow = dis_inst.calc(small_grays[idx], small_grays[nearest_k], None)
            else:
                flow = cv2.calcOpticalFlowFarneback(
                    small_grays[idx], small_grays[nearest_k], None, 0.5, 2, 11, 2, 5, 1.1, 0
                )
            warped = cv2.remap(
                ref_m, grid_x + flow[:, :, 0], grid_y + flow[:, :, 1],
                cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0,
            )
            m_360 = cv2.resize(np.clip(warped, 0, 255).astype(np.uint8), (sw, sh), interpolation=cv2.INTER_LINEAR)
            # Re-enforce scalp crown clamp using warped mask hint so zero basket edges reappear
            _, cy = _locate_head_and_crown(frames_360[idx], m_360)
            m_360[:cy, :] = 0
            out_masks[idx] = m_360

    smoothed: List[np.ndarray] = []
    for i in range(n):
        acc = out_masks[i].astype(np.float32) * 0.6
        w = 0.6
        if i > 0:
            acc += out_masks[i - 1].astype(np.float32) * 0.2
            w += 0.2
        if i + 1 < n:
            acc += out_masks[i + 1].astype(np.float32) * 0.2
            w += 0.2
        smoothed.append(np.clip(acc / w, 0, 255).astype(np.uint8))
    return smoothed


def _make_bg_gradient(layer_desc: str) -> Tuple[np.ndarray, float]:
    """Generate 1080x1920 uint8 Business حواديت chamber gradient plate + room bokeh blend weight."""
    yy, xx = np.ogrid[:OUT_H, :OUT_W]
    ny = yy.astype(np.float32) / float(OUT_H)
    nx = xx.astype(np.float32) / float(OUT_W)
    rad = np.sqrt((nx - 0.50) ** 2 + ((ny - 0.42) * 1.4) ** 2)
    radial = np.clip(1.0 - rad / 0.85, 0.0, 1.0)

    plate = np.zeros((OUT_H, OUT_W, 3), dtype=np.float32)
    if "Crimson" in layer_desc:
        plate[:, :, 0] = 10.0 + 18.0 * radial
        plate[:, :, 1] = 13.0 + 16.0 * radial
        plate[:, :, 2] = 5.0 + 58.0 * (radial ** 1.6)
        room_w = 0.20
    elif "Dark Emerald" in layer_desc:
        plate[:, :, 0] = 21.0 + 38.0 * radial
        plate[:, :, 1] = 28.0 + 52.0 * radial
        plate[:, :, 2] = 8.0 + 22.0 * radial
        room_w = 0.22
    elif "Gold Rule" in layer_desc:
        plate[:, :, 0] = 14.0 + 12.0 * radial
        plate[:, :, 1] = 22.0 + 26.0 * radial
        plate[:, :, 2] = 10.0 + 34.0 * (radial ** 1.4)
        room_w = 0.24
    else:
        plate[:, :, 0] = 10.0 + 16.0 * radial
        plate[:, :, 1] = 13.0 + 24.0 * radial
        plate[:, :, 2] = 5.0 + 14.0 * radial
        room_w = 0.22
    return np.clip(plate, 0, 255).astype(np.uint8), room_w


def _build_grade_lut(cut_luma_gain: float) -> np.ndarray:
    """Build 256x1x3 uint8 Rec.709 documentary grade LUT for instant C++ cv2.LUT."""
    v = np.arange(256, dtype=np.float32)
    gains = [cut_luma_gain * 0.965, cut_luma_gain * 1.0, cut_luma_gain * 1.032]
    lut = np.zeros((256, 1, 3), dtype=np.uint8)
    for ch, g in enumerate(gains):
        mapped = np.clip((v * g - 128.0) * 1.06 + 128.0, 0.0, 255.0)
        # Mild highlight compression above 230 to keep forehead shiny spot warm & natural
        mapped = np.where(mapped > 228.0, 228.0 + (mapped - 228.0) * 0.65, mapped)
        lut[:, 0, ch] = np.clip(mapped, 0.0, 255.0).astype(np.uint8)
    return lut


def _blend_ov_u8(dst_u8: np.ndarray, ov_pair: Optional[Tuple[np.ndarray, np.ndarray]], opacity: float = 1.0) -> np.ndarray:
    if ov_pair is None or opacity <= 0.01:
        return dst_u8
    rgb_u8, a_f = ov_pair
    if opacity < 0.999:
        a = a_f * float(opacity)
    else:
        a = a_f
    return cv2.blendLinear(dst_u8, rgb_u8, 1.0 - a, a)


import threading

_BOT_CACHE_LOCK = threading.Lock()
_BOT_A_F32: Optional[np.ndarray] = None
_BOT_1MA_F32: Optional[np.ndarray] = None
_BOT_PLATE_U8: Optional[np.ndarray] = None

_REMBG_POOL_LOCK = threading.Lock()
_REMBG_POOL: Optional[ThreadPoolExecutor] = None
_REMBG_TLS = threading.local()


def _get_bot_fade_arrays() -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    global _BOT_A_F32, _BOT_1MA_F32, _BOT_PLATE_U8
    if _BOT_A_F32 is None:
        with _BOT_CACHE_LOCK:
            if _BOT_A_F32 is None:
                a_bot = np.ascontiguousarray(
                    np.broadcast_to(_BOTTOM_OBS_ALPHA[1590:, :, 0], (OUT_H - 1590, OUT_W)),
                    dtype=np.float32,
                )
                one_minus = np.ascontiguousarray(1.0 - a_bot, dtype=np.float32)
                plate = np.full((OUT_H - 1590, OUT_W, 3), (10, 13, 5), dtype=np.uint8)
                _BOT_A_F32 = a_bot
                _BOT_1MA_F32 = one_minus
                _BOT_PLATE_U8 = plate
    return _BOT_1MA_F32, _BOT_A_F32, _BOT_PLATE_U8


def _get_rembg_pool() -> ThreadPoolExecutor:
    global _REMBG_POOL
    if _REMBG_POOL is None:
        with _REMBG_POOL_LOCK:
            if _REMBG_POOL is None:
                _REMBG_POOL = ThreadPoolExecutor(max_workers=2)
    return _REMBG_POOL


def _composite_frame(
    src_bgr: np.ndarray,
    mask_360_u8: np.ndarray,
    grade_lut: np.ndarray,
    bg_plate_u8: np.ndarray,
    bg_room_w: float,
    z1_ov: Optional[Tuple[np.ndarray, np.ndarray]],
    z1_opacity: float,
    z3_ov: Optional[Tuple[np.ndarray, np.ndarray]],
    z3_opacity: float,
) -> np.ndarray:
    """Fast AVX2 OpenCV compositing with documentary LUT, 360p dual-rim glow, and bottom jeans fade."""
    # Documentary skin grade in <1ms via C++ LUT
    fg_u8 = cv2.LUT(src_bgr, grade_lut)

    # Blend subtle room bokeh with dark Obsidian/Emerald plate in C++
    blur_room = cv2.GaussianBlur(cv2.resize(src_bgr, (180, 320), interpolation=cv2.INTER_AREA), (13, 13), 0)
    blur_room_full = cv2.resize(blur_room, (OUT_W, OUT_H), interpolation=cv2.INTER_LINEAR)
    z0_u8 = cv2.addWeighted(blur_room_full, bg_room_w, bg_plate_u8, 1.0 - bg_room_w, 0.0)

    # Z1 behind-host depth typography / cards
    z01_u8 = _blend_ov_u8(z0_u8, z1_ov, z1_opacity)

    # Compute dual-rim + outer aura on 360x640 (9x fewer pixels than 1080x1920)
    m_s = mask_360_u8.astype(np.float32) / 255.0
    gx = cv2.Sobel(m_s, cv2.CV_32F, 1, 0, ksize=3)
    left_rim = np.clip(gx, 0.0, 1.5)
    right_rim = np.clip(-gx, 0.0, 1.5)
    rim_360 = np.zeros((640, 360, 3), dtype=np.float32)
    rim_360[:, :, 0] = left_rim * 11.0 + right_rim * 129.0
    rim_360[:, :, 1] = left_rim * 158.0 + right_rim * 185.0
    rim_360[:, :, 2] = left_rim * 245.0 + right_rim * 16.0
    rim_360 = cv2.GaussianBlur(rim_360, (5, 5), 1.3) * 0.40
    rim_u8 = cv2.resize(np.clip(rim_360, 0, 255).astype(np.uint8), (OUT_W, OUT_H), interpolation=cv2.INTER_LINEAR)

    # Add subtle dual-rim light onto foreground subject & edge contour
    fg_rim_u8 = cv2.add(fg_u8, cv2.convertScaleAbs(rim_u8, alpha=0.58))
    z01_glow_u8 = cv2.add(z01_u8, cv2.convertScaleAbs(rim_u8, alpha=0.45))

    # Z2 composite
    alpha_f = cv2.resize(mask_360_u8, (OUT_W, OUT_H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255.0
    z012_u8 = cv2.blendLinear(z01_glow_u8, fg_rim_u8, 1.0 - alpha_f, alpha_f)

    # Subtle bottom Obsidian editorial fade (y=83%..97%) cleans denim jeans edge behind lower captions
    bot_slice = np.ascontiguousarray(z012_u8[1590:, :])
    bot_w1, bot_w2, bot_plate = _get_bot_fade_arrays()
    z012_u8[1590:, :] = cv2.blendLinear(bot_slice, bot_plate, bot_w1, bot_w2)

    # Z3 lower-chest captions
    return _blend_ov_u8(z012_u8, z3_ov, z3_opacity)


def _compute_cut_masks_parallel(
    cut_frames_list: List[List[np.ndarray]],
    kf_stride: int = 20,
) -> List[List[np.ndarray]]:
    """Reuse 2 persistent ONNX Runtime rembg workers across all cuts/batches."""

    def _job(frames: List[np.ndarray]) -> List[np.ndarray]:
        if not hasattr(_REMBG_TLS, "sess"):
            _REMBG_TLS.sess = _new_rembg_session()
        return _compute_cut_mattes(frames, _REMBG_TLS.sess, kf_stride=kf_stride)

    return list(_get_rembg_pool().map(_job, cut_frames_list))


def _render_short(
    ffmpeg_exe: str,
    short_key: str,
    data: Dict[str, Any],
    smoke_test: bool = False,
) -> Dict[str, Any]:
    t0_wall = time.time()
    cfg = SHORT_CONFIGS[short_key]
    edl = data["selected_edl"][short_key]
    sync_offset = float(data["shorts"][short_key]["sync"]["audio_to_video_offset_sec"])
    fx_schedule = edl["effect_schedule"]

    out_sub = SCRATCH_RENDER / short_key
    out_sub.mkdir(parents=True, exist_ok=True)

    planned_cuts, spoken_total = _compute_timeline_plan(edl, sync_offset)
    only_ids: Optional[set] = set(cfg["smoke_cuts"]) if smoke_test else None
    if only_ids:
        planned_cuts = [c for c in planned_cuts if c["cut_id"] in only_ids]
        # Compact smoke timeline to sequential 0-start cuts
        cur = 0.0
        for c in planned_cuts:
            d = c["n_frames"] / float(FPS)
            c["tl_v_start"] = cur
            c["tl_v_end"] = cur + d
            c["a_tl_start"] = cur
            c["audio_xfade_ms"] = 0
            cur += d
        spoken_total = cur

    print(f"\n[{short_key}] 1/5 Mastering audio ({len(planned_cuts)} cuts, spoken={spoken_total:.2f}s)...", flush=True)
    master_wav, audio_metrics = _stitch_and_master_audio(
        ffmpeg_exe, cfg["audio_file"], planned_cuts, spoken_total, out_sub, short_key
    )
    print(f"    Audio mastered: I={audio_metrics['master_lufs']} LUFS, Peak={audio_metrics['master_peak_dbfs']} dBFS", flush=True)

    print(f"[{short_key}] 2/5 Rendering HarfBuzz RTL overlays via Playwright...", flush=True)
    z1_imgs, z3_imgs = _render_all_overlays(short_key, planned_cuts, fx_schedule, out_sub, only_cut_ids=None if not smoke_test else only_ids)
    bg_cache: Dict[str, Tuple[np.ndarray, float]] = {}
    for fx in fx_schedule:
        if fx["first_cut"] != "ENDSCREEN" and fx["layer_background"] not in bg_cache:
            bg_cache[fx["layer_background"]] = _make_bg_gradient(fx["layer_background"])

    print(f"[{short_key}] 3/5 Decoding 4K cuts & running batched rembg + optical flow...", flush=True)
    # Process in batches of 8 cuts to bound peak RAM cleanly (~1.5 GB max)
    spoken_mp4 = out_sub / f"{short_key}_{'smoke_' if smoke_test else ''}spoken.mp4"
    enc_cmd = [
        ffmpeg_exe, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OUT_W}x{OUT_H}", "-r", str(FPS),
        "-i", "pipe:0",
        "-i", str(master_wav),
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
        "-shortest",
        str(spoken_mp4),
    ]
    enc_proc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)
    assert enc_proc.stdin is not None

    smoke_pngs: List[str] = []
    batch_size = 6
    global_frame = 0
    fx_spoken = [f for f in fx_schedule if f["first_cut"] != "ENDSCREEN"]

    for b0 in range(0, len(planned_cuts), batch_size):
        batch = planned_cuts[b0 : b0 + batch_size]
        with ThreadPoolExecutor(max_workers=2) as dec_pool:
            raw_batch_frames = list(dec_pool.map(lambda c: _decode_cut_frames(ffmpeg_exe, cfg["video_file"], c), batch))
        batch_masks = _compute_cut_masks_parallel(raw_batch_frames, kf_stride=20)

        for cut, frames, masks in zip(batch, raw_batch_frames, batch_masks):
            cid = cut["cut_id"]
            pose_luma = float((cut.get("pose_in") or {}).get("mean_luma", 129.0))
            luma_gain = max(0.94, min(1.06, 129.0 / max(80.0, pose_luma)))
            grade_lut = _build_grade_lut(luma_gain)
            cap_list = z3_imgs.get(cid, [])

            def _prep_frame_job(idx_arg: int) -> Tuple[int, np.ndarray]:
                src_f = frames[idx_arg]
                m_u8 = masks[idx_arg]
                tl_t = cut["tl_v_start"] + (idx_arg / float(FPS))
                rel_t = idx_arg / float(FPS)

                t_lookup = cut["orig_tl_mid"] if smoke_test else tl_t
                fx_hit = fx_spoken[-1]
                for fx in fx_spoken:
                    if fx["t_start_sec"] <= t_lookup <= fx["t_end_sec"]:
                        fx_hit = fx
                        break
                if smoke_test and fx_hit["effect_id"] not in z1_imgs:
                    fx_hit = next((fx for fx in fx_spoken if fx["effect_id"] in z1_imgs and fx["beat_tag"] == cut["beat_tag"]), next(f for f in fx_spoken if f["effect_id"] in z1_imgs))

                bg_plate_u8, bg_room_w = bg_cache[fx_hit["layer_background"]]
                # Pin S2_VIRAL_EXPLOSION cuts directly to the '5 DAYS: 1M -> 2 MONTHS: 100M' forensic card
                card_override = z1_imgs.get(f"card_{cut['beat_tag']}")
                z1_ov = card_override if card_override is not None else z1_imgs.get(fx_hit["effect_id"])
                z1_op = min(1.0, max(0.30, (tl_t - fx_hit["t_start_sec"]) / 0.18)) if (not smoke_test and card_override is None) else 1.0

                z3_ov, z3_op = None, 0.0
                for ov_img, s_r, e_r in cap_list:
                    if s_r <= rel_t <= e_r + 0.05:
                        z3_ov = ov_img
                        z3_op = min(1.0, max(0.45, (rel_t - s_r) / 0.14)) if not smoke_test else 1.0
                        break

                comp = _composite_frame(
                    src_f, m_u8, grade_lut, bg_plate_u8, bg_room_w,
                    z1_ov, z1_op, z3_ov, z3_op,
                )
                return idx_arg, comp

            with ThreadPoolExecutor(max_workers=4) as comp_pool:
                comp_frames = [res[1] for res in sorted(comp_pool.map(_prep_frame_job, range(len(frames))), key=lambda x: x[0])]

            for f_i, comp in enumerate(comp_frames):
                enc_proc.stdin.write(comp.tobytes())
                if smoke_test and f_i == len(frames) // 2:
                    sp = out_sub / f"smoke_{cid}.png"
                    cv2.imwrite(str(sp), comp)
                    smoke_pngs.append(str(sp))
                global_frame += 1

        print(f"    Processed cuts {b0+1}..{min(len(planned_cuts), b0+batch_size)}/{len(planned_cuts)} ({global_frame} frames, {time.time()-t0_wall:.1f}s elapsed)", flush=True)

    enc_proc.stdin.close()
    ret = enc_proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg encode failed for {short_key} with exit {ret}")

    if smoke_test:
        return {"short_key": short_key, "smoke_mp4": str(spoken_mp4), "smoke_pngs": smoke_pngs, "audio": audio_metrics}

    final_mp4 = cfg["output_mp4"]
    print(f"[{short_key}] 4/5 Appending 4.0s branded_endscreen.mp4 -> {final_mp4.name}...", flush=True)
    concat_cmd = [
        ffmpeg_exe, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(spoken_mp4),
        "-i", str(ENDSCREEN_MP4),
        "-filter_complex",
        f"[0:v]fps={FPS},format=yuv420p,setsar=1[v0];"
        f"[0:a]aresample={SR},aformat=sample_fmts=fltp:channel_layouts=stereo[a0];"
        f"[1:v]fps={FPS},format=yuv420p,setsar=1[v1];"
        f"[1:a]aresample={SR},aformat=sample_fmts=fltp:channel_layouts=stereo[a1];"
        f"[v0][a0][v1][a1]concat=n=2:v=1:a=1[outv][outa]",
        "-map", "[outv]", "-map", "[outa]",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
        "-movflags", "+faststart",
        str(final_mp4),
    ]
    subprocess.run(concat_cmd, check=True)
    print(f"[{short_key}] 5/5 COMPLETE in {time.time()-t0_wall:.1f}s -> {final_mp4}", flush=True)
    return {
        "short_key": short_key,
        "output_mp4": str(final_mp4),
        "frames": global_frame,
        "spoken_sec": spoken_total,
        "audio": audio_metrics,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Phase 2 Weekly Shorts Renderer")
    parser.add_argument("--smoke-test", action="store_true", help="Render 2 keyframe cuts per Short & export PNG previews.")
    parser.add_argument("--short", choices=["1", "2"], help="Render only Short 1 or Short 2.")
    parser.add_argument("--all", action="store_true", help="Render both Shorts end-to-end with endscreen.")
    args = parser.parse_args()

    if not args.smoke_test and not args.short and not args.all:
        parser.error("Specify --smoke-test, --short 1|2, or --all")

    ffmpeg_exe = find_ffmpeg_executable()
    if not ffmpeg_exe:
        raise FileNotFoundError("ffmpeg executable not found")
    data = json.loads(AUDIT_JSON.read_text(encoding="utf-8"))

    targets = ["short_1", "short_2"] if (args.smoke_test or args.all) else [f"short_{args.short}"]
    results = []
    for skey in targets:
        results.append(_render_short(ffmpeg_exe, skey, data, smoke_test=args.smoke_test))

    print("\n=== PHASE 2 RENDER SUMMARY ===")
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
