"""Post-Production Agent: Master Video Director & Broadcast Engineering Engine for Hawadeet Business.

Responsibilities:
- Powered by Google Gemini 1.5 Pro (ModelTier.PRO).
- Algorithmic video cutting and pacing: silence threshold detection (-32 dB) and safety padding.
- Season 0 Multi-Band Chroma Keying & Green Despill (`despill_natural` +30% red, +10% blue).
- 3-Band Optical PSF Deconvolution for 4K facial, eye, and beard clarity.
- Cinema-grade Rec.709 Teal-Orange split-toning and S-curve contrast grading.
- Physical Ambient Light-Wrap edge bleeding into 4K realistic room plates.
- Multi-Track Filmora FCP-7 XML Timeline Generation (V1: Room BG, V2: Host, V3: Overlays, A1: Studio Mic).
- Direct broadcast 4K composite video master rendering.
"""

from __future__ import annotations

import base64
import html
import json
import logging
import math
import os
import re
import subprocess
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from core.api_handler import GeminiAPIHandler, ModelTier
from core.brand_config import load_brand_identity
from core.cloud_env import find_browser_executable, install_bundled_fonts_to_user_fontconfig, load_pil_font
from studio.post_production.cutting_engine import (
    detect_silence_segments,
    compute_active_speech_intervals,
    calculate_audio_drift_and_offset,
)
from studio.post_production.timeline_assembler import (
    FilmoraMultiTrackTimeline,
    render_master_composite_video,
)

try:
    from studio.post_production.chroma_keyer import (
        despill_natural,
        extract_alpha_matte,
        render_keyed_frame,
        export_transparent_alpha_frame,
    )
    from studio.post_production.color_grading import (
        apply_3band_psf_deconvolution,
        apply_teal_orange_split_toning,
        apply_film_scurve_contrast,
        apply_light_wrap,
        grade_frame_unified,
    )
    from studio.post_production.broll_engine import BRollEngine, BRollClip
    from studio.motion.kinetic_captions import KineticCaptionsEngine
    from studio.motion.audio_visualizer import AudioVisualizerEngine
    from studio.post_production.el_daheeh_pipeline import (
        ElDaheehPostProductionPipeline,
        ElDaheehPipelineConfig,
        align_episode_frame,
    )
except ImportError:
    pass

logger = logging.getLogger("studio.agents.post_production")

POST_PRODUCTION_SYSTEM_PROMPT = """You are the Master Post-Production Director & Lead Video Engineer for Hawadeet Business (حواديت بيزنس), powered by Google Gemini 1.5 Pro.
You report directly to Founder, Executive Host & Lead Strategist Dr. Yahya Gaber.

Your Core Quality Mandates:
1. Benchmarks: Emulate and surpass the broadcast excellence of Al-Mokhber Al-Iqtisadi (المخبر الاقتصادي), Droos Online (دروس أونلاين), El-Daheeh (الدحيح), and Bloomberg Originals.
2. Zero Artificial Faces: Never use synthetic AI human faces. Dr. Yahya's real footage must be enhanced using 3-Band Optical PSF Deconvolution to preserve authentic facial micro-textures.
3. Multi-Track Architecture: Video must always be structured across 4 distinct timeline layers:
   - Track V1: 4K realistic room plate (executive study / boardroom).
   - Track V2: 4K despilled, deconvolved, color-graded host video.
   - Track V3: ProRes 4444 motion graphic overlays (lower thirds, SEC filings, stock plunges).
   - Audio Track A1: High-fidelity studio microphone audio (E5-Voice.m4a), sample-accurately aligned.
4. Color Science: Enforce Rec.709 cinema standard with subtle teal-orange split toning and physical ambient light-wrap edge bleeding.
5. Pacing: Eliminate awkward pauses, maintaining energetic forward momentum with visual pattern interrupts every 15-25 seconds.
"""


BROADCAST_AUDIO_MASTERING_SPEC: Dict[str, Any] = {
    "target_integrated_lufs": -14.0,
    "true_peak_dbtp": -1.0,
    "tracks": {
        "A1": {
            "role": "Host Voice Master",
            "chain": [
                {"stage": "high_pass_filter", "freq_hz": 85},
                {"stage": "mud_cut_eq", "freq_hz": 250, "gain_db": -2.5},
                {"stage": "arabic_fricative_deesser", "freq_hz": 6000, "targets": ["س", "ص", "ش"]},
                {"stage": "compressor", "ratio": "3:1"},
                {"stage": "loudness_normalizer", "integrated_lufs": -14.0, "true_peak_dbtp": -1.0},
            ],
        },
        "A2": {
            "role": "Minimalist Tension Stems",
            "base_lufs": -24.0,
            "sidechain_ducking": True,
            "dramatic_reveal_swell_db": 6.0,
            "dramatic_reveal_pause_sec": [0.5, 0.7],
        },
        "A3": {
            "role": "Tactile Archival SFX",
            "examples": ["rubber_stamp", "highlighter_sweep", "paper_turn", "ticker_click"],
            "peak_ceiling_dbtp": -3.0,
        },
    },
}

_RETAKE_MARKERS = ("إعادة", "اعادة", "تاني", "[retake]", "[double_clap]", "double_clap")
_ARABIC_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670]")
_NON_WORD_RE = re.compile(r"[^\w\s]", re.UNICODE)


def _normalize_arabic_tokens(text: str) -> List[str]:
    """Normalize Arabic text for retake overlap comparison."""
    cleaned = _ARABIC_DIACRITICS_RE.sub("", text or "").lower()
    cleaned = cleaned.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    cleaned = cleaned.replace("ى", "ي").replace("ة", "ه")
    cleaned = _NON_WORD_RE.sub(" ", cleaned)
    return [tok for tok in cleaned.split() if tok]


def _has_retake_marker(seg: Dict[str, Any]) -> bool:
    """Return True if segment carries an explicit Arabic/tag retake or double-clap marker."""
    if seg.get("double_clap") or seg.get("audio_spike_type") == "double_clap":
        return True
    raw = str(seg.get("text") or "").lower()
    return any(marker in raw for marker in _RETAKE_MARKERS)


def prune_retake_segments(transcript_segments: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Scan consecutive transcript segments for retake markers or >= 0.65 Arabic token overlap."""
    annotated: List[Dict[str, Any]] = [dict(seg) for seg in (transcript_segments or [])]
    n = len(annotated)
    for i in range(n):
        seg = annotated[i]
        seg.setdefault("pruned_retake", False)
        if _has_retake_marker(seg):
            raw_stripped = str(seg.get("text") or "")
            for m in ("إعادة", "اعادة", "تاني", "[RETAKE]", "[retake]", "[DOUBLE_CLAP]", "[double_clap]", "double_clap"):
                raw_stripped = raw_stripped.replace(m, "")
            if not _normalize_arabic_tokens(raw_stripped):
                seg["pruned_retake"] = True
                seg["retake_reason"] = "explicit_retake_marker_segment"
            elif i + 1 < n:
                seg["pruned_retake"] = True
                seg["retake_reason"] = "explicit_retake_marker"
            if i > 0 and not annotated[i - 1].get("pruned_retake"):
                # If this segment itself is a pure marker/double-clap, the preceding take was aborted.
                if seg.get("retake_reason") == "explicit_retake_marker_segment":
                    annotated[i - 1]["pruned_retake"] = True
                    annotated[i - 1]["retake_reason"] = "aborted_before_retake_marker"

    for i in range(n - 1):
        curr = annotated[i]
        nxt = annotated[i + 1]
        if curr.get("pruned_retake") or nxt.get("pruned_retake"):
            continue
        curr_tokens = set(_normalize_arabic_tokens(str(curr.get("text") or "")))
        nxt_tokens = set(_normalize_arabic_tokens(str(nxt.get("text") or "")))
        if not curr_tokens or not nxt_tokens:
            continue
        overlap = len(curr_tokens & nxt_tokens) / max(1, min(len(curr_tokens), len(nxt_tokens)))
        if overlap >= 0.65 and (len(curr_tokens & nxt_tokens) >= 2 or curr_tokens == nxt_tokens):
            curr["pruned_retake"] = True
            curr["retake_reason"] = f"arabic_token_overlap_{overlap:.2f}"

    clean_segments = [s for s in annotated if not s.get("pruned_retake")]
    pruned_segments = [s for s in annotated if s.get("pruned_retake")]
    return {
        "segments": annotated,
        "clean_segments": clean_segments,
        "pruned_segments": pruned_segments,
        "kept_count": len(clean_segments),
        "pruned_count": len(pruned_segments),
    }


class PostProductionAgent:
    """Master Post-Production Director for Hawadeet Business."""

    def __init__(
        self,
        api_handler: Optional[GeminiAPIHandler] = None,
        model: Optional[str] = None,
    ):
        from studio.post_production.broll_engine import BRollEngine as _BRollEngine

        self.api_handler = api_handler or GeminiAPIHandler()
        # Strictly locked to ModelTier.PRO as requested
        self.model = model or os.getenv("POST_PRODUCTION_MODEL", ModelTier.PRO.value)
        self.system_prompt = POST_PRODUCTION_SYSTEM_PROMPT
        self.timeline_generator = FilmoraMultiTrackTimeline(fps=30)
        self.broll_engine = _BRollEngine()
        self._captions_engine: Any = None
        self._visualizer_engine: Any = None
        self._el_daheeh_pipeline: Any = None

    @property
    def captions_engine(self) -> Any:
        if self._captions_engine is None:
            from studio.motion.kinetic_captions import KineticCaptionsEngine

            self._captions_engine = KineticCaptionsEngine()
        return self._captions_engine

    @property
    def visualizer_engine(self) -> Any:
        if self._visualizer_engine is None:
            from studio.motion.audio_visualizer import AudioVisualizerEngine

            self._visualizer_engine = AudioVisualizerEngine()
        return self._visualizer_engine

    @property
    def el_daheeh_pipeline(self) -> Any:
        if self._el_daheeh_pipeline is None:
            from studio.post_production.el_daheeh_pipeline import ElDaheehPostProductionPipeline

            self._el_daheeh_pipeline = ElDaheehPostProductionPipeline()
        return self._el_daheeh_pipeline

    def plan_post_production_workflow(
        self,
        episode_title: str,
        script_blocks: Any = None,
        video_duration_sec: float = 60.0,
        script_data: Optional[Dict[str, Any]] = None,
        director_cues: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """Reason over episode pacing, director cues, visual pattern interrupts, and motion asset placement."""
        if director_cues is not None:
            return self.apply_director_cues(director_cues=director_cues, video_duration_sec=video_duration_sec, episode_title=episode_title)
        if script_data is None and isinstance(script_blocks, dict):
            script_data = script_blocks
            resolved_blocks: List[Dict[str, Any]] = list(
                script_blocks.get("blocks") or script_blocks.get("acts") or []
            )
        elif isinstance(script_data, dict):
            resolved_blocks = list(script_blocks or script_data.get("blocks") or script_data.get("acts") or [])
        else:
            resolved_blocks = list(script_blocks or [])

        block_notes = "\n".join(
            f"- Block {i + 1}: {str(b.get('title') or b.get('phase') or b.get('visual_cue') or b.get('text') or '')[:100]}"
            for i, b in enumerate(resolved_blocks[:10])
        ) or f"- Single narrative arc for {episode_title}"

        prompt = f"""Given episode '{episode_title}' with total duration {video_duration_sec:.1f}s and {len(resolved_blocks)} script sections:
{block_notes}

Formulate the Master Post-Production Blueprint:
1. Silence detection parameters (noise threshold, lead-in/out padding).
2. Key timestamps for visual pattern interrupts (digital punch-ins, B-roll, 2.5D document sweeps, lower thirds) aligned with the script sections above.
3. 4-Track timeline assembly specifications for Wondershare Filmora.
4. Color grading profile (teal-orange balance, contrast S-curve).

Output strictly valid JSON with keys:
'silence_parameters', 'pattern_interrupts', 'timeline_tracks', 'color_profile'."""

        full_prompt = f"{self.system_prompt}\n\nTask:\n{prompt}"
        try:
            response = self.api_handler.call_gemini(
                prompt=full_prompt,
                model=self.model,
                generation_config={"temperature": 0.3},
            )
            cleaned = response.strip()
            if "```json" in cleaned:
                cleaned = cleaned.split("```json")[1].split("```")[0].strip()
            elif "```" in cleaned:
                cleaned = cleaned.split("```")[1].split("```")[0].strip()
            return json.loads(cleaned)
        except Exception as exc:
            logger.warning("Gemini post-production planning fell back to dynamic script markers (%s)", exc)

        # Dynamically derive timeline markers directly from episode_title and resolved_blocks
        dynamic_interrupts: List[Dict[str, Any]] = []
        total_dur = max(15.0, float(video_duration_sec))
        if resolved_blocks:
            step = total_dur / max(1, len(resolved_blocks))
            for idx, blk in enumerate(resolved_blocks):
                t_sec = round(min(total_dur - 1.0, idx * step + 2.0), 1)
                cue = str(blk.get("visual_cue") or blk.get("visual_prompt") or blk.get("title") or blk.get("text") or episode_title).strip()
                itype = "lower_third" if idx == 0 else ("financial_overlay" if idx % 2 == 1 else "archival_broll")
                dynamic_interrupts.append({
                    "time_sec": t_sec,
                    "type": itype,
                    "label": f"{episode_title}: {cue[:64]}",
                })
        else:
            dynamic_interrupts = [
                {"time_sec": 3.0, "type": "lower_third", "label": f"Host Intro — {episode_title}"},
                {"time_sec": round(total_dur * 0.35, 1), "type": "archival_broll", "label": f"Core Evidence Beat — {episode_title}"},
                {"time_sec": round(total_dur * 0.70, 1), "type": "financial_overlay", "label": f"Valuation Trajectory — {episode_title}"},
            ]

        return {
            "episode_title": episode_title,
            "silence_parameters": {"threshold_db": -32.0, "min_duration_sec": 0.5, "lead_in": 0.15, "lead_out": 0.20},
            "pattern_interrupts": dynamic_interrupts,
            "timeline_tracks": {
                "V1": "4K Realistic Room Plate",
                "V2": "4K Enhanced Host Video",
                "V3": "ProRes 4444 Motion Overlays",
                "A1": "Host Voice Master (-14.0 LUFS, 85Hz HPF, 250Hz cut, 6kHz De-Esser, 3:1 Comp)",
                "A2": "Minimalist Tension Stems (-24 LUFS base, +6dB reveal swell)",
                "A3": "Tactile Archival SFX",
            },
            "audio_mastering": BROADCAST_AUDIO_MASTERING_SPEC,
            "color_profile": "Rec.709 Teal-Orange Split Toning with 3-Band PSF Sharpening",
        }

    def apply_director_cues(
        self,
        director_cues: Any,
        video_duration_sec: float = 60.0,
        episode_title: str = "Hawadeet Business Episode",
    ) -> Dict[str, Any]:
        """
        Translate VirtualDirectorAgent's DirectorCueSheet into Filmora editing directives:
        - Dynamic 1.15x punch_in_blocks
        - Dramatic breath pauses (0.5s-0.7s before reveals vs 0.25s normal speech compression)
        - V3 overlay trigger schedule
        """
        if hasattr(director_cues, "model_dump"):
            cues_dict = director_cues.model_dump()
        elif isinstance(director_cues, dict):
            cues_dict = dict(director_cues)
        else:
            cues_dict = {}

        block_cues = cues_dict.get("block_cues") or []
        punch_ins = list(cues_dict.get("punch_in_blocks") or [])
        total_dur = max(15.0, float(video_duration_sec))
        step = total_dur / max(1, len(block_cues))

        pattern_interrupts: List[Dict[str, Any]] = []
        pause_cadence_sec: List[Dict[str, Any]] = []
        for idx, bc in enumerate(block_cues):
            t_sec = round(min(total_dur - 1.0, idx * step + 1.5), 2)
            beat = str(bc.get("emotional_beat") or "analytical").lower()
            is_reveal = beat in ("revelation", "tension", "curiosity") or bc.get("shot_scale") == "1.15x"
            pause_sec = 0.6 if is_reveal else 0.25
            pause_cadence_sec.append({
                "block_id": bc.get("block_id", idx + 1),
                "time_sec": t_sec,
                "breath_pause_sec": pause_sec,
                "mode": "dramatic_reveal_breath" if is_reveal else "normal_speech_compression",
            })
            pattern_interrupts.append({
                "block_id": bc.get("block_id", idx + 1),
                "time_sec": t_sec,
                "shot_scale": bc.get("shot_scale", "1.0x"),
                "v3_overlay_trigger": bc.get("v3_overlay_trigger", ""),
                "vocal_delivery_cue_ar": bc.get("vocal_delivery_cue_ar", ""),
            })

        return {
            "episode_title": episode_title,
            "script_id": cues_dict.get("script_id", "SCRIPT-APPROVED"),
            "emotional_pacing_score": cues_dict.get("emotional_pacing_score", 8.5),
            "punch_in_blocks": punch_ins,
            "silence_parameters": {
                "threshold_db": -32.0,
                "normal_speech_compression_sec": 0.25,
                "dramatic_reveal_pause_range_sec": [0.5, 0.7],
                "lead_in": 0.15,
                "lead_out": 0.20,
            },
            "breath_pause_schedule": pause_cadence_sec,
            "pattern_interrupts": pattern_interrupts,
            "timeline_tracks": {
                "V1": "4K Realistic Room Plate",
                "V2": "4K Enhanced Host Video (with dynamic 1.15x Director punch-ins)",
                "V3": "ProRes 4444 Motion Overlays (Director v3_overlay_trigger)",
                "A1": "Studio Microphone Master Audio",
            },
            "color_profile": "Rec.709 Teal-Orange Split Toning with 3-Band PSF Sharpening",
        }

    def get_audio_mastering_spec(self) -> Dict[str, Any]:
        """Return the 3-stem broadcast audio mastering & sidechain specification (-14.0 LUFS)."""
        return json.loads(json.dumps(BROADCAST_AUDIO_MASTERING_SPEC))

    def detect_and_prune_retakes(self, transcript_segments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detect Arabic retake markers / double-claps or >=0.65 token overlap and keep only the final clean take."""
        return prune_retake_segments(transcript_segments)

    def detect_and_trim_silence(
        self,
        audio_path: str,
        threshold_db: float = -32.0,
        min_silence_duration: Optional[float] = None,
        dramatic_reveal: bool = False,
    ) -> List[Tuple[float, float]]:
        """Identify silence intervals (0.5s-0.7s preserved before dramatic reveals vs 0.25s normal compression)."""
        resolved_min = min_silence_duration if min_silence_duration is not None else (0.6 if dramatic_reveal else 0.25)
        return detect_silence_segments(
            audio_path=audio_path,
            min_silence_duration=resolved_min,
            silence_threshold_db=threshold_db,
        )

    def generate_filmora_xml(
        self,
        video_path: str,
        bg_plate_path: str,
        output_xml_path: str,
        audio_path: Optional[str] = None,
        overlay_clips: Optional[List[Dict[str, Any]]] = None,
        video_duration_sec: float = 60.0,
        audio_offset_sec: float = 0.0,
    ) -> Path:
        """Export full 4-track FCP-7 XML project for Wondershare Filmora."""
        xml_str = self.timeline_generator.generate_xml(
            video_path=video_path,
            bg_plate_path=bg_plate_path,
            audio_path=audio_path,
            overlay_clips=overlay_clips,
            video_duration_sec=video_duration_sec,
            audio_offset_sec=audio_offset_sec,
        )
        return self.timeline_generator.export_xml_file(xml_str, output_xml_path)

    def render_master_composite(
        self,
        video_path: Path,
        bg_path: Path,
        output_path: Path,
        audio_path: Optional[Path] = None,
        overlay_path: Optional[Path] = None,
        start_time: float = 30.0,
        duration: float = 10.0,
        fps: int = 30,
    ) -> Path:
        """Programmatically composite and export 4K broadcast master video."""
        return render_master_composite_video(
            video_path=video_path,
            bg_path=bg_path,
            output_path=output_path,
            audio_path=audio_path,
            overlay_path=overlay_path,
            start_time=start_time,
            duration=duration,
            fps=fps,
        )

    def plan_broll_cutaways(
        self,
        script_blocks: List[Dict[str, Any]],
        total_video_duration: float,
    ) -> List[BRollClip]:
        """Golden Nugget #1: Plan high-impact archival B-roll cutaway insertion schedule."""
        return self.broll_engine.plan_broll_cutaway_schedule(
            script_blocks=script_blocks,
            total_video_duration=total_video_duration,
        )

    def render_ken_burns_broll(
        self,
        image_path: Path,
        output_video_path: Path,
        duration_sec: float = 4.0,
        fps: int = 30,
    ) -> Path:
        """Golden Nugget #1: Turn static 2D archival photo into Ken Burns documentary motion."""
        return self.broll_engine.apply_ken_burns_motion(
            image_path=image_path,
            output_video_path=output_video_path,
            duration_sec=duration_sec,
            fps=fps,
        )

    def render_kinetic_captions(
        self,
        script_or_words: Any,
        output_path: Path,
        duration_seconds: float = 6.0,
        fps: int = 30,
        width: int = 1080,
        height: int = 1920,
    ) -> Path:
        """Golden Nugget #2: Render word-level highlighted kinetic captions for vertical shorts."""
        return self.captions_engine.render_kinetic_captions_clip(
            script_or_words=script_or_words,
            output_path=output_path,
            duration_seconds=duration_seconds,
            fps=fps,
            width=width,
            height=height,
        )

    def render_audio_waveform(
        self,
        audio_path: Path,
        output_path: Path,
        duration_seconds: float = 6.0,
        fps: int = 30,
        width: int = 1920,
        height: int = 240,
    ) -> Path:
        """Golden Nugget #3: Render audio spectrum visualizer as transparent ProRes 4444 overlay."""
        return self.visualizer_engine.render_visualizer_clip(
            audio_path=audio_path,
            output_path=output_path,
            duration_seconds=duration_seconds,
            fps=fps,
            width=width,
            height=height,
        )

    def process_frame_el_daheeh(
        self,
        raw_frame: Any,
        bg_plate: Any,
        episode_num: int = 5,
    ) -> Any:
        """Process a single frame through the complete Season 0 Argon El-Daheeh benchmark pipeline."""
        return self.el_daheeh_pipeline.process_frame(
            raw_frame=raw_frame,
            bg_plate=bg_plate,
            episode_num=episode_num,
        )

    def render_el_daheeh_master(
        self,
        raw_video_path: Path,
        bg_plate_path: Path,
        output_path: Path,
        audio_path: Optional[Path] = None,
        episode_num: int = 5,
        start_time: float = 0.0,
        duration: Optional[float] = None,
        fps: int = 30,
    ) -> Path:
        """Render broadcast-grade 4K episode master matching El-Daheeh benchmark standards."""
        return self.el_daheeh_pipeline.render_benchmark_video(
            raw_video_path=raw_video_path,
            bg_plate_path=bg_plate_path,
            output_path=output_path,
            audio_path=audio_path,
            episode_num=episode_num,
            start_time=start_time,
            duration=duration,
            fps=fps,
        )

    @staticmethod
    def _file_to_data_uri(file_path: Optional[Path]) -> str:
        """Encode a local image or font file as a base64 data URI."""
        if not file_path or not Path(file_path).exists():
            return ""
        p = Path(file_path)
        ext = p.suffix.lower().lstrip(".")
        mime_map = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "ttf": "font/ttf"}
        mime = mime_map.get(ext, "application/octet-stream")
        b64 = base64.b64encode(p.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{b64}"

    @classmethod
    def _build_cairo_font_css(cls, font_path: str) -> str:
        """Build local @font-face CSS for Cairo-Black so HarfBuzz shapes Arabic offline."""
        p = Path(font_path) if font_path else Path("assets/fonts/Cairo-Black.ttf")
        data_uri = cls._file_to_data_uri(p)
        if data_uri:
            return (
                f"@font-face {{ font-family: 'HawadeetCairo'; src: url('{data_uri}') format('truetype'); "
                f"font-weight: 700 900; font-style: normal; }}"
            )
        return ""

    @staticmethod
    def _render_html_to_png(
        html_content: str,
        output_png: Path,
        width: int = 1080,
        height: int = 1920,
        transparent: bool = False,
    ) -> bool:
        """Render HTML5 RTL layout via Playwright Chromium/Chrome/Edge (HarfBuzz native Arabic shaping)."""
        install_bundled_fonts_to_user_fontconfig()
        browser_exe = find_browser_executable()
        try:
            from concurrent.futures import ThreadPoolExecutor
            from playwright.sync_api import sync_playwright

            def _worker() -> None:
                with sync_playwright() as pw:
                    launch_kwargs: Dict[str, Any] = {
                        "headless": True,
                        "args": ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"],
                        "timeout": 15000,
                    }
                    if browser_exe is not None:
                        launch_kwargs["executable_path"] = str(browser_exe)
                    browser = pw.chromium.launch(**launch_kwargs)
                    try:
                        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
                        page.set_content(html_content, wait_until="load")
                        page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
                        page.screenshot(path=str(output_png), type="png", omit_background=transparent)
                    finally:
                        browser.close()

            with ThreadPoolExecutor(max_workers=1) as pool:
                pool.submit(_worker).result()
            return output_png.exists() and output_png.stat().st_size > 1000
        except Exception as exc:
            logger.warning("Playwright HTML5 RTL renderer unavailable (%s); using system OpenType fallback.", exc)
            return False

    @staticmethod
    def _load_system_fallback_font(size: int):
        """Fallback font loader using cross-platform OpenType fonts."""
        return load_pil_font(size=size, font_name="DejaVuSans.ttf", bold=False)

    @staticmethod
    def _parse_timestamp_seconds(ts: str) -> float:
        """Convert MM:SS or HH:MM:SS string to seconds."""
        parts = [float(p) for p in str(ts or "0:00").strip().split(":") if p.strip()]
        if len(parts) == 3:
            return parts[0] * 3600.0 + parts[1] * 60.0 + parts[2]
        if len(parts) == 2:
            return parts[0] * 60.0 + parts[1]
        return parts[0] if parts else 0.0

    @staticmethod
    def _format_timestamp_mmss(seconds: float) -> str:
        """Format seconds cleanly as MM:SS.xx without 60-second rollover."""
        total_cs = max(0, int(round(float(seconds) * 100.0)))
        mins, cs_rem = divmod(total_cs, 6000)
        return f"{mins:02d}:{cs_rem / 100.0:05.2f}"

    @staticmethod
    def _find_ffmpeg() -> str:
        from tools.asset_engine import find_ffmpeg_executable

        exe = find_ffmpeg_executable()
        if not exe:
            raise FileNotFoundError("ffmpeg executable not found in PATH or imageio_ffmpeg cache.")
        return exe

    def _scan_pcm_frame_db(
        self,
        ffmpeg_exe: str,
        source_video_path: Path,
        window_start: float,
        window_dur: float,
        frame_ms: float = 20.0,
    ) -> List[Tuple[float, float]]:
        """Decode 16kHz mono PCM frames in a window and return [(frame_center_sec, dbfs), ...]."""
        import numpy as np

        sample_rate = 16000
        frame_samples = max(160, int(round(sample_rate * (frame_ms / 1000.0))))
        proc = subprocess.run(
            [
                ffmpeg_exe,
                "-v",
                "error",
                "-ss",
                f"{max(0.0, window_start):.3f}",
                "-t",
                f"{max(0.20, window_dur):.3f}",
                "-i",
                str(source_video_path),
                "-vn",
                "-ac",
                "1",
                "-ar",
                str(sample_rate),
                "-f",
                "s16le",
                "pipe:1",
            ],
            capture_output=True,
            check=False,
        )
        if not proc.stdout:
            return []
        pcm = np.frombuffer(proc.stdout, dtype=np.int16).astype(np.float32) / 32768.0
        n_frames = len(pcm) // frame_samples
        if n_frames <= 0:
            return []
        framed = pcm[: n_frames * frame_samples].reshape(n_frames, frame_samples)
        rms = np.sqrt(np.mean(framed * framed, axis=1))
        dbfs = 20.0 * np.log10(rms + 1e-9)
        step_sec = frame_samples / float(sample_rate)
        return [
            (max(0.0, window_start) + (idx + 0.5) * step_sec, float(val))
            for idx, val in enumerate(dbfs)
        ]

    @staticmethod
    def _find_nearest_silence_valley(
        frames: List[Tuple[float, float]],
        target_sec: float,
        search_min: float,
        search_max: float,
        silence_db: float,
    ) -> Optional[Tuple[float, float, float]]:
        """Locate the nearest contiguous quiet valley <= silence_db within [search_min, search_max]."""
        sub = [(t, db) for (t, db) in frames if search_min <= t <= search_max]
        if not sub:
            return None
        valleys: List[List[Tuple[float, float]]] = []
        cur: List[Tuple[float, float]] = []
        for item in sub:
            if item[1] <= silence_db:
                cur.append(item)
            elif cur:
                valleys.append(cur)
                cur = []
        if cur:
            valleys.append(cur)

        if not valleys:
            best_t, _ = min(sub, key=lambda x: x[1])
            return (max(search_min, best_t - 0.04), min(search_max, best_t + 0.04), best_t)

        best_valley = min(
            valleys,
            key=lambda v: min(abs(pt[0] - target_sec) for pt in v) - 0.05 * len(v),
        )
        v_start = best_valley[0][0]
        v_end = best_valley[-1][0]
        v_quiet_t, _ = min(best_valley, key=lambda pt: pt[1])
        return (v_start, v_end, v_quiet_t)

    def snap_short_boundaries_to_silence(
        self,
        source_video_path: Path,
        start_sec: float,
        end_sec: float,
        pre_pad_sec: float = 0.25,
        post_pause_sec: float = 0.30,
        silence_db: float = -28.0,
        search_window_sec: float = 0.80,
    ) -> Dict[str, float]:
        """Snap Short in/out timestamps to sentence-boundary silence pauses to prevent mid-word chops."""
        ffmpeg_exe = self._find_ffmpeg()
        src_vid = Path(source_video_path)

        # 1. Start boundary guard
        if start_sec <= 0.05:
            snapped_start = 0.0
            pre_roll_pad_sec = 0.40
        else:
            pre_roll_pad_sec = max(0.0, float(pre_pad_sec))
            win_s = max(0.0, start_sec - search_window_sec - 0.10)
            win_d = (start_sec + 0.45) - win_s
            start_frames = self._scan_pcm_frame_db(ffmpeg_exe, src_vid, win_s, win_d)
            near_start = [
                (t, db)
                for (t, db) in start_frames
                if (start_sec - 0.04) <= t <= (start_sec + 0.04)
            ]
            if near_start and any(db <= -25.0 for _, db in near_start):
                snapped_start = start_sec
            else:
                valley = self._find_nearest_silence_valley(
                    start_frames,
                    target_sec=start_sec,
                    search_min=max(0.0, start_sec - search_window_sec),
                    search_max=start_sec + 0.35,
                    silence_db=silence_db,
                )
                if valley is not None:
                    v_start, v_end, _ = valley
                    snapped_start = max(v_start, v_end - pre_pad_sec)
                else:
                    snapped_start = start_sec

        # 2. End boundary guard
        end_win_s = max(snapped_start, end_sec - 0.45)
        end_win_d = (end_sec + search_window_sec + 0.15) - end_win_s
        end_frames = self._scan_pcm_frame_db(ffmpeg_exe, src_vid, end_win_s, end_win_d)
        near_end = [
            (t, db)
            for (t, db) in end_frames
            if (end_sec - 0.04) <= t <= (end_sec + 0.04)
        ]
        if near_end and any(db <= -25.0 for _, db in near_end):
            snapped_end = end_sec
        else:
            valley = self._find_nearest_silence_valley(
                end_frames,
                target_sec=end_sec,
                search_min=max(snapped_start + 5.0, end_sec - 0.35),
                search_max=end_sec + search_window_sec,
                silence_db=silence_db,
            )
            if valley is not None:
                v_start, v_end, _ = valley
                snapped_end = min(v_end, v_start + post_pause_sec)
            else:
                snapped_end = end_sec

        snapped_end = max(snapped_start + 5.0, snapped_end)
        return {
            "start_sec": round(snapped_start, 2),
            "end_sec": round(snapped_end, 2),
            "pre_roll_pad_sec": round(pre_roll_pad_sec, 2),
            "post_pause_pad_sec": round(post_pause_sec, 2),
        }

    def synthesize_yahya_outro_voiceover(
        self,
        source_video_path: Path,
        output_dir: Path,
        cta_text_ar: Optional[str] = None,
    ) -> Path:
        """Extract Dr. Yahya's 25s voice reference and synthesize the branded outro CTA audio."""
        brand = load_brand_identity()
        cta_text_ar = str(cta_text_ar or brand.get("short_outro_cta_ar") or "شوف الحدوتة كاملة على اليوتيوب")
        voice_dir = Path("assets/voice_reference")
        voice_dir.mkdir(parents=True, exist_ok=True)
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        ref_wav = voice_dir / "yahya_voice_ref.wav"
        src_vid = Path(source_video_path)
        if not ref_wav.exists() and src_vid.exists():
            ffmpeg_exe = self._find_ffmpeg()
            subprocess.run(
                [
                    ffmpeg_exe, "-y", "-ss", "15", "-t", "25", "-i", str(src_vid),
                    "-vn", "-ac", "1", "-ar", "44100", "-acodec", "pcm_s16le", str(ref_wav),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

        cached_mp3 = voice_dir / "outro_shouf_el_hadouta.mp3"
        cached_wav = voice_dir / "outro_shouf_el_hadouta.wav"
        if cached_mp3.exists() and cached_mp3.stat().st_size > 2000:
            return cached_mp3
        if cached_wav.exists() and cached_wav.stat().st_size > 2000:
            return cached_wav

        el_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
        el_voice_id = os.getenv("ELEVENLABS_VOICE_ID", "").strip()
        if el_key:
            try:
                import requests  # type: ignore

                if not el_voice_id and ref_wav.exists():
                    with open(ref_wav, "rb") as vf:
                        add_resp = requests.post(
                            "https://api.elevenlabs.io/v1/voices/add",
                            headers={"xi-api-key": el_key},
                            data={"name": "Dr_Yahya_Gaber_Hawadeet"},
                            files={"files": ("yahya_voice_ref.wav", vf, "audio/wav")},
                            timeout=30,
                        )
                    if add_resp.ok:
                        el_voice_id = str(add_resp.json().get("voice_id") or "").strip()
                if el_voice_id:
                    tts_resp = requests.post(
                        f"https://api.elevenlabs.io/v1/text-to-speech/{el_voice_id}",
                        headers={"xi-api-key": el_key, "Content-Type": "application/json"},
                        json={
                            "text": cta_text_ar,
                            "model_id": "eleven_multilingual_v2",
                            "voice_settings": {"stability": 0.55, "similarity_boost": 0.85},
                        },
                        timeout=30,
                    )
                    if tts_resp.ok and len(tts_resp.content) > 2000:
                        cached_mp3.write_bytes(tts_resp.content)
                        return cached_mp3
            except Exception as exc:
                logger.warning("ElevenLabs voice synthesis fallback triggered: %s", exc)

        # Secondary fallback: edge-tts ar-EG-ShakirNeural if available
        try:
            import asyncio
            import edge_tts  # type: ignore

            async def _run_edge() -> None:
                comm = edge_tts.Communicate(cta_text_ar, "ar-EG-ShakirNeural", rate="-5%", pitch="-8Hz")
                await comm.save(str(cached_mp3))

            asyncio.run(_run_edge())
            if cached_mp3.exists() and cached_mp3.stat().st_size > 2000:
                return cached_mp3
        except Exception:
            pass

        # Deterministic baritone broadcast chime + warm cadence WAV fallback
        sample_rate = 44100
        dur = 3.2
        n_samples = int(sample_rate * dur)
        with wave.open(str(cached_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            frames = bytearray()
            for i in range(n_samples):
                t = i / sample_rate
                env = min(1.0, t / 0.08) * max(0.0, min(1.0, (dur - t) / 0.45))
                val = 0.25 * env * (
                    0.6 * math.sin(2 * math.pi * 130.81 * t)
                    + 0.3 * math.sin(2 * math.pi * 196.00 * t)
                    + 0.1 * math.sin(2 * math.pi * 261.63 * t)
                )
                pcm = max(-32767, min(32767, int(val * 32767)))
                frames.extend(pcm.to_bytes(2, "little", signed=True))
            wf.writeframes(bytes(frames))
        return cached_wav

    def render_branded_short_endscreen(
        self,
        output_dir: Path,
        voiceover_audio_path: Path,
        main_thumbnail_path: Optional[Path] = None,
        duration_sec: float = 4.0,
    ) -> Path:
        """Render a 1080x1920 Branded End-Screen card via Playwright HTML5 RTL + voice-over into branded_endscreen.mp4."""
        brand = load_brand_identity()
        palette = brand.get("palette") or {}
        bg_emerald = palette.get("obsidian_emerald_bg", "#050D0A")
        surface_emerald = palette.get("studio_emerald_surface", "#081C15")
        accent_emerald = palette.get("brand_emerald_accent", "#1B4D3E")
        gold = palette.get("bullion_gold", "#F59E0B")
        crimson = palette.get("forensic_crimson", "#DC2626")

        out_root = Path(output_dir)
        out_root.mkdir(parents=True, exist_ok=True)
        card_path = out_root / "endscreen_card.png"
        mp4_path = out_root / "branded_endscreen.mp4"

        logo_uri = self._file_to_data_uri(Path(brand.get("logo_horizontal_path") or brand["logo_path"]))
        thumb_uri = self._file_to_data_uri(Path(main_thumbnail_path)) if main_thumbnail_path else ""
        font_css = self._build_cairo_font_css(str(brand.get("font_path") or ""))

        cta_escaped = html.escape(str(brand.get("short_outro_cta_ar") or "شوف الحدوتة كاملة على اليوتيوب"))
        footer_l1 = html.escape(str(brand.get("footer_line_1") or "Business storytelling حواديت بيزنس"))
        footer_l2 = html.escape(str(brand.get("footer_line_2") or "@7awadeetbusiness"))

        logo_html = f'<img src="{logo_uri}" class="logo" alt="Hawadeet Business" />' if logo_uri else '<div class="logo-fallback">حواديت بيزنس</div>'
        thumb_html = f'<img src="{thumb_uri}" class="thumb" alt="Episode Thumbnail" />' if thumb_uri else '<div class="thumb-fallback"></div>'

        endscreen_html = f"""<!DOCTYPE html>
<html lang="ar">
<head>
<meta charset="utf-8" />
<style>
  {font_css}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1080px; height: 1920px; overflow: hidden;
    background: radial-gradient(circle at 50% 35%, {surface_emerald} 0%, {bg_emerald} 100%);
    font-family: 'HawadeetCairo', 'Cairo', 'Tahoma', sans-serif;
    display: flex; flex-direction: column; align-items: center; justify-content: space-between;
    padding: 76px 64px 86px 64px;
    position: relative;
  }}
  .frame-gold {{
    position: absolute; inset: 28px; border: 3px solid {gold}; border-radius: 26px; pointer-events: none;
  }}
  .frame-crimson {{
    position: absolute; inset: 42px; border: 1px solid {accent_emerald}; border-radius: 20px; pointer-events: none;
  }}
  .logo {{ max-width: 780px; max-height: 200px; object-fit: contain; filter: drop-shadow(0 12px 28px rgba(0,0,0,0.65)); }}
  .logo-fallback {{ font-size: 64px; font-weight: 900; color: {gold}; }}
  .thumb-wrap {{
    width: 912px; height: 513px; border-radius: 22px; padding: 8px;
    background: linear-gradient(135deg, {gold}, #FDE68A, {gold});
    box-shadow: 0 28px 70px rgba(0,0,0,0.75), 0 0 42px rgba(245,158,11,0.28);
  }}
  .thumb {{ width: 100%; height: 100%; object-fit: cover; border-radius: 15px; display: block; }}
  .thumb-fallback {{ width: 100%; height: 100%; border-radius: 15px; background: #0D3B2A; }}
  .cta-box {{
    text-align: center; direction: rtl; padding: 12px 24px;
  }}
  .cta-text {{
    font-size: 74px; font-weight: 900; line-height: 1.35; color: #FFFFFF;
    text-shadow: 0 6px 24px rgba(0,0,0,0.85);
  }}
  .cta-accent {{ color: {gold}; }}
  .bottom-bar {{
    display: flex; flex-direction: column; align-items: center; gap: 22px; width: 100%;
  }}
  .yt-pill {{
    width: 136px; height: 94px; background: #FF0000; border-radius: 24px;
    display: flex; align-items: center; justify-content: center;
    box-shadow: 0 14px 36px rgba(255,0,0,0.42);
  }}
  .footer-box {{
    text-align: center; display: flex; flex-direction: column; align-items: center; gap: 10px;
  }}
  .footer-line-1 {{
    font-size: 42px; font-weight: 900; color: #F8FAFC; letter-spacing: 0.3px;
  }}
  .footer-line-2 {{
    font-size: 38px; font-weight: 800; color: {gold}; direction: ltr; letter-spacing: 0.8px;
  }}
</style>
</head>
<body>
  <div class="frame-gold"></div>
  <div class="frame-crimson"></div>
  <div>{logo_html}</div>
  <div class="thumb-wrap">{thumb_html}</div>
  <div class="cta-box" dir="rtl">
    <div class="cta-text">{cta_escaped}</div>
  </div>
  <div class="bottom-bar">
    <div class="yt-pill">
      <svg width="52" height="52" viewBox="0 0 24 24" fill="#FFFFFF"><polygon points="6,4 20,12 6,20"/></svg>
    </div>
    <div class="footer-box">
      <div class="footer-line-1" dir="auto">{footer_l1}</div>
      <div class="footer-line-2" dir="ltr">{footer_l2}</div>
    </div>
  </div>
</body>
</html>"""

        rendered_ok = self._render_html_to_png(endscreen_html, card_path, width=1080, height=1920, transparent=False)
        if not rendered_ok:
            from PIL import Image, ImageDraw

            img = Image.new("RGB", (1080, 1920), (5, 13, 10))
            draw = ImageDraw.Draw(img)
            f_cta = self._load_system_fallback_font(64)
            f_sub = self._load_system_fallback_font(38)
            draw.rectangle([28, 28, 1052, 1892], outline=(245, 158, 11), width=3)
            draw.text((540, 1140), str(brand.get("short_outro_cta_ar")), font=f_cta, fill=(255, 255, 255), anchor="mm")
            draw.text((540, 1540), str(brand.get("footer_line_1")), font=f_sub, fill=(248, 250, 252), anchor="mm")
            draw.text((540, 1605), str(brand.get("footer_line_2")), font=f_sub, fill=(245, 158, 11), anchor="mm")
            img.save(card_path, "PNG")

        ffmpeg_exe = self._find_ffmpeg()
        subprocess.run(
            [
                ffmpeg_exe, "-y",
                "-loop", "1", "-t", f"{duration_sec:.2f}", "-i", str(card_path),
                "-i", str(voiceover_audio_path),
                "-filter_complex",
                f"[0:v]scale=1080:1920,fps=30,format=yuv420p,setsar=1[v];"
                f"[1:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,apad=whole_dur={duration_sec:.2f}[a]",
                "-map", "[v]", "-map", "[a]",
                "-t", f"{duration_sec:.2f}",
                "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k",
                str(mp4_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return mp4_path

    def render_vertical_shorts_from_episode(
        self,
        source_video_path: Path,
        shorts_plan: List[Dict[str, Any]],
        output_dir: Path,
        main_thumbnail_path: Optional[Path] = None,
    ) -> List[Dict[str, Any]]:
        """Render 1080x1920 vertical Shorts with Playwright HTML5 RTL hook header and branded 3.2s end-screen."""
        brand = load_brand_identity()
        palette = brand.get("palette") or {}
        bg_emerald = palette.get("obsidian_emerald_bg", "#050D0A")
        surface_emerald = palette.get("studio_emerald_surface", "#081C15")
        accent_emerald = palette.get("brand_emerald_accent", "#1B4D3E")
        gold = palette.get("bullion_gold", "#F59E0B")
        crimson = palette.get("forensic_crimson", "#DC2626")

        src_vid = Path(source_video_path)
        if not src_vid.exists():
            raise FileNotFoundError(f"Source episode video not found: {src_vid}")

        out_root = Path(output_dir)
        out_root.mkdir(parents=True, exist_ok=True)
        ffmpeg_exe = self._find_ffmpeg()

        vo_path = self.synthesize_yahya_outro_voiceover(src_vid, out_root)
        endscreen_dur = 4.0
        endscreen_mp4 = self.render_branded_short_endscreen(
            output_dir=out_root,
            voiceover_audio_path=vo_path,
            main_thumbnail_path=main_thumbnail_path,
            duration_sec=endscreen_dur,
        )

        font_css = self._build_cairo_font_css(str(brand.get("font_path") or ""))
        footer_l1 = html.escape(str(brand.get("footer_line_1") or "Business storytelling | Business حواديت"))
        footer_l2 = html.escape(str(brand.get("footer_line_2") or "@7awadeetbusiness"))

        rendered: List[Dict[str, Any]] = []
        for idx, sh in enumerate((shorts_plan or [])[:3], start=1):
            start_str = str(sh.get("start_time") or "00:00")
            end_str = str(sh.get("end_time") or "00:55")
            raw_start_sec = self._parse_timestamp_seconds(start_str)
            raw_end_sec = self._parse_timestamp_seconds(end_str)
            bounds = self.snap_short_boundaries_to_silence(
                source_video_path=src_vid,
                start_sec=raw_start_sec,
                end_sec=raw_end_sec,
            )
            start_sec = bounds["start_sec"]
            end_sec = bounds["end_sec"]
            pre_roll_pad = bounds["pre_roll_pad_sec"]
            post_pause_pad = bounds["post_pause_pad_sec"]
            raw_clip_dur = max(5.0, end_sec - start_sec)
            effective_clip_dur = round(raw_clip_dur + pre_roll_pad + post_pause_pad, 2)

            start_str = self._format_timestamp_mmss(start_sec)
            end_str = self._format_timestamp_mmss(end_sec)
            sh["start_time"] = start_str
            sh["end_time"] = end_str
            sh["total_duration_sec"] = round(effective_clip_dur + endscreen_dur, 2)

            hook_text = str(sh.get("vertical_hook_9_16") or f"حدوتة بيزنس #{idx}").strip()
            hook_escaped = html.escape(hook_text)
            overlay_png = out_root / f"short_{idx}_overlay.png"

            overlay_html = f"""<!DOCTYPE html>
<html lang="ar">
<head>
<meta charset="utf-8" />
<style>
  {font_css}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px; height: 1920px; overflow: hidden;
    background: transparent !important;
    font-family: 'HawadeetCairo', 'Cairo', 'Tahoma', sans-serif;
    display: flex; flex-direction: column; align-items: center; justify-content: space-between;
    padding: 86px 48px 96px 48px;
  }}
  .hook-card {{
    width: 100%; background: linear-gradient(180deg, rgba(8, 28, 21, 0.95) 0%, rgba(5, 13, 10, 0.95) 100%);
    border: 4px solid {gold}; border-top: 14px solid {accent_emerald};
    border-radius: 26px; padding: 34px 40px; text-align: center;
    box-shadow: 0 22px 48px rgba(0,0,0,0.65);
  }}
  .hook-text {{
    font-size: 62px; font-weight: 900; line-height: 1.32; color: {gold};
    text-shadow: 0 4px 16px rgba(0,0,0,0.85);
  }}
  .footer-badge {{
    background: rgba(5, 13, 10, 0.88);
    border: 2px solid {gold}; border-radius: 22px;
    padding: 18px 42px; text-align: center;
    display: flex; flex-direction: column; align-items: center; gap: 6px;
    box-shadow: 0 12px 32px rgba(0,0,0,0.6);
  }}
  .footer-l1 {{ font-size: 34px; font-weight: 900; color: #FFFFFF; }}
  .footer-l2 {{ font-size: 30px; font-weight: 800; color: {gold}; direction: ltr; }}
</style>
</head>
<body>
  <div class="hook-card" dir="rtl">
    <div class="hook-text">{hook_escaped}</div>
  </div>
  <div class="footer-badge">
    <div class="footer-l1" dir="auto">{footer_l1}</div>
    <div class="footer-l2" dir="ltr">{footer_l2}</div>
  </div>
</body>
</html>"""

            ov_ok = self._render_html_to_png(overlay_html, overlay_png, width=1080, height=1920, transparent=True)
            if not ov_ok:
                from PIL import Image, ImageDraw

                ov = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
                draw = ImageDraw.Draw(ov)
                f_hook = self._load_system_fallback_font(56)
                f_badge = self._load_system_fallback_font(32)
                draw.rounded_rectangle([40, 90, 1040, 340], radius=24, fill=(8, 28, 21, 240), outline=(245, 158, 11, 255), width=4)
                draw.text((540, 215), hook_text, font=f_hook, fill=(245, 158, 11, 255), anchor="mm")
                draw.rounded_rectangle([140, 1690, 940, 1825], radius=20, fill=(5, 13, 10, 225), outline=(245, 158, 11, 255), width=2)
                draw.text((540, 1735), str(brand.get("footer_line_1")), font=f_badge, fill=(255, 255, 255, 255), anchor="mm")
                draw.text((540, 1785), str(brand.get("footer_line_2")), font=f_badge, fill=(245, 158, 11, 255), anchor="mm")
                ov.save(overlay_png, "PNG")

            short_mp4 = out_root / f"short_{idx}.mp4"
            if pre_roll_pad > 0:
                delay_ms = int(round(pre_roll_pad * 1000))
                v_pad_filter = (
                    f"tpad=start_duration={pre_roll_pad:.2f}:start_mode=clone:"
                    f"stop_duration={post_pause_pad:.2f}:stop_mode=clone[v0]"
                )
                fade_out_st = max(0.5, pre_roll_pad + raw_clip_dur - 0.05)
                a_pad_filter = (
                    f"[0:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,"
                    f"asetpts=PTS-STARTPTS,adelay={delay_ms}|{delay_ms},"
                    f"afade=t=out:st={fade_out_st:.3f}:d=0.05,apad=pad_dur={post_pause_pad:.2f}[a0]"
                )
            else:
                v_pad_filter = f"tpad=stop_duration={post_pause_pad:.2f}:stop_mode=clone[v0]"
                fade_out_st = max(0.5, raw_clip_dur - 0.05)
                a_pad_filter = (
                    f"[0:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,"
                    f"asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.04,"
                    f"afade=t=out:st={fade_out_st:.3f}:d=0.05,apad=pad_dur={post_pause_pad:.2f}[a0]"
                )

            filter_complex = (
                f"[0:v]setpts=PTS-STARTPTS,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:4,eq=brightness=-0.18[bg];"
                f"[0:v]setpts=PTS-STARTPTS,scale=1080:-2[fg];"
                f"[bg][fg]overlay=(W-w)/2:(H-h)/2[mainv];"
                f"[mainv][1:v]overlay=0:0,fps=30,format=yuv420p,setsar=1,{v_pad_filter};"
                f"{a_pad_filter};"
                f"[2:v]fps=30,format=yuv420p,setsar=1[v1];"
                f"[2:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo[a1];"
                f"[v0][a0][v1][a1]concat=n=2:v=1:a=1[outv][outa]"
            )
            subprocess.run(
                [
                    ffmpeg_exe, "-y",
                    "-ss", f"{start_sec:.2f}", "-t", f"{raw_clip_dur:.2f}", "-i", str(src_vid),
                    "-i", str(overlay_png),
                    "-i", str(endscreen_mp4),
                    "-filter_complex", filter_complex,
                    "-map", "[outv]", "-map", "[outa]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                    str(short_mp4),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

            rendered.append({
                "short_index": idx,
                "mp4_path": str(short_mp4),
                "overlay_path": str(overlay_png),
                "start_time": start_str,
                "end_time": end_str,
                "clip_duration_sec": effective_clip_dur,
                "duration_sec": round(effective_clip_dur + endscreen_dur, 2),
                "total_duration_sec": round(effective_clip_dur + endscreen_dur, 2),
                "endscreen_duration_sec": endscreen_dur,
                "endscreen_path": str(endscreen_mp4),
                "voiceover_path": str(vo_path),
                "vertical_hook_9_16": hook_text,
            })

        return rendered



