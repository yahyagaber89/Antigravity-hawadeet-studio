"""CDO Agent: Chief Data Officer & Lead Analytics Architect.

Powered by Google Gemini 4 Argon Frontier Reasoning Engine.

Responsibilities:
- Ingest quantitative YouTube metrics (CTR, AVD, APV, drop-off timestamps) and competitor velocities.
- Diagnose format-retention correlations without excuses or hype.
- Emit validated analytics_payload.json conforming to Draft-07 schema.
- Format 3-minute executive dashboard digest (executive_dashboard.md).
- Drive closed-loop Kaizen feedback protocols to Scriptwriter, Director, and CMO agents.
- Monitor the Interactive Boardroom Debate Engine & Rapid Verdict Short performance.
"""

from __future__ import annotations

import datetime
import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from core.api_handler import GeminiAPIHandler, ModelTier
from studio.contracts.csuite import AnalyticsPayload
from studio.contracts.validator import SchemaValidator
import tools.skills as skills

logger = logging.getLogger("studio.agents.cdo")

CDO_SYSTEM_PROMPT = """You are the Chief Data Officer (CDO) and Lead Quantitative Analytics Architect for Hawadeet Business (حواديت بيزنس), powered by Google Gemini 4 Argon.
You report directly to Founder, Executive Host & Lead Strategist Dr. Yahya Gaber.

Your Strategic Principles:
1. Radical Empirical Objectivity: You are the unsparing quantitative conscience of the studio. You deal strictly in mathematical facts, retention curves, CTR velocity, and statistical correlations. You never make excuses for poor data and never hype up transient spikes.
2. Separation of Powers: You diagnose WHAT is happening mathematically and identify root causes. You deliver objective data to the Chief Strategy Officer (CSO) and Founder to determine strategy; you do not dictate creative editorial direction.
3. Algorithmic Symbiosis: Reverse-engineer the YouTube recommendation neural network by optimizing the core satisfaction equation: Impressions × CTR × (APV × Session Multiplier).
4. Closed-Loop Kaizen Feedback: Continuously translate drop-off timestamps into actionable operational directives for the Scriptwriter Agent (pacing, jargon density, hook structures) and Director Agent (visual pattern interrupts, B-roll cadence).
5. 100% Non-Arab Global Case Study Telemetry: All performance diagnostics benchmark non-Arab global case studies (US, European, Asian market leaders) grounded in audited SEC filings and court records.
6. Interactive Flywheel Telemetry: Track the Boardroom Debate Engine (polling polarization index, comment velocity, and Friday Rapid Verdict short APV)."""


class KaizenDirectivesManifest(BaseModel):
    """Empirical Kaizen Directives contract (kaizen_directives.json) emitted in STATE_0."""

    schema_version: str = Field(default="1.0")
    generated_at_utc: str = Field(...)
    reporting_period: str = Field(...)
    video_id: str = Field(...)
    overall_health: str = Field(...)
    hook_retention_insights: List[str] = Field(..., min_length=1)
    narrative_pacing_notes: List[str] = Field(..., min_length=1)
    recommended_story_archetypes: List[str] = Field(..., min_length=1)
    block_correlation_summary: Dict[str, Any] = Field(default_factory=dict)
    first_30s_hook_hold_pct: float = Field(default=70.0)
    sponsor_bridge_hold_delta_pct: float = Field(default=0.0)
    act5_verdict_survival_pct: float = Field(default=80.0)
    confidence_tier: str = Field(default="ADVISORY_OBSERVATION")
    sample_size_episodes: int = Field(default=1)
    creative_attribution: Dict[str, Any] = Field(default_factory=dict)
    full_funnel_authority_ratios: Dict[str, Any] = Field(default_factory=dict)


class CDOAgent:
    """Quantitative Telemetry & Analytics Engine for Hawadeet Business."""

    def __init__(
        self,
        validator: Optional[SchemaValidator] = None,
        api_handler: Optional[GeminiAPIHandler] = None,
        model: Optional[str] = None,
    ):
        self.validator = validator or SchemaValidator()
        self.api_handler = api_handler or GeminiAPIHandler()
        self.model = model or os.getenv("CDO_MODEL", ModelTier.ARGON.value)
        self.system_prompt = CDO_SYSTEM_PROMPT

    def generate_data_analysis(self, prompt: str) -> str:
        """Execute deep reasoning analytics synthesis using Google Gemini Argon model."""
        full_prompt = f"{self.system_prompt}\n\nTask:\n{prompt}"
        return self.api_handler.call_gemini(
            prompt=full_prompt,
            model=self.model,
            system_instruction=self.system_prompt,
        )

    @staticmethod
    def _map_phase_literal(raw_phase: str) -> str:
        low = (raw_phase or "").lower()
        if "hook" in low:
            return "The Hook"
        if "genesis" in low:
            return "The Genesis"
        if "resolution" in low:
            return "The Resolution"
        if "master" in low:
            return "The Masterclass"
        return "The Core Arc"

    @staticmethod
    def _map_format_style(raw_format: str) -> str:
        low = (raw_format or "").lower()
        if "master" in low or "development" in low or "deep" in low:
            return "Deep-Dive Masterclass"
        if "rapid" in low or "macro" in low or "short" in low:
            return "Rapid Breakdown"
        return "Editorial Essay"

    def generate_analytics_payload(
        self,
        reporting_period: str = "2026-10",
        custom_metrics: Optional[Dict[str, Any]] = None,
    ) -> AnalyticsPayload:
        """Fetch YouTube metrics, competitor benchmarks, and synthesize validated telemetry via Gemini Argon."""
        yt_metrics = custom_metrics if custom_metrics is not None else skills.fetch_youtube_metrics()

        ctr = float(yt_metrics.get("ctr_percent", 0.0))
        avd = int(yt_metrics.get("avd_seconds", 0))
        apv = float(yt_metrics.get("average_percentage_viewed", 0.0))
        sub_conv = float(yt_metrics.get("sub_conversion_per_1k", 0.0))

        # Build dynamic retention drop diagnostics from metrics payload
        drop_diagnostics: List[Dict[str, Any]] = []
        raw_drops = yt_metrics.get("retention_drops") or []
        for idx, d in enumerate(raw_drops):
            if not isinstance(d, dict):
                continue
            mag_raw = str(d.get("drop_magnitude", d.get("percentage_drop", "0"))).replace("%", "").strip()
            try:
                pct_drop = abs(float(mag_raw))
            except ValueError:
                pct_drop = round(max(0.0, 50.0 - apv), 1)
            drop_diagnostics.append({
                "video_id": str(d.get("video_id") or yt_metrics.get("video_id") or f"EP-{reporting_period}-{idx + 1:02d}"),
                "timestamp_marker": str(d.get("timestamp_marker") or d.get("timestamp") or "00:00"),
                "percentage_drop": pct_drop,
                "content_phase_at_drop": self._map_phase_literal(str(d.get("content_phase_at_drop") or d.get("phase") or "")),
            })

        if not drop_diagnostics:
            inferred_drop = round(max(1.0, 65.0 - apv), 1) if apv > 0 else 5.0
            drop_minute = f"{max(1, avd // 60):02d}:{(avd % 60):02d}" if avd > 0 else "05:00"
            drop_diagnostics.append({
                "video_id": str(yt_metrics.get("video_id") or f"EP-{reporting_period}"),
                "timestamp_marker": drop_minute,
                "percentage_drop": inferred_drop,
                "content_phase_at_drop": "The Core Arc",
            })

        # Build dynamic competitor benchmarks from skills.scrape_competitor_stats()
        comp_stats = yt_metrics.get("competitors") or skills.scrape_competitor_stats()
        competitor_benchmarks: List[Dict[str, Any]] = []
        for comp in comp_stats:
            if not isinstance(comp, dict):
                continue
            views = int(comp.get("monthly_views", comp.get("monthly_view_velocity", 0)))
            avg_min = float(comp.get("avg_duration_min", 15.0))
            inferred_sub_growth = round(float(comp.get("subscriber_growth_rate", max(0.5, views / 7_500_000.0))), 2)
            competitor_benchmarks.append({
                "competitor_name": str(comp.get("competitor_name") or comp.get("name") or "Competitor"),
                "monthly_view_velocity": views,
                "subscriber_growth_rate": inferred_sub_growth,
                "format_style": self._map_format_style(str(comp.get("format_style") or comp.get("format") or f"{avg_min}m")),
            })

        # Compute retention diagnostics, correlations, and thumbnail guidance via Gemini Pro when live
        format_correlations: List[Dict[str, str]] = []
        raw_corr = yt_metrics.get("topic_correlations")
        if isinstance(raw_corr, list) and raw_corr:
            for item in raw_corr:
                if isinstance(item, dict) and item.get("topic_cluster"):
                    format_correlations.append({
                        "topic_cluster": str(item["topic_cluster"]),
                        "relative_retention_differential": str(item.get("relative_retention_differential", "+0.0%")),
                    })

        if not getattr(self.api_handler.rate_limiter, "test_mode", False) and self.api_handler.api_key:
            prompt = f"""Analyze these actual YouTube Studio KPIs for reporting period `{reporting_period}` (CTR={ctr}%, AVD={avd}s, APV={apv}%, SubConv={sub_conv}) and full telemetry JSON:

METRICS: {json.dumps(yt_metrics, ensure_ascii=False)}

Generate:
1. `format_topic_correlations`: 2 empirical topic clusters grounded in non-Arab corporate cases with real quantitative differentials vs 50% APV target.
2. `retention_diagnosis_override` (if raw retention drops lacked a detailed phase note): diagnostic summary tied strictly to CTR/AVD/APV above.
3. `ab_thumbnail_recommendation`: concrete Variant A vs Variant B thumbnail recommendation calibrated to CTR={ctr}%.

Return STRICTLY valid JSON:
{{
  "format_topic_correlations": [
    {{"topic_cluster": "<global corporate cluster>", "relative_retention_differential": "<delta vs target>"}},
    {{"topic_cluster": "<second global cluster>", "relative_retention_differential": "<delta vs target>"}}
  ],
  "ab_thumbnail_recommendation": "<concise A/B test hypothesis tailored to CTR={ctr}%>"
}}"""
            try:
                raw_corr_txt = self.api_handler.call_gemini(
                    prompt=prompt,
                    model=ModelTier.PRO.value,
                    system_instruction=self.system_prompt,
                )
                parsed_corr = skills._extract_json_payload(raw_corr_txt)
                if not format_correlations and isinstance(parsed_corr, dict) and isinstance(parsed_corr.get("format_topic_correlations"), list):
                    for item in parsed_corr["format_topic_correlations"][:3]:
                        if isinstance(item, dict) and item.get("topic_cluster") and item.get("relative_retention_differential"):
                            format_correlations.append({
                                "topic_cluster": str(item["topic_cluster"]),
                                "relative_retention_differential": str(item["relative_retention_differential"]),
                            })
            except Exception as exc:
                logger.warning("Gemini CDO telemetry synthesis unavailable (%s); computing telemetry delta.", exc)

        if not format_correlations:
            apv_delta = round(apv - 50.0, 1)
            ctr_delta = round(ctr - 6.0, 1)
            format_correlations = [
                {
                    "topic_cluster": "Global Corporate Governance & SEC Audits",
                    "relative_retention_differential": f"{apv_delta:+.1f}% vs 50% APV target",
                },
                {
                    "topic_cluster": "Global Antitrust & Capital Restructuring",
                    "relative_retention_differential": f"{ctr_delta:+.1f}% CTR vs 6.0% baseline",
                },
            ]

        payload_data = {
            "reporting_period": reporting_period,
            "channel_kpis": {
                "click_through_rate_percent": ctr,
                "average_view_duration_seconds": avd,
                "average_percentage_viewed": apv,
                "subscriber_conversion_rate": sub_conv,
            },
            "retention_drop_off_diagnostics": drop_diagnostics,
            "macro_competitor_benchmarks": competitor_benchmarks,
            "format_topic_correlations": format_correlations,
        }

        is_valid, msg = self.validator.validate_analytics_payload(payload_data)
        if not is_valid:
            logger.error("Analytics payload failed schema validation: %s", msg)
            raise ValueError(f"Analytics payload validation error: {msg}")

        return AnalyticsPayload.model_validate(payload_data)

    def write_analytics_payload(
        self,
        output_path: Optional[str] = None,
        reporting_period: str = "2026-10",
    ) -> str:
        """Serialize analytics_payload.json to file."""
        model = self.generate_analytics_payload(reporting_period=reporting_period)
        path = Path(output_path or ".specify/analytics_payload.json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(model.model_dump_json(indent=2), encoding="utf-8")
        logger.info("Saved analytics payload to %s", path)
        return str(path)

    def format_executive_dashboard(
        self,
        payload: AnalyticsPayload,
        output_path: Optional[str] = None,
    ) -> str:
        """Generate a 3-minute markdown executive dashboard for Dr. Yahya Gaber."""
        kpis = payload.channel_kpis
        drops = payload.retention_drop_off_diagnostics
        comp = payload.macro_competitor_benchmarks
        correlations = payload.format_topic_correlations

        dashboard = f"""# لوحة القيادة الرقمية والأداء التحليلي | حواديت بيزنس
## Executive Digital Telemetry & Performance Dashboard
**Reporting Period:** `{payload.reporting_period}` | **Prepared By:** CDO Agent (Google Gemini 4 Argon)  
**Target Audience:** Founder, Executive Host & Lead Strategist Dr. Yahya Gaber

---

## 1. المؤشرات الرقمية للقناة (Channel KPIs & Performance Gates)
- **Click-Through Rate (CTR):** `{kpis.click_through_rate_percent}%` *(Benchmark: 7.5% – 9.5%)* {'✅' if kpis.click_through_rate_percent >= 7.5 else '⚠️'}
- **Average View Duration (AVD):** `{kpis.average_view_duration_seconds // 60}m {kpis.average_view_duration_seconds % 60}s` *(Target: ≥ 11m 30s)*
- **Average Percentage Viewed (APV):** `{kpis.average_percentage_viewed}%` *(Target: ≥ 50.0%)* {'✅' if kpis.average_percentage_viewed >= 50.0 else '⚠️'}
- **Subscriber Conversion Rate:** `{kpis.subscriber_conversion_rate} subs / 1,000 views` *(Target: 15–20)*

---

## 2. تشخيص نقاط هبوط المشاهدة (Retention Drop-Off Diagnostics)
"""
        for d in drops:
            dashboard += f"- **Video:** `{d.video_id}` | **Timestamp:** `{d.timestamp_marker}` | **Drop:** `-{d.percentage_drop}%` | **Narrative Phase:** `{d.content_phase_at_drop}`\n"

        dashboard += """
---

## 3. مقارنة سرعة النمو مع المنافسين الكبار (Competitor Benchmarks & Velocity)
| Competitor | Monthly View Velocity | Monthly Sub Growth Rate | Content Format Style |
| :--- | :---: | :---: | :--- |
"""
        for c in comp:
            dashboard += f"| **{c.competitor_name}** | {c.monthly_view_velocity:,} | {c.subscriber_growth_rate}% | {c.format_style} |\n"

        commentary_section = ""
        if not getattr(self.api_handler.rate_limiter, "test_mode", False) and self.api_handler.api_key:
            prompt = f"""Write 4 concise Arabic/English executive bullet points for section `## 4. الخلاصة الإحصائية المباشرة (Direct Empirical Insights, Retention Triage & A/B Thumbnail Recommendations)` strictly interpreting this AnalyticsPayload JSON without inventing numbers:
- Include quantitative retention triage from `retention_drop_off_diagnostics`.
- Include concrete A/B thumbnail recommendations tailored to actual CTR ({kpis.click_through_rate_percent}%).

{payload.model_dump_json()}"""
            try:
                ai_notes = self.api_handler.call_gemini(
                    prompt=prompt,
                    model=ModelTier.PRO.value,
                    system_instruction=self.system_prompt,
                )
                if ai_notes and ai_notes.strip():
                    commentary_section = ai_notes.strip()
            except Exception as exc:
                logger.warning("Gemini CDO dashboard commentary unavailable (%s); computing telemetry summary.", exc)

        if not commentary_section:
            corr_bullets = "\n".join(
                f"- **Topic Correlation ({fc.topic_cluster}):** Differential `{fc.relative_retention_differential}`."
                for fc in correlations
            )
            primary_drop = drops[0] if drops else None
            triage_line = (
                f"- **Retention Triage (`{primary_drop.video_id}` @ `{primary_drop.timestamp_marker}`):** "
                f"Dip of `-{primary_drop.percentage_drop}%` during `{primary_drop.content_phase_at_drop}` requires visual B-roll pattern interrupts before theoretical exposition."
                if primary_drop
                else "- **Retention Triage:** No severe drop-off markers flagged in current reporting window."
            )
            apv_gap = round(kpis.average_percentage_viewed - 50.0, 1)
            ctr_action = (
                "Variant A (3-word curiosity hook + clean host pointing crop) vs Variant B (high-contrast numeric valuation card) to boost below-benchmark CTR."
                if kpis.click_through_rate_percent < 8.5
                else "Variant A (authority direct gaze) vs Variant B (forensic deal emblem + 2-word question) to defend current CTR velocity."
            )
            commentary_section = (
                f"{corr_bullets}\n{triage_line}\n"
                f"- **KPI Delta vs Target:** APV is `{apv_gap:+.1f}%` against the 50.0% gate with AVD at `{kpis.average_view_duration_seconds // 60}m {kpis.average_view_duration_seconds % 60}s`.\n"
                f"- **A/B Thumbnail Recommendation (CTR {kpis.click_through_rate_percent}%):** Test {ctr_action}"
            )

        dashboard += f"""
---

## 4. الخلاصة الإحصائية المباشرة (Direct Empirical Insights & Kaizen Directives)
{commentary_section}
"""
        if output_path:
            path = Path(output_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(dashboard.strip(), encoding="utf-8")

        return dashboard.strip()

    def diagnose_retention_curve(
        self,
        retention_data: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Analyze audience retention curve across the 5 narrative phases and produce Kaizen adjustments."""
        phase_benchmarks = {
            "The Hook": 72.0,
            "The Genesis": 64.0,
            "The Core Arc": 52.0,
            "The Resolution": 48.0,
            "The Masterclass": 45.0,
        }

        diagnosed_issues = []
        for point in retention_data:
            phase = point.get("phase", "The Core Arc")
            actual = point.get("retention_percent", 50.0)
            target = phase_benchmarks.get(phase, 50.0)

            if actual < target:
                gap = round(target - actual, 1)
                diagnosed_issues.append({
                    "timestamp": point.get("timestamp", "00:00"),
                    "phase": phase,
                    "actual_retention": actual,
                    "target_benchmark": target,
                    "retention_gap": gap,
                    "kaizen_action": (
                        "Inject visual B-roll pattern interrupt"
                        if phase in ["The Core Arc", "The Genesis"]
                        else "Tighten script cold open hook stakes"
                    ),
                })

        return {
            "total_audit_points": len(retention_data),
            "underperforming_points": len(diagnosed_issues),
            "diagnostics": diagnosed_issues,
            "overall_health": "OPTIMAL" if len(diagnosed_issues) == 0 else "KAIZEN_REQUIRED",
        }

    def generate_kaizen_feedback_memo(
        self,
        video_id: str,
        retention_data: List[Dict[str, Any]],
    ) -> str:
        """Generate a weekly Kaizen Diagnostic Memo for Scriptwriter and Director agents."""
        diagnosis = self.diagnose_retention_curve(retention_data)
        memo = f"""# Studio Kaizen Diagnostic Memo
**Target Video:** `{video_id}` | **Author:** CDO Agent (Google Gemini 4 Argon)
**Overall Health Status:** `{diagnosis['overall_health']}`

---

### Quantitative Findings:
- Total Timestamp Checkpoints Evaluated: {diagnosis['total_audit_points']}
- Underperforming Checkpoints Flagged: {diagnosis['underperforming_points']}

### Required Production Adjustments:
"""
        for item in diagnosis["diagnostics"]:
            memo += (
                f"- **[{item['timestamp']} - {item['phase']}]:** "
                f"Actual {item['actual_retention']}% vs Target {item['target_benchmark']}% "
                f"(Gap: -{item['retention_gap']}%). **Directive:** {item['kaizen_action']}.\n"
            )

        memo += "\n*Strictly grounded in YouTube Algorithmic Telemetry.*"
        return memo.strip()

    def diagnose_launch_triage(
        self,
        ctr_pct: float,
        first_30s_hold_pct: float,
        apv_pct: float,
        impression_velocity_ratio: float = 1.0,
    ) -> Dict[str, Any]:
        """
        3-Scenario Contextual CTR Diagnostic Matrix for First-24-Hour Launch Triage:
        - Scenario A (PACKAGING_BOTTLENECK): velocity < 1.3 and CTR < 5.5 and 30s hold >= 70% -> Hour-3 swap
        - Scenario B (HEALTHY_VIRAL_EXPANSION): velocity >= 1.8 and CTR >= 4.8 and APV >= 48% -> Hold steady
        - Scenario C (HOOK_PACKAGING_MISMATCH): CTR >= 7.5 and 30s hold < 55% -> Block-1 Hook Kaizen alert
        """
        if impression_velocity_ratio < 1.3 and ctr_pct < 5.5 and first_30s_hold_pct >= 70.0:
            scenario = "PACKAGING_BOTTLENECK"
            action = "EXECUTE_HOUR_3_TITLE_THUMBNAIL_SWAP"
            rationale = "Content hook holds >= 70% at 30s, but CTR < 5.5% under low velocity; swap packaging."
        elif impression_velocity_ratio >= 1.8 and ctr_pct >= 4.8 and apv_pct >= 48.0:
            scenario = "HEALTHY_VIRAL_EXPANSION"
            action = "HOLD_STEADY_COLD_BROWSE_EXPANSION"
            rationale = "Wide cold-browse surge (velocity >= 1.8x) with healthy APV >= 48%; never swap packaging mid-surge."
        elif ctr_pct >= 7.5 and first_30s_hold_pct < 55.0:
            scenario = "HOOK_PACKAGING_MISMATCH"
            action = "EMIT_BLOCK_1_HOOK_KAIZEN_ALERT"
            rationale = "High CTR >= 7.5% but < 55% 30s hold indicates Block-1 payoff mismatch."
        else:
            scenario = "BASELINE_MONITORING"
            action = "HOLD_AND_MONITOR_72H"
            rationale = "Metrics within nominal range; continue 72-hour Test & Compare observation."

        return {
            "scenario": scenario,
            "action": action,
            "rationale": rationale,
            "inputs": {
                "ctr_pct": ctr_pct,
                "first_30s_hold_pct": first_30s_hold_pct,
                "apv_pct": apv_pct,
                "impression_velocity_ratio": impression_velocity_ratio,
            },
        }

    def evaluate_kaizen_confidence(
        self,
        sample_size_episodes: int = 1,
        pattern_count: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Enforce 2-Tier Kaizen Confidence Law: N=1 Advisory vs. N>=3 Mandatory Structural Directive."""
        effective_n = int(pattern_count if pattern_count is not None else sample_size_episodes)
        if effective_n >= 3:
            tier = "MANDATORY_STRUCTURAL_DIRECTIVE"
            rule = "Rolling N>=3 episode pattern confirmed; structural prompt/pacing update required."
        else:
            tier = "ADVISORY_OBSERVATION"
            rule = "Single-episode (N<3) observation logged; monitor before mutating structural rules."
        return {
            "confidence_tier": tier,
            "sample_size_episodes": effective_n,
            "rule": rule,
        }

    def generate_year_1_data_plan(self, output_path: Optional[str] = None) -> str:
        """Load or write the comprehensive Year 1 Operational Telemetry & Analytics Plan."""
        plan_path = Path(output_path or "docs/cdo_data_plan.md")
        if plan_path.exists():
            return plan_path.read_text(encoding="utf-8")
        return "# CDO Year 1 Operational Telemetry & Algorithmic Analytics Masterplan"

    def generate_kaizen_directives_manifest(
        self,
        video_id: str = "LATEST",
        retention_curve: Optional[List[Dict[str, Any]]] = None,
        script_blocks: Optional[List[Dict[str, Any]]] = None,
        reporting_period: str = "2026-10",
        output_path: Optional[str] = None,
        sample_size_episodes: int = 1,
        creative_attribution: Optional[Dict[str, Any]] = None,
    ) -> KaizenDirectivesManifest:
        """
        Synthesize STATE_0 KaizenDirectivesManifest (kaizen_directives.json) by correlating
        audience retention curves with script blocks via skills.correlate_retention_to_script_blocks.
        """
        yt_metrics = skills.fetch_youtube_metrics()
        apv = float(yt_metrics.get("average_percentage_viewed", 50.0))
        ctr = float(yt_metrics.get("click_through_rate_percent", 7.5))

        curve = retention_curve or [
            {"pct_elapsed": 0, "retention_pct": 100.0},
            {"pct_elapsed": 10, "retention_pct": max(55.0, min(85.0, apv + 24.0))},
            {"pct_elapsed": 45, "retention_pct": max(42.0, apv + 4.0)},
            {"pct_elapsed": 75, "retention_pct": max(38.0, apv - 2.0)},
            {"pct_elapsed": 100, "retention_pct": max(30.0, apv - 8.0)},
        ]
        blocks = script_blocks or [
            {"block_id": "act1_paradox_hook", "block_type": "hook", "start_pct": 0, "end_pct": 15},
            {"block_id": "act2_genesis_stakes", "block_type": "genesis", "start_pct": 15, "end_pct": 45},
            {"block_id": "act3_therefore_but_crisis", "block_type": "escalation", "start_pct": 45, "end_pct": 75},
            {"block_id": "act4_5_boardroom_verdict", "block_type": "masterclass", "start_pct": 75, "end_pct": 100},
        ]

        correlation = skills.correlate_retention_to_script_blocks(curve, blocks)
        worst = correlation.get("worst_dropoff_block") or {}
        best = correlation.get("best_spike_block") or {}

        hook_insights: List[str] = []
        pacing_notes: List[str] = list(correlation.get("kaizen_directives") or [])

        hook_blocks = [b for b in correlation.get("block_analysis", []) if "hook" in str(b.get("block_type", "")).lower()]
        if hook_blocks:
            hb = hook_blocks[0]
            hook_insights.append(
                f"Hook '{hb['block_id']}' retained {hb['end_retention_pct']}% at {hb['end_pct']}% elapsed "
                f"(delta {hb['retention_delta_pct']:+.1f} pts; baseline CTR={ctr}%)."
            )
        else:
            hook_insights.append(f"Channel baseline CTR={ctr}% and APV={apv}%; open with a counter-intuitive financial paradox in first 45s.")

        if worst:
            pacing_notes.append(
                f"Primary drop-off at '{worst.get('block_id')}' ({worst.get('block_type')}): "
                f"{worst.get('start_retention_pct')}% -> {worst.get('end_retention_pct')}%. "
                "Inject 2.5D forensic document callout or 'Therefore/But' reversal."
            )
        if best and best.get("block_id") != worst.get("block_id"):
            pacing_notes.append(
                f"Strongest retention hold in '{best.get('block_id')}' ({best.get('retention_delta_pct', 0.0):+.1f} pts delta)."
            )
        if not pacing_notes:
            pacing_notes.append("Maintain 90-second visual pattern interrupts and SEC primary-filing highlights.")

        recommended_archetypes = (
            ["The Phoenix Arc", "Asymmetric War Arc", "Turnarounds"]
            if apv >= 50.0
            else ["Tragic Autopsy Arc", "Corporate Drama", "Asymmetric War Arc"]
        )
        overall_health = "OPTIMAL" if apv >= 50.0 and ctr >= 7.5 else "KAIZEN_REQUIRED"
        confidence = self.evaluate_kaizen_confidence(sample_size_episodes=sample_size_episodes)
        attribution = dict(creative_attribution or {
            "portfolio_tier": "HUB",
            "writers_room_lens": "Boardroom Autopsy",
            "thumbnail_archetype": "Forensic Split",
            "title_archetype": "Paradox Question",
        })
        authority_ratios = {
            "returning_viewer_target_pct": "30-40%",
            "new_viewer_target_pct": "60-70%",
            "short_to_long_assist_rate_pct": float(yt_metrics.get("short_to_long_assist_rate_pct", 12.5)),
            "tear_sheet_capture_rate_pct": float(yt_metrics.get("tear_sheet_capture_rate_pct", 4.2)),
        }

        manifest = KaizenDirectivesManifest(
            generated_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            reporting_period=reporting_period,
            video_id=video_id,
            overall_health=overall_health,
            hook_retention_insights=hook_insights,
            narrative_pacing_notes=pacing_notes,
            recommended_story_archetypes=recommended_archetypes,
            block_correlation_summary=correlation,
            first_30s_hook_hold_pct=float(correlation.get("first_30s_hook_hold_pct", 70.0)),
            sponsor_bridge_hold_delta_pct=float(correlation.get("sponsor_bridge_hold_delta_pct", 0.0)),
            act5_verdict_survival_pct=float(correlation.get("act5_verdict_survival_pct", 80.0)),
            confidence_tier=confidence["confidence_tier"],
            sample_size_episodes=confidence["sample_size_episodes"],
            creative_attribution=attribution,
            full_funnel_authority_ratios=authority_ratios,
        )

        if output_path:
            out_file = Path(output_path)
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_text(manifest.model_dump_json(indent=2), encoding="utf-8")

        return manifest

    def write_kaizen_directives_manifest(
        self,
        video_id: str = "LATEST",
        retention_curve: Optional[List[Dict[str, Any]]] = None,
        script_blocks: Optional[List[Dict[str, Any]]] = None,
        reporting_period: str = "2026-10",
        output_path: Optional[str] = None,
    ) -> str:
        """Persist kaizen_directives.json for STATE_0 telemetry handoff."""
        target = output_path or ".specify/kaizen_directives.json"
        self.generate_kaizen_directives_manifest(
            video_id=video_id,
            retention_curve=retention_curve,
            script_blocks=script_blocks,
            reporting_period=reporting_period,
            output_path=target,
        )
        return str(target)
