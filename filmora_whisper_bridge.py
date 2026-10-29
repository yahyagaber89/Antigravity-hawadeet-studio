import os
import json
import time
import whisper
from difflib import SequenceMatcher
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import xml.etree.ElementTree as ET
from xml.dom import minidom

# ---------------- CONFIGURATION ---------------- #
RAW_FOOTAGE_DIR = "./raw_footage"
OUTPUT_DIR = "./filmora_timelines"
SCRIPT_JSON_PATH = "./production_script.json"
FPS = 30 # Standard frames per second for the XML timeline

class StudioAssetEngine(FileSystemEventHandler):
    def __init__(self):
        print("Loading Whisper AI Model (this may take a moment)...")
        # 'small' or 'medium' is recommended for accurate Arabic transcription
        self.model = whisper.load_model("small")
        print(f"Asset Engine Active. Watching {RAW_FOOTAGE_DIR} for new video files...")

    def on_created(self, event):
        if event.is_directory or not event.src_path.endswith(('.mp4', '.mov')):
            return
        
        print(f"\n[DETECTED] New raw video found: {event.src_path}")
        # Wait a moment to ensure the file has finished copying/saving
        time.sleep(5) 
        self.process_video(event.src_path)

    def process_video(self, video_path):
        # 1. Transcribe the video with timestamps
        print("[1/3] Transcribing video with Whisper...")
        result = self.model.transcribe(video_path, language="ar")
        segments = result["segments"]

        # 2. Load the Production Script
        print("[2/3] Analyzing Production Script for Shorts Markers...")
        with open(SCRIPT_JSON_PATH, 'r', encoding='utf-8') as f:
            script_data = json.load(f)

        shorts_timestamps = self.extract_shorts_timestamps(segments, script_data["script_blocks"])

        # 3. Generate Filmora XML Timeline
        if shorts_timestamps:
            print(f"[3/3] Found {len(shorts_timestamps)} Shorts. Generating Filmora XML...")
            self.generate_filmora_xml(video_path, shorts_timestamps)
        else:
            print("[!] No shorts markers found or matched.")

    def extract_shorts_timestamps(self, whisper_segments, script_blocks):
        """
        Fuzzy matches the Arabic text in the JSON script blocks to the Whisper 
        transcription to find the exact Start and End times in seconds.
        """
        shorts_data = {}
        active_short = None
        start_time = 0.0

        for block in script_blocks:
            marker = block.get("shorts_extraction_marker", "None")
            expected_text = block.get("teleprompter_text_arabic", "")

            # If a short starts, find its timestamp in the whisper segments
            if "START" in marker:
                active_short = marker.replace("_START", "")
                start_time = self.find_timestamp_for_text(expected_text, whisper_segments, is_end=False)
            
            # If a short ends, find its timestamp and save the clip data
            elif "END" in marker and active_short:
                end_time = self.find_timestamp_for_text(expected_text, whisper_segments, is_end=True)
                shorts_data[active_short] = {"start": start_time, "end": end_time}
                active_short = None

        return shorts_data

    def find_timestamp_for_text(self, expected_text, segments, is_end=False):
        """
        Compares expected script text to spoken transcript using fuzzy matching 
        to tolerate slight deviations when you read the teleprompter.
        """
        highest_ratio = 0
        best_time = 0.0

        for seg in segments:
            spoken_text = seg["text"]
            # Calculate similarity between script text and spoken text
            ratio = SequenceMatcher(None, expected_text, spoken_text).ratio()
            
            if ratio > highest_ratio:
                highest_ratio = ratio
                # If finding the end of a block, take the end time of the segment
                best_time = seg["end"] if is_end else seg["start"]
                
        return best_time

    def generate_filmora_xml(self, video_path, shorts_timestamps):
        """
        Builds a standard FCP-7 XML (xmeml) file. Filmora supports importing 
        this format, which will instantly load your video with the 5 cuts pre-made.
        """
        xmeml = ET.Element('xmeml', version='4')
        project = ET.SubElement(xmeml, 'project')
        children = ET.SubElement(project, 'children')
        sequence = ET.SubElement(children, 'sequence')
        ET.SubElement(sequence, 'name').text = 'Automated_Shorts_Timeline'
        
        rate = ET.SubElement(sequence, 'rate')
        ET.SubElement(rate, 'timebase').text = str(FPS)
        
        media = ET.SubElement(sequence, 'media')
        video = ET.SubElement(media, 'video')
        track = ET.SubElement(video, 'track')

        timeline_current_frame = 0

        # Create a clip item for each short
        for idx, (short_name, times) in enumerate(shorts_timestamps.items()):
            in_frame = int(times["start"] * FPS)
            out_frame = int(times["end"] * FPS)
            duration_frames = out_frame - in_frame

            clipitem = ET.SubElement(track, 'clipitem', id=f"clip_{idx}")
            ET.SubElement(clipitem, 'name').text = f"{short_name}_Cut"
            
            file_node = ET.SubElement(clipitem, 'file', id='file_1')
            ET.SubElement(file_node, 'name').text = os.path.basename(video_path)
            ET.SubElement(file_node, 'pathurl').text = f"file://localhost{os.path.abspath(video_path)}"
            
            # Source video in/out points
            ET.SubElement(clipitem, 'in').text = str(in_frame)
            ET.SubElement(clipitem, 'out').text = str(out_frame)
            
            # Placement on the timeline
            ET.SubElement(clipitem, 'start').text = str(timeline_current_frame)
            ET.SubElement(clipitem, 'end').text = str(timeline_current_frame + duration_frames)
            
            # Add a 1-second gap between clips on the timeline for easy viewing
            timeline_current_frame += (duration_frames + FPS) 

        # Format and save the XML
        xml_str = minidom.parseString(ET.tostring(xmeml)).toprettyxml(indent="  ")
        output_filename = os.path.join(OUTPUT_DIR, f"{os.path.basename(video_path)}_timeline.xml")
        
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        with open(output_filename, "w", encoding="utf-8") as f:
            f.write(xml_str)
            
        print(f"\n[SUCCESS] Timeline exported to: {output_filename}")
        print("You can now import this XML directly into Wondershare Filmora.")

if __name__ == "__main__":
    os.makedirs(RAW_FOOTAGE_DIR, exist_ok=True)
    
    event_handler = StudioAssetEngine()
    observer = Observer()
    observer.schedule(event_handler, RAW_FOOTAGE_DIR, recursive=False)
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()