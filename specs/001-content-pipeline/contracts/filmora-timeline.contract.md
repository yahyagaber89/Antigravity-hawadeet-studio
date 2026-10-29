# Interface Contract: Wondershare Filmora XML Timeline Specification

**Version**: 1.0  
**Domain**: State 5 Automated Assembly & Editorial Handoff  
**Format**: Final Cut Pro XML Interchange Format (`xmeml` v4 / v5 compatible)

---

## 1. Overview & Purpose
In State 5 of the Hawadeet Business workflow, the Asset Engine ingests raw video footage from the physical shoot, transcribes it via Whisper, aligns timestamps against `production_script.json`, slices the 3 vertical shorts, and outputs a pre-assembled project file for Wondershare Filmora.

Rather than rendering the entire 30-minute episode headlessly, this contract defines the structure of the exported `.xml` timeline project, allowing Executive Producer Yahya to open Filmora, review pre-cut transitions, tweak graphic overlays, and export the master render in ~15 minutes.

---

## 2. Timeline Sequence Hierarchy

```text
Sequence: "Hawadeet_Business_[EPISODE_ID]_RoughCut"
├── Track V1: Primary A-Cam Footage (Solo Yahya, 16:9 4K/1080p)
│   ├── Cuts and digital punch-in scaling (1.0x master -> 1.15x emphasis cuts)
│   └── Audio-sync marker baseline
├── Track V2: B-Roll & Visual Assets
│   ├── Generated charts (Matplotlib / Seaborn renders)
│   ├── Business framework diagrams (SVG / PNG overlays)
│   └── Archival images / historical corporate assets
├── Track V3: Lower Thirds & Text Graphics
│   ├── Protagonist / executive title cards
│   ├── Key quantitative metric callouts (e.g., "$120B -> $4B")
│   └── Teleprompter section title headers
├── Track A1: Primary Audio (JOUNIVO Wireless Lapel, 48kHz 24-bit)
│   └── Noise gate & dialogue compression baseline
└── Track A2: Subtle Background Score & Sound Effects
    └── Audio ducking applied beneath speech blocks
```

---

## 3. Structural XML Elements

Each generated timeline XML MUST contain:
1. `<xmeml version="4">` root container.
2. `<project>` definition containing a `<media>` bank linking to local asset paths:
   - Raw video file (watched directory).
   - Generated visual asset stills/clips (`assets/graphics/`, `assets/charts/`).
   - Background audio tracks.
3. `<sequence>` container defining:
   - Frame rate: 29.97 or 30 fps (timebase 30).
   - Resolution: 3840x2160 or 1920x1080 (16:9).
   - Audio sample rate: 48000 Hz.
4. `<video>` and `<audio>` tracks populated with `<clipitem>` entries:
   - In-point and out-point aligned with Whisper word timestamps for each `block_id`.
   - Scale/Transform effect parameters for digital punch-ins linked to `performance_cue`.

---

## 4. Shorts Secondary Sequences

In addition to the main 30-minute sequence, the XML project file MUST include five 9:16 vertical sequences scheduled one per weekday:
- `Short_01_[CATALYST]` (Duration: 45–60s)
- `Short_02_[DECISION]` (Duration: 45–60s)
- `Short_03_[WILDCARD]` (Duration: 45–60s)
- `Short_04_[FINANCIAL_WARNING]` (Duration: 45–60s)
- `Short_05_[CORE_LESSON]` (Duration: 45–60s)

Each Short sequence features:
- Resolution: 1080x1920 (9:16 aspect ratio).
- Center crop on host Yahya with face-tracking centering.
- Pre-timed dynamic Arabic caption subtitle track (`.srt` / title clips).

