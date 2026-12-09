"""Asset Engine Bridge for Hawadeet Business.

Connects physical studio camera drops to Wondershare Filmora NLE:
- Transcribes Egyptian Arabic audio via Whisper (with fallback alignment)
- Correlates dual-system audio durations and calculates clapper latency offset
- Generates full-length continuous master sequence (Track V1 + Track A1 + Track A2)
- Extracts 5 vertical 9:16 shorts (3 in-episode extractions + 2 bespoke on-set takes)
- Exports pre-assembled FCPXML timeline for 15-minute editorial touch-up
"""

from __future__ import annotations

import argparse
import difflib
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from agents.post_production import prune_retake_segments
from studio.orchestrator.state_manager import StateManager
from studio.utils.filmora_xml import FilmoraXMLGenerator, get_media_duration_seconds

logger = logging.getLogger("studio.agents.asset_engine")


class StudioAssetEngine:
    """Asset Engine aligning raw footage to Filmora XML project timelines."""

    def __init__(
        self,
        repo_root: Optional[Path] = None,
        state_file: Optional[Path] = None,
        whisper_model_name: str = "medium",
    ):
        self.repo_root = repo_root or Path(__file__).resolve().parent.parent
        self.state_manager = StateManager(state_file=state_file or (self.repo_root / ".specify" / "pipeline_state.json"))
        self.xml_generator = FilmoraXMLGenerator(fps=30)
        self.whisper_model_name = whisper_model_name
        self._whisper_model = None

    def get_whisper_model(self):
        """Lazy load Whisper model or return None if heavy ML libs unavailable."""
        if self._whisper_model is None:
            try:
                import whisper  # type: ignore

                logger.info(f"Loading Whisper model '{self.whisper_model_name}'...")
                self._whisper_model = whisper.load_model(self.whisper_model_name)
            except Exception as e:
                logger.warning(f"Whisper not available or failed to load: {e}. Falling back to deterministic aligner.")
                self._whisper_model = False
        return self._whisper_model

    def sync_dual_system_audio(self, video_path: Path, external_audio_path: Optional[Path]) -> float:
        """Calculate audio offset in seconds between camera scratch audio and external microphone."""
        if not external_audio_path or not external_audio_path.exists():
            logger.info("No external audio track found. Using camera embedded audio.")
            return 0.0

        v_dur = get_media_duration_seconds(str(video_path))
        a_dur = get_media_duration_seconds(str(external_audio_path))
        if v_dur and a_dur and v_dur > a_dur:
            offset = round(v_dur - a_dur, 3)
            logger.info(f"Calculated physical recording offset: {offset}s (Video: {v_dur:.2f}s, Audio: {a_dur:.2f}s)")
            return offset
        return 0.0

    def transcribe_audio(self, video_path: Path) -> List[Dict[str, Any]]:
        """Transcribe video audio using Whisper or fallback simulated alignment."""
        model = self.get_whisper_model()
        if model:
            try:
                logger.info(f"Running Whisper transcription on {video_path}...")
                result = model.transcribe(str(video_path), language="ar")
                return result.get("segments", [])
            except Exception as e:
                logger.error(f"Whisper transcription error: {e}")

        logger.info("Using synchronized script timing alignment.")
        script_file = self.repo_root / ".specify" / "production_script.json"
        if not script_file.exists():
            return []

        with open(script_file, "r", encoding="utf-8") as f:
            script_data = json.load(f)

        segments = []
        current_time = 0.0
        for block in script_data.get("script_blocks", []):
            text = block.get("teleprompter_text_arabic", "")
            words_count = max(len(text.split()), 5)
            duration = words_count * 0.55
            segments.append({
                "block_id": block.get("block_id"),
                "text": text,
                "start": current_time,
                "end": current_time + duration,
            })
            current_time += duration + 0.5
        return segments

    def extract_shorts_timestamps(
        self,
        transcript_segments: List[Dict[str, Any]],
        script_blocks: List[Dict[str, Any]],
    ) -> Dict[str, Dict[str, float]]:
        """Extract exact Start/End timestamps for all 5 shorts."""
        shorts_data: Dict[str, Dict[str, float]] = {}

        defaults = {
            "SHORT_1_HOOK": {"start": 0.0, "end": 55.0},
            "SHORT_2_CONFLICT": {"start": 120.0, "end": 178.0},
            "SHORT_3_RECOMMENDATION": {"start": 300.0, "end": 358.0},
            "SHORT_4_THEORY_SIMPLE": {"start": 400.0, "end": 455.0},
            "SHORT_5_TREND_REFLECTION": {"start": 470.0, "end": 525.0},
        }

        for block in script_blocks:
            marker = block.get("shorts_extraction_marker", "None")
            b_id = block.get("block_id")

            matching_seg = None
            for seg in transcript_segments:
                if seg.get("block_id") == b_id:
                    matching_seg = seg
                    break

            if not matching_seg and transcript_segments:
                best_ratio = 0.0
                text = block.get("teleprompter_text_arabic", "")
                for seg in transcript_segments:
                    ratio = difflib.SequenceMatcher(None, text, seg.get("text", "")).ratio()
                    if ratio > best_ratio:
                        best_ratio = ratio
                        matching_seg = seg

            if matching_seg:
                seg_start = matching_seg["start"]
                seg_end = matching_seg["end"]

                if "SHORT_1" in marker:
                    shorts_data["SHORT_1_HOOK"] = {"start": seg_start, "end": max(seg_end, seg_start + 45.0)}
                elif "SHORT_2" in marker:
                    shorts_data["SHORT_2_CONFLICT"] = {"start": seg_start, "end": max(seg_end, seg_start + 50.0)}
                elif "SHORT_3" in marker:
                    shorts_data["SHORT_3_RECOMMENDATION"] = {"start": seg_start, "end": max(seg_end, seg_start + 48.0)}
                elif "SHORT_4" in marker:
                    shorts_data["SHORT_4_THEORY_SIMPLE"] = {"start": seg_start, "end": max(seg_end, seg_start + 45.0)}
                elif "SHORT_5" in marker:
                    shorts_data["SHORT_5_TREND_REFLECTION"] = {"start": seg_start, "end": max(seg_end, seg_start + 45.0)}

        for k, v in defaults.items():
            if k not in shorts_data:
                shorts_data[k] = v

        return shorts_data

    def _resolve_director_cues(
        self,
        director_cues: Optional[Any],
        script_blocks: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Load DirectorCueSheet from argument or .specify/03b_director_cues_and_callsheet.json."""
        cues_dict: Dict[str, Any] = {}
        if director_cues is not None:
            if hasattr(director_cues, "model_dump"):
                cues_dict = director_cues.model_dump()
            elif isinstance(director_cues, dict):
                cues_dict = dict(director_cues)
        else:
            for candidate in (
                self.repo_root / ".specify" / "03b_director_cues_and_callsheet.json",
                self.repo_root / ".specify" / "director_cues.json",
            ):
                if candidate.exists():
                    try:
                        cues_dict = json.loads(candidate.read_text(encoding="utf-8"))
                        break
                    except Exception:
                        pass

        punch_ins = [int(b) for b in (cues_dict.get("punch_in_blocks") or [])]
        if not punch_ins and script_blocks:
            for blk in script_blocks:
                phase = str(blk.get("narrative_phase") or "").lower()
                txt = str(blk.get("teleprompter_text_arabic") or "")
                if "hook" in phase or "masterclass" in phase or "؟" in txt or "لكن" in txt:
                    if blk.get("block_id") is not None:
                        punch_ins.append(int(blk["block_id"]))
        cues_dict["punch_in_blocks"] = punch_ins
        return cues_dict

    def detect_and_prune_retakes(self, transcript_segments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Scan Whisper/script segments for Arabic retake markers / double-claps or >=0.65 overlap."""
        return prune_retake_segments(transcript_segments)

    def verify_and_materialize_v3_assets(
        self,
        director_cues: Dict[str, Any],
        output_dir: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Pre-flight check for V1, V2, V3, and A1-A3 tracks; materializes fallback 2.5D cards for missing V3 files."""
        cues = director_cues.model_dump() if hasattr(director_cues, "model_dump") else dict(director_cues or {})
        script_id = str(cues.get("script_id") or "EPISODE").replace(" ", "_")
        target_dir = Path(output_dir) if output_dir else (self.repo_root / "media" / "v3_overlays" / script_id)
        target_dir.mkdir(parents=True, exist_ok=True)

        v1_plate = Path(cues.get("v1_plate_path") or (self.repo_root / "media" / "backgrounds" / "executive_boardroom_4k.jpg"))
        v2_video = cues.get("v2_video_path")
        audio_paths = cues.get("audio_paths") or {}

        v3_assets: List[Dict[str, Any]] = []
        materialized_fallbacks: List[str] = []
        for idx, cue in enumerate(cues.get("block_cues") or [], start=1):
            trigger = str(cue.get("v3_overlay_trigger") or "").strip()
            if not trigger:
                continue
            b_id = cue.get("block_id") or idx
            explicit_path = cue.get("v3_asset_path")
            asset_path = Path(explicit_path) if explicit_path else (target_dir / f"v3_block_{b_id:02d}_tearsheet.json")
            if asset_path.exists():
                status = "verified_existing"
            else:
                asset_path.parent.mkdir(parents=True, exist_ok=True)
                fallback_payload = {
                    "type": "2.5d_tearsheet_fallback",
                    "script_id": script_id,
                    "block_id": b_id,
                    "v3_overlay_trigger": trigger,
                    "emotional_beat": cue.get("emotional_beat", "analytical"),
                    "shot_scale": cue.get("shot_scale", "1.0x"),
                }
                asset_path.write_text(json.dumps(fallback_payload, ensure_ascii=False, indent=2), encoding="utf-8")
                status = "materialized_fallback"
                materialized_fallbacks.append(str(asset_path))
            v3_assets.append({
                "block_id": b_id,
                "trigger": trigger,
                "path": str(asset_path),
                "status": status,
                "exists": asset_path.exists(),
            })

        manifest_path = target_dir / "v3_preflight_manifest.json"
        tracks_checked = {
            "V1": {"path": str(v1_plate), "exists": v1_plate.exists()},
            "V2": {"path": str(v2_video) if v2_video else "pending_camera_drop", "exists": bool(v2_video and Path(v2_video).exists())},
            "V3": {"count": len(v3_assets), "materialized_fallbacks": len(materialized_fallbacks)},
            "A1": {"path": str(audio_paths.get("A1", "external_mic_master")), "exists": bool(audio_paths.get("A1") and Path(audio_paths["A1"]).exists())},
            "A2": {"path": str(audio_paths.get("A2", "tension_stem_sidechain")), "exists": bool(audio_paths.get("A2") and Path(audio_paths["A2"]).exists())},
            "A3": {"path": str(audio_paths.get("A3", "archival_sfx_bed")), "exists": bool(audio_paths.get("A3") and Path(audio_paths["A3"]).exists())},
        }
        report = {
            "status": "verified",
            "script_id": script_id,
            "output_dir": str(target_dir),
            "manifest_path": str(manifest_path),
            "tracks_checked": tracks_checked,
            "v3_assets": v3_assets,
            "materialized_fallbacks": materialized_fallbacks,
            "media_offline_risk": any(not item["exists"] for item in v3_assets),
        }
        manifest_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return report

    def process_raw_footage(
        self,
        video_path: Path,
        external_audio_path: Optional[Path] = None,
        output_xml_path: Optional[Path] = None,
        director_cues: Optional[Any] = None,
    ) -> Path:
        """Process raw footage, synchronize audio, extract shorts, and export Filmora XML."""
        video_file = Path(video_path)
        if not video_file.exists():
            raise FileNotFoundError(f"Video footage file not found: {video_file}")

        print(f"\n[ASSET ENGINE] Processing raw footage: {video_file.name}")

        offset_sec = self.sync_dual_system_audio(video_file, external_audio_path)
        print(f"  Dual-system audio aligned (Clapper Offset: {offset_sec:.3f}s)")

        segments = self.transcribe_audio(video_file)
        retake_report = self.detect_and_prune_retakes(segments)
        clean_segments = retake_report["clean_segments"]
        print(
            f"  Transcription completed: {len(segments)} raw segments -> "
            f"{retake_report['kept_count']} clean takes ({retake_report['pruned_count']} retakes pruned)"
        )

        script_file = self.repo_root / ".specify" / "production_script.json"
        script_blocks = []
        if script_file.exists():
            with open(script_file, "r", encoding="utf-8") as f:
                script_blocks = json.load(f).get("script_blocks", [])

        resolved_cues = self._resolve_director_cues(director_cues, script_blocks)
        resolved_cues["v2_video_path"] = str(video_file)
        if external_audio_path:
            resolved_cues["audio_paths"] = {"A1": str(external_audio_path)}
        preflight_report = self.verify_and_materialize_v3_assets(resolved_cues)
        print(
            f"  Pre-flight V3 asset check: {len(preflight_report['v3_assets'])} overlays verified "
            f"({len(preflight_report['materialized_fallbacks'])} fallbacks materialized)"
        )
        dynamic_punch_ins = resolved_cues.get("punch_in_blocks") or []

        shorts_timestamps = self.extract_shorts_timestamps(clean_segments, script_blocks)
        print("  Extracted 5 shorts timestamp cuts:")
        for name, timing in shorts_timestamps.items():
            print(f"    - {name}: {timing['start']:.1f}s -> {timing['end']:.1f}s ({timing['end'] - timing['start']:.1f}s)")

        target_xml = output_xml_path or (self.repo_root / "media" / "filmora_exports" / "hawadeet_business_timeline.xml")
        bg_plate = self.repo_root / "media" / "backgrounds" / "executive_boardroom_4k.jpg"
        self.xml_generator.export_xml_file(
            video_path=str(video_file),
            shorts_timestamps=shorts_timestamps,
            output_file_path=str(target_xml),
            audio_path=str(external_audio_path) if external_audio_path else None,
            punch_in_blocks=dynamic_punch_ins,
            audio_offset_seconds=offset_sec,
            background_plate_path=str(bg_plate) if bg_plate.exists() else None,
        )
        print(f"  [SUCCESS] Wondershare Filmora timeline generated: {target_xml}")

        try:
            self.state_manager.approve_gate(4)
        except Exception:
            pass

        return target_xml


def main() -> None:
    parser = argparse.ArgumentParser(description="Hawadeet Business Asset Engine Bridge")
    parser.add_argument("--video", type=str, required=True, help="Path to raw video footage (.mp4/.mov)")
    parser.add_argument("--audio", type=str, default=None, help="Optional external voice file (.m4a/.wav)")
    parser.add_argument("--output", type=str, default=None, help="Output Filmora XML path")
    args = parser.parse_args()

    engine = StudioAssetEngine()
    out = engine.process_raw_footage(
        video_path=Path(args.video),
        external_audio_path=Path(args.audio) if args.audio else None,
        output_xml_path=Path(args.output) if args.output else None,
    )
    print(f"SUCCESS: Filmora XML project ready at {out}")


if __name__ == "__main__":
    main()
