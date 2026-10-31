"""Contract tests for CDO Agent (AnalyticsPayload schema and Executive Dashboard)."""

from studio.contracts.csuite import AnalyticsPayload
from studio.contracts.validator import SchemaValidator


def test_cdo_analytics_payload_schema():
    validator = SchemaValidator()
    payload = {
        "reporting_period": "2026-10",
        "channel_kpis": {
            "click_through_rate_percent": 8.5,
            "average_view_duration_seconds": 915,
            "average_percentage_viewed": 58.2,
            "subscriber_conversion_rate": 18.5,
        },
        "retention_drop_off_diagnostics": [
            {
                "video_id": "VID-SWVL-01",
                "timestamp_marker": "10:15",
                "percentage_drop": 12.0,
                "content_phase_at_drop": "The Core Arc",
            }
        ],
        "macro_competitor_benchmarks": [
            {
                "competitor_name": "Al-Daheeh",
                "monthly_view_velocity": 18000000,
                "subscriber_growth_rate": 2.4,
                "format_style": "Editorial Essay",
            },
            {
                "competitor_name": "Droos Online",
                "monthly_view_velocity": 6500000,
                "subscriber_growth_rate": 1.8,
                "format_style": "Deep-Dive Masterclass",
            },
        ],
        "format_topic_correlations": [
            {
                "topic_cluster": "Local Egyptian Startups",
                "relative_retention_differential": "+14.8%",
            }
        ],
    }
    is_valid, msg = validator.validate_analytics_payload(payload)
    assert is_valid, f"Analytics payload contract failed: {msg}"

    model = AnalyticsPayload.model_validate(payload)
    assert model.reporting_period == "2026-10"
    assert model.channel_kpis.click_through_rate_percent == 8.5
    assert len(model.macro_competitor_benchmarks) == 2
