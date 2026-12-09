"""Generate Egyptian Arabic sentence-by-sentence Ear-Prompting («تلقين») MP3s for Weekly Dual 3-Min Shorts."""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import edge_tts
import numpy as np
import requests

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from core.api_credentials_manager import APICredentialsManager
from tools.asset_engine import find_ffmpeg_executable

VOICE_AR_EG = "ar-EG-ShakirNeural"
VOICE_RATE = "+8%"
GEMINI_TTS_MODELS = [
    "gemini-3.8-flash-lite-tts",
    "gemini-3.8-flash-tts",
    "gemini-2.5-flash-preview-tts",
    "gemini-3.1-flash-tts-preview",
    "gemini-2.5-pro-preview-tts",
]
GEMINI_TTS_VOICE = "Charon"
DEFAULT_SCRIPTS_MD = ROOT_DIR / "media" / "season0_launch" / "ep1_honda" / "weekly_dual_3min_shorts_scripts.md"
DEFAULT_OUT_DIR = ROOT_DIR / "media" / "season0_launch" / "ep1_honda" / "shorts"


def parse_weekly_shorts_scripts(md_path: Path) -> List[Dict[str, str]]:
    """Extract Teleprompter Sections body copy for Weekly Short #1 and Short #2."""
    text = Path(md_path).read_text(encoding="utf-8")
    sections = re.split(r"(?m)^##\s+Weekly Short #\d+.*?$", text)
    headers = re.findall(r"(?m)^##\s+Weekly Short #(\d+)\s*\(([^)]+)\):\s*(.+)$", text)

    parsed: List[Dict[str, str]] = []
    for idx, (num_str, day_str, subtitle) in enumerate(headers):
        block = sections[idx + 1] if (idx + 1) < len(sections) else ""
        title_m = re.search(r"^\s*-\s*\*\*Title \(Arabic\)\*\*:\s*(.+)$", block, re.M)
        hook_m = re.search(r"^\s*-\s*\*\*9:16 Top Hook\*\*:\s*`?([^`\n]+)`?$", block, re.M)
        tele_m = re.search(
            r"###\s+Teleprompter Sections\s*(.*?)(?:\n###\s+5-Platform|\n---\s*$|\Z)",
            block,
            re.S,
        )
        raw_tele = tele_m.group(1) if tele_m else ""
        kept_lines: List[str] = []
        skip_section = False
        for line in raw_tele.splitlines():
            s = line.strip()
            if s.startswith("####"):
                skip_section = "Branded End-Screen" in s or "End-Screen" in s
                continue
            if skip_section or not s:
                if not skip_section and kept_lines and kept_lines[-1] != "":
                    kept_lines.append("")
                continue
            if s.startswith("End-screen visual:"):
                continue
            kept_lines.append(s.replace("**", "").strip())

        body_text = "\n".join(kept_lines).strip()
        parsed.append({
            "index": num_str,
            "day": day_str.strip(),
            "subtitle": subtitle.strip(),
            "title_ar": (title_m.group(1).strip() if title_m else subtitle.strip()),
            "hook_9_16": (hook_m.group(1).strip() if hook_m else subtitle.strip()),
            "body_text": body_text,
        })
    return parsed


def chunk_arabic_for_talqeen(text: str, min_words: int = 7, max_words: int = 18) -> List[str]:
    """Split Arabic teleprompter copy into natural 7-18 word ear-prompt clauses."""
    raw_clauses: List[str] = []
    for para in text.splitlines():
        p = re.sub(r"\s+", " ", para).strip()
        if not p:
            continue
        # Split after sentence endings (?, !, ;, .., ., :) while preserving punctuation
        parts = re.split(r"(?<=[؟!؛])\s+|(?<=\.\.)\s+|(?<=[^.]\.)\s+|(?<=:)\s+", p)
        for part in parts:
            part = part.strip()
            if not part:
                continue
            if len(part.split()) <= max_words:
                raw_clauses.append(part)
                continue
            # Split overly long sentences cleanly on Arabic comma '،'
            sub_parts = re.split(r"(?<=،)\s+", part)
            buf = ""
            for sp in sub_parts:
                sp = sp.strip()
                if not sp:
                    continue
                cand = f"{buf} {sp}".strip() if buf else sp
                if len(cand.split()) <= max_words:
                    buf = cand
                else:
                    if buf:
                        raw_clauses.append(buf)
                    if len(sp.split()) <= max_words:
                        buf = sp
                    else:
                        # Last-resort split on natural Arabic conjunctions/prepositions near max_words - 4
                        words = sp.split()
                        break_starts = ("اللي", "أو", "لأن", "عشان", "بس", "لكن", "قبل", "بعد", "بين", "بسبب", "وبين")
                        pos = 0
                        while pos < len(words):
                            if (len(words) - pos) <= max_words:
                                buf = " ".join(words[pos:])
                                break
                            target = min(len(words) - 1, pos + max(min_words, max_words - 3))
                            cut = target
                            for cand_i in range(target, pos + min_words - 1, -1):
                                w_clean = words[cand_i].strip("،.")
                                if w_clean in break_starts or (w_clean.startswith("و") and len(w_clean) > 3):
                                    cut = cand_i
                                    break
                            raw_clauses.append(" ".join(words[pos:cut]))
                            pos = cut
            if buf:
                raw_clauses.append(buf)

    # Merge tiny trailing fragments (< min_words) with neighbors when combined <= max_words
    merged: List[str] = []
    for cl in raw_clauses:
        w_cnt = len(cl.split())
        if merged and w_cnt < min_words and (len(merged[-1].split()) + w_cnt) <= max_words:
            # Don't merge across an explicit question, exclamation, or sentence period
            if not merged[-1].endswith(("؟", "!", ".")):
                merged[-1] = f"{merged[-1]} {cl}"
                continue
        merged.append(cl)

    # Second pass: fold any isolated short chunk forward if it didn't fold backward
    final_chunks: List[str] = []
    i = 0
    while i < len(merged):
        cur = merged[i]
        if (
            len(cur.split()) < min_words
            and i + 1 < len(merged)
            and (len(cur.split()) + len(merged[i + 1].split())) <= max_words
        ):
            final_chunks.append(f"{cur} {merged[i + 1]}")
            i += 2
        else:
            final_chunks.append(cur)
            i += 1
    return final_chunks


async def _synth_phrase_edge(phrase: str, out_mp3: Path, voice: str = VOICE_AR_EG, rate: str = VOICE_RATE) -> None:
    comm = edge_tts.Communicate(phrase, voice=voice, rate=rate)
    await comm.save(str(out_mp3))


def _decode_mp3_pcm_44k_stereo(ffmpeg_exe: str, mp3_path: Path) -> bytes:
    proc = subprocess.run(
        [
            ffmpeg_exe,
            "-v",
            "error",
            "-i",
            str(mp3_path),
            "-vn",
            "-ac",
            "2",
            "-ar",
            "44100",
            "-f",
            "s16le",
            "pipe:1",
        ],
        capture_output=True,
        check=True,
    )
    return proc.stdout


def _trim_pcm_silence_44k_stereo(pcm_bytes: bytes, threshold_db: float = -45.0, head_pad_sec: float = 0.02, tail_pad_sec: float = 0.06) -> bytes:
    """Trim leading/trailing silence (< threshold_db) from 44.1kHz stereo s16le PCM bytes."""
    if not pcm_bytes:
        return pcm_bytes
    samples = np.frombuffer(pcm_bytes, dtype=np.int16).reshape(-1, 2)
    n_samples = samples.shape[0]
    win = 441  # 10ms @ 44.1kHz
    n_wins = n_samples // win
    if n_wins <= 2:
        return pcm_bytes
    thresh = 10.0 ** (threshold_db / 20.0)
    win_arr = samples[: n_wins * win].astype(np.float32) / 32768.0
    win_arr = win_arr.reshape(n_wins, win, 2)
    rms = np.sqrt(np.mean(win_arr * win_arr, axis=(1, 2)))
    active = np.where(rms > thresh)[0]
    if len(active) == 0:
        return pcm_bytes
    s0 = max(0, int(active[0]) * win - int(head_pad_sec * 44100))
    s1 = min(n_samples, (int(active[-1]) + 1) * win + int(tail_pad_sec * 44100))
    return samples[s0:s1].tobytes()


def _decode_gemini_audio_to_pcm_44k_stereo(inline_data: Dict[str, Any], ffmpeg_exe: str) -> bytes:
    mime = str(inline_data.get("mimeType") or "").lower()
    raw_audio = base64.b64decode(inline_data["data"])
    if "wav" in mime:
        ff_cmd = [ffmpeg_exe, "-v", "error", "-i", "pipe:0", "-vn", "-ac", "2", "-ar", "44100", "-f", "s16le", "pipe:1"]
    else:
        rate_m = re.search(r"rate=(\d+)", mime)
        in_rate = rate_m.group(1) if rate_m else "24000"
        ff_cmd = [
            ffmpeg_exe,
            "-v",
            "error",
            "-f",
            "s16le",
            "-ar",
            in_rate,
            "-ac",
            "1",
            "-i",
            "pipe:0",
            "-ac",
            "2",
            "-ar",
            "44100",
            "-f",
            "s16le",
            "pipe:1",
        ]
    conv = subprocess.run(ff_cmd, input=raw_audio, capture_output=True, check=True)
    return _trim_pcm_silence_44k_stereo(conv.stdout)


def _call_gemini_tts_raw(prompt: str, ffmpeg_exe: str, api_key: str, voice_name: str = GEMINI_TTS_VOICE) -> bytes:
    """Invoke Gemini Native TTS across model cascade with backoff and decode to 44.1kHz stereo s16le PCM."""
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice_name}}},
        },
    }
    backoffs = [2, 5, 10]
    last_err = ""
    for model_name in GEMINI_TTS_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        for attempt in range(len(backoffs) + 1):
            try:
                resp = requests.post(url, json=payload, timeout=60)
                if resp.status_code in (429, 500, 503):
                    last_err = f"{model_name} HTTP {resp.status_code}: {resp.text[:200]}"
                    if attempt < len(backoffs):
                        time.sleep(backoffs[attempt])
                        continue
                    break
                if not resp.ok:
                    last_err = f"{model_name} HTTP {resp.status_code}: {resp.text[:200]}"
                    break
                data = resp.json()
                parts = (data.get("candidates") or [{}])[0].get("content", {}).get("parts") or []
                inline = next((pt.get("inlineData") for pt in parts if isinstance(pt, dict) and pt.get("inlineData")), None)
                if not inline or not inline.get("data"):
                    last_err = f"{model_name} returned no inlineData audio"
                    if attempt < len(backoffs):
                        time.sleep(backoffs[attempt])
                        continue
                    break
                return _decode_gemini_audio_to_pcm_44k_stereo(inline, ffmpeg_exe)
            except Exception as exc:
                last_err = f"{model_name}: {exc}"
                if attempt < len(backoffs):
                    time.sleep(backoffs[attempt])
                    continue
                break
    raise RuntimeError(f"All Gemini TTS models failed: {last_err}")


def _normalize_tts_arabic(text: str) -> str:
    """Apply phonetic text normalization for cleaner bilingual brand pronunciation."""
    return str(text).replace("آبل", "Apple").strip()


def _synth_phrase_gemini_tts(
    phrase: str,
    ffmpeg_exe: str,
    api_key: str,
    voice_name: str = GEMINI_TTS_VOICE,
) -> bytes:
    """Synthesize a single phrase via Gemini Native TTS (pure text only -> 44.1kHz stereo s16le PCM)."""
    clean_text = _normalize_tts_arabic(phrase)
    return _call_gemini_tts_raw(clean_text, ffmpeg_exe=ffmpeg_exe, api_key=api_key, voice_name=voice_name)


def _synth_batch_gemini_tts(
    batch_phrases: List[str],
    ffmpeg_exe: str,
    api_key: str,
    voice_name: str = GEMINI_TTS_VOICE,
) -> List[bytes]:
    """Synthesize up to batch_size pure-Arabic phrases in 1 API call and split along inter-line pauses."""
    joined = "\n\n...\n\n".join(_normalize_tts_arabic(p) for p in batch_phrases)
    batch_pcm = _call_gemini_tts_raw(joined, ffmpeg_exe=ffmpeg_exe, api_key=api_key, voice_name=voice_name)
    return _split_batch_pcm_into_phrases(batch_pcm, expected_count=len(batch_phrases))


def _split_batch_pcm_into_phrases(pcm_bytes: bytes, expected_count: int) -> List[bytes]:
    """Split a 44.1kHz stereo s16le batch PCM buffer into expected_count segments along quiet gaps."""
    trimmed = _trim_pcm_silence_44k_stereo(pcm_bytes)
    if expected_count <= 1 or not trimmed:
        return [trimmed]

    samples = np.frombuffer(trimmed, dtype=np.int16).reshape(-1, 2)
    n_samples = samples.shape[0]
    win = 882  # 20ms @ 44.1kHz
    n_wins = n_samples // win
    if n_wins < 20:
        return [trimmed]

    win_arr = samples[: n_wins * win].astype(np.float32) / 32768.0
    win_arr = win_arr.reshape(n_wins, win, 2)
    rms = np.sqrt(np.mean(win_arr * win_arr, axis=(1, 2)))
    dbfs = 20.0 * np.log10(rms + 1e-9)

    needed = expected_count - 1
    edge_frames = int(1.0 / 0.02)
    min_gap_frames = int(1.4 / 0.02)

    selected_centers: List[int] = []
    for db_lim, min_run in ((-35.0, 12), (-32.0, 9), (-29.0, 7), (-25.0, 5)):
        runs: List[Tuple[float, int]] = []
        run_start = None
        for idx, val in enumerate(dbfs):
            if val <= db_lim:
                if run_start is None:
                    run_start = idx
            elif run_start is not None:
                run_len = idx - run_start
                center = (run_start + idx) // 2
                if run_len >= min_run and edge_frames <= center <= (n_wins - edge_frames):
                    score = float(run_len) * max(1.0, float(-np.mean(dbfs[run_start:idx])))
                    runs.append((score, center))
                run_start = None
        if run_start is not None:
            run_len = n_wins - run_start
            center = (run_start + n_wins) // 2
            if run_len >= min_run and edge_frames <= center <= (n_wins - edge_frames):
                score = float(run_len) * max(1.0, float(-np.mean(dbfs[run_start:n_wins])))
                runs.append((score, center))

        runs.sort(reverse=True, key=lambda x: x[0])
        chosen: List[int] = []
        for _, ctr in runs:
            if all(abs(ctr - prev) >= min_gap_frames for prev in chosen):
                chosen.append(ctr)
                if len(chosen) == needed:
                    break
        if len(chosen) >= len(selected_centers):
            selected_centers = chosen
        if len(selected_centers) == needed:
            break

    split_frames = sorted(selected_centers)
    # Fallback: if fewer than needed quiet runs were found, split the longest segment at its quietest interior frame
    while len(split_frames) < needed:
        bounds = [0] + split_frames + [n_wins]
        best_gap_idx = max(range(len(bounds) - 1), key=lambda k: bounds[k + 1] - bounds[k])
        lo = bounds[best_gap_idx] + edge_frames
        hi = bounds[best_gap_idx + 1] - edge_frames
        if hi <= lo:
            break
        quiet_rel = int(np.argmin(dbfs[lo:hi]))
        split_frames = sorted(split_frames + [lo + quiet_rel])

    frame_bounds = [0] + split_frames + [n_wins]
    segments: List[bytes] = []
    for k in range(len(frame_bounds) - 1):
        s0 = frame_bounds[k] * win
        s1 = n_samples if k == len(frame_bounds) - 2 else frame_bounds[k + 1] * win
        seg_bytes = _trim_pcm_silence_44k_stereo(samples[s0:s1].tobytes())
        segments.append(seg_bytes)
    return segments


def build_talqeen_mp3(
    phrases: List[str],
    out_mp3: Path,
    tmp_dir: Path,
    ffmpeg_exe: str,
    engine: str = "gemini",
    batch_size: int = 6,
    lead_in_sec: float = 1.5,
) -> Dict[str, Any]:
    """Synthesize phrases cleanly (batched for Gemini quota safety) and stitch with adaptive delivery silence."""
    tmp_dir.mkdir(parents=True, exist_ok=True)
    bytes_per_sec = 44100 * 2 * 2  # 44.1kHz stereo 16-bit PCM
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    pcm_chunks: List[bytes] = []
    if engine == "gemini":
        if not api_key:
            raise EnvironmentError("GEMINI_API_KEY is required for --engine gemini")
        eff_batch = max(1, int(batch_size))
        if eff_batch == 1:
            for phr in phrases:
                pcm_chunks.append(_synth_phrase_gemini_tts(phr, ffmpeg_exe=ffmpeg_exe, api_key=api_key))
        else:
            for start_i in range(0, len(phrases), eff_batch):
                group = phrases[start_i : start_i + eff_batch]
                segs = _synth_batch_gemini_tts(group, ffmpeg_exe=ffmpeg_exe, api_key=api_key)
                pcm_chunks.extend(segs)
    else:
        async def _run_all() -> List[Path]:
            paths: List[Path] = []
            for idx, phr in enumerate(phrases, start=1):
                p = tmp_dir / f"phrase_{idx:03d}.mp3"
                await _synth_phrase_edge(phr, p)
                paths.append(p)
            return paths

        for mp3_p in asyncio.run(_run_all()):
            pcm_chunks.append(_trim_pcm_silence_44k_stereo(_decode_mp3_pcm_44k_stereo(ffmpeg_exe, mp3_p)))

    pcm_buffer = bytearray(b"\x00" * (int(round(lead_in_sec * 44100)) * 4))
    cues: List[Dict[str, Any]] = []
    cursor_sec = float(lead_in_sec)

    for idx, (phr, pcm) in enumerate(zip(phrases, pcm_chunks), start=1):
        dur_sec = len(pcm) / float(bytes_per_sec)
        pause_sec = max(3.5, min(9.5, round(dur_sec * 1.40 + 1.5, 2)))
        silence_samples = int(round(pause_sec * 44100))

        cues.append({
            "index": idx,
            "start_sec": round(cursor_sec, 2),
            "spoken_sec": round(dur_sec, 2),
            "pause_sec": pause_sec,
            "words": len(phr.split()),
            "text": phr,
        })
        pcm_buffer.extend(pcm)
        pcm_buffer.extend(b"\x00" * (silence_samples * 4))
        cursor_sec += dur_sec + pause_sec

    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            "-v",
            "error",
            "-f",
            "s16le",
            "-ar",
            "44100",
            "-ac",
            "2",
            "-i",
            "pipe:0",
            "-codec:a",
            "libmp3lame",
            "-q:a",
            "3",
            str(out_mp3),
        ],
        input=bytes(pcm_buffer),
        check=True,
    )
    return {
        "mp3_path": str(out_mp3),
        "phrase_count": len(cues),
        "total_duration_sec": round(cursor_sec, 2),
        "size_bytes": out_mp3.stat().st_size,
        "cues": cues,
    }


def send_audio_telegram(
    mp3_path: Path,
    title: str,
    caption: str,
) -> Dict[str, Any]:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not (token and chat_id):
        return {"status": "skipped_missing_credentials", "file": str(mp3_path)}
    try:
        with Path(mp3_path).open("rb") as fh:
            resp = requests.post(
                f"https://api.telegram.org/bot{token}/sendAudio",
                data={
                    "chat_id": chat_id,
                    "title": title,
                    "performer": "Business حواديت — تلقين",
                    "caption": caption,
                },
                files={"audio": (mp3_path.name, fh, "audio/mpeg")},
                timeout=60,
            )
        data = resp.json() if resp.content else {}
        return {
            "status": "sent" if resp.ok else "error",
            "status_code": resp.status_code,
            "message_id": (data.get("result") or {}).get("message_id"),
            "description": data.get("description", ""),
        }
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Egyptian Arabic Talqeen (ear-prompt) MP3s for Weekly 3-Min Shorts.")
    parser.add_argument("--scripts-md", type=str, default=str(DEFAULT_SCRIPTS_MD), help="Path to weekly_dual_3min_shorts_scripts.md")
    parser.add_argument("--out-dir", type=str, default=str(DEFAULT_OUT_DIR), help="Directory to save short1_talqeen.mp3 & short2_talqeen.mp3")
    parser.add_argument("--engine", choices=["gemini", "edge"], default="gemini", help="TTS engine (gemini=Cairene Egyptian human voice, edge=fallback)")
    parser.add_argument("--only-short", choices=["1", "2", "all"], default="all", help="Regenerate only Short 1, only Short 2, or both")
    parser.add_argument("--batch-size", type=int, default=3, help="Phrases per Gemini TTS request (default 3 for clean pause splitting)")
    parser.add_argument("--send-telegram", action="store_true", help="Send generated MP3 files to configured Telegram chat")
    args = parser.parse_args()

    APICredentialsManager()
    ffmpeg_exe = find_ffmpeg_executable()
    if not ffmpeg_exe:
        raise FileNotFoundError("ffmpeg executable not found.")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_root = out_dir / "_tmp_talqeen"
    shorts = parse_weekly_shorts_scripts(Path(args.scripts_md))
    if len(shorts) < 2:
        raise ValueError(f"Expected 2 shorts in {args.scripts_md}, found {len(shorts)}")

    target_shorts = [s for s in shorts[:2] if args.only_short == "all" or s["index"] == args.only_short]

    voice_desc = f"Gemini Native TTS ({GEMINI_TTS_MODELS[0]} / {GEMINI_TTS_VOICE}, Cairene Egyptian)" if args.engine == "gemini" else f"Edge TTS ({VOICE_AR_EG} {VOICE_RATE})"
    cue_sections: Dict[str, List[str]] = {}
    cue_sheet_path = out_dir / "talqeen_cue_sheet.txt"
    if args.only_short != "all" and cue_sheet_path.exists():
        # Preserve existing cue sections for the Short we did NOT regenerate
        cur_id: Optional[str] = None
        for line in cue_sheet_path.read_text(encoding="utf-8").splitlines():
            m_sec = re.match(r"^##\s+Short\s+#(\d+)", line)
            if m_sec:
                cur_id = m_sec.group(1)
                cue_sections[cur_id] = [line]
            elif cur_id is not None:
                cue_sections[cur_id].append(line)

    report: Dict[str, Any] = {"engine": args.engine, "only_short": args.only_short, "batch_size": args.batch_size, "shorts": []}

    telegram_titles = {
        "1": "Short 1 Talqeen V2 (Egyptian) - ٣ قواعد تنقذ شركتك",
        "2": "Short 2 Talqeen (Final Egyptian) - حرب الـ AI وعربية Apple",
    }

    try:
        for sh in target_shorts:
            idx = sh["index"]
            phrases = chunk_arabic_for_talqeen(sh["body_text"])
            out_mp3 = out_dir / f"short{idx}_talqeen.mp3"
            build_res = build_talqeen_mp3(
                phrases=phrases,
                out_mp3=out_mp3,
                tmp_dir=tmp_root / f"s{idx}",
                ffmpeg_exe=ffmpeg_exe,
                engine=args.engine,
                batch_size=args.batch_size,
            )

            sec_lines: List[str] = [
                f"## Short #{idx} ({sh['day']}): {sh['title_ar']}",
                f"File: {out_mp3.name} | Segments: {build_res['phrase_count']} | Total: {build_res['total_duration_sec']:.1f}s",
                "",
            ]
            for c in build_res["cues"]:
                sec_lines.append(
                    f"[{c['index']:02d}] @ {c['start_sec']:6.2f}s | speak={c['spoken_sec']:4.2f}s -> pause={c['pause_sec']:4.2f}s | ({c['words']}w) {c['text']}"
                )
            sec_lines.append("")
            cue_sections[idx] = sec_lines

            tg_res = None
            if args.send_telegram:
                tg_title = telegram_titles.get(idx, f"Short {idx} Talqeen V2 (Egyptian)")
                tg_caption = (
                    f"🎧 ملف التلقين المحدّث V2 (لهجة مصرية قاهرية طبيعية) — Short #{idx} ({sh['day']})\n"
                    f"{sh['title_ar']}\n"
                    f"• {build_res['phrase_count']} جملة | المدة الإجمالية: {int(build_res['total_duration_sec'] // 60)}m {int(build_res['total_duration_sec'] % 60):02d}s\n"
                    f"💡 البس AirPod واحدة في الودن البعيدة عن المايك، واسمع كل جملة وكررها للكاميرا في فترة الصمت."
                )
                tg_res = send_audio_telegram(out_mp3, tg_title, tg_caption)

            report["shorts"].append({
                "index": idx,
                "title_ar": sh["title_ar"],
                "mp3_path": str(out_mp3),
                "phrase_count": build_res["phrase_count"],
                "total_duration_sec": build_res["total_duration_sec"],
                "size_bytes": build_res["size_bytes"],
                "telegram": tg_res,
            })
    finally:
        if tmp_root.exists():
            shutil.rmtree(tmp_root, ignore_errors=True)

    cue_lines: List[str] = [
        "# Business حواديت — Talqeen (تلقين) Ear-Prompt Cue Sheet",
        f"# Voice: {voice_desc} | Formula: pause = clamp(spoken_sec * 1.40 + 1.5, 3.5s, 9.5s)",
        "",
    ]
    for sec_key in sorted(cue_sections.keys()):
        cue_lines.extend(cue_sections[sec_key])
    cue_sheet_path.write_text("\n".join(cue_lines), encoding="utf-8")
    report["cue_sheet_path"] = str(cue_sheet_path)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
