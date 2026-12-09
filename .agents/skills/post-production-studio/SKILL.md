---
name: post-production-studio
description: Cinema-grade Video Post-Production, Chroma Keying, 3-Band Optical PSF Deconvolution, Color Grading, Silence Removal & Multi-Track Filmora Timeline Assembly for Hawadeet Business. Emulates benchmark standards of Al-Mokhber Al-Iqtisadi, Droos Online, El-Daheeh, and Bloomberg Originals.
---

# Post-Production Studio Skill: Broadcast Video Engineering for Hawadeet Business

This skill defines the technical, algorithmic, and aesthetic pipeline for the **Post-Production Agent** in the Hawadeet Business Automated Video Production Studio. It guarantees broadcast-grade master quality rivaling benchmark industry channels (**Al-Mokhber Al-Iqtisadi**, **Droos Online**, **El-Daheeh**, **Johnny Harris**, and **Bloomberg Originals**).

---

## 1. Architectural Principles & GitHub Framework Foundations

The post-production suite synthesizes industry best practices and algorithmic architectures from leading open-source video engines:
1. **Algorithmic Cutting & Pacing (`auto-editor` / `jumpcutter`)**:
   - Audio energy envelope analysis using root-mean-square (RMS) and decibel thresholds ($-30\text{ dB}$ to $-35\text{ dB}$).
   - Padded silence trimming with configurable lead-in ($0.15\text{s}$) and lead-out ($0.20\text{s}$) margins to ensure natural Arabic consonant breath without speech clipping.
   - Script-aligned teleprompter anchor matching using Levenshtein fuzzy string distance.
2. **Advanced Multi-Band Chroma Keying & Despill (Season 0 Proven Engine)**:
   - Multi-band green spill suppression (`despill_natural`): Surplus green ($g_{\text{excess}} = G - \max(R, B)$) is suppressed and dynamically routed $+30\%$ into red and $+10\%$ into blue to preserve natural Egyptian skin warmth.
   - Dual-threshold chroma alpha calculation with 5x5 elliptical morphological open/close operations (`cv2.morphologyEx`) and Gaussian edge feathering.
   - Garbage matte bounds clamping to eliminate studio lighting rigs and green screen boundaries.
3. **3-Band Optical PSF Deconvolution**:
   - Lab-space luma ($L$) channel deconstruction using bilateral filter guidance ($d=5, \sigma_{\text{color}}=7.5, \sigma_{\text{space}}=3.0$).
   - Three distinct spatial frequency bands:
     * $b_{\text{fine}}$ ($0.85\sigma$): Eyelashes, facial pores, and beard micro-textures.
     * $b_{\text{med}}$ ($1.85\sigma$): Hair strands and suit fabric weaves.
     * $b_{\text{struct}}$ ($3.8\sigma$): Facial contours and structural edge contrast.
   - Hyperbolic saturation dampening to prevent ringing artifacts or digital over-sharpening halos.
4. **DaVinci Resolve-Inspired Color Science & Rec.709 Grading**:
   - Custom S-curve contrast transfer function with black pedestal adjustment.
   - High-end teal-orange split toning:
     * Shadow tint: $\text{RGB} = [0.10, 0.07, 0.04]$ (cool slate-teal).
     * Highlight tint: $\text{RGB} = [0.06, 0.32, 0.65]$ (warm golden-amber rim).
     * Highlight rolloff preserving specular facial highlights without blown-out whites.
5. **Photorealistic Ambient Light-Wrap & Layer Compositing**:
   - Physical photon edge bleeding: Core alpha erosion subtracted from raw alpha creates a localized boundary edge mask.
   - Boundary pixels receive $18\%$ background photon bleed, integrating the host seamlessly into photorealistic sets (El-Daheeh study bokeh or executive boardroom).
6. **Multi-Track Filmora FCP-7 XML Assembly (`PyAV` / `xmeml`)**:
   - Track V1: 4K Photorealistic Room Background Plate.
   - Track V2: 4K Enhanced Host Video (despilled, deconvolved, color-graded).
   - Track V3: ProRes 4444 Motion Graphics Overlays (with native alpha transparency).
   - Track A1: Synchronized Studio Voice Master (`E5-Voice.m4a`).

---

## 2. Chroma Keying & Spill Suppression Pipeline

```python
import cv2
import numpy as np

def despill_natural(frame: np.ndarray) -> np.ndarray:
    """Restores natural Egyptian skin warmth and eradicates green edge fringing."""
    b = frame[:, :, 0].astype(np.float32)
    g = frame[:, :, 1].astype(np.float32)
    r = frame[:, :, 2].astype(np.float32)
    
    g_ceiling = np.where(r > b + 12.0, 0.44 * r + 0.56 * b, np.maximum(r, b))
    spill = np.maximum(0.0, g - g_ceiling)
    
    g_clean = g - spill
    r_clean = np.clip(r + spill * 0.30, 0.0, 255.0)
    b_clean = np.clip(b + spill * 0.10, 0.0, 255.0)
    return cv2.merge([b_clean, g_clean, r_clean]).astype(np.uint8)

def extract_clean_matte(frame: np.ndarray) -> np.ndarray:
    """Extract clean, smooth alpha matte from green screen footage."""
    h, w = frame.shape[:2]
    b = frame[:, :, 0].astype(np.float32)
    g = frame[:, :, 1].astype(np.float32)
    r = frame[:, :, 2].astype(np.float32)

    g_excess = g - np.maximum(r, b)
    a_chroma = np.clip(1.0 - (g_excess - 8.0) / 20.0, 0.0, 1.0)

    # Garbage boundary clamp to remove studio rigging outside presenter area
    garbage = np.zeros((h, w), dtype=np.float32)
    garbage[:, int(w * 0.13):int(w * 0.89)] = 1.0
    a_guided = np.minimum(a_chroma, garbage)

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    a_bin = (a_guided > 0.5).astype(np.uint8)
    a_clean = cv2.morphologyEx(a_bin, cv2.MORPH_OPEN, kernel)
    a_clean = cv2.morphologyEx(a_clean, cv2.MORPH_CLOSE, kernel)
    return cv2.GaussianBlur(a_clean.astype(np.float32), (5, 5), 0)
```

---

## 3. 3-Band Optical PSF Deconvolution

```python
def apply_3band_psf_deconvolution(frame: np.ndarray) -> np.ndarray:
    """Restores 4K crystal sharpness to face, hair, and beard textures."""
    lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[:, :, 0]
    L_clean = cv2.bilateralFilter(L, d=5, sigmaColor=7.5, sigmaSpace=3.0)

    b_fine = L_clean - cv2.GaussianBlur(L_clean, (0, 0), 0.85)
    b_med = L_clean - cv2.GaussianBlur(L_clean, (0, 0), 1.85)
    b_struct = L_clean - cv2.GaussianBlur(L_clean, (0, 0), 3.8)

    # Nonlinear hyperbolic compression
    b_med = b_med / (1.0 + np.abs(b_med) * (1.0 / 16.0))
    b_struct = b_struct / (1.0 + np.abs(b_struct) * (1.0 / 12.0))

    L_refocused = L + (1.10 * b_fine + 0.88 * b_med + 0.42 * b_struct)
    lab[:, :, 0] = np.clip(L_refocused, 0.0, 255.0)
    return cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR)
```

---

## 4. Multi-Track Timeline XML Specifications for Filmora

When generating FCP-7 XML (`xmeml v4`), the timeline must specify:
1. **Sequence Format**: 3840x2160 UHD (or 1920x1080), 30 FPS, square pixel aspect ratio.
2. **Video Track 1**: Photorealistic Room Background (`el_daheeh_style_study_bokeh_4k.jpg` or `room_corner_3_zoom10.jpg`).
3. **Video Track 2**: Pre-keyed/enhanced host footage.
4. **Video Track 3**: ProRes 4444 Motion Graphic overlays with alpha transparency (`dr_yahya_lower_third_alpha.mov`, `sec_document_highlight_stamp_alpha.mov`).
5. **Audio Track 1**: High-fidelity external microphone audio (`E5-Voice.m4a`), aligned to speech onset.

---

## 5. The 3 Golden Nuggets (Assimilated from OpenMontage)

### Golden Nugget #1: Automated Archival B-Roll & Ken Burns Engine (`studio.post_production.broll_engine`)
- **Entity Discovery**: Extracts visual financial entities (e.g. Wall Street, SEC, Apple Inc, Oil Refineries) directly from script blocks.
- **Archival Fetcher**: Seamless queries across local catalogs (`media/broll/`) and open Wikimedia Commons public domain archives.
- **Cinematic Ken Burns Motion**: Procedural 1.0x -> 1.15x cubic-eased pan/zoom animation transforms static 2D historical photographs into cinematic documentary cutaways.

### Golden Nugget #2: Word-Level Kinetic Captions for 9:16 Shorts (`studio.motion.kinetic_captions`)
- **Word-Level Synchronization**: Matches spoken word timings derived from Whisper metadata.
- **Flawless Arabic Layout**: Employs `arabic_reshaper` + `python-bidi` with `segoeuib.ttf` to guarantee zero disconnected glyphs.
- **High-Contrast Style**: Active word pops in Executive Gold (`#F59E0B`) or Highlighter Yellow (`#FACC15`) with a solid dark slate pill container (`#0F172A`).
- **Transparency**: Exports to Apple ProRes 4444 (`yuva444p10le`) for instant Filmora drop-in.

### Golden Nugget #3: Audio-Reactive Frequency Visualizers (`studio.motion.audio_visualizer`)
- **Fast Fourier Transform (FFT)**: 48 frequency bins spanning bass to presence octaves.
- **Brand Aesthetic**: Mirror spectrum bars with rounded caps styled in Command Navy -> Cyan -> Executive Gold.
- **Broadcast Transparency**: Exports transparent ProRes 4444 `.mov` overlays for podcast teasers, quote reels, and shorts.

---

## 6. The Argon Season 0 El-Daheeh Benchmark Architecture

Studied and assimilated directly from Season 0 (`render_unified_4k_episode.py`):
1. **Dynamic Skin-Tone & Arm Rescue (`skin_rescue`)**:
   - `skin_rescue = ((r > g + 10.0) & (g > b - 10.0) & (r > 65.0) & (a_chroma > 0.85))`
   - Protects outstretched hands, wrists, and animated gestures from being dropped by silhouette matting models against dark clothing or edges.
2. **Connected Component Noise Elimination**:
   - Connected component analysis with `CC_STAT_AREA >= 800` px filters out floating green dots, rig artifacts, and noise without degrading fingertips or gestures.
3. **Dual-Pass Guided Boundary Refinement**:
   - Morphological ellipse dilation ($K7$) and erosion ($K7$) isolates the boundary transition zone (`in_band = (u2_dil > 0.05) & (u2_ero < 0.95)`), blending chroma key with silhouette alpha.
4. **Filmic Toe-Elevated S-Curve (`CURVE_LUT_F32`)**:
   - Filmic contrast transfer function with shadow-toe elevation preventing Dr. Yahya's charcoal/black suits and dark hair from crushing into flat black:
     `linear_curve = (img_gamma - 0.5) * 1.12 + 0.49`
     `shadow_toe = img_gamma * 0.72 + (1.0 - np.exp(-img_gamma * 18.0)) * 0.015`
5. **Rec.709 Teal-Orange Split Toning with Saturation Dampening**:
   - Slate-teal deep shadows ($[0.10, 0.07, 0.04] \times 0.11$), warm amber highlights ($[0.06, 0.32, 0.65] \times 0.11$), and $85\%$ HSV saturation scaling ensuring natural, authoritative Egyptian skin tones.
6. **Dual-Scale Body Mask Clothing Sharpening (`BODY_MASK`)**:
   - Vertical gradient mask ramp from $y=340$ to $y=460$ targeting suits and shirt fabric without adding skin pore or face noise.
7. **Per-Episode Affine Sensor Alignment**:
   - Standardizes camera angle, eye level, and shoulder width across takes and episodes using calibrated affine warp matrices with Lanczos-4 interpolation.



