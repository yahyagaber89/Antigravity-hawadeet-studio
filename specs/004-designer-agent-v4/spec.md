# Feature Specification: Designer Agent v4 (Autonomous A-to-Z Creative Director & Motion Studio)

**Feature Identifier**: `004-designer-agent-v4`  
**Target Agent**: `agents/designer_agent.py`  
**Toolset Location**: `tools/creative_studio/`  

---

## 1. Executive Overview & Problem Statement
In previous iterations, visual synthesis relied on either primitive PIL/OpenCV raster compositing (which yields flat, unpolished, aliased shapes without true typography or lighting) or ungrounded generative attempts. Designer Agent v4 transforms the creative pipeline into a 100% free, zero-intervention, autonomous production-grade studio operating on mathematical vector curves, open-source asset hunting, 60fps programmatic motion graphics, DOM/saliency layout auditing, and an autonomous 3-turn reflexion correction loop.

---

## 2. Core Functional Requirements (FR)

### FR-1: True Vector Logo Engine (`tools/creative_studio/vector_engine.py`)
- Ingest master raster logo `/assets/brand/Final Logo.png`.
- Utilize `vtracer` (Rust-based open-source raster-to-SVG converter) and `cairosvg` to convert the logo into clean mathematical SVG curves.
- Apply pure brand hex color fills:
  - Bullion Gold: `#D4AF37`
  - Imperial Emerald: `#0D3B2A`
  - Financial Parchment: `#F5F2EB`
- Enable infinite resolution rasterization at any target DPI/dimensions with zero white crusting or compression artifacts.
- Permanently retire and remove partial-letter monogram cropping scripts. Provide official vector variants:
  - Full Master Logo SVG (`logo_master.svg`)
  - Dark Mode Logo SVG (`logo_dark.svg`)
  - Crest Badge Plaque SVG (`logo_crest.svg`)
  - Isolated Rising Gold Arrow SVG (`logo_arrow.svg`)

### FR-2: Autonomous Open-Source Asset Hunter (`tools/creative_studio/asset_hunter.py`)
- `fetch_wikimedia_assets(query: str, max_results: int = 5) -> List[Dict[str, Any]]`:
  - Query Wikimedia Commons API (MediaWiki Action API: `action=query&generator=search&gsrnamespace=6&prop=imageinfo&iiprop=url|size|mime|extmetadata`).
  - Search public-domain and Creative Commons high-resolution archival photos, historical dockets, and official corporate `.svg` logos (e.g., Slack, Salesforce, NYSE).
  - Download high-res master files to `assets/archival/` with caching.
- `fetch_vector_icons(concept: str) -> Optional[str]`:
  - Pull clean SVG business/tech/finance icons from SimpleIcons and open-source SVG repositories.

### FR-3: Programmatic 60FPS Motion Graphics Engine (`tools/creative_studio/motion_engine.py`)
- Python-driven programmatic motion generation utilizing Manim Community concepts and pure ffmpeg/Python rendering:
  - **Financial Trendlines**: Smooth parametric drawing of gold/crimson curve moving left-to-right with glowing head.
  - **Animated Number Tickers**: Dynamic count-up counter (e.g., `$0` to `$27.7B`) with max 12 words on screen.
  - **2.5D Parallax Documentary Cards**: 100% static Wikimedia portrait on the left with animated forensic data points on the right.
- Output formats: 60fps ProRes 4444 / WebM with alpha transparency for overlay, and 60fps MP4 master clips.
- Seamlessly inject rendered clips into `studio/utils/filmora_xml.py` multi-track timelines.

### FR-4: Mathematical Layout & Eye-Tracking Auditor (`tools/creative_studio/visual_auditor.py`)
- **DOM Collision & Overflow Pre-Render Check**:
  - Headless Playwright script that inspects DOM nodes with `getBoundingClientRect()`.
  - Verifies zero bounding-box collisions, zero text truncation, and zero horizontal/vertical overflow.
  - If collision or overflow > 0px, automatically scale font sizes and padding proportionally until layout fits perfectly.
- **OpenCV Saliency & Heatmap Check**:
  - Run `cv2.saliency.StaticSaliencySpectralResidual_create()`.
  - Compute saliency map and verify that peak eye-tracking visual energy concentrates on the Host portrait (right) and the 3-word Arabic headline (left).

### FR-5: 3-Turn Reflexion Loop & Dida Telegram Amendment Handler (`agents/designer_agent.py`)
- Autonomous 3-turn self-correction loop:
  1. Generate visual composite (HTML/CSS + assets).
  2. Audit via DOM collision test + Saliency test + Vision critic.
  3. If score < threshold, parse flaws, auto-adjust CSS/typography/offsets, and re-render.
  4. Terminate on PASS or after 3 turns.
- Natural-Language Diff Parser connected to Dida on Telegram:
  - Parses founder amendments (e.g., "move the logo to the left", "make the headline gold", "increase host size").
  - Maps to layout tokens in `core/brand_identity_system.json` and triggers re-render within 30 seconds.

