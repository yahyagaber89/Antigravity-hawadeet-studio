"""Wondershare Filmora XML (xmeml v4/v5) timeline project generator.

Generates pre-assembled Apple Final Cut Pro XML projects ready for 15-minute editorial
review in Wondershare Filmora. Supports:
- 16:9 master sequence with digital punch-ins (1.0x to 1.15x)
- Five 9:16 vertical shorts sub-sequences (3 in-episode extractions + 2 on-set bespoke takes)
- Pre-cut clips with start/end frames calculated at 30 fps
"""

import os
from pathlib import Path
from typing import Dict, List, Optional
import xml.etree.ElementTree as ET
from xml.dom import minidom


class FilmoraXMLGenerator:
    def __init__(self, fps: int = 30):
        self.fps = fps

    def build_timeline_xml(
        self,
        video_path: str,
        shorts_timestamps: Dict[str, Dict[str, float]],
        audio_path: Optional[str] = None,
        punch_in_blocks: Optional[List[int]] = None
    ) -> str:
        """Constructs an FCP-7 XML document compatible with Wondershare Filmora.
        
        Args:
            video_path: Path to raw camera video (.mp4/.mov).
            shorts_timestamps: Dict of short_name -> {'start': float_sec, 'end': float_sec}.
            audio_path: Optional path to synchronized high-quality JOUNIVO .wav file.
            punch_in_blocks: Optional list of block IDs requiring digital punch-in scaling.
        """
        abs_video_path = os.path.abspath(video_path)
        video_filename = os.path.basename(video_path)
        
        xmeml = ET.Element('xmeml', version='4')
        project = ET.SubElement(xmeml, 'project')
        ET.SubElement(project, 'name').text = 'Hawadeet_Business_Studio_Cut'
        children = ET.SubElement(project, 'children')

        # ---------------- 1. MASTER TIMELINE SEQUENCE (16:9) ---------------- #
        seq_master = ET.SubElement(children, 'sequence', id='sequence_master')
        ET.SubElement(seq_master, 'name').text = '01_Master_Episode_16x9'
        
        rate_node = ET.SubElement(seq_master, 'rate')
        ET.SubElement(rate_node, 'timebase').text = str(self.fps)
        ET.SubElement(rate_node, 'ntsc').text = 'FALSE'
        
        media_node = ET.SubElement(seq_master, 'media')
        video_node = ET.SubElement(media_node, 'video')
        
        # 16:9 4K format settings
        format_node = ET.SubElement(video_node, 'format')
        sample_chars = ET.SubElement(format_node, 'samplecharacteristics')
        ET.SubElement(sample_chars, 'width').text = '3840'
        ET.SubElement(sample_chars, 'height').text = '2160'
        ET.SubElement(sample_chars, 'pixelaspectratio').text = 'square'
        
        track_v1 = ET.SubElement(video_node, 'track')
        
        # Audio media
        audio_node = ET.SubElement(media_node, 'audio')
        track_a1 = ET.SubElement(audio_node, 'track')

        # Add clips to master timeline
        timeline_frame = 0
        for idx, (short_name, times) in enumerate(shorts_timestamps.items()):
            in_frame = int(times['start'] * self.fps)
            out_frame = int(times['end'] * self.fps)
            duration_frames = max(out_frame - in_frame, 1)

            # Video clipitem
            clip = ET.SubElement(track_v1, 'clipitem', id=f"master_clip_{idx}")
            ET.SubElement(clip, 'name').text = f"Part_{idx+1}_{short_name}"
            
            file_node = ET.SubElement(clip, 'file', id='file_raw_video')
            ET.SubElement(file_node, 'name').text = video_filename
            ET.SubElement(file_node, 'pathurl').text = f"file://localhost/{abs_video_path.replace(os.sep, '/')}"
            
            ET.SubElement(clip, 'in').text = str(in_frame)
            ET.SubElement(clip, 'out').text = str(out_frame)
            ET.SubElement(clip, 'start').text = str(timeline_frame)
            ET.SubElement(clip, 'end').text = str(timeline_frame + duration_frames)

            # Digital punch-in scaling (1.15x) for emphasis if specified
            if punch_in_blocks and (idx + 1) in punch_in_blocks:
                filter_node = ET.SubElement(clip, 'filter')
                effect_node = ET.SubElement(filter_node, 'effect')
                ET.SubElement(effect_node, 'name').text = 'Basic Motion'
                ET.SubElement(effect_node, 'effectid').text = 'basic'
                param_scale = ET.SubElement(effect_node, 'parameter')
                ET.SubElement(param_scale, 'parameterid').text = 'scale'
                ET.SubElement(param_scale, 'name').text = 'Scale'
                ET.SubElement(param_scale, 'value').text = '115'

            # Audio clipitem (JOUNIVO track or video embedded)
            clip_a = ET.SubElement(track_a1, 'clipitem', id=f"master_audio_{idx}")
            ET.SubElement(clip_a, 'name').text = f"Audio_{idx+1}_{short_name}"
            file_a_node = ET.SubElement(clip_a, 'file', id='file_audio' if audio_path else 'file_raw_video')
            ET.SubElement(file_a_node, 'name').text = os.path.basename(audio_path) if audio_path else video_filename
            ET.SubElement(clip_a, 'in').text = str(in_frame)
            ET.SubElement(clip_a, 'out').text = str(out_frame)
            ET.SubElement(clip_a, 'start').text = str(timeline_frame)
            ET.SubElement(clip_a, 'end').text = str(timeline_frame + duration_frames)

            timeline_frame += duration_frames

        # ---------------- 2. 9:16 VERTICAL SHORTS SUB-SEQUENCES ---------------- #
        for idx, (short_name, times) in enumerate(shorts_timestamps.items()):
            in_frame = int(times['start'] * self.fps)
            out_frame = int(times['end'] * self.fps)
            duration_frames = max(out_frame - in_frame, 1)

            seq_short = ET.SubElement(children, 'sequence', id=f"seq_short_{idx+1}")
            ET.SubElement(seq_short, 'name').text = f"Short_{idx+1:02d}_{short_name}_9x16"
            
            r_node = ET.SubElement(seq_short, 'rate')
            ET.SubElement(r_node, 'timebase').text = str(self.fps)
            
            m_node = ET.SubElement(seq_short, 'media')
            v_node = ET.SubElement(m_node, 'video')
            
            # 9:16 1080x1920 format settings
            fmt_node = ET.SubElement(v_node, 'format')
            sc_node = ET.SubElement(fmt_node, 'samplecharacteristics')
            ET.SubElement(sc_node, 'width').text = '1080'
            ET.SubElement(sc_node, 'height').text = '1920'
            ET.SubElement(sc_node, 'pixelaspectratio').text = 'square'
            
            tr_v = ET.SubElement(v_node, 'track')
            c_v = ET.SubElement(tr_v, 'clipitem', id=f"short_clip_{idx}")
            ET.SubElement(c_v, 'name').text = f"{short_name}_VerticalCut"
            
            fn = ET.SubElement(c_v, 'file', id='file_raw_video')
            ET.SubElement(fn, 'name').text = video_filename
            ET.SubElement(fn, 'pathurl').text = f"file://localhost/{abs_video_path.replace(os.sep, '/')}"
            
            ET.SubElement(c_v, 'in').text = str(in_frame)
            ET.SubElement(c_v, 'out').text = str(out_frame)
            ET.SubElement(c_v, 'start').text = '0'
            ET.SubElement(c_v, 'end').text = str(duration_frames)

        return minidom.parseString(ET.tostring(xmeml)).toprettyxml(indent="  ")

    def export_xml_file(
        self,
        video_path: str,
        shorts_timestamps: Dict[str, Dict[str, float]],
        output_file_path: str,
        audio_path: Optional[str] = None,
        punch_in_blocks: Optional[List[int]] = None
    ) -> Path:
        xml_content = self.build_timeline_xml(
            video_path=video_path,
            shorts_timestamps=shorts_timestamps,
            audio_path=audio_path,
            punch_in_blocks=punch_in_blocks
        )
        out_path = Path(output_file_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(xml_content)
        return out_path
