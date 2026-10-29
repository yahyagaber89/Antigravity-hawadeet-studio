"""Contract tests for EpisodePitch schema compliance."""

import json
from pathlib import Path
from studio.contracts.pitch import EpisodePitchManifest, PitchCandidate, OutcomeType, HostExpression, ResearchDataAvailability
from studio.contracts.validator import SchemaValidator


def test_valid_pitch_manifest_against_json_schema():
    validator = SchemaValidator()
    valid_payload = {
        "schema_version": "1.1",
        "channel": "Hawadeet Business",
        "season_theme": "Disruptive Innovation & Corporate Downfalls",
        "delivery_date": "2026-10-31",
        "proposed_pitches": [
            {
                "pitch_id": "PITCH-2026-NOKIA-01",
                "company_or_case_study": "Nokia Mobile",
                "outcome_type": "Catastrophic Failure",
                "the_hook_mystery": "How did a titan controlling 90% smartphone operating profit collapse in 24 months?",
                "core_theory_or_framework": "Christensen's Disruptive Innovation",
                "core_business_lesson": "When market disruption strikes, organizational competency traps become fatal blind spots.",
                "narrative_arc_summary": {
                    "genesis": "Nokia transitions from rubber boots into the undisputed global king of mobile communication.",
                    "core_conflict": "Apple launches the iPhone, and Nokia executives dismiss capacitive touchscreens as fragile toys.",
                    "resolution": "Market capitalization plummets by 90% culminating in a fire-sale acquisition by Microsoft."
                },
                "thumbnail_concept": {
                    "background_visual_prompt": "Cinematic dark shattered glass smartphone background, high contrast lighting",
                    "host_expression_required": "Shocked",
                    "arabic_text_hook": "سقوط إمبراطورية نوكيا"
                },
                "search_trend_score": 88,
                "research_data_availability": "High"
            }
        ]
    }
    is_valid, msg = validator.validate_pitch(valid_payload)
    assert is_valid, f"Expected valid pitch payload, got error: {msg}"


def test_pydantic_pitch_model_parsing():
    manifest = EpisodePitchManifest(
        schema_version="1.1",
        channel="Hawadeet Business",
        season_theme="Strategic Failures",
        delivery_date="2026-10-31",
        proposed_pitches=[
            PitchCandidate(
                pitch_id="PITCH-2026-ENRON-01",
                company_or_case_study="Enron",
                outcome_type=OutcomeType.CATASTROPHIC_FAILURE,
                the_hook_mystery="How did the seventh largest US company vaporize into bankruptcy overnight?",
                core_theory_or_framework="Agency Theory & Mark-to-Market Accounting Fallacies",
                core_business_lesson="Executive incentives misaligned with transparent reporting create systemic corporate fraud.",
                narrative_arc_summary={
                    "genesis": "Enron transforms from an unglamorous gas pipeline operator into an aggressive energy trading machine.",
                    "core_conflict": "Mark-to-market accounting masks massive debt through off-balance-sheet special purpose vehicles.",
                    "resolution": "Whistleblower disclosure triggers immediate share collapse, criminal trials, and total dissolution."
                },
                thumbnail_concept={
                    "background_visual_prompt": "Wall street ticker falling into flames, dramatic moody lighting",
                    "host_expression_required": HostExpression.SERIOUS,
                    "arabic_text_hook": "أكبر كذبة بالبورصة"
                },
                search_trend_score=92,
                research_data_availability=ResearchDataAvailability.HIGH
            )
        ]
    )
    assert len(manifest.proposed_pitches) == 1
    assert manifest.proposed_pitches[0].pitch_id == "PITCH-2026-ENRON-01"
