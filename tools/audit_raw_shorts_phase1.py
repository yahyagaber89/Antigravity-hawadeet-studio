"""Phase 1 Forensic Audit, Retake Selection, A/V Sync, Pose Continuity & Reel Montage Planner.

Executes PHASE 1 ONLY (NO final MP4 rendering) on raw multi-take 4K vertical videos and
external studio microphone audio inside `media/season0_launch/ep1_honda/shorts/Raw shorts/`:
  - Short #1 (`Ep1_sh1.MOV` + `Ep1_sh1.mp4`) -> Actionable Rules for Founders & Managers
  - Short #2 (`Ep2_sh2.MOV` + `Ep1_sh2.mp4`) -> OpenAI (Nov 2022) vs. Google Strategy Reflection
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
import requests
from scipy import signal

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from core.api_credentials_manager import APICredentialsManager
from tools.asset_engine import find_ffmpeg_executable

RAW_SHORTS_DIR = ROOT_DIR / "media" / "season0_launch" / "ep1_honda" / "shorts" / "Raw shorts"
SHORTS_OUT_DIR = ROOT_DIR / "media" / "season0_launch" / "ep1_honda" / "shorts"
SCRIPTS_MD = ROOT_DIR / "media" / "season0_launch" / "ep1_honda" / "weekly_dual_3min_shorts_scripts.md"
SCRATCH_ROOT = Path(
    r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\scratch\phase1_audit"
)

GEMINI_TRANSCRIPTION_MODELS = [
    "gemini-3.5-flash",
    "gemini-3.6-flash",
    "gemini-3-flash-preview",
    "gemini-3.7-flash",
]

SHORT_1_BEATS = [
    ("S1_HOOK_Q", "لو قعدت مع أي مدير أو صاحب شركة وسألته إيه أكبر غلطة كلفت شركتك فلوس؟ مستحيل يقولك إننا مكنش عندنا خطة"),
    ("S1_HOOK_TWIST", "بالعكس الكارثة دايماً بتبدأ لما يكون عندك خطة شكلها حلو في البرزنتيشن بس التيم قافل دماغه والزبون عايز حاجة تانية"),
    ("S1_MINTZBERG_INTRO", "الحكاية دي بتحصل في أكبر الشركات والأسواق.. بروفيسور هنري مينتزبرج فرق بين نوعين استراتيجيات"),
    ("S1_DELIBERATE_EMERGENT", "الخطة المتعمدة Deliberate Strategy في المكتب والاجتماعات vs الخطة الطارئة Emergent Strategy من قلب السوق"),
    ("S1_THESIS_3ACTIONS", "المشكلة إن الخطة تتحول لسجن.. ٣ حاجات عملية تطبقها مع التيم فوراً"),
    ("S1_RULE1_SACRED", "الأولى: اكسر فخ الخطة المقدسة / تجمل الأرقام / الكاش بيتحرق / تفصل العمل عن التبعية وتكافئ اللي يقول السوق رفض"),
    ("S1_RULE2_SIGNALS", "تاني حاجة: ارصد إشارات الزبون غير المقصودة / شكاوى وطلبات غريبة / قائمة أسبوعية / Secondary Product طوق النجاة"),
    ("S1_RULE3_80_20", "تالت حاجة: استخدم قاعدة 80/20 — 80% للأساسي و20% مرنة للتجارب تقفلها في أسبوعين لو فشلت"),
    ("S1_CTA_HONDA", "لو عايز تشوف إزاي غلطة زي دي كانت هتفلس هوندا في أمريكا سنة ٥٩.. شوف الحلقة الكاملة على Business حواديت"),
]

SHORT_2_BEATS = [
    ("S2_HOOK_SURPRISE", "عارف إن ChatGPT اللي قلب كوكب الأرض وغير شغلنا مكنش أصلاً في خطة OpenAI؟"),
    ("S2_HOOK_B2B_ACCIDENT", "OpenAI كانت B2B technology service provider و ChatGPT مشروع جانبي من تيم صغير للتجربة من غير إعلانات"),
    ("S2_DELIBERATE_NOV2022", "نوفمبر ٢٠٢٢ الخطة الرسمية Deliberate Strategy كانت APIs وأدوات للشركات والمبرمجين Business to Business"),
    ("S2_COMPETITION_PROMPT", "قبل رأس السنة بأسبوعين الـ Management سمعوا منافسين هينزلوا AI شات فقالوا نزلوا موديل قديم شاشة بسيطة كتجربة"),
    ("S2_ZERO_MARKETING", "محدش توقع حد يعبره.. بوست صغير على الـ Blog، لا حفلة إطلاق ولا حملة تسويق ولا اسم سهل"),
    ("S2_GOOGLE_PARALYSIS", "في جوجل كان عندهم التكنولوجيا وموديل شات قوي بس الإدارة قافلة عليه عشان الخطة وخايفين الناس تضحك على الأخطاء"),
    ("S2_VIRAL_EXPLOSION", "بعد ٥ أيام مليون مستخدم وقعوا السيرفرات، وفي شهرين ١٠٠ مليون أسرع منتج في تاريخ البشرية"),
    ("S2_EMERGENT_PIVOT", "إدارة OpenAI معندتش.. قلبوا الترابيزة ورا الـ Secondary Product وبقت Emergent Strategy أعلنت الطوارئ في جوجل"),
    ("S2_MIRROR_QUESTION", "السؤال لشركتك: قافل على فكرة في الدرج خايف متطلعش ١٠٠٪ ولا تنزلها الشارع والزبون يقولك الكنز فين؟"),
    ("S2_CTA_HONDA", "التاريخ بيعيد نفسه.. نفس القصة حصلت لهوندا في أمريكا سنة ٥٩.. شوف الحلقة الأولى على Business حواديت"),
]


def probe_media_streams(ffmpeg_exe: str, path: Path) -> Dict[str, Any]:
    """Extract duration, codec, resolution, fps, rotation, and sample rate via ffmpeg stderr."""
    proc = subprocess.run([ffmpeg_exe, "-i", str(path)], capture_output=True, text=True, errors="replace")
    stderr = proc.stderr or ""
    dur_m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", stderr)
    dur_sec = 0.0
    if dur_m:
        dur_sec = int(dur_m.group(1)) * 3600 + int(dur_m.group(2)) * 60 + float(dur_m.group(3))

    vid_m = re.search(r"Video:\s*([^\n]+)", stderr)
    aud_m = re.search(r"Audio:\s*([^\n]+)", stderr)
    rot_m = re.search(r"rotation of\s*([-.\d]+)\s*degrees", stderr)
    res_m = re.search(r"Video:.*?,\s*(\d{3,4}x\d{3,4})", stderr)
    fps_m = re.search(r"([\d.]+)\s*fps", stderr)
    return {
        "filename": path.name,
        "path": str(path),
        "size_bytes": path.stat().st_size,
        "duration_sec": round(dur_sec, 2),
        "video_stream": vid_m.group(1).strip() if vid_m else "",
        "audio_stream": aud_m.group(1).strip() if aud_m else "",
        "coded_resolution": res_m.group(1) if res_m else "",
        "fps": float(fps_m.group(1)) if fps_m else 0.0,
        "rotation_deg": float(rot_m.group(1)) if rot_m else 0.0,
    }


def measure_ebur128(ffmpeg_exe: str, audio_path: Path) -> Dict[str, float]:
    """Measure integrated LUFS, loudness range (LRA), and true peak via ffmpeg ebur128."""
    proc = subprocess.run(
        [
            ffmpeg_exe,
            "-nostats",
            "-i",
            str(audio_path),
            "-vn",
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        errors="replace",
    )
    txt = proc.stderr or ""
    i_m = re.findall(r"I:\s*([-.\d]+)\s*LUFS", txt)
    lra_m = re.findall(r"LRA:\s*([-.\d]+)\s*LU", txt)
    tp_m = re.findall(r"Peak:\s*([-.\d]+)\s*dBFS", txt)
    return {
        "integrated_lufs": float(i_m[-1]) if i_m else -99.0,
        "lra_lu": float(lra_m[-1]) if lra_m else 0.0,
        "true_peak_dbtp": float(tp_m[-1]) if tp_m else -99.0,
    }


def _decode_pcm_mono(
    ffmpeg_exe: str,
    media_path: Path,
    sample_rate: int = 16000,
    start_sec: Optional[float] = None,
    dur_sec: Optional[float] = None,
) -> np.ndarray:
    cmd = [ffmpeg_exe, "-v", "error"]
    if start_sec is not None:
        cmd.extend(["-ss", f"{max(0.0, start_sec):.3f}"])
    if dur_sec is not None:
        cmd.extend(["-t", f"{dur_sec:.3f}"])
    cmd.extend(["-i", str(media_path), "-vn", "-ac", "1", "-ar", str(sample_rate), "-f", "s16le", "pipe:1"])
    proc = subprocess.run(cmd, capture_output=True, check=True)
    return np.frombuffer(proc.stdout, dtype=np.int16).astype(np.float32) / 32768.0


def compute_av_sync_offset(
    ffmpeg_exe: str,
    video_path: Path,
    ext_audio_path: Path,
    duration_sec: float,
    max_shift_sec: float = 12.0,
) -> Dict[str, Any]:
    """Cross-correlate camera scratch audio vs external mic across 3 windows to prove sync & drift."""
    sr = 8000
    win_dur = 60.0
    probes = [
        ("start", 45.0),
        ("mid", max(60.0, duration_sec * 0.50 - 30.0)),
        ("end", max(120.0, duration_sec - 105.0)),
    ]
    window_results: List[Dict[str, float]] = []
    for label, center_start in probes:
        a_start = max(0.0, center_start)
        v_start = max(0.0, center_start - max_shift_sec)
        v_dur = win_dur + 2.0 * max_shift_sec
        a_sig = _decode_pcm_mono(ffmpeg_exe, ext_audio_path, sample_rate=sr, start_sec=a_start, dur_sec=win_dur)
        v_sig = _decode_pcm_mono(ffmpeg_exe, video_path, sample_rate=sr, start_sec=v_start, dur_sec=v_dur)
        if len(a_sig) < sr * 10 or len(v_sig) <= len(a_sig):
            continue

        a_z = a_sig - np.mean(a_sig)
        a_norm = float(np.sqrt(np.sum(a_z * a_z)) + 1e-9)
        corr = signal.correlate(v_sig - np.mean(v_sig), a_z, mode="valid", method="fft")
        # Normalize local energy denominator across sliding windows via cumulative sum
        v_sq = (v_sig - np.mean(v_sig)) ** 2
        csum = np.concatenate(([0.0], np.cumsum(v_sq)))
        m_len = len(a_z)
        local_energy = np.sqrt(np.maximum(1e-9, csum[m_len:] - csum[:-m_len]))
        pearson = corr / (local_energy * a_norm + 1e-9)

        best_idx = int(np.argmax(pearson))
        peak_r = float(pearson[best_idx])
        # v_start + best_idx/sr corresponds to a_start in external audio => video_t - audio_t
        offset = (v_start + best_idx / float(sr)) - a_start
        window_results.append({
            "window": label,
            "audio_window_start_sec": round(a_start, 2),
            "offset_sec": round(offset, 4),
            "pearson_r": round(peak_r, 4),
        })

    offsets = [w["offset_sec"] for w in window_results]
    median_offset = float(np.median(offsets)) if offsets else 0.0
    drift_ms = (offsets[-1] - offsets[0]) * 1000.0 if len(offsets) >= 2 else 0.0
    mean_r = float(np.mean([w["pearson_r"] for w in window_results])) if window_results else 0.0
    return {
        "audio_to_video_offset_sec": round(median_offset, 4),
        "mean_pearson_r": round(mean_r, 4),
        "drift_start_to_end_ms": round(drift_ms, 2),
        "synced_match_verified": bool(mean_r >= 0.15 and abs(drift_ms) < 250.0),
        "windows": window_results,
    }


def build_acoustic_vad_map(pcm_16k: np.ndarray, sample_rate: int = 16000) -> Dict[str, Any]:
    """Compute 20ms frame RMS dBFS map and active speech islands separated by >=0.28s pauses."""
    frame_len = int(round(sample_rate * 0.02))  # 320 samples (20ms)
    n_frames = len(pcm_16k) // frame_len
    trimmed = pcm_16k[: n_frames * frame_len].reshape(n_frames, frame_len)
    rms = np.sqrt(np.mean(trimmed * trimmed, axis=1))
    dbfs = 20.0 * np.log10(rms + 1e-9)

    noise_floor = float(np.percentile(dbfs, 18))
    speech_p85 = float(np.percentile(dbfs, 85))
    silence_thresh = round(max(-36.0, min(-28.0, noise_floor + 8.0)), 2)

    min_silence_frames = 14  # 0.28s
    is_active = dbfs > silence_thresh
    # Bridge micro-dips shorter than min_silence_frames
    bridged = is_active.copy()
    quiet_run = 0
    quiet_start = 0
    for i, act in enumerate(is_active):
        if not act:
            if quiet_run == 0:
                quiet_start = i
            quiet_run += 1
        else:
            if 0 < quiet_run < min_silence_frames and quiet_start > 0:
                bridged[quiet_start:i] = True
            quiet_run = 0

    islands: List[Dict[str, Any]] = []
    in_seg = False
    seg_s = 0
    for i, act in enumerate(bridged):
        if act and not in_seg:
            in_seg = True
            seg_s = i
        elif not act and in_seg:
            in_seg = False
            if (i - seg_s) >= 8:  # >= 0.16s spoken island
                seg_db = dbfs[seg_s:i]
                islands.append({
                    "start_sec": round(seg_s * 0.02, 2),
                    "end_sec": round(i * 0.02, 2),
                    "dur_sec": round((i - seg_s) * 0.02, 2),
                    "rms_db": round(float(np.mean(seg_db)), 1),
                    "peak_db": round(float(np.max(seg_db)), 1),
                })
    if in_seg and (n_frames - seg_s) >= 8:
        seg_db = dbfs[seg_s:n_frames]
        islands.append({
            "start_sec": round(seg_s * 0.02, 2),
            "end_sec": round(n_frames * 0.02, 2),
            "dur_sec": round((n_frames - seg_s) * 0.02, 2),
            "rms_db": round(float(np.mean(seg_db)), 1),
            "peak_db": round(float(np.max(seg_db)), 1),
        })

    return {
        "total_duration_sec": round(len(pcm_16k) / float(sample_rate), 2),
        "noise_floor_db": round(noise_floor, 2),
        "speech_p85_db": round(speech_p85, 2),
        "silence_threshold_db": silence_thresh,
        "frame_dbfs": dbfs,
        "islands": islands,
    }


def plan_silence_split_chunks(vad: Dict[str, Any], target_chunk_sec: float = 95.0) -> List[Tuple[float, float]]:
    """Split long audio strictly on pauses >= 0.45s near target_chunk_sec boundaries."""
    total_dur = vad["total_duration_sec"]
    dbfs = vad["frame_dbfs"]
    thresh = vad["silence_threshold_db"]
    splits = [0.0]
    cursor = 0.0

    while (total_dur - cursor) > (target_chunk_sec + 25.0):
        target_t = cursor + target_chunk_sec
        lo_idx = max(0, int((target_t - 15.0) / 0.02))
        hi_idx = min(len(dbfs) - 1, int((target_t + 15.0) / 0.02))
        # Find longest/quietest contiguous pause >= 0.45s (22 frames) in window
        best_score = -1.0
        best_center = target_t
        run_s = None
        for idx in range(lo_idx, hi_idx + 1):
            if dbfs[idx] <= thresh:
                if run_s is None:
                    run_s = idx
            elif run_s is not None:
                r_len = idx - run_s
                if r_len >= 18:
                    ctr = ((run_s + idx) / 2.0) * 0.02
                    sc = r_len * max(1.0, float(-np.mean(dbfs[run_s:idx]))) - 0.5 * abs(ctr - target_t)
                    if sc > best_score:
                        best_score = sc
                        best_center = ctr
                run_s = None
        if best_score < 0:
            quiet_rel = int(np.argmin(dbfs[lo_idx : hi_idx + 1]))
            best_center = (lo_idx + quiet_rel) * 0.02
        splits.append(round(best_center, 2))
        cursor = best_center

    splits.append(round(total_dur, 2))
    return [(splits[i], splits[i + 1]) for i in range(len(splits) - 1)]


def snap_boundary_to_quiet_frame(
    dbfs: np.ndarray,
    target_sec: float,
    mode: str,
    silence_thresh: float,
    min_sec: float = 0.0,
    max_sec: Optional[float] = None,
) -> Tuple[float, float]:
    """Snap a transcription timestamp cleanly into the nearest 20ms silence valley so zero syllables clip."""
    n = len(dbfs)
    t_max_all = n * 0.02
    upper = t_max_all if max_sec is None else min(t_max_all, max_sec)
    # Search +/-0.65s around timestamp; prefer valleys BEFORE speech for 'in' and AFTER speech for 'out'
    if mode == "in":
        lo_t = max(min_sec, target_sec - 0.65)
        hi_t = min(upper, target_sec + 0.35)
    else:
        lo_t = max(min_sec, target_sec - 0.35)
        hi_t = min(upper, target_sec + 0.65)
    i0 = max(0, int(lo_t / 0.02))
    i1 = min(n - 1, int(hi_t / 0.02))
    if i1 <= i0:
        idx = min(n - 1, max(0, int(target_sec / 0.02)))
        return round(target_sec, 2), round(float(dbfs[idx]), 1)

    t_idx = min(n - 1, max(0, int(target_sec / 0.02)))
    if dbfs[t_idx] <= silence_thresh:
        return round(target_sec, 2), round(float(dbfs[t_idx]), 1)

    sub = dbfs[i0 : i1 + 1]
    quiet_rel = np.where(sub <= silence_thresh)[0]
    if len(quiet_rel) > 0:
        # Pick quiet frame closest to target_sec with a small preference for deeper silence
        cand_indices = i0 + quiet_rel
        best_i = min(cand_indices, key=lambda idx: abs(idx - t_idx) * 0.6 + (dbfs[idx] / 10.0))
    else:
        best_i = int(i0 + np.argmin(sub))
    return round(best_i * 0.02, 2), round(float(dbfs[best_i]), 1)


def transcribe_audio_chunks_with_gemini(
    ffmpeg_exe: str,
    audio_path: Path,
    vad: Dict[str, Any],
    short_key: str,
    beats: List[Tuple[str, str]],
    script_text: str,
    cache_dir: Path,
    api_key: str,
) -> List[Dict[str, Any]]:
    """Split studio audio into silence-safe MP3 chunks and transcribe + score every take via Gemini."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    chunk_bounds = plan_silence_split_chunks(vad, target_chunk_sec=95.0)
    beat_guide = "\n".join(f"- {tag}: {desc}" for tag, desc in beats)

    all_segments: List[Dict[str, Any]] = []
    backoffs = [3, 8, 16]

    for c_idx, (c_start, c_end) in enumerate(chunk_bounds, start=1):
        c_dur = c_end - c_start
        cache_file = cache_dir / f"{short_key}_chunk_{c_idx:02d}.json"
        if cache_file.exists():
            seg_list = json.loads(cache_file.read_text(encoding="utf-8"))
        else:
            mp3_chunk = cache_dir / f"{short_key}_chunk_{c_idx:02d}.mp3"
            if not mp3_chunk.exists():
                subprocess.run(
                    [
                        ffmpeg_exe,
                        "-y",
                        "-v",
                        "error",
                        "-ss",
                        f"{c_start:.2f}",
                        "-t",
                        f"{c_dur:.2f}",
                        "-i",
                        str(audio_path),
                        "-vn",
                        "-ac",
                        "1",
                        "-ar",
                        "16000",
                        "-b:a",
                        "64k",
                        str(mp3_chunk),
                    ],
                    check=True,
                )
            b64_audio = base64.b64encode(mp3_chunk.read_bytes()).decode("ascii")
            prompt = f"""You are a forensic broadcast video editor auditing raw unedited studio footage in Egyptian Business Ammiya (with English business terms).
This audio clip is chunk #{c_idx} ({c_dur:.1f}s long, representing global time {c_start:.1f}s to {c_end:.1f}s) of Short #{short_key[-1]}.

CRITICAL TASK:
Transcribe EVERY SINGLE spoken take, retake, false start, stumble, throat clear, off-script remark, or setup chatter chronologically with accurate timestamps RELATIVE TO THE START OF THIS CLIP (`0.0` to `{c_dur:.1f}` seconds).
Do NOT skip false starts, aborted retakes, or off-script tangents — list each separate spoken take/clause as its own item!

REFERENCE BEATS FOR THIS SHORT:
{beat_guide}

FULL SCRIPT REFERENCE (for identifying on-script vs retakes vs off-script):
{script_text}

Return ONLY a JSON array of objects, each with these exact keys:
- "rel_start_sec": float (relative to this clip start 0.0)
- "rel_end_sec": float (relative to this clip start)
- "verbatim_text": string (exact spoken Egyptian Arabic + English words, preserving stumbles/repeats faithfully)
- "script_beat_tag": string (one of the beat tags above, or "OFF_SCRIPT", "FALSE_START", "SETUP_CHATTER")
- "take_attempt": string (e.g. "Take 1", "Take 2 (retake)", "Off-script insight", "Aborted stumble")
- "delivery_score": integer 1-10 (vocal energy, confidence, conviction, conversational naturalness)
- "clarity_score": integer 1-10 (articulation, crispness, zero rushed mumble, clean bilingual term pronunciation)
- "ammiya_punch_score": integer 1-10 (authentic Cairo boardroom punchiness, charisma)
- "stumble_or_artifact": string ("none", "false_start", "mid_sentence_stumble", "throat_clear", "repetition", "mic_bump", "chatter")
- "off_script_value": string ("on_script", "high_keep", "optional_keep", "drop")
- "editor_note": string (brief actionable editor note on why strong or why to cut)
"""
            payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": prompt},
                            {"inlineData": {"mimeType": "audio/mp3", "data": b64_audio}},
                        ]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.1,
                    "responseMimeType": "application/json",
                },
            }

            seg_list = None
            last_err = ""
            for model_name in GEMINI_TRANSCRIPTION_MODELS:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
                for attempt in range(len(backoffs) + 1):
                    try:
                        resp = requests.post(url, json=payload, timeout=120)
                        if resp.status_code in (429, 500, 503):
                            last_err = f"{model_name} HTTP {resp.status_code}: {resp.text[:180]}"
                            if attempt < len(backoffs):
                                time.sleep(backoffs[attempt])
                                continue
                            break
                        if not resp.ok:
                            last_err = f"{model_name} HTTP {resp.status_code}: {resp.text[:180]}"
                            break
                        data = resp.json()
                        txt = (
                            (data.get("candidates") or [{}])[0]
                            .get("content", {})
                            .get("parts", [{}])[0]
                            .get("text", "[]")
                        )
                        parsed_json = json.loads(txt)
                        if isinstance(parsed_json, dict):
                            for k in ("segments", "takes", "items"):
                                if isinstance(parsed_json.get(k), list):
                                    parsed_json = parsed_json[k]
                                    break
                        if isinstance(parsed_json, list):
                            seg_list = parsed_json
                            print(f"    [{short_key}] Chunk {c_idx}/{len(chunk_bounds)} ({c_start:.1f}-{c_end:.1f}s) via {model_name} -> {len(seg_list)} segs", flush=True)
                            break
                        last_err = f"{model_name} returned non-list JSON"
                    except Exception as exc:
                        last_err = f"{model_name}: {exc}"
                        if attempt < len(backoffs):
                            time.sleep(backoffs[attempt])
                            continue
                        break
                if seg_list is not None:
                    break
            if seg_list is None:
                raise RuntimeError(f"Gemini transcription failed on {short_key} chunk {c_idx}: {last_err}")
            cache_file.write_text(json.dumps(seg_list, ensure_ascii=False, indent=2), encoding="utf-8")

        dbfs = vad["frame_dbfs"]
        thresh = vad["silence_threshold_db"]
        for item in seg_list:
            r0 = float(item.get("rel_start_sec") or 0.0)
            r1 = float(item.get("rel_end_sec") or r0)
            abs0 = max(c_start, min(c_end, c_start + r0))
            abs1 = max(abs0 + 0.1, min(c_end, c_start + r1))
            snap0, in_db = snap_boundary_to_quiet_frame(dbfs, abs0, "in", thresh, min_sec=c_start, max_sec=abs1 - 0.1)
            snap1, out_db = snap_boundary_to_quiet_frame(dbfs, abs1, "out", thresh, min_sec=snap0 + 0.1, max_sec=c_end)

            # Actual acoustic RMS across the segment
            f0 = max(0, int(snap0 / 0.02))
            f1 = min(len(dbfs), max(f0 + 1, int(snap1 / 0.02)))
            seg_rms_db = round(float(np.mean(dbfs[f0:f1])), 1)

            deliv = int(item.get("delivery_score") or 6)
            clar = int(item.get("clarity_score") or 6)
            punch = int(item.get("ammiya_punch_score") or 6)
            art = str(item.get("stumble_or_artifact") or "none").lower()
            off_val = str(item.get("off_script_value") or "on_script").lower()
            penalty = 3.5 if art in ("false_start", "mid_sentence_stumble", "throat_clear", "chatter") else (1.5 if art in ("repetition", "mic_bump") else 0.0)
            comp = round(0.40 * deliv + 0.30 * clar + 0.30 * punch - penalty, 2)

            all_segments.append({
                "seg_id": f"{short_key}_seg_{len(all_segments) + 1:03d}",
                "chunk_index": c_idx,
                "raw_audio_start_sec": round(abs0, 2),
                "raw_audio_end_sec": round(abs1, 2),
                "audio_in_sec": snap0,
                "audio_out_sec": snap1,
                "dur_sec": round(max(0.1, snap1 - snap0), 2),
                "in_db": in_db,
                "out_db": out_db,
                "seg_rms_db": seg_rms_db,
                "verbatim_text": str(item.get("verbatim_text") or "").strip(),
                "script_beat_tag": str(item.get("script_beat_tag") or "OFF_SCRIPT").strip(),
                "take_attempt": str(item.get("take_attempt") or "").strip(),
                "delivery_score": deliv,
                "clarity_score": clar,
                "ammiya_punch_score": punch,
                "composite_score": comp,
                "stumble_or_artifact": art,
                "off_script_value": off_val,
                "editor_note": str(item.get("editor_note") or "").strip(),
            })

    return all_segments


def analyze_video_frame_pose_exposure(
    ffmpeg_exe: str,
    video_path: Path,
    video_time_sec: float,
) -> Dict[str, Any]:
    """Decode portrait frame at video_time_sec (scaled 540px wide) and compute head/skin centroid, exposure & motion."""
    t_probe = max(0.0, video_time_sec - 0.12)
    proc = subprocess.run(
        [
            ffmpeg_exe,
            "-v",
            "error",
            "-ss",
            f"{t_probe:.3f}",
            "-t",
            "0.28",
            "-i",
            str(video_path),
            "-vf",
            "scale=540:-2",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgr24",
            "pipe:1",
        ],
        capture_output=True,
        check=False,
    )
    frame_w, frame_h = 540, 960
    frame_bytes = frame_w * frame_h * 3
    buf = proc.stdout or b""
    n_frames = len(buf) // frame_bytes
    if n_frames == 0:
        return {"ok": False}

    frames = np.frombuffer(buf[: n_frames * frame_bytes], dtype=np.uint8).reshape(n_frames, frame_h, frame_w, 3)
    mid_frame = frames[n_frames // 2]
    gray = cv2.cvtColor(mid_frame, cv2.COLOR_BGR2GRAY)
    mean_luma = float(np.mean(gray))
    b_mean, g_mean, r_mean = [float(np.mean(mid_frame[:, :, c])) for c in range(3)]
    warm_ratio = round(r_mean / max(1.0, b_mean), 3)

    motion_diff = 0.0
    if n_frames >= 2:
        motion_diff = float(np.mean(np.abs(frames[-1].astype(np.float32) - frames[0].astype(np.float32))))

    ycrcb = cv2.cvtColor(mid_frame, cv2.COLOR_BGR2YCrCb)
    y0, y1 = int(frame_h * 0.24), int(frame_h * 0.62)
    roi = ycrcb[y0:y1, :, :]
    skin_mask = (
        (roi[:, :, 0] > 60)
        & (roi[:, :, 1] >= 133)
        & (roi[:, :, 1] <= 173)
        & (roi[:, :, 2] >= 77)
        & (roi[:, :, 2] <= 127)
    )
    ys, xs = np.where(skin_mask)
    if len(xs) >= 150:
        cx_pct = round((float(np.median(xs)) / frame_w) * 100.0, 1)
        cy_pct = round(((float(np.median(ys)) + y0) / frame_h) * 100.0, 1)
        fw_pct = round(((float(np.percentile(xs, 90) - np.percentile(xs, 10))) / frame_w) * 100.0, 1)
    else:
        cx_pct, cy_pct, fw_pct = 42.0, 48.0, 24.0

    return {
        "ok": True,
        "face_cx_pct": cx_pct,
        "face_cy_pct": cy_pct,
        "face_w_pct": fw_pct,
        "mean_luma": round(mean_luma, 1),
        "warm_rb_ratio": warm_ratio,
        "motion_delta": round(motion_diff, 2),
    }


def parse_short_script_markdown(md_path: Path, short_num: int) -> str:
    txt = Path(md_path).read_text(encoding="utf-8")
    m = re.search(
        rf"##\s+Weekly Short #{short_num}\b.*?###\s+Teleprompter Sections\s*(.*?)(?:\n###\s+5-Platform|\n---\s*$|\Z)",
        txt,
        re.S,
    )
    return m.group(1).strip() if m else ""


def fmt_ts(sec: float) -> str:
    cs = max(0, int(round(sec * 100)))
    mins, rem = divmod(cs, 6000)
    return f"{mins:02d}:{rem / 100.0:05.2f}"


def main() -> None:
    parser = argparse.ArgumentParser(description="PHASE 1 Audit, Retake Scoring & Montage Plan for Raw Shorts.")
    parser.add_argument("--sync-only", action="store_true", help="Only inspect media metadata and A/V sync offsets.")
    args = parser.parse_args()

    APICredentialsManager()
    ffmpeg_exe = find_ffmpeg_executable()
    if not ffmpeg_exe:
        raise FileNotFoundError("ffmpeg executable not found.")

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not args.sync_only and not api_key:
        raise EnvironmentError("GEMINI_API_KEY missing in .env")

    pairs = [
        {
            "short_key": "short_1",
            "title": "Short #1 (Saturday): ٣ قواعد تحمي شركتك من فخ الخطة المثالية",
            "video": RAW_SHORTS_DIR / "Ep1_sh1.MOV",
            "audio": RAW_SHORTS_DIR / "Ep1_sh1.mp4",
            "beats": SHORT_1_BEATS,
            "script_text": parse_short_script_markdown(SCRIPTS_MD, 1),
        },
        {
            "short_key": "short_2",
            "title": "Short #2 (Tuesday): ChatGPT طلع بالصدفة — OpenAI vs. Google",
            "video": RAW_SHORTS_DIR / "Ep2_sh2.MOV",
            "audio": RAW_SHORTS_DIR / "Ep1_sh2.mp4",
            "beats": SHORT_2_BEATS,
            "script_text": parse_short_script_markdown(SCRIPTS_MD, 2),
        },
    ]

    ref_info = probe_media_streams(ffmpeg_exe, RAW_SHORTS_DIR / "video_1.mp4.MP4")
    audit_out: Dict[str, Any] = {"style_reference": ref_info, "shorts": {}}

    for pair in pairs:
        skey = pair["short_key"]
        v_path = pair["video"]
        a_path = pair["audio"]
        print(f"=== Auditing {skey}: video={v_path.name} + audio={a_path.name} ===", flush=True)

        v_info = probe_media_streams(ffmpeg_exe, v_path)
        a_info = probe_media_streams(ffmpeg_exe, a_path)
        a_loud = measure_ebur128(ffmpeg_exe, a_path)
        sync = compute_av_sync_offset(ffmpeg_exe, v_path, a_path, duration_sec=a_info["duration_sec"])
        print(f"  Sync: offset={sync['audio_to_video_offset_sec']}s | pearson_r={sync['mean_pearson_r']} | drift={sync['drift_start_to_end_ms']}ms | ok={sync['synced_match_verified']}", flush=True)

        if args.sync_only:
            audit_out["shorts"][skey] = {
                "title": pair["title"],
                "video_info": v_info,
                "audio_info": a_info,
                "audio_loudness": a_loud,
                "sync": sync,
            }
            continue

        pcm_16k = _decode_pcm_mono(ffmpeg_exe, a_path, sample_rate=16000)
        vad = build_acoustic_vad_map(pcm_16k, sample_rate=16000)
        print(f"  VAD: {len(vad['islands'])} speech islands | noise_floor={vad['noise_floor_db']} dB | thresh={vad['silence_threshold_db']} dB", flush=True)

        segments = transcribe_audio_chunks_with_gemini(
            ffmpeg_exe=ffmpeg_exe,
            audio_path=a_path,
            vad=vad,
            short_key=skey,
            beats=pair["beats"],
            script_text=pair["script_text"],
            cache_dir=SCRATCH_ROOT / "chunks",
            api_key=api_key,
        )
        print(f"  Transcribed {len(segments)} total segments/takes across chunks.", flush=True)

        offset = sync["audio_to_video_offset_sec"]
        for seg in segments:
            seg["video_in_sec"] = round(max(0.0, seg["audio_in_sec"] + offset), 2)
            seg["video_out_sec"] = round(max(0.0, seg["audio_out_sec"] + offset), 2)

        # Probe YCrCb head/skin centroid, exposure, and motion on candidate cut boundaries
        for seg in segments:
            if seg["composite_score"] >= 5.5 or seg["off_script_value"] in ("on_script", "high_keep", "optional_keep"):
                seg["pose_in"] = analyze_video_frame_pose_exposure(ffmpeg_exe, v_path, seg["video_in_sec"])
                seg["pose_out"] = analyze_video_frame_pose_exposure(ffmpeg_exe, v_path, seg["video_out_sec"])
            else:
                seg["pose_in"] = {"ok": False}
                seg["pose_out"] = {"ok": False}

        # Group by script beat to recommend primary takes cleanly
        beat_order = [b[0] for b in pair["beats"]]
        beat_candidates: Dict[str, List[Dict[str, Any]]] = {b: [] for b in beat_order}
        off_script_candidates: List[Dict[str, Any]] = []
        for seg in segments:
            btag = seg["script_beat_tag"]
            if btag in beat_candidates and seg["stumble_or_artifact"] not in ("false_start", "throat_clear", "chatter"):
                beat_candidates[btag].append(seg)
            elif btag == "OFF_SCRIPT" or seg["off_script_value"] in ("high_keep", "optional_keep"):
                off_script_candidates.append(seg)

        audit_out["shorts"][skey] = {
            "title": pair["title"],
            "video_info": v_info,
            "audio_info": a_info,
            "audio_loudness": a_loud,
            "sync": sync,
            "vad_summary": {
                "noise_floor_db": vad["noise_floor_db"],
                "speech_p85_db": vad["speech_p85_db"],
                "silence_threshold_db": vad["silence_threshold_db"],
                "speech_island_count": len(vad["islands"]),
                "islands": vad["islands"],
            },
            "segments": segments,
            "off_script_candidates": off_script_candidates,
        }

    out_json = SHORTS_OUT_DIR / "phase1_audit_data.json"
    out_json.write_text(json.dumps(audit_out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved forensic Phase 1 JSON -> {out_json}", flush=True)


if __name__ == "__main__":
    main()
