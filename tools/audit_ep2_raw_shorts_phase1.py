"""Phase 1 Forensic Audit, Retake Selection, A/V Sync & Pose Continuity for EP2 Nokia Weekly Shorts.

Runs on:
  - Short #1: media/season0_launch/ep2_nokia/Raw Shorts/Ep2-sh1-Video.MOV + Ep2-sh1.m4a
  - Short #2: media/season0_launch/ep2_nokia/Raw Shorts/Ep2-sh2-Video.MOV + Ep2-sh2.m4a
Outputs:
  - media/season0_launch/ep2_nokia/shorts/phase1_audit_data.json
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from core.api_credentials_manager import APICredentialsManager
from tools.asset_engine import find_ffmpeg_executable
from tools.audit_raw_shorts_phase1 import (
    _decode_pcm_mono,
    analyze_video_frame_pose_exposure,
    build_acoustic_vad_map,
    compute_av_sync_offset,
    measure_ebur128,
    probe_media_streams,
    transcribe_audio_chunks_with_gemini,
)

RAW_SHORTS_DIR = ROOT_DIR / "media" / "season0_launch" / "ep2_nokia" / "Raw Shorts"
SHORTS_OUT_DIR = ROOT_DIR / "media" / "season0_launch" / "ep2_nokia" / "shorts"
SCRIPTS_MD = ROOT_DIR / "media" / "season0_launch" / "ep2_nokia" / "weekly_dual_3min_shorts_scripts.md"
SCRATCH_ROOT = Path(
    r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\scratch\ep2_phase1_audit"
)

EP2_SHORT_1_BEATS = [
    ("S1_HOOK_PEAK", "أخطر لحظة في عمر أي شركة مش لما تكون بتخسر.. أخطر لحظة لما تكون رقم واحد والمبيعات في السما / مرض إداري قتل نوكيا وهي ماسكة 40%"),
    ("S1_RD_PARADOX", "السر مش في التكنولوجيا؛ نوكيا كانت بتصرف 5 أضعاف منافسيها على R&D وأول سمارت فون / 3 فخاخ إدارية و3 قواعد واضحة"),
    ("S1_RULE1_SUCCESS_TRAP", "القاعدة الأولى: اكسر فخ النجاح Success Trap / اللي تكسب بيه العب بيه / نوكيا صرفت مليارات على الوقعة والبطارية والزبون عايز كمبيوتر في جيبه"),
    ("S1_RULE1_SOLUTION", "الحل العملي: كون تيم صغير ومستقل يبني المنتج الجديد اللي ياكل منتجك القديم قبل المنافس / خلي عينك على اللي جاي"),
    ("S1_RULE2_FEAR_REPORTS", "القاعدة التانية: يا بخت من بكاني / اقتل ثقافة تجميل التقارير وتكييفها / مهندسين نوكيا 2007 والإدارة في النص خافت وجملوا التقارير"),
    ("S1_RULE2_RED_FLAGS", "لو الأخبار الوحشة بتتأخر / قاعدة أول 10 دقايق للـ Red Flags والمخاطر وكافئ اللي يكتشف التهديد بدري مش باوربوينت أخضر"),
    ("S1_RULE3_OSBORNE", "القاعدة التالتة: اوعى تقع في تأثير أوسبورن Osborne Effect / 2011 مدير نوكيا أعلن Symbian مات قبل Windows Phone يجهز والمبيعات وقعت"),
    ("S1_RULE3_TRANSITION", "اوعى تحرق منتجك الحالي قبل البديل يجهز / خطة transition إمتى تقفل الحنفية القديمة وتفتح الجديدة بأقل تأثير"),
    ("S1_CTA_NOKIA", "تشريح كامل لإزاي نوكيا اتباعت بـ 7.2 مليار بتلت تمن واتساب / الحلقة التانية على قناة حواديت Business على يوتيوب"),
]

EP2_SHORT_2_BEATS = [
    ("S2_HOOK_CONTRAST", "الشركة اللي كانت حاكمة كل كمبيوتر وسيرفر قيمتها أقل من 10% من شركة كروت شاشة / إنتل وإنفيديا إعادة بالكربون لسقوط نوكيا بتريليونات (أو BYD 2011 ضحكة ماسك)"),
    ("S2_MOMENT1_2007", "اللحظة الأولى 2007: ستيف جوبز عرض على بول أوتيليني رئيس إنتل يصنع processor الآيفون الأول ورفضوا بسبب الإكسيل وفخ النجاح (أو تحول السيارات الكهربا والفخ الإدراكي)"),
    ("S2_MOMENT2_ECOSYSTEM", "اللحظة التانية مع الذكاء الاصطناعي: إنتل صرفت على CPU وإنفيديا جينسن هوانج بنت منظومة سوفت وير CUDA (أو BYD تكامل رأسي vertical integration بطارية ورقائق وسفن)"),
    ("S2_EXPLOSION_RESULT", "في الوقت اللي إنتل بتتخانق على ميزانيات ومشاكل التصنيع والتأخيرات موجة AI انفجرت وإنفيديا عدت 3 تريليون وإنتل خسائر وتسريح (أو BYD عدت تسلا وفولكس فاجن بتقفل مصانع)"),
    ("S2_LESSON", "الدرس واحد في نوكيا وإنتل: السوق مبيشتريش أقوى هاردوير في المعمل.. السوق بيشتري المنظومة والسوفت وير (أو مين الـ BYD الصغير في مجالك)"),
    ("S2_CTA_NOKIA", "نفس الفخ الإدراكي دمر نوكيا في 5 سنين واتباعت بتلت تمن واتساب / الحلقة التانية على قناة حواديت Business على يوتيوب"),
]


def main() -> None:
    APICredentialsManager()
    ffmpeg_exe = find_ffmpeg_executable()
    if not ffmpeg_exe:
        raise FileNotFoundError("ffmpeg executable not found.")
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise EnvironmentError("GEMINI_API_KEY missing in .env")

    SHORTS_OUT_DIR.mkdir(parents=True, exist_ok=True)
    full_scripts_text = SCRIPTS_MD.read_text(encoding="utf-8")

    pairs = [
        {
            "short_key": "short_1",
            "title": "EP2 Weekly Short #1 (Sun Nov 29): ٣ فخاخ قتلت نوكيا وممكن تقفل شركتك وإنت بتكسب!",
            "video": RAW_SHORTS_DIR / "Ep2-sh1-Video.MOV",
            "audio": RAW_SHORTS_DIR / "Ep2-sh1.m4a",
            "beats": EP2_SHORT_1_BEATS,
            "script_text": full_scripts_text[:4500],
        },
        {
            "short_key": "short_2",
            "title": "EP2 Weekly Short #2 (Tue Dec 1): Trending Parallel (Intel vs. Nvidia / BYD)",
            "video": RAW_SHORTS_DIR / "Ep2-sh2-Video.MOV",
            "audio": RAW_SHORTS_DIR / "Ep2-sh2.m4a",
            "beats": EP2_SHORT_2_BEATS,
            "script_text": full_scripts_text[3500:],
        },
    ]

    audit_out: Dict[str, Any] = {"episode": "ep2_nokia", "shorts": {}}

    for pair in pairs:
        skey = pair["short_key"]
        v_path = pair["video"]
        a_path = pair["audio"]
        print(f"\n=== Auditing EP2 {skey}: video={v_path.name} + audio={a_path.name} ===", flush=True)

        v_info = probe_media_streams(ffmpeg_exe, v_path)
        a_info = probe_media_streams(ffmpeg_exe, a_path)
        a_loud = measure_ebur128(ffmpeg_exe, a_path)
        sync = compute_av_sync_offset(ffmpeg_exe, v_path, a_path, duration_sec=a_info["duration_sec"])
        print(
            f"  Stream: V={v_info.get('resolution')}@{v_info.get('fps')}fps ({v_info['duration_sec']:.2f}s) | "
            f"A={a_info['duration_sec']:.2f}s | Loud={a_loud}",
            flush=True,
        )
        print(
            f"  Sync: offset={sync['audio_to_video_offset_sec']}s | r={sync['mean_pearson_r']} | "
            f"drift={sync['drift_start_to_end_ms']}ms | ok={sync['synced_match_verified']}",
            flush=True,
        )

        pcm_16k = _decode_pcm_mono(ffmpeg_exe, a_path, sample_rate=16000)
        vad = build_acoustic_vad_map(pcm_16k, sample_rate=16000)
        print(
            f"  VAD: {len(vad['islands'])} speech islands | noise={vad['noise_floor_db']} dB | thresh={vad['silence_threshold_db']} dB",
            flush=True,
        )

        segments = transcribe_audio_chunks_with_gemini(
            ffmpeg_exe=ffmpeg_exe,
            audio_path=a_path,
            vad=vad,
            short_key=f"ep2_{skey}",
            beats=pair["beats"],
            script_text=pair["script_text"],
            cache_dir=SCRATCH_ROOT / "chunks",
            api_key=api_key,
        )
        print(f"  Transcribed {len(segments)} segments/takes.", flush=True)

        offset = sync["audio_to_video_offset_sec"]
        for seg in segments:
            seg["video_in_sec"] = round(max(0.0, seg["audio_in_sec"] + offset), 2)
            seg["video_out_sec"] = round(max(0.0, seg["audio_out_sec"] + offset), 2)
            if seg["composite_score"] >= 5.5 or seg["off_script_value"] in ("on_script", "high_keep", "optional_keep"):
                seg["pose_in"] = analyze_video_frame_pose_exposure(ffmpeg_exe, v_path, seg["video_in_sec"])
                seg["pose_out"] = analyze_video_frame_pose_exposure(ffmpeg_exe, v_path, seg["video_out_sec"])
            else:
                seg["pose_in"] = {"ok": False}
                seg["pose_out"] = {"ok": False}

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
        }

    out_json = SHORTS_OUT_DIR / "phase1_audit_data.json"
    out_json.write_text(json.dumps(audit_out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSAVED EP2 PHASE 1 AUDIT -> {out_json}", flush=True)


if __name__ == "__main__":
    main()
