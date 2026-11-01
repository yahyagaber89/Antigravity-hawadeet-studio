"""Contract tests for CSO Agent (StrategicRoadmap schema)."""

from studio.contracts.csuite import StrategicRoadmap
from studio.contracts.validator import SchemaValidator


def test_cso_strategic_roadmap_schema():
    validator = SchemaValidator()
    payload = {
        "schema_version": "1.0",
        "quarter": "Q1-2027",
        "season_theme": "Corporate Governance & Capital Allocation Fractures",
        "societal_value_assessment": {
            "north_star_educational_thesis": "Educating Arab youth on capital discipline and enterprise board governance.",
            "target_skills_developed": ["Financial Statement Analysis", "Corporate Governance Audit"],
        },
        "upcoming_strategic_initiatives": [
            {
                "initiative_id": "INIT-2027-THNDR",
                "category": "Strategic Partnership",
                "target_partner_or_entity": "Thndr",
                "strategic_objective": "Co-branded financial literacy series for retail Arab investors.",
            },
            {
                "initiative_id": "INIT-2027-AUC",
                "category": "Offline/Educational Expansion",
                "target_partner_or_entity": "American University in Cairo",
                "strategic_objective": "Interactive university masterclass tour on digital transformation.",
            },
        ],
        "quarterly_okrs_and_revenue_targets": {
            "audience_growth_okr": "Reach 500,000 subscribers and maintain 60% Average Percentage Viewed.",
            "societal_reach_okr": "Empower 100,000 Arab entrepreneurs through MBA-level case breakdowns.",
            "annual_revenue_target_usd": 250000.0,
        },
        "the_kaizen_directive": {
            "diagnosed_retention_issue": "Drop-off of 12% at minute 10:15 in last episode during technical matrix explanation.",
            "scriptwriter_micro_optimization": "Introduce the academic theory using a dramatic boardroom crisis anecdote before displaying matrices.",
            "director_asset_optimization": "Trigger 1.15x digital punch-in and dark high-contrast graphic card at minute 10:00.",
        },
        "the_differentiation_play": {
            "macro_competitor_evaluated": "Al-Daheeh",
            "observed_format_limitation": "Competitors focus heavily on comedic skits; leave business executives underserved.",
            "our_blue_ocean_advantage": "Hawadeet Business delivers MBA/DBA executive rigor with zero street slang.",
        },
        "innovation_experiment": {
            "experiment_name": "Interactive Live Balance Sheet Breakdown",
            "hypothesis": "Live audience auditing of a real MENA balance sheet will boost average retention by 15%.",
            "execution_parameters": "Test in week 4 episode as a special 5-minute interactive segment.",
        },
    }
    is_valid, msg = validator.validate_strategic_roadmap(payload)
    assert is_valid, f"Strategic roadmap contract failed: {msg}"

    model = StrategicRoadmap.model_validate(payload)
    assert model.quarter == "Q1-2027"
    assert len(model.upcoming_strategic_initiatives) == 2

