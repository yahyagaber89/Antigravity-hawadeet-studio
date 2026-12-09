---
name: "forensic-infographics-engine"
description: "2.5D Isometric Forensic Document Synthesis & Kinetic Financial Infographics Engine for Hawadeet Business. Renders authentic SEC 10-K filings, court dockets, animated yellow highlighter sweeps, forensic crimson rubber stamp impacts with physical bounce physics, and animated stock valuation plunge charts."
compatibility: "Python 3.10+, OpenCV (warpPerspective), Pillow, FFmpeg 7.1"
metadata:
  author: "Hawadeet Business Studio"
  version: "1.0"
---

# Forensic Infographics Engine Skill

## Core Mandate
This skill turns raw corporate financial data, SEC EDGAR filings, and Delaware Chancery Court dockets into high-tension visual evidence. Rather than showing flat, boring tables, it synthesizes **2.5D isometric documents** that feel physical, historical, and investigative (inspired by Johnny Harris and Bloomberg Originals).

---

## Technical Capabilities

1. **2.5D Camera Tilting & Isometric Warping (`cv2.warpPerspective`):**
   - Projects 2D document cards into 3D isometric space using a 4-point perspective matrix.
   - Simulates a cinema camera gliding across a high-stakes boardroom briefing table.

2. **Animated Yellow Highlighter Sweeps:**
   - Animates a translucent fluorescent yellow marker (`#FEF08A` at 65% opacity) tracking across key incriminating sentences from left to right.
   - Uses `ease_out_cubic` for natural hand-drawn acceleration and deceleration.

3. **Forensic Crimson Rubber Stamp Slam (`ease_out_bounce`):**
   - Renders a multi-border rubber stamp (`INSOLVENCY RISK: HIGH`, `FRAUDULENT CONCEALMENT`, `CHAPTER 11`).
   - Rotates slightly (-11 degrees) and slams onto the document with realistic physical gravity rebound.

4. **Kinetic Financial Plunge Charts (`studio.motion.chart_animator`):**
   - Dark executive grid (`#0F172A`) with glowing neon red collapse lines (`#EF4444`).
   - Dynamic area fill gradient under the trajectory.
   - Live counting ticker in top right (e.g. descending from `+$45.0B` to `-$1.0B`).
   - Milestone event dots marking fateful leadership blunders.

---

## Python API Reference

### 1. Rendering a 2.5D Animated SEC Document Clip
```python
from pathlib import Path
from studio.motion import render_forensic_document_frame, render_motion_clip

doc_file = Path("media/filmora_exports/motion_graphics/sec_apple_1997_insolvency.mov")

render_motion_clip(
    frame_generator=lambda progress: render_forensic_document_frame(
        doc_header="SECURITIES AND EXCHANGE COMMISSION | FORM 10-K",
        company_name="APPLE COMPUTER, INC. - FISCAL YEAR ENDED SEPT 26, 1997",
        key_sentence="Operating cash flow fell to negative $389 Million. Liquidity reserves critical.",
        stamp_text="INSOLVENCY RISK: 63 DAYS",
        progress=progress,
        apply_3d_perspective=True
    ),
    output_path=doc_file,
    duration_seconds=3.0,
    fps=30,
    with_alpha=True  # Transparent background
)
```

### 2. Rendering a Kinetic Stock Collapse Chart
```python
from pathlib import Path
from studio.motion import render_stock_plunge_frame, render_motion_clip

chart_file = Path("media/filmora_exports/motion_graphics/apple_stock_plunge.mp4")

render_motion_clip(
    frame_generator=lambda progress: render_stock_plunge_frame(
        title="APPLE COMPUTER (NASDAQ: AAPL) - MARKET VALUATION COLLAPSE",
        data_points=[45.0, 38.5, 31.0, 26.2, 18.0, 11.5, 5.8, 3.2],
        time_labels=["1991", "1992", "1993", "1994", "1995", "1996", "Q1-97", "Q3-97"],
        start_metric=45.0,
        end_metric=3.2,
        currency_unit="$ Billion",
        progress=progress
    ),
    output_path=chart_file,
    duration_seconds=3.0,
    fps=30,
    with_alpha=False
)
```

