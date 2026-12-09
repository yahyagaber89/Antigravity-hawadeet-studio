# Hawadeet Business (حواديت بيزنس)
## 4K Green Screen Keying, Lighting & Color Grading Engineering Manual
**Mandate:** Elimination of Green Spill, Cinema-Grade 4K Chroma Keying & Rec.709 Mastering  
**Governing Standard:** [`docs/quality_assurance_standards.md`](./quality_assurance_standards.md) & Founder Constitution `v2.0`  
**Host & Lead Strategist:** Dr. Yahya Gaber  
**Lead Agent:** `asset-engine` & `graphic-designer`  

---

## 1. Physical Studio Lighting Architecture (Preventing Green Spill at Capture)

The secret to a flawless green screen cutout is not software post-processing—it is **physical lighting separation**:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        PHYSICAL STUDIO LIGHTING ARCHITECTURE                           │
├────────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                        │
│     [Green Screen Wall] ◄──────────────────────────────────────────────────────┐       │
│     (Evenly lit, NO shadows, 50% luminance)                                    │       │
│                                                                                │       │
│              ▲                              ▲                                  │       │
│              │ (≥ 1.5 - 2.0 Meters)         │                                  │       │
│              │                              │                                  │       │
│     [Amber Rim / Hair Light] ────────┐      │                                  │       │
│     (3200K Tungsten, 40% power)      ▼      ▼                                  │       │
│                                 ╭─────────╮                                    │       │
│                                 │ DR.     │ ◄─── (Amber light neutralizes any  │       │
│                                 │ YAHYA   │      green bounce on shoulders)    │       │
│                                 ╰────┬────╯                                    │       │
│                                      │                                         │       │
│                  [Fill Bounce] ◄─────┴─────► [Key Light Softbox]               │       │
│                  (20% Ambient, 5600K)        (120W+ Daylight, 5600K, CRI ≥ 96) │       │
│                                      │                                         │       │
│                                      ▼                                         │       │
│                           [4K Cinema Camera @ 30fps]                           │       │
│                                                                                │       │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### Critical Physical Rules:
1. **The 1.5-Meter Separation Rule:** Dr. Yahya must sit at least **1.5 to 2.0 meters in front of the green backdrop**. Sitting closer than 1.5m causes green light to bounce onto dark blazer fabric and ears, making clean keying impossible.
2. **The Amber Hair/Rim Light:** Position a focused warm light (3200K) behind and above Dr. Yahya aimed at the back of his shoulders and hair. **Warm amber physically cancels green spill** on the subject's edges.
3. **Green Screen Exposure:** The green backdrop must be lit completely evenly with dedicated soft lights at **40%–50% luminance on the waveform monitor** (never brighter than the host's face).

---

## 2. Wondershare Filmora 4K Chroma Key & Layering Workflow

Our timeline XML project ([`media/filmora_exports/hawadeet_business_timeline.xml`](../media/filmora_exports/hawadeet_business_timeline.xml)) automatically structures your media into two dedicated video tracks:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        FILMORA MULTI-TRACK COMPOSITING LAYOUT                          │
├────────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                        │
│  [TRACK V2: HOST FOOTAGE]  ──►  E5 - Uber - Power.MOV (Chroma Key / Smart Cutout)      │
│  (Top Layer)                    • Select green color picker with eye-dropper           │
│                                 • Offset: 12% | Tolerance: 45% | Feather: 2px          │
│                                                                                        │
│  [TRACK V1: 4K BACKGROUND] ──►  executive_boardroom_4k.jpg (3840 × 2160 UHD)          │
│  (Bottom Layer)                 • Full-length realistic boardroom with optical bokeh   │
│                                                                                        │
│  [TRACK A1: CAMERA AUDIO]  ──►  Camera Scratch Reference (Muted for broadcast)         │
│                                                                                        │
│  [TRACK A2: STUDIO VOICE]  ──►  E5-Voice.m4a (High-Fidelity JOUNIVO Track, +1.8s Sync) │
│                                                                                        │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### Step-by-Step Chroma Key Execution in Filmora:
1. Double-click the host video clip on **Track V2**.
2. Go to **Video ➔ AI Tools ➔ Chroma Key** (or toggle Chroma Key ON).
3. Use the **Color Picker Eye-Dropper** and click the green area immediately adjacent to Dr. Yahya's shoulder.
4. **Calibrate the Sliders:**
   - **Offset:** `10% – 15%` (Cleans remaining dark green shadows).
   - **Tolerance:** `40% – 50%` (Ensures complete green elimination without eating into dark blue blazer fabric).
   - **Edge Feather:** `1.5 – 2.5` (Softens the boundary to blend naturally with the background).
   - **Edge Thickness:** `-1` (Shrinks the boundary slightly to remove any green halo).
5. *(Optional Filmora 12/13/14 Alternative)*: Use **Video ➔ AI Tools ➔ Smart Cutout / AI Portrait**, which removes the green screen using neural person segmentation with zero keying artifacts.

---

## 3. Rec.709 Color Grading Specification (The "Financial Noir" Look)

To match our brand identity and distinguish *Hawadeet Business* from casual vlogs, apply these color parameters in Filmora’s **Color** panel:

| Color Parameter | Setting | Strategic Visual Objective |
| :--- | :--- | :--- |
| **Color Space** | **Rec.709** | Universal standard for YouTube 4K/UHD broadcast across all devices. |
| **Color Temperature** | **5600K (Neutral)** | Eliminates yellow room cast; keeps white shirts crisp. |
| **Contrast** | **+12 to +15** | Deepens dark blazer tones and strengthens authority presence. |
| **Shadows (Lift)** | **-5 (Subtle Navy Tint)** | Shadows sit at clean slate navy (`#0B1120`) without crushing facial details. |
| **Midtones (Gamma)** | **0.0 (Preserved)** | Keeps skin tones completely natural along the vectorscope I-line. |
| **Highlights (Gain)** | **+4 (Warm Amber)** | Subtle golden warmth on key light reflections and hair. |
| **Vibrance** | **+8** | Boosts rich tones without oversaturating skin tones. |
| **Saturation** | **102%** | Disciplined, restrained corporate color—never neon or hyper-saturated. |

---

## 4. 4K Master Export Profile Settings

When exporting the final master video from Wondershare Filmora:

* **Format:** `MP4` (MPEG-4 Part 14)
* **Encoder:** `H.264 / AVC` or `H.265 / HEVC` (Best for 4K)
* **Resolution:** `3840 × 2160` (4K UHD, 16:9)
* **Frame Rate:** `30.00 fps` (matches source camera take)
* **Bitrate Mode:** `VBR, 2-Pass` (Variable Bitrate)
* **Target Bitrate:** `45 – 55 Mbps`
* **Audio Format:** `AAC`, Stereo, `48,000 Hz`, Bitrate: `320 kbps`
* **Loudness Compliance:** Calibrated to **-14 LUFS** (YouTube optimal loudness standard; zero compression penalty).
