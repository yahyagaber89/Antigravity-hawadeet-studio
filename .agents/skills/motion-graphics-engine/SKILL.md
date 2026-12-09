---
name: "motion-graphics-engine"
description: "Programmatic Motion Graphics & Video Overlay Engine for Hawadeet Business. Inspired by top GitHub frameworks (rezoo/movis, VasiniDevi/motion-skills, ManimCE). Generates animated broadcast lower thirds, chapter bumpers, kinetic typography, and wipes with full RGBA alpha transparency (Apple ProRes 4444) for instant drop-in onto Filmora Track 3."
compatibility: "Python 3.10+, OpenCV, Pillow, FFmpeg 7.1 with ProRes 4444"
metadata:
  author: "Hawadeet Business Studio"
  version: "1.0"
---

# Motion Graphics Engine Skill

## Core Mandate
This skill enables the automated generation of broadcast-grade motion graphics, kinetic typography, and video overlays for **Hawadeet Business**. Instead of tedious manual timeline keyframing in video editors, animations are defined as code using mathematical easing functions and rendered directly to **Apple ProRes 4444 (`yuva444p10le`)** files with full alpha transparency.

---

## Technical Capabilities

1. **Alpha Channel Transparency (ProRes 4444):**
   - Automatically multiplexes RGBA raw frames into ProRes 4444 `.mov` files.
   - When dropped onto Filmora Track 3 above the host footage, background transparency is 100% native with zero green fringe or chroma keying needed.

2. **Mathematical Easing Curves (`studio.motion.easing`):**
   - `ease_out_cubic`: Smooth decelerating motion for corporate text wipes.
   - `ease_out_back`: Subtle overshoot bounce for badges and icons.
   - `ease_out_bounce`: Physical gravity bounce for rubber stamp impacts.
   - `ease_in_out_cubic`: Symmetrical cinematic camera pan/zooms.

3. **Broadcast Lower Thirds (`studio.motion.lower_thirds`):**
   - Animated slate card with expanding Executive Gold accent bar.
   - High-contrast Arabic typography (Presenter Name, Credentials, Channel Category).
   - Solid drop shadow layer for legibility over bright or dark video backgrounds.

---

## Python API Reference

### 1. Generating an Animated Lower Third Video
```python
from pathlib import Path
from studio.motion import render_lower_third_frame, render_motion_clip

output_file = Path("media/filmora_exports/motion_graphics/dr_yahya_lower_third.mov")

render_motion_clip(
    frame_generator=lambda progress: render_lower_third_frame(
        name_arabic="د. يحيى جابر",
        title_arabic="مستشار الإدارة الاستراتيجية والتحول الرقمي",
        category_tag="حواديت بيزنس | HAWADEET BUSINESS",
        progress=progress
    ),
    output_path=output_file,
    duration_seconds=3.0,
    fps=30,
    with_alpha=True  # Renders Apple ProRes 4444 with alpha
)
```

### 2. Word-Level Kinetic Captions for 9:16 Shorts
```python
from studio.motion import KineticCaptionsEngine

engine = KineticCaptionsEngine()
engine.render_kinetic_captions_clip(
    script_or_words="قرار الـ 45 مليار إنقاذ شركة أبل قبل الإفلاس",
    output_path=Path("media/filmora_exports/motion_graphics/apple_shorts_caption.mov"),
    duration_seconds=5.0,
    width=1080,
    height=1920,
)
```

### 3. Audio-Reactive Spectrum Waveform Visualizer
```python
from studio.motion import AudioVisualizerEngine

viz = AudioVisualizerEngine()
viz.render_visualizer_clip(
    audio_path=Path("media/raw_footage/E5-Voice.m4a"),
    output_path=Path("media/filmora_exports/motion_graphics/audio_waveform.mov"),
    duration_seconds=5.0,
)
```

### 4. Custom Frame-by-Frame Motion Generation
Any function that maps `progress: float` (from `0.0` to `1.0`) to a `(height, width, 4)` uint8 NumPy RGBA array can be passed into `render_motion_clip`.

---

## Operational Integration with Filmora XML Timeline
- Track 1 (V1): Photorealistic Background Plate (`room_corner_3_zoom10.jpg`)
- Track 2 (V2): 4K Despilled Host Video (`E5_Uber_4K_Enhanced_Master.mp4`)
- Track 3 (V3): Motion Graphics Overlays (`dr_yahya_lower_third.mov`, `sec_document.mov`)
- Audio Track 1 (A1): Master Studio Audio (`E5-Voice.m4a`)

