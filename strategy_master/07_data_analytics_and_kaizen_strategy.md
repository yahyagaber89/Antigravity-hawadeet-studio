# 07. Data Analytics & Kaizen Strategy — Hawadeet Business (حواديت بيزنس)

**Co-Authored By:** `CDOAgent` (`agents/cdo.py`) + `CSOAgent` (`agents/cso.py`)  
**Architecture Baseline:** Hawadeet OS v5 (`specs/hawadeet_v5_architecture.md`)

---

## 1. The 3 Core Diagnostic Metrics & 3 Micro-Zone Retention Checkpoints (`CDOAgent`)

`CDOAgent` operates with **Radical Empirical Objectivity**—diagnosing mathematical reality without excuses and optimizing the YouTube satisfaction equation: `Impressions × CTR × (APV × Session Multiplier)`.

| Checkpoint / Metric | Target Benchmark | Current Baseline | Diagnostic Action When Below Gate |
| :--- | :---: | :---: | :--- |
| **`first_30s_hook_hold_pct`** | `>= 70.0%` | `82.2%` | Tighten `packaging_promise` payoff in Block 1; cut preamble |
| **`sponsor_bridge_hold_delta_pct`** (Act 2->3) | `< 3.0%` drop | `0.0%` | Enforce 3-Beat Anti-Skip Sponsor Bridge (`15s` mirror + `25s` pivot + `10s` CTA) |
| **`act5_verdict_survival_pct`** (Act 4->5) | `>= 80.0%` | `89.32%` | Sharpen MBA Verdict & Tear-Sheet callout in Act 5 |
| **Average Percentage Viewed (APV)** | `>= 50.0%` | `58.2%` | Inspect Act-by-Act slope in `correlate_retention_to_script_blocks` |
| **Contextual CTR** | `7.5% – 9.5%` | `8.4%` | Run `diagnose_launch_triage()` before any packaging swap |

---

## 2. First-24-Hour Launch Triage: The 3-Scenario Contextual CTR Diagnostic Matrix

`CDOAgent.diagnose_launch_triage(ctr_pct, first_30s_hold_pct, apv_pct, impression_velocity_ratio)` governs every Sunday launch:

| Scenario | Trigger Conditions | Automated Decision (`action`) | Operational Rule |
| :--- | :--- | :--- | :--- |
| **A — `PACKAGING_BOTTLENECK`** | `velocity < 1.3` & `CTR < 5.5%` & `30s_hold >= 70.0%` | `EXECUTE_HOUR_3_TITLE_THUMBNAIL_SWAP` | Content holds strong; swap to highest-contrast backup Title + Thumbnail |
| **B — `HEALTHY_VIRAL_EXPANSION`** | `velocity >= 1.8` & `CTR >= 4.8%` & `APV >= 48.0%` | `HOLD_STEADY_COLD_BROWSE_EXPANSION` | **Never swap packaging** during a wide cold-browse algorithmic surge |
| **C — `HOOK_PACKAGING_MISMATCH`** | `CTR >= 7.5%` & `30s_hold < 55.0%` | `EMIT_BLOCK_1_HOOK_KAIZEN_ALERT` | High click-in, weak Block-1 payoff; log Kaizen alert for `ScriptwriterAgent` |

---

## 3. Creative Attribution Telemetry, Full-Funnel Authority Ratios & 2-Tier Kaizen Confidence Law

### A. Creative Attribution & Full-Funnel Authority Ratios
- **Creative Attribution Dimensions:** Every episode logs winning **Portfolio Tier** (`HUB | HERO | EVERGREEN_HELP`), **Writers' Room Lens**, **Compositional Thumbnail Archetype** (*Forensic Split*, *Titan Duel*, *Macro Anomaly*), and **Title Archetype**.
- **3 Full-Funnel Authority Ratios:**
  1. **Returning vs. New Viewer Mix:** Target `30–40%` Returning Executive Core vs. `60–70%` New Discovery.
  2. **3+2 Short-to-Long Assist Rate:** Track % of `9:16` Reel viewers converting into Main `16:9` Episode sessions.
  3. **Executive Tear-Sheet Capture Rate:** Track % of viewers downloading `04b_executive_tear_sheet.md` / Lead Magnet.

### B. The 2-Tier Kaizen Confidence Law (`evaluate_kaizen_confidence`)
- **`N = 1` (`ADVISORY_OBSERVATION`):** Single-episode dips are logged as advisory observations only—never overreact or mutate core prompts after one outlier.
- **`N >= 3` (`MANDATORY_STRUCTURAL_DIRECTIVE`):** A pattern confirmed across `>= 3` rolling episodes triggers a mandatory structural directive handed off from `CDOAgent` to `CSOAgent`.

```json
{
  "confidence_tier": "ADVISORY_OBSERVATION",
  "sample_size_episodes": 1,
  "creative_attribution": {
    "portfolio_tier": "HUB | HERO | EVERGREEN_HELP",
    "writers_room_lens": "Boardroom Autopsy | Asymmetric War | Behavioral Finance",
    "thumbnail_archetype": "Forensic Split | Titan Duel | Macro Anomaly",
    "title_archetype": "Paradox Question | Quantitative Shock | Strategic Mystery"
  },
  "full_funnel_authority_ratios": {
    "returning_vs_new_target": "30-40% Returning / 60-70% New",
    "short_to_long_assist_target": ">= 12%",
    "tear_sheet_capture_target": ">= 4%"
  }
}
```

---

## 4. The Closed-Loop Kaizen Engine (`STATE_0_TELEMETRY`)

Implemented via `skills.correlate_retention_to_script_blocks(retention_curve, script_blocks)` -> `CDOAgent.generate_kaizen_directives_manifest()`:

```
YouTube Retention Curve + Script Blocks
   └──> skills.correlate_retention_to_script_blocks()
           ├── Computes 3 Micro-Zone Checkpoints + worst_dropoff_block & best_spike_block
           └──> CDOAgent.write_kaizen_directives_manifest() -> .specify/kaizen_directives.json (KaizenDirectivesManifest)
                   └──> CSOAgent.write_strategic_roadmap(kaizen_directives=...) [N=1 Advisory vs N>=3 Mandatory]
                           └──> ScriptwriterAgent (STATE_3) + VirtualDirectorAgent (STATE_3)
```

---

## 5. Retention Drop-Off Diagnosis & Action Matrix

| Retention Symptom | Diagnostic Root Cause (`CDOAgent`) | Automated Kaizen Fix (`STATE_0` -> `STATE_3`) |
| :--- | :--- | :--- |
| **`first_30s_hook_hold_pct < 70%`** | Disconnect between thumbnail hook and Block-1 payoff | Enforce `packaging_promise` payoff in Block 1 (`ScriptwriterAgent`) |
| **`sponsor_bridge_hold_delta_pct >= 3%`** | Abrupt pitch break between Act 2 and Act 3 | Enforce 3-Beat Anti-Skip Sponsor Bridge (`MonetizationAgent`) |
| **`act5_verdict_survival_pct < 80%`** | Weak Act 4 -> Act 5 MBA Verdict handoff | Sharpen Boardroom Takeaway & Tear-Sheet bridge (`ScriptwriterAgent`) |
| **Act 2–3 Slope > -5 pts/block** | Monotonous exposition wall without visual reset | Trigger `v3_overlay_trigger` 2.5D tear-sheet + `1.15x` punch-in (`VirtualDirectorAgent`) |

---

## 6. Weekly `STATE_0_TELEMETRY` Execution Checklist & A/B Governance

1. Run `CDOAgent.write_analytics_payload()` & `CDOAgent.write_kaizen_directives_manifest()` (with `evaluate_kaizen_confidence`).
2. Run `CSOAgent.write_strategic_roadmap(kaizen_directives=...)` to lock weekly archetype & pacing priorities.
3. Run `EngagementAgent.write_community_pulse()` to capture audience debate seeds in `.specify/community_pulse.json`.
4. Feed `.specify/kaizen_directives.json` directly into `IdeationAgent` (`STATE_1`) and `ScriptwriterAgent` (`STATE_3`).

| Experiment Type | Controlled Variable | Minimum Sample Window | Success Threshold |
| :--- | :--- | :---: | :--- |
| **Thumbnail Packaging** | 3 `creative_agency` Archetypes (*Forensic Split*, *Titan Duel*, *Macro Anomaly*) | First 7 days (`Test & Compare`) | `CTR >= 7.5%` & highest `CTR × APV` |
| **Title Complementarity** | Hour-3 Arabic Title swap (Scenario A only) | 3 hours post-launch | Lift CTR `+1.5%` with `overlap_ratio <= 0.40` |
| **Narrative Pacing** | `1.15x` punch-ins & `0.6s` reveal pauses (`DirectorCueSheet`) | Per episode retention curve | `< 5%` drop per block |
| **Thematic Reels Bridge** | 3 Weekday 9:16 Reels (`design_thematic_weekly_reels_plan`) | 7 days post-Sunday | Measurable `3+2` Short-to-Long Assist lift |

---

## 7. Code & Artifact Bindings

- **Analytics Engine:** `agents/cdo.py` -> `CDOAgent.diagnose_launch_triage()`, `evaluate_kaizen_confidence()`, `generate_kaizen_directives_manifest()`
- **Correlation Tool:** `tools/skills.py` -> `correlate_retention_to_script_blocks()` (3 Micro-Zone Checkpoints)
- **Strategy Consumer:** `agents/cso.py` -> `CSOAgent.evaluate_kaizen_confidence()`, `write_strategic_roadmap(kaizen_directives=...)`
- **Artifacts:** `.specify/kaizen_directives.json` (`KaizenDirectivesManifest`), `.specify/analytics_payload.json`, `.specify/executive_dashboard.md`
