# 06. Operations & Production Strategy — Hawadeet Business (حواديت بيزنس)

**Co-Authored By:** `VirtualDirectorAgent` (`agents/virtual_director.py`) + `PostProductionAgent` (`agents/post_production.py`) + `StudioAssetEngine` (`agents/asset_engine.py`)  
**Architecture Baseline:** Hawadeet OS v5 (`specs/hawadeet_v5_architecture.md`)

---

## 1. The Frictionless Studio, Anti-Eye-Scan Teleprompter & Hardware Bible

Dr. Yahya's solo-host studio is standardized for **zero-setup-friction Saturday filming** and broadcast-grade 4K output:

| Subsystem | Locked Specification | Operational Rule |
| :--- | :--- | :--- |
| **Camera (`A-Cam`)** | `16:9 native 4K UHD (3840x2160) at 25fps` | Shutter `1/50s (180° shutter rule)`, `f/2.8 - f/4.0 for gentle background separation while keeping host face sharp`, `Base ISO 100-400 (clean noise floor)` |
| **Lighting (`COOPIC`)** | 45° camera-left Key Bounce Umbrella + camera-right Fill (`1/8`–`1/16`) | Tripod stands locked at eye-level; 4:1 dramatic or 2:1 analytical ratio |
| **Audio (`JOUNIVO`)** | `Clip to host's inner collar/lapel exactly 18cm below chin, capsule pointing upward.` | Dual-channel `-6dB` belt safety backup + unity `0dB` external recorder |
| **Teleprompter (`teleprompter_rig_spec`)** | Center `35%` column width, `4-5` Arabic words/line at `2.2m` | **Anti-Eye-Scan Protocol:** `YahyaVoiceDNA` punchlines tagged `[OFF-PROMPTER / IMPROVISE WITH GESTURE]` |
| **Wardrobe** | Navy or charcoal tailored blazer, crisp open-collar shirt | Zero moiré patterns; **blazer/collar change cue** between Main 16:9 Episode and 3 Thematic 9:16 Reels |

---

## 2. The 90-Minute Saturday 1+3 Batch Shoot, Weekly Calendar & 2-Episode Buffer Vault

### A. Saturday 90-Minute 1+3 Batch Shoot Session (`build_saturday_batch_shoot_bundle`)
- **Unified Session (90 min):** Shoot **1 Main 16:9 Episode** (`55 min`) + **10-min blazer/collar change cue** + **3 Thematic 9:16 Reels** (`25 min`) in a single studio setup.
- **2-Episode Evergreen Buffer Vault (`media/buffer_vault/`):** Always maintain **2 fully edited, Gate-4-approved evergreen episodes** inside `media/buffer_vault/` so executive travel, illness, or boardroom emergencies never risk a missed Sunday upload.

| Time Window | Block | Aspect Ratio | Operational Action |
| :--- | :--- | :--- | :--- |
| **00:00–00:05** | Studio Pre-Flight | `16:9` | Verify COOPIC 45° key, JOUNIVO `-6dB` safety, `35%` teleprompter column at `2.2m` |
| **00:05–01:00** | Main Episode | `16:9` | Deliver Acts 1–5; improvise `[OFF-PROMPTER / IMPROVISE WITH GESTURE]` DNA punchlines |
| **01:00–01:10** | Wardrobe Reset | Transition | Blazer/collar change cue + quick water/vocal reset |
| **01:10–01:30** | 3 Thematic Reels | `9:16` | Record 3 standalone vertical hooks/takeaways (`Reel 1`–`Reel 3`) for weekly distribution |

- **Buffer Vault Rotation Rule:** Whenever a banked episode from `media/buffer_vault/` is promoted to Sunday publish, the very next Saturday `1+3` session replenishes the vault back to `2` ready episodes before any live-week slot is skipped.
- **Clap & Retake Discipline:** If a line is stumbled on set, say `"إعادة"` (or double-clap) and immediately restart the sentence—`detect_and_prune_retakes` automatically strips the aborted attempt in post.

### B. Weekly 5-State Production Calendar (`STATE_0` -> `STATE_5`)

| Day | Pipeline State | Responsible Agents | Gate / Output Artifact |
| :--- | :--- | :--- | :--- |
| **Sunday** | `STATE_0_TELEMETRY` | `CDOAgent` + `CSOAgent` + `EngagementAgent` | `kaizen_directives.json`, `strategic_roadmap.json`, `community_pulse.json` |
| **Monday** | `STATE_1_PACKAGING_FIRST` | `IdeationAgent` + `CMOAgent` + `DesignerAgent` | `01_packaging_pitches.json` -> **Gate 1** -> `01_approved_packaging.json` |
| **Tuesday** | `STATE_2_FORENSIC_RESEARCH_AND_VOICE_DNA` | `ResearchAgent` + `DidaAgent` | `02_case_dossier.json` -> **Gate 2 (`.ogg`)** -> `02b_yahya_voice_dna.json` |
| **Wed–Thu** | `STATE_3_SCRIPT_GUARDIAN_AND_DIRECTOR` | `ScriptwriterAgent` -> `CausalityLinter` + `GuardianAgent` (max 2 retries) -> **Sequential** `VirtualDirectorAgent` | `production_script.json` + `03b_director_cues_and_callsheet.json` -> **Gate 3** |
| **Saturday** | **90-Min 1+3 Batch Shoot** | Dr. Yahya + Narrow Teleprompter (`35%`) + `media/raw_footage/` | Raw 4K `.mp4` (16:9 + 3 Reels) + external `.m4a/.wav` |
| **Sunday** | `STATE_4` & `STATE_5` | `PostProductionAgent` + `StudioAssetEngine` + `DesignerAgent` + `CMOAgent` -> `PublishingAgent` + `MonetizationAgent` | `04_launch_kit.json`, Filmora XML -> **Gate 4** -> Omnichannel Launch |

---

## 3. Automated Retake Pruning, Artistic Post-Production & 3-Stem Audio Mastering (`-14.0 LUFS`)

1. **Automated Retake Deduplication Engine (`detect_and_prune_retakes`):**
   - Scans consecutive Whisper/script segments for explicit Arabic retake markers (`"إعادة"`, `"تاني"`, `[RETAKE]`, or double-clap audio spikes) OR consecutive segments with `>= 0.65` normalized Arabic token overlap.
   - Automatically marks aborted earlier attempts as `pruned_retake=True` and keeps **only the final clean take** in the assembled Filmora XML timeline.
2. **Sequential Director-Driven Editing:**
   - `VirtualDirectorAgent.generate_shoot_and_edit_cues(approved_script)` scores every script block *after* `GuardianAgent` approval, producing `DirectorCueSheet` (`03b_director_cues_and_callsheet.json`) with bespoke `punch_in_blocks` (`"1.0x"` vs. `"1.15x"`), `vocal_delivery_cue_ar`, `v3_overlay_trigger`, `teleprompter_rig_spec`, and `batch_shoot_bundle`.
   - `StudioAssetEngine._resolve_director_cues()` and `PostProductionAgent.apply_director_cues()` consume those dynamic cues—zero hardcoded block numbers.
3. **Breath-Aware Silence Compression:**
   - Normal speech pauses are tightened to `0.25s` for crisp forward momentum, while dramatic reveals preserve `0.5s–0.7s` breath pauses (`detect_and_trim_silence(..., dramatic_reveal=True)`).
4. **3-Stem Broadcast Audio Mastering & Sidechain Spec (`-14.0 LUFS` / `-1.0 dBTP`):**
   - **`A1` Broadcast Voice Chain:** `85Hz` High-Pass Filter -> `250Hz` mud cut -> `6kHz` Arabic Fricative De-Esser (`س، ص، ش`) -> `3:1` Compressor -> **`-14.0 LUFS`** Integrated Loudness (`-1.0 dBTP` True Peak).
   - **`A2` Dynamic Sidechain Ducking:** Minimalist tension stem at **`-24 LUFS`** under active speech, automatically swelling **`+6dB`** during `0.5s–0.7s` dramatic reveal pauses.
   - **`A3` Tactile Archival SFX:** Crisp foley hits (crimson rubber stamps, yellow highlighter sweeps, paper turns, ticker clicks) capped at `-3.0 dBTP`.

---

## 4. Pre-Flight XML Asset Verification & Saturday-to-Sunday SOP

| Phase | Owner | Verification Check | Artifact / Output |
| :--- | :--- | :--- | :--- |
| **Pre-Shoot** | `VirtualDirectorAgent` | Confirm `03b_director_cues_and_callsheet.json` + `teleprompter_rig_spec` locked after Gate 3 | `DirectorCueSheet` |
| **On-Set Audio** | Host / Studio Rig | Dual-channel JOUNIVO `-6dB` safety + `0dB` external `.wav`/`.m4a` | Synced scratch + master audio |
| **Ingest** | `studio/orchestrator/watcher.py` | Drop `.mp4` into `media/raw_footage/` -> `trigger_state_4_on_footage()` | Triggers `STATE_4` |
| **Retake & V3 Check** | `StudioAssetEngine` | `detect_and_prune_retakes()` + `verify_and_materialize_v3_assets()` (`V1`, `V2`, `V3`, `A1–A3`) | Zero "Media Offline" errors (`v3_preflight_manifest.json`) |
| **Assembly** | `StudioAssetEngine` | `_resolve_director_cues()` loads `punch_in_blocks` dynamically | `hawadeet_business_timeline.xml` |
| **Finishing** | `PostProductionAgent` | `grade_frame_unified()` + `apply_3band_psf_deconvolution()` + `-14.0 LUFS` 3-stem mix | 4K Master Render + `media/buffer_vault/` |

---

## 5. Production SLA & Quality Benchmarks

- **Saturday Filming Window:** Maximum **90 minutes** on set for the **1+3 Batch Shoot** (1 Main 16:9 Episode + 3 Thematic 9:16 Reels).
- **Audio Clarity Gate:** `-14.0 LUFS` integrated broadcast loudness (`-1.0 dBTP` true peak), zero clipping, `< -32 dB` room noise floor, `A2` tension stem at `-24 LUFS` with `+6dB` reveal swells.
- **Buffer Continuity Gate:** Minimum `2` evergreen episodes staged in `media/buffer_vault/` at all times.
- **Zero-Offline Guarantee:** `verify_and_materialize_v3_assets()` must report `media_offline_risk: false` before any Filmora XML leaves `StudioAssetEngine`.
- **Retake Hygiene:** Zero `"إعادة"` / `"تاني"` / double-clap aborted takes in `clean_segments` prior to `extract_shorts_timestamps()`.
- **Turnaround SLA:** Raw drop on Saturday -> `04_launch_kit.json`, zero-offline Filmora XML, and V2 thumbnails ready for Gate 4 sign-off within 12 hours.

---

## 6. Post-Production & Filmora Track Mapping Reference (`V1–V3` + `A1–A3`)

| Track | Layer Name | Source / Processor | Key Parameters |
| :--- | :--- | :--- | :--- |
| **`V1`** | 4K Room Plate | `media/backgrounds/executive_boardroom_4k.jpg` | Ambient light-wrap reference |
| **`V2`** | Host Master | `PostProductionAgent` (`el_daheeh_pipeline.py`) | Multi-band despill (`+30%` R, `+10%` B) + 3-Band PSF + Rec.709 Teal-Orange + `1.15x` `punch_in_blocks` |
| **`V3`** | Motion Overlays | `tools/creative_studio/motion_engine.py` + `verify_and_materialize_v3_assets()` | Apple ProRes 4444 RGBA (`v3_overlay_trigger` tear-sheets, stock charts, fallback 2.5D cards) |
| **`A1`** | Host Voice Master | JOUNIVO Dual-Channel `.wav`/`.m4a` | `85Hz` HPF -> `250Hz` cut -> `6kHz` De-Esser (`س، ص، ش`) -> `3:1` Comp -> `-14.0 LUFS` (`-1.0 dBTP`) |
| **`A2`** | Tension Stems | Minimalist Documentary Score | `-24 LUFS` under speech; sidechain `+6dB` swell on `0.5s–0.7s` reveal pauses |
| **`A3`** | Tactile SFX | Archival Foley Bed | Rubber stamp, highlighter sweep, paper turn (`-3.0 dBTP` ceiling) |

---

## 7. Code & Artifact Bindings

- **Director:** `agents/virtual_director.py` -> `VirtualDirectorAgent.generate_shoot_and_edit_cues()`, `calculate_teleprompter_rig_spec()`, `build_saturday_batch_shoot_bundle()`
- **Asset Bridge:** `agents/asset_engine.py` -> `StudioAssetEngine.process_raw_footage()`, `detect_and_prune_retakes()`, `verify_and_materialize_v3_assets()`
- **Post Engine:** `agents/post_production.py` -> `PostProductionAgent.detect_and_prune_retakes()`, `get_audio_mastering_spec()`, `apply_director_cues()`
- **Watcher:** `studio/orchestrator/watcher.py` -> `create_raw_footage_watcher()`
- **Cue Artifact:** `.specify/03b_director_cues_and_callsheet.json` (`DirectorCueSheet`)
