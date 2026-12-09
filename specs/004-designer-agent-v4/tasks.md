# Tasks: Designer Agent v4 (Autonomous A-to-Z Creative Director & Motion Studio)

**Input**: Design documents from `/specs/004-designer-agent-v4/`  
**Prerequisites**: [plan.md](./plan.md) (required), [spec.md](./spec.md) (required)

---

## Phase 1: Setup & Dependencies
- [X] T001 Install and verify `vtracer`, `cairosvg`, and Playwright prerequisites in project virtual environment.
- [X] T002 Initialize `tools/creative_studio/__init__.py` module package.

---

## Phase 2: True Vector Logo Engine
- [X] T003 [P] Implement `tools/creative_studio/vector_engine.py` with `vtracer` binding, palette color normalization (#D4AF37, #0D3B2A, #F5F2EB), and SVG export.
- [X] T004 Generate clean mathematical SVG assets in `assets/brand/vector/`: `logo_master.svg`, `logo_dark.svg`, `logo_crest.svg`, and `logo_arrow.svg`.
- [X] T005 Remove deprecated partial monogram crop logic and verify clean infinite-scale vector rendering.

---

## Phase 3: Autonomous Open-Source Asset Hunter
- [X] T006 [P] Implement `tools/creative_studio/asset_hunter.py` with `fetch_wikimedia_assets(query)` and `fetch_vector_icons(concept)`.
- [X] T007 Add caching mechanism and test asset hunter by retrieving high-res archival assets for Stewart Butterfield and Slack/Salesforce SVG logos.

---

## Phase 4: Programmatic 60FPS Motion Graphics Engine
- [X] T008 [P] Implement `tools/creative_studio/motion_engine.py` for 60fps trendlines, dynamic number tickers, and 2.5D parallax documentary cards.
- [X] T009 Add alpha-transparent WebM export and Filmora XML injection helpers for rendered motion assets.

---

## Phase 5: Mathematical Layout & Eye-Tracking Auditor
- [X] T010 [P] Implement `tools/creative_studio/visual_auditor.py` with Playwright DOM collision check (`getBoundingClientRect`) and auto-scale fallback.
- [X] T011 Implement OpenCV Spectral Residual visual saliency heatmap verification in `visual_auditor.py`.

---

## Phase 6: Agent v4 Integration & Reflexion Loop
- [X] T012 Update `agents/designer_agent.py` to v4 architecture incorporating all 4 tools, the 3-turn autonomous reflexion loop, and Dida Telegram natural-language amendment handling.
- [X] T013 Create unit test suite `tests/unit/test_designer_agent_v4.py` and verify all tests pass.

