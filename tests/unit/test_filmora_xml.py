"""Unit tests for Wondershare Filmora XML timeline generation."""

import xml.etree.ElementTree as ET
from studio.utils.filmora_xml import FilmoraXMLGenerator


def test_filmora_xml_generation(tmp_path):
    generator = FilmoraXMLGenerator(fps=30)
    fake_video = tmp_path / "raw_recording.mp4"
    fake_video.write_text("fake video content")
    
    shorts_data = {
        "Short_01_Hook_Catalyst": {"start": 0.0, "end": 45.0},
        "Short_02_Catchy_Conflict": {"start": 480.0, "end": 535.0},
        "Short_03_Strategic_Recommendation": {"start": 1400.0, "end": 1458.0},
        "Short_04_Theory_Simplified": {"start": 1600.0, "end": 1650.0},
        "Short_05_Trend_Reflection": {"start": 1660.0, "end": 1715.0}
    }
    
    output_xml = tmp_path / "timeline.xml"
    generator.export_xml_file(
        video_path=str(fake_video),
        shorts_timestamps=shorts_data,
        output_file_path=str(output_xml),
        punch_in_blocks=[1, 3]
    )
    
    assert output_xml.exists()
    content = output_xml.read_text(encoding="utf-8")
    root = ET.fromstring(content)
    assert root.tag == "xmeml"
    assert root.attrib["version"] == "4"
    
    # Check sequences
    sequences = root.findall(".//sequence")
    # Master sequence + 5 vertical shorts sequences = 6 sequences
    assert len(sequences) == 6
    
    master_seq = sequences[0]
    assert master_seq.find("name").text == "01_Master_Episode_16x9"
    
    # Check 9:16 vertical sequence dimensions
    short_seq = sequences[1]
    assert "9x16" in short_seq.find("name").text
    sample_chars = short_seq.find(".//samplecharacteristics")
    assert sample_chars.find("width").text == "1080"
    assert sample_chars.find("height").text == "1920"
