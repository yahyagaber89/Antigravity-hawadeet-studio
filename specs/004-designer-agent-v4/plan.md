# Implementation Plan: Designer Agent v4 (Autonomous A-to-Z Creative Director & Motion Studio)

**Feature**: `004-designer-agent-v4`  
**Status**: Ready for Implementation  

---

## Technical Stack & Dependencies
- **Vector Engine**: `vtracer` (Rust-based SVG tracer), `cairosvg` / `svglib` for vector rendering to PNG/PDF, Python `xml.etree.ElementTree` for SVG DOM manipulation.
- **Asset Hunter**: Python `requests`, `urllib.parse`, Wikimedia Commons Action API.
- **Motion Engine**: Python `numpy`, `cv2`, `ffmpeg` (installed on PATH), Manim / programmatic frame generators at 60fps, WebM VP9 (with alpha) & MP4 H.264 codecs.
- **Visual Auditor**: Playwright headless Chromium for DOM geometry checks; `cv2.saliency` (OpenCV Contrib) for spectral residual visual attention maps.
- **Agent Integration**: `agents/designer_agent.py` extended with v4 workflows, linked to `agents/dida.py` and `core/brand_identity_system.json`.

---

## File Structure & Module Responsibilities

```text
tools/creative_studio/
├── __init__.py                # Package exports
├── vector_engine.py           # Ingests raster logo, vectors to SVG via vtracer, cleans paths, applies brand palette
├── asset_hunter.py            # Queries Wikimedia Commons & SimpleIcons, downloads high-res assets
├── motion_engine.py           # 60fps MP4/WebM generator for financial trendlines, tickers, and parallax cards
└── visual_auditor.py          # Playwright DOM overflow checker & OpenCV saliency heatmap verification

agents/
└── designer_agent.py          # Refactored v4 DesignerAgent with 3-turn reflexion loop & Dida amendment handler
```

---

## Execution Phases & Validation Checkpoints
1. **Phase 1: True Vector Logo Engine**:
   - Install required packages (`vtracer`, `cairosvg`).
   - Create `tools/creative_studio/vector_engine.py`.
   - Vectorize `/assets/brand/Final Logo.png` into clean SVGs: `logo_master.svg`, `logo_dark.svg`, `logo_crest.svg`, `logo_arrow.svg`.
   - Clean up and permanently retire legacy partial monogram scripts.
2. **Phase 2: Autonomous Asset Hunter**:
   - Create `tools/creative_studio/asset_hunter.py`.
   - Implement `fetch_wikimedia_assets` and `fetch_vector_icons`.
   - Test by pulling Stewart Butterfield, Slack logo SVG, and financial icons.
3. **Phase 3: Programmatic 60FPS Motion Graphics Engine**:
   - Create `tools/creative_studio/motion_engine.py`.
   - Implement 60fps trendlines, number tickers, and 2.5D parallax documentary cards.
   - Test rendering to MP4 and alpha WebM.
4. **Phase 4: Mathematical Layout & Eye-Tracking Auditor**:
   - Create `tools/creative_studio/visual_auditor.py`.
   - Implement Playwright DOM collision/overflow check.
   - Implement OpenCV Spectral Residual saliency check.
5. **Phase 5: Agent v4 Integration & Reflexion Loop**:
   - Update `agents/designer_agent.py` with the 3-turn reflexion loop.
   - Connect Telegram amendment diff parser in `agents/dida.py` / `designer_agent.py`.
   - Run end-to-end test suite in `tests/unit/test_designer_agent_v4.py`.

