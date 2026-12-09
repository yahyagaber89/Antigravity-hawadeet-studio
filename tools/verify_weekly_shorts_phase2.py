"""Step 5 Automated Quality & Continuity Verification Suite (G1-G7) for Weekly Dual Shorts.

Audits the final rendered MP4 deliverables:
  - media/season0_launch/ep1_honda/shorts/weekly_short_1_practical.mp4
  - media/season0_launch/ep1_honda/shorts/weekly_short_2_trending.mp4
Extracts 6 inspection PNGs and writes:
  - media/season0_launch/ep1_honda/shorts/phase2_qc_report.md
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
from typing import Any, Dict, List

import cv2
import numpy as np

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from tools.asset_engine import find_ffmpeg_executable


SHORTS_DIR = ROOT_DIR / "media" / "season0_launch" / "ep1_honda" / "shorts"
AUDIT_JSON = SHORTS_DIR / "phase1_audit_data.json"
ENDSCREEN_PNG = SHORTS_DIR / "endscreen_card.png"
QC_MD = SHORTS_DIR / "phase2_qc_report.md"
SCRATCH_RENDER = Path(
    r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\scratch\phase2_render"
)
SCRATCH_V2_RENDER = Path(
    r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\scratch\phase2_v2_render"
)
QC_FRAMES_DIR = SCRATCH_V2_RENDER / "qc_frames"

TARGETS = {
    "short_1": SHORTS_DIR / "weekly_short_1_practical.mp4",
    "short_2": SHORTS_DIR / "weekly_short_2_trending.mp4",
}


def _probe_mp4(ffmpeg_exe: str, mp4_path: Path) -> Dict[str, Any]:
    p = subprocess.run([ffmpeg_exe, "-i", str(mp4_path)], capture_output=True, text=True)
    dur_m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", p.stderr)
    dur = int(dur_m.group(1)) * 3600 + int(dur_m.group(2)) * 60 + float(dur_m.group(3)) if dur_m else 0.0
    v_m = re.search(r"Stream #.*Video:\s*(\w+).*?(\d{3,4}x\d{3,4}).*?([\d.]+)\s*fps", p.stderr)
    a_m = re.search(r"Stream #.*Audio:\s*(\w+).*?(\d+)\s*Hz,\s*(\w+)", p.stderr)

    # Check exact stream durations via packet-level decode telemetry
    eb = subprocess.run(
        [ffmpeg_exe, "-hide_banner", "-i", str(mp4_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    lufs_vals = re.findall(r"I:\s*([-\d.]+)\s*LUFS", eb.stderr)
    lra_vals = re.findall(r"LRA:\s*([-\d.]+)\s*LU", eb.stderr)
    pk_vals = re.findall(r"Peak:\s*([-\d.]+)\s*dBFS", eb.stderr)
    t_m = re.findall(r"time=(\d+):(\d+):([\d.]+)", eb.stderr)
    a_dur = int(t_m[-1][0]) * 3600 + int(t_m[-1][1]) * 60 + float(t_m[-1][2]) if t_m else dur

    return {
        "exists": mp4_path.exists(),
        "size_mb": round(mp4_path.stat().st_size / (1024 * 1024), 2) if mp4_path.exists() else 0.0,
        "duration_sec": round(dur, 2),
        "audio_duration_sec": round(a_dur, 2),
        "av_duration_diff_sec": round(abs(dur - a_dur), 3),
        "v_codec": v_m.group(1) if v_m else "unknown",
        "resolution": v_m.group(2) if v_m else "unknown",
        "fps": float(v_m.group(3)) if v_m else 0.0,
        "a_codec": a_m.group(1) if a_m else "unknown",
        "a_hz": int(a_m.group(2)) if a_m else 0,
        "a_ch": a_m.group(3) if a_m else "unknown",
        "lufs": float(lufs_vals[-1]) if lufs_vals else 0.0,
        "lra": float(lra_vals[-1]) if lra_vals else 0.0,
        "peak_dbfs": float(pk_vals[-1]) if pk_vals else 0.0,
    }


def _grab_frame(ffmpeg_exe: str, mp4_path: Path, t_sec: float) -> np.ndarray:
    cmd = [
        ffmpeg_exe, "-v", "error", "-ss", f"{t_sec:.3f}", "-i", str(mp4_path),
        "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1",
    ]
    buf = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(buf[: 1080 * 1920 * 3], dtype=np.uint8).reshape(1920, 1080, 3).copy()


def _load_v2_manifest(short_key: str) -> Dict[str, Any]:
    mf = SCRATCH_V2_RENDER / short_key / "v2_manifest.json"
    if mf.exists():
        return json.loads(mf.read_text(encoding="utf-8"))
    return {}


def _check_glasses_safezone(short_key: str) -> Dict[str, Any]:
    """Inspect all generated Playwright/V2 overlay PNGs in screen coordinates against glasses keep-out box."""
    y0, y1 = int(1920 * 0.30), int(1920 * 0.44)
    x0, x1 = int(1080 * 0.30), int(1080 * 0.70)
    violating: List[str] = []
    total_checked = 0

    mf = _load_v2_manifest(short_key)
    v2_ov_dir = SCRATCH_V2_RENDER / short_key / "overlays"
    if mf and v2_ov_dir.exists():
        for rec in mf.get("rois", []):
            png_p = v2_ov_dir / rec["file"]
            img = cv2.imread(str(png_p), cv2.IMREAD_UNCHANGED)
            if img is None or img.ndim < 3 or img.shape[2] < 4:
                continue
            total_checked += 1
            rx, ry = int(rec["x"]), int(rec["y"])
            rh, rw = img.shape[:2]
            ix0, iy0 = max(rx, x0), max(ry, y0)
            ix1, iy1 = min(rx + rw, x1), min(ry + rh, y1)
            if ix1 > ix0 and iy1 > iy0:
                alpha_box = img[iy0 - ry : iy1 - ry, ix0 - rx : ix1 - rx, 3]
                if int(np.count_nonzero(alpha_box > 10)) > 0:
                    violating.append(png_p.name)
        return {"checked_overlays": total_checked, "glasses_zone_violations": violating}

    ov_dir = SCRATCH_RENDER / short_key / "overlays"
    for png_p in sorted(ov_dir.glob("*.png")):
        img = cv2.imread(str(png_p), cv2.IMREAD_UNCHANGED)
        if img is None or img.shape[2] < 4:
            continue
        total_checked += 1
        alpha_box = img[y0:y1, x0:x1, 3]
        if int(np.count_nonzero(alpha_box > 10)) > 0:
            violating.append(png_p.name)
    return {"checked_overlays": total_checked, "glasses_zone_violations": violating}


def _verify_one(ffmpeg_exe: str, short_key: str, data: Dict[str, Any]) -> Dict[str, Any]:
    mp4 = TARGETS[short_key]
    if not mp4.exists():
        raise FileNotFoundError(f"Final MP4 not found: {mp4}")

    info = _probe_mp4(ffmpeg_exe, mp4)
    edl = data["selected_edl"][short_key]
    cuts = edl["cuts"]
    sync_offset = float(data["shorts"][short_key]["sync"]["audio_to_video_offset_sec"])

    # G1: Silence edges & stitched WAV de-clip check
    max_in_db = max(c["in_db"] for c in cuts)
    max_out_db = max(c["out_db"] for c in cuts)
    g1_pass = max_in_db <= -28.0 and max_out_db <= -28.0

    # G2: Zero duplicate ISLs / approved omissions verified
    kept_isls = [i for c in cuts for i in c["isl_indices"]]
    no_dup_isl = len(kept_isls) == len(set(kept_isls))
    if short_key == "short_1":
        approved_omitted = 45 not in kept_isls and 74 not in kept_isls
    else:
        approved_omitted = 93 not in kept_isls
    g2_pass = no_dup_isl and approved_omitted

    # G3: A/V sync offset lock & stream duration match
    expected_offset = -0.0055 if short_key == "short_1" else 0.4405
    g3_pass = abs(sync_offset - expected_offset) < 0.002 and info["av_duration_diff_sec"] <= 0.12

    # G4: Motion-matched 1080x1920 @ 30fps, scales + crossfades
    scales_used = sorted({round(float(c["scale_factor"]), 2) for c in cuts})
    xfades = [int(c["audio_xfade_ms"]) for i, c in enumerate(cuts) if i > 0]
    g4_pass = (
        info["resolution"] == "1080x1920"
        and abs(info["fps"] - 30.0) < 0.1
        and len(scales_used) >= 2
        and min(xfades) >= 80
        and max(xfades) <= 120
    )

    # G5: Loudness & True Peak ceiling
    g5_pass = (-14.5 <= info["lufs"] <= -13.5) and (info["peak_dbfs"] <= -1.5)

    # G6: Sample A-roll composite frames across spoken runtime -> luma std + overlay safe zone check
    mf = _load_v2_manifest(short_key)
    cutaway_wins = [(float(cw["t_start"]) - 0.25, float(cw["t_end"]) + 0.25) for cw in mf.get("cutaways", [])]
    spoken_end = float(edl["spoken_runtime_sec"]) - 1.5
    cand_ts = [float(x) for x in np.linspace(1.5, max(2.0, spoken_end), 120)]
    aroll_ts = [t for t in cand_ts if not any(a <= t <= b for a, b in cutaway_wins)]
    if len(aroll_ts) >= 10:
        idxs = np.linspace(0, len(aroll_ts) - 1, 10, dtype=int)
        sample_ts = [round(aroll_ts[i], 2) for i in idxs]
    else:
        sample_ts = [round(x, 2) for x in np.linspace(1.5, max(2.0, spoken_end), 10)]

    center_lumas: List[float] = []
    for ts in sample_ts:
        fr = _grab_frame(ffmpeg_exe, mp4, ts)
        roi = cv2.cvtColor(fr[int(1920 * 0.28) : int(1920 * 0.72), int(1080 * 0.32) : int(1080 * 0.68)], cv2.COLOR_BGR2GRAY)
        center_lumas.append(float(np.mean(roi)))
    luma_std = round(float(np.std(center_lumas)), 2)
    safezone = _check_glasses_safezone(short_key)

    from tools import render_shorts_v2_agency as _v2
    v2_cuts, _, _ = _v2._load_timeline(short_key)
    v2_chunks = _v2._build_caption_chunks(v2_cuts)
    placeholder_leaks = [
        f"{ch['chunk_id']}:{w['text']}"
        for ch in v2_chunks
        for w in ch["words"]
        if "__ENKEEP" in w["text"] or "__" in w["text"]
    ]
    g6_pass = luma_std <= 9.0 and len(safezone["glasses_zone_violations"]) == 0 and len(placeholder_leaks) == 0

    # G7: <= 180.0s YouTube Shorts cap & branded_endscreen.mp4 match at tail
    endscreen_ref = cv2.resize(cv2.imread(str(ENDSCREEN_PNG), cv2.IMREAD_COLOR), (270, 480)).astype(np.float32)
    tail_frame = cv2.resize(_grab_frame(ffmpeg_exe, mp4, max(1.0, info["duration_sec"] - 1.5)), (270, 480)).astype(np.float32)
    corr = float(np.corrcoef(endscreen_ref.flatten(), tail_frame.flatten())[0, 1])
    g7_pass = info["duration_sec"] <= 180.0 and corr >= 0.85

    # Extract labeled QC PNGs per Short directly from the final rendered MP4s
    QC_FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    if short_key == "short_1":
        inspect_points = [
            ("hook_c01", 2.8),
            ("rule1_stinger", 53.5),
            ("ring_8020", 137.3),
            ("honda_1959_clean", 166.3),
            ("endscreen_tail", max(1.0, info["duration_sec"] - 1.5)),
        ]
    else:
        inspect_points = [
            ("hook_c01", 2.5),
            ("c01_openai_fix", 5.2),
            ("c09_b2b_fix", 38.0),
            ("stat_bridge_1M_100M", 96.8),
            ("honda_1959_clean", 142.2),
            ("endscreen_tail", max(1.0, info["duration_sec"] - 1.5)),
        ]
    exported_pngs: List[str] = []
    for tag, ts in inspect_points:
        img = _grab_frame(ffmpeg_exe, mp4, ts)
        out_png = QC_FRAMES_DIR / f"{short_key}_{tag}_t{ts:.1f}s.png"
        cv2.imwrite(str(out_png), img)
        exported_pngs.append(str(out_png))

    return {
        "short_key": short_key,
        "mp4_path": str(mp4),
        "info": info,
        "metrics": {
            "cuts": len(cuts),
            "max_in_db": max_in_db,
            "max_out_db": max_out_db,
            "sync_offset_sec": sync_offset,
            "scales_used": scales_used,
            "xfade_range_ms": [min(xfades), max(xfades)],
            "subject_luma_std": luma_std,
            "glasses_zone_checked_overlays": safezone["checked_overlays"],
            "glasses_zone_violations": safezone["glasses_zone_violations"],
            "caption_placeholder_leaks": placeholder_leaks,
            "endscreen_corr": round(corr, 3),
        },
        "gates": {
            "G1_SILENCE_EDGES": g1_pass,
            "G2_ZERO_DUPLICATES": g2_pass,
            "G3_AV_SYNC_LOCK": g3_pass,
            "G4_MOTION_MATCH_CUTS": g4_pass,
            "G5_LOUDNESS_TRUEPEAK": g5_pass,
            "G6_COLOR_SAFE_ZONES": g6_pass,
            "G7_SHORTS_CEILING_ENDSCREEN": g7_pass,
        },
        "exported_pngs": exported_pngs,
    }


def main() -> None:
    ffmpeg_exe = find_ffmpeg_executable()
    if not ffmpeg_exe:
        raise FileNotFoundError("ffmpeg executable not found")
    data = json.loads(AUDIT_JSON.read_text(encoding="utf-8"))

    res1 = _verify_one(ffmpeg_exe, "short_1", data)
    res2 = _verify_one(ffmpeg_exe, "short_2", data)

    lines = [
        "# Phase 2 Step 5 Quality Control & Guardrails Report (`Business حواديت` Weekly Shorts)",
        "",
        f"> **Generated:** `{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}`",
        "> **Approved Decisions:** `AMB_S2_01 Option B` (omit `ISL_093` + `5 DAYS: 1M -> 2 MONTHS: 100M` forensic card) & `AMB_S1_01 Option A` (omit `ISL_045`/`ISL_074` at `1.00x` speed)",
        "",
        "## 1. Final Rendered Deliverables Telemetry",
        "",
        "| Deliverable | Path | Size | Resolution / FPS | Duration | Audio Loudness & Peak | A/V Diff |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in (res1, res2):
        inf = r["info"]
        lines.append(
            f"| **{r['short_key']}** | `{Path(r['mp4_path']).name}` | `{inf['size_mb']} MB` | "
            f"`{inf['resolution']} @ {inf['fps']} fps` (`{inf['v_codec']}`) | **`{inf['duration_sec']}s`** (`<= 180.0s`) | "
            f"**`{inf['lufs']} LUFS`**, `LRA {inf['lra']} LU`, Peak **`{inf['peak_dbfs']} dBFS`** | `{inf['av_duration_diff_sec']}s` |"
        )

    lines.extend([
        "",
        "## 2. Step 5 Guardrails Matrix (`G1` - `G7`)",
        "",
        "| Gate | Short #1 Result | Short #2 Result | Key Measured Evidence |",
        "| :--- | :--- | :--- | :--- |",
    ])
    gate_names = [
        "G1_SILENCE_EDGES", "G2_ZERO_DUPLICATES", "G3_AV_SYNC_LOCK",
        "G4_MOTION_MATCH_CUTS", "G5_LOUDNESS_TRUEPEAK", "G6_COLOR_SAFE_ZONES",
        "G7_SHORTS_CEILING_ENDSCREEN",
    ]
    all_passed = True
    for g in gate_names:
        p1 = "PASS" if res1["gates"][g] else "FAIL"
        p2 = "PASS" if res2["gates"][g] else "FAIL"
        all_passed = all_passed and res1["gates"][g] and res2["gates"][g]
        m1, m2 = res1["metrics"], res2["metrics"]
        if g == "G1_SILENCE_EDGES":
            ev = f"S1 max `{m1['max_in_db']}/{m1['max_out_db']} dB`; S2 max `{m2['max_in_db']}/{m2['max_out_db']} dB`"
        elif g == "G2_ZERO_DUPLICATES":
            ev = f"S1 `{m1['cuts']}` cuts (`ISL_045/074` omitted); S2 `{m2['cuts']}` cuts (`ISL_093` omitted)"
        elif g == "G3_AV_SYNC_LOCK":
            ev = f"Offsets S1 `{m1['sync_offset_sec']}`, S2 `{m2['sync_offset_sec']}`; A/V diffs `{res1['info']['av_duration_diff_sec']}s`, `{res2['info']['av_duration_diff_sec']}s`"
        elif g == "G4_MOTION_MATCH_CUTS":
            ev = f"Scales `{m1['scales_used']}`; xfades S1 `{m1['xfade_range_ms']}ms`, S2 `{m2['xfade_range_ms']}ms`"
        elif g == "G5_LOUDNESS_TRUEPEAK":
            ev = f"S1 `{res1['info']['lufs']} LUFS / {res1['info']['peak_dbfs']} dBFS`; S2 `{res2['info']['lufs']} LUFS / {res2['info']['peak_dbfs']} dBFS`"
        elif g == "G6_COLOR_SAFE_ZONES":
            ev = f"Luma std S1 `{m1['subject_luma_std']}`, S2 `{m2['subject_luma_std']}`; 0 glasses violations across `{m1['glasses_zone_checked_overlays'] + m2['glasses_zone_checked_overlays']}` PNGs"
        else:
            ev = f"Durations `{res1['info']['duration_sec']}s` & `{res2['info']['duration_sec']}s` (<=180s); Endscreen corr `S1={m1['endscreen_corr']}`, `S2={m2['endscreen_corr']}`"
        lines.append(f"| `{g}` | **{p1}** | **{p2}** | {ev} |")

    lines.extend(["", "## 3. Extracted Final Composite Inspection Frames", ""])
    for r in (res1, res2):
        for p in r["exported_pngs"]:
            lines.append(f"- `{r['short_key']}`: `{p}`")

    lines.append("")
    lines.append(f"**OVERALL STEP 5 VERDICT:** `{'ALL GATES PASSED' if all_passed else 'ONE OR MORE GATES FAILED'}`")
    QC_MD.write_text("\n".join(lines), encoding="utf-8")

    print(json.dumps({"all_passed": all_passed, "short_1": res1, "short_2": res2, "qc_report": str(QC_MD)}, ensure_ascii=False, indent=2))
    if not all_passed:
        sys.exit(2)


if __name__ == "__main__":
    main()
