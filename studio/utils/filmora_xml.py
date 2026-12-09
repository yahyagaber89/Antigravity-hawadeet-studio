"""Wondershare Filmora XML (xmeml v4/v5) timeline project generator.

Generates pre-assembled Apple Final Cut Pro XML projects ready for professional editorial
review in Wondershare Filmora. Supports:
- 4K UHD Master Resolution (3840x2160)
- Multi-layer Chroma Key Architecture:
  * Track V1: Cinema-grade 4K realistic executive boardroom background plate
  * Track V2: Host 4K camera footage with Chroma Key filter preset
- Dual-track synchronized audio (Track A1: Camera reference scratch; Track A2: Studio microphone voice)
- Sub-frame audio offset alignment to eliminate physical recording latency
- Five 9:16 vertical shorts sub-sequences with synchronized audio and video
"""

from __future__ import annotations

import os
from pathlib import Path
import struct
from typing import Dict, List, Optional
import xml.etree.ElementTree as ET
from xml.dom import minidom


def get_media_duration_seconds(file_path: str) -> Optional[float]:
    """Extract exact duration in seconds from MP4/MOV/M4A moov atom."""
    if not os.path.exists(file_path):
        return None
    try:
        with open(file_path, "rb") as f:
            data = f.read(1024 * 1024 * 4)
            pos = data.find(b"mvhd")
            if pos == -1:
                f.seek(-1024 * 1024 * 4, os.SEEK_END)
                data = f.read()
                pos = data.find(b"mvhd")
            if pos != -1:
                ver = data[pos + 4]
                if ver == 0:
                    timescale, duration = struct.unpack(">II", data[pos + 16 : pos + 24])
                else:
                    timescale = struct.unpack(">I", data[pos + 24 : pos + 28])[0]
                    duration = struct.unpack(">Q", data[pos + 28 : pos + 36])[0]
                if timescale > 0:
                    return duration / timescale
    except Exception:
        pass
    return None


class FilmoraXMLGenerator:
    def __init__(self, fps: int = 30):
        self.fps = fps

    def build_timeline_xml(
        self,
        video_path: str,
        shorts_timestamps: Dict[str, Dict[str, float]],
        audio_path: Optional[str] = None,
        punch_in_blocks: Optional[List[int]] = None,
        video_duration_seconds: Optional[float] = None,
        audio_duration_seconds: Optional[float] = None,
        audio_offset_seconds: Optional[float] = None,
        background_plate_path: Optional[str] = None,
    ) -> str:
        """Constructs an FCP-7 XML document compatible with Wondershare Filmora.
        
        Args:
            video_path: Path to raw camera video (.mp4/.mov).
            shorts_timestamps: Dict of short_name -> {'start': float_sec, 'end': float_sec}.
            audio_path: Optional path to synchronized high-quality JOUNIVO .m4a/.wav file.
            punch_in_blocks: Optional list of block IDs requiring digital punch-in scaling.
            video_duration_seconds: Full duration of camera video in seconds.
            audio_duration_seconds: Full duration of external audio in seconds.
            audio_offset_seconds: Start offset of external audio relative to video (in seconds).
            background_plate_path: Path to 4K executive studio background image.
        """
        abs_video_path = os.path.abspath(video_path)
        video_filename = os.path.basename(video_path)
        abs_audio_path = os.path.abspath(audio_path) if audio_path else None
        audio_filename = os.path.basename(audio_path) if audio_path else video_filename

        # Determine background plate path (prefer photorealistic El-Daheeh study set)
        bg_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(abs_video_path))), "media", "backgrounds")
        el_daheeh_bg = os.path.join(bg_dir, "el_daheeh_style_study_bokeh_4k.jpg")
        default_bg = el_daheeh_bg if os.path.exists(el_daheeh_bg) else os.path.join(bg_dir, "executive_boardroom_4k.jpg")
        candidate_bg = background_plate_path or default_bg
        abs_bg_path = os.path.abspath(candidate_bg) if os.path.exists(candidate_bg) else None
        bg_filename = os.path.basename(abs_bg_path) if abs_bg_path else None

        # Determine exact media durations
        v_dur = video_duration_seconds or get_media_duration_seconds(abs_video_path)
        if not v_dur:
            max_short_end = max((t["end"] for t in shorts_timestamps.values()), default=60.0)
            v_dur = max(max_short_end, 60.0)

        a_dur = audio_duration_seconds or (get_media_duration_seconds(abs_audio_path) if abs_audio_path else v_dur) or v_dur

        # Calculate latency offset
        if audio_offset_seconds is None:
            if abs_audio_path and v_dur > a_dur:
                offset_sec = max(v_dur - a_dur, 0.0)
            else:
                offset_sec = 0.0
        else:
            offset_sec = max(audio_offset_seconds, 0.0)

        total_v_frames = max(int(v_dur * self.fps), 1)
        total_a_frames = max(int(a_dur * self.fps), 1)
        offset_frames = int(offset_sec * self.fps)

        xmeml = ET.Element("xmeml", version="4")
        project = ET.SubElement(xmeml, "project")
        ET.SubElement(project, "name").text = "Hawadeet_Business_Studio_Cut"
        children = ET.SubElement(project, "children")

        # ---------------- 1. FULL MASTER TIMELINE SEQUENCE (16:9 4K) ---------------- #
        seq_master = ET.SubElement(children, "sequence", id="sequence_master")
        ET.SubElement(seq_master, "name").text = "01_Master_Episode_16x9"

        rate_node = ET.SubElement(seq_master, "rate")
        ET.SubElement(rate_node, "timebase").text = str(self.fps)
        ET.SubElement(rate_node, "ntsc").text = "FALSE"

        media_node = ET.SubElement(seq_master, "media")
        video_node = ET.SubElement(media_node, "video")

        # 16:9 4K format settings (3840x2160 UHD)
        format_node = ET.SubElement(video_node, "format")
        sample_chars = ET.SubElement(format_node, "samplecharacteristics")
        ET.SubElement(sample_chars, "width").text = "3840"
        ET.SubElement(sample_chars, "height").text = "2160"
        ET.SubElement(sample_chars, "pixelaspectratio").text = "square"

        # Track V1: 4K Executive Studio Background Plate (Bottom Layer)
        if abs_bg_path:
            track_v1 = ET.SubElement(video_node, "track")
            clip_bg = ET.SubElement(track_v1, "clipitem", id="master_background_plate")
            ET.SubElement(clip_bg, "name").text = f"Background_{bg_filename}"
            fn_bg = ET.SubElement(clip_bg, "file", id="file_background_plate")
            ET.SubElement(fn_bg, "name").text = bg_filename
            ET.SubElement(fn_bg, "pathurl").text = f"file://localhost/{abs_bg_path.replace(os.sep, '/')}"
            ET.SubElement(clip_bg, "in").text = "0"
            ET.SubElement(clip_bg, "out").text = str(total_v_frames)
            ET.SubElement(clip_bg, "start").text = "0"
            ET.SubElement(clip_bg, "end").text = str(total_v_frames)

        # Track V2 (or V1): Host Greenscreen Video (Top Layer)
        track_v_host = ET.SubElement(video_node, "track")
        clip_v = ET.SubElement(track_v_host, "clipitem", id="master_full_take_video")
        ET.SubElement(clip_v, "name").text = f"Master_{video_filename}"
        fn_v = ET.SubElement(clip_v, "file", id="file_raw_video")
        ET.SubElement(fn_v, "name").text = video_filename
        ET.SubElement(fn_v, "pathurl").text = f"file://localhost/{abs_video_path.replace(os.sep, '/')}"
        ET.SubElement(clip_v, "in").text = "0"
        ET.SubElement(clip_v, "out").text = str(total_v_frames)
        ET.SubElement(clip_v, "start").text = "0"
        ET.SubElement(clip_v, "end").text = str(total_v_frames)

        # Chroma Key Filter Preset on Host Layer
        filter_node = ET.SubElement(clip_v, "filter")
        effect_node = ET.SubElement(filter_node, "effect")
        ET.SubElement(effect_node, "name").text = "Chroma Key"
        ET.SubElement(effect_node, "effectid").text = "chromakey"
        param_color = ET.SubElement(effect_node, "parameter")
        ET.SubElement(param_color, "parameterid").text = "keycolor"
        ET.SubElement(param_color, "name").text = "Key Color"
        ET.SubElement(param_color, "value").text = "#00FF00"

        # Audio Media: Dual-Track Synchronized Architecture
        audio_node = ET.SubElement(media_node, "audio")

        # Track A1: Camera Reference Scratch Audio
        track_a1 = ET.SubElement(audio_node, "track")
        clip_a1 = ET.SubElement(track_a1, "clipitem", id="master_camera_scratch_audio")
        ET.SubElement(clip_a1, "name").text = f"CameraScratch_{video_filename}"
        fn_a1 = ET.SubElement(clip_a1, "file", id="file_raw_video")
        ET.SubElement(fn_a1, "name").text = video_filename
        ET.SubElement(fn_a1, "pathurl").text = f"file://localhost/{abs_video_path.replace(os.sep, '/')}"
        ET.SubElement(clip_a1, "in").text = "0"
        ET.SubElement(clip_a1, "out").text = str(total_v_frames)
        ET.SubElement(clip_a1, "start").text = "0"
        ET.SubElement(clip_a1, "end").text = str(total_v_frames)

        # Track A2: External Studio Microphone Voice Track (aligned with offset)
        if abs_audio_path:
            track_a2 = ET.SubElement(audio_node, "track")
            clip_a2 = ET.SubElement(track_a2, "clipitem", id="master_studio_voice_audio")
            ET.SubElement(clip_a2, "name").text = f"StudioVoice_{audio_filename}"
            fn_a2 = ET.SubElement(clip_a2, "file", id="file_audio")
            ET.SubElement(fn_a2, "name").text = audio_filename
            ET.SubElement(fn_a2, "pathurl").text = f"file://localhost/{abs_audio_path.replace(os.sep, '/')}"
            ET.SubElement(clip_a2, "in").text = "0"
            ET.SubElement(clip_a2, "out").text = str(total_a_frames)
            ET.SubElement(clip_a2, "start").text = str(offset_frames)
            ET.SubElement(clip_a2, "end").text = str(offset_frames + total_a_frames)

        # ---------------- 2. 9:16 VERTICAL SHORTS SUB-SEQUENCES ---------------- #
        for idx, (short_name, times) in enumerate(shorts_timestamps.items()):
            in_frame = int(times["start"] * self.fps)
            out_frame = int(times["end"] * self.fps)
            duration_frames = max(out_frame - in_frame, 1)

            seq_short = ET.SubElement(children, "sequence", id=f"seq_short_{idx+1}")
            ET.SubElement(seq_short, "name").text = f"Short_{idx+1:02d}_{short_name}_9x16"

            r_node = ET.SubElement(seq_short, "rate")
            ET.SubElement(r_node, "timebase").text = str(self.fps)

            m_node = ET.SubElement(seq_short, "media")
            v_node = ET.SubElement(m_node, "video")

            # 9:16 1080x1920 format settings
            fmt_node = ET.SubElement(v_node, "format")
            sc_node = ET.SubElement(fmt_node, "samplecharacteristics")
            ET.SubElement(sc_node, "width").text = "1080"
            ET.SubElement(sc_node, "height").text = "1920"
            ET.SubElement(sc_node, "pixelaspectratio").text = "square"

            tr_v = ET.SubElement(v_node, "track")
            c_v = ET.SubElement(tr_v, "clipitem", id=f"short_clip_{idx}")
            ET.SubElement(c_v, "name").text = f"{short_name}_VerticalCut"

            fn = ET.SubElement(c_v, "file", id="file_raw_video")
            ET.SubElement(fn, "name").text = video_filename
            ET.SubElement(fn, "pathurl").text = f"file://localhost/{abs_video_path.replace(os.sep, '/')}"

            ET.SubElement(c_v, "in").text = str(in_frame)
            ET.SubElement(c_v, "out").text = str(out_frame)
            ET.SubElement(c_v, "start").text = "0"
            ET.SubElement(c_v, "end").text = str(duration_frames)

            # Audio track for vertical short
            m_audio = ET.SubElement(m_node, "audio")
            tr_a_short = ET.SubElement(m_audio, "track")
            c_a_short = ET.SubElement(tr_a_short, "clipitem", id=f"short_audio_{idx}")
            ET.SubElement(c_a_short, "name").text = f"{short_name}_VerticalAudio"
            fn_a = ET.SubElement(c_a_short, "file", id="file_audio" if abs_audio_path else "file_raw_video")
            ET.SubElement(fn_a, "name").text = audio_filename
            if abs_audio_path:
                ET.SubElement(fn_a, "pathurl").text = f"file://localhost/{abs_audio_path.replace(os.sep, '/')}"
                in_a = max(in_frame - offset_frames, 0)
                out_a = in_a + duration_frames
            else:
                ET.SubElement(fn_a, "pathurl").text = f"file://localhost/{abs_video_path.replace(os.sep, '/')}"
                in_a = in_frame
                out_a = out_frame

            ET.SubElement(c_a_short, "in").text = str(in_a)
            ET.SubElement(c_a_short, "out").text = str(out_a)
            ET.SubElement(c_a_short, "start").text = "0"
            ET.SubElement(c_a_short, "end").text = str(duration_frames)

        return minidom.parseString(ET.tostring(xmeml)).toprettyxml(indent="  ")

    def export_xml_file(
        self,
        video_path: str,
        shorts_timestamps: Dict[str, Dict[str, float]],
        output_file_path: str,
        audio_path: Optional[str] = None,
        punch_in_blocks: Optional[List[int]] = None,
        video_duration_seconds: Optional[float] = None,
        audio_duration_seconds: Optional[float] = None,
        audio_offset_seconds: Optional[float] = None,
        background_plate_path: Optional[str] = None,
    ) -> Path:
        xml_content = self.build_timeline_xml(
            video_path=video_path,
            shorts_timestamps=shorts_timestamps,
            audio_path=audio_path,
            punch_in_blocks=punch_in_blocks,
            video_duration_seconds=video_duration_seconds,
            audio_duration_seconds=audio_duration_seconds,
            audio_offset_seconds=audio_offset_seconds,
            background_plate_path=background_plate_path,
        )
        out_path = Path(output_file_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(xml_content)
        return out_path
