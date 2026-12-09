---
name: "graphic-design-studio"
description: "Cinema-grade Graphic Design & YouTube Packaging Studio for Hawadeet Business. Enforces benchmark standards of Al-Mokhber Al-Iqtisadi, Droos Online, and Al-Araby TV. Synthesizes 2-tier broadcast banners, dual-rim chiaroscuro lighting on real host cutouts, 4K realistic room plates, and 1-page executive PDF companion tear-sheets."
compatibility: "Python 3.10+, Pillow, OpenCV, arabic-reshaper, python-bidi"
metadata:
  author: "Hawadeet Business Studio"
  version: "2.0"
---

# Graphic Design Studio Skill

## Core Mandate
This skill governs all static graphic design, YouTube thumbnail packaging, executive PDF tear-sheets, and vertical short covers for **Hawadeet Business (حواديت بيزنس)**. Every visual asset must project the authority of a global management consultancy (McKinsey, BCG, Bloomberg Originals).

---

## The 3-Element Thumbnail Rule (Benchmarks: Al-Mokhber Al-Iqtisadi & Al-Araby TV)

Every YouTube thumbnail must strictly assemble three visual planes:

1. **Plane 1: Authority Host Portrait (Right Side, 55% Width, 94% Height)**
   - **Zero Synthetic Faces:** Always use Dr. Yahya Gaber's real portrait cutout from raw footage or Season 0 master.
   - **Chiaroscuro Dual-Rim Lighting:** Amber warm glow (`#F59E0B`, 3200K) on the primary camera side, soft cool key (`#38BDF8`) on the secondary side.
   - **Optical Deconvolution:** 3-Band Optical PSF sharpening for razor-sharp beard, skin, and eyes.
   - **Light-Wrap:** $18\%$ background edge bleeding to seamlessly seat the presenter inside the environment.

2. **Plane 2: Photorealistic Executive Environment (Background)**
   - High-end executive study / library set (`room_corner_3_zoom10.jpg` or `el_daheeh_style_study_bokeh_4k.jpg`).
   - S-curve contrast grading, warm practical lamps, and deep bokeh blur.
   - Left-quadrant soft dark gradient wash ($58\%$ width) to maximize typography contrast.

3. **Plane 3: 2-Tier Layered Broadcast Banners (Left Side)**
   - **Archive Pill Tag:** Deep Forensic Crimson (`#DC2626`) container with 2px white border (`وثائق SEC السرية 1997`).
   - **Tier 1 Container:** Pure White solid block with bold dark slate text (`#0F172A`) and solid 3D shadow.
   - **Tier 2 Impact Block:** Crimson Red solid block with high-impact Yellow accent bar (`#FACC15`) and bold white text.
   - **Metric Box:** Dark Slate container with Executive Gold border (`#F59E0B`).
   - **Channel Badge:** Top-right monogram box (`حواديت بيزنس | HAWADEET BUSINESS`).

---

## Official Logo Lockup Architecture (Stacked Crest vs. Full-Width Horizontal Masthead)

- **Typography Standard:** `Cairo-Black` (Weight 900), strict RTL optical justification, zero vertical stretching.
- **Stacked Master (`3840x2800`):** `assets/brand/identity/4k/masters/logo_master_dark_4k.png` / `logo_master_light_4k.png` — used for square avatars, watermarks, and corner badges.
- **Horizontal Master (`3840x960`, `4:1`):** `assets/brand/identity/4k/masters/logo_horizontal_emerald_4k.png` / `logo_horizontal_dark_4k.png` / `logo_horizontal_light_4k.png` (`BUSINESS ↗ | حواديت`) — mandatory for full-width magazine cover mastheads (`1080x1350`), social headers, and wide banners.
- **Zero-Crop Mandate:** Never slice `حواديت` horizontally above `y=1512`; the lower swoops of `و` and `د`, the two diamond dots `..` under `ي`, and the ornament under `ت` must remain 100% intact.

---

## Brand Palette & Color Discipline

```python
BRAND_PALETTE = {
    "command_navy": (10, 17, 40),        # #0A1128 - Deep luxury backdrop
    "slate_card": (15, 23, 42),          # #0F172A - Secondary container & panels
    "corporate_border": (30, 41, 59),    # #1E293B - Card strokes & dividers
    "executive_gold": (245, 158, 11),    # #F59E0B - Key metric highlights & badges
    "amber_glow": (217, 119, 6),         # #D97706 - Frame borders & rim light
    "forensic_crimson": (220, 38, 38),   # #DC2626 - Operating loss redline boxes
    "highlighter_yellow": (250, 204, 21), # #FACC15 - WSJ headline highlight sweep
    "pure_white": (255, 255, 255),       # #FFFFFF - Primary typography
    "muted_slate": (148, 163, 184),      # #94A3B8 - Subtitles and dockets
}
```

---

## Typography & Arabic BiDi Engine

To prevent broken letters or missing-glyph tofu boxes (`[]`):
1. **Always Reshape and Reorder:**
   ```python
   import arabic_reshaper
   from bidi.algorithm import get_display

   def get_arabic(text: str) -> str:
       return get_display(arabic_reshaper.reshape(text))
   ```
2. **Approved High-Coverage Windows Display Fonts:**
   - Primary Bold: `segoeuib.ttf` (Segoe UI Bold)
   - Secondary Bold: `majallab.ttf` (Sakkal Majalla Bold)
   - Fallback Bold: `arialbd.ttf` (Arial Bold)

---

## Usage Workflow

To generate a master thumbnail programmatically:
```python
from tools.build_benchmark_thumbnail import render_benchmark_thumbnail
from pathlib import Path

repo_root = Path(".")
render_benchmark_thumbnail(
    bg_path=repo_root / "media/backgrounds/room_corner_3_zoom10.jpg",
    host_cutout_path=repo_root / "media/filmora_exports/dr_yahya_s0_cutout.png",
    output_path=repo_root / "media/filmora_exports/thumbnail_final.jpg",
    title_line1="قرار الـ 45 مليار:",
    title_line2="إنقاذ آبل من الإفلاس!",
    tag_text="وثائق SEC السرية 1997",
    metric_text="باقي 63 يوم على الإغلاق",
)
```

