"""Contract tests for CaseDossier schema compliance and 5-zone extraction."""

from studio.contracts.dossier import CaseDossierModel
from studio.contracts.validator import SchemaValidator


def test_valid_dossier_against_json_schema():
    validator = SchemaValidator()
    valid_dossier = {
        "pitch_id": "PITCH-2026-NOKIA-01",
        "company_or_case_study": "Nokia Mobile",
        "core_theory_or_framework": "Christensen's Disruptive Innovation",
        "executive_summary": {
            "paradox_mystery": "How did Nokia control over 90% of global smartphone profits in 2007 only to collapse completely by 2012?",
            "thesis": "Nokia illustrates Christensen's innovator's dilemma where optimizing for existing high-margin feature phones blinded them to software ecosystem disruption."
        },
        "key_protagonists_and_antagonists": [
            {
                "name": "Jorma Ollila",
                "role": "CEO of Nokia",
                "profile_or_dynamic": "Engineering hubris and extreme hardware optimization mindset prioritizing physical build quality over touch-screen software."
            },
            {
                "name": "Steve Jobs",
                "role": "CEO of Apple",
                "profile_or_dynamic": "Visionary outsider treating phones as software platforms with multi-touch capacitive interfaces and third-party developer ecosystems."
            }
        ],
        "quantitative_financial_proof": {
            "peak_valuation_or_revenue": "$110B in 2007",
            "trough_valuation_or_revenue": "$7.2B in 2013 (Microsoft acquisition)",
            "key_metric_shift": "Global smartphone OS market share plunged from 49.4% in 2007 to under 3% by 2012",
            "filing_citations": [
                "Nokia Corporation SEC Form 20-F Annual Report 2007",
                "Nokia Corporation SEC Form 20-F Annual Report 2013"
            ]
        },
        "chronological_timeline": {
            "phase_1_genesis": [
                "1992: Jorma Ollila focuses conglomerate on telecommunications.",
                "1998: Nokia overtakes Motorola to become global market leader."
            ],
            "phase_2_core_arc": [
                "2007: Apple launches iPhone; Nokia engineers mock 2G and battery life.",
                "2008: Google releases Android, providing free OS to competitors.",
                "2010: Symbian OS architecture crumbles under smartphone complexity."
            ],
            "phase_3_resolution": [
                "2011: Stephen Elop issues 'Burning Platform' memo and bets on Windows Phone.",
                "2013: Mobile division sold to Microsoft for $7.2 billion."
            ]
        },
        "micro_content_extraction_zones": {
            "short_1_hook_catalyst": "How Nokia dismissed the iPhone launch in 2007 because it failed their internal drop test onto concrete.",
            "short_2_catchy_conflict": "The secret internal meeting where Symbian engineers confessed it took 2 weeks to change a calendar icon.",
            "short_3_strategic_recommendation": "Why optimizing current core products blinds executives to asymmetric software ecosystem disruption.",
            "short_4_theory_simplified": "The Innovator's Dilemma explained simply: Why doing everything right by listening to current customers leads to total failure.",
            "short_5_trend_reflection": "How modern legacy automotive brands face the exact same software disruption trap from electric vehicle platforms today."
        },
        "framework_application_masterclass": {
            "primary_hook": "Why your greatest strength in business today will be the exact reason for your bankruptcy tomorrow.",
            "theory_breakdown": "Christensen's Disruptive Innovation model explains how incumbent leaders focus on sustaining innovations for demanding customers while new entrants capture the low-end with simpler software.",
            "case_application": "Nokia focused on radio antennae, battery life, and durability while Apple changed the game to developer ecosystems and capacitive touch software.",
            "second_hook": "The single memo that erased $100 billion of European tech market value in one afternoon.",
            "actionable_takeaway": "Never measure competitive advantage solely by current customer satisfaction; audit external platform shifts annually."
        },
        "verified_sources": [
            {
                "title": "Nokia SEC Form 20-F (2007)",
                "url": "https://www.sec.gov/edgar/searchedgar/companysearch"
            },
            {
                "title": "Harvard Business Review: The Real Reason Nokia Fell",
                "url": "https://hbr.org/2015/09/the-real-reason-nokia-lost-the-smartphone-war"
            }
        ]
    }
    is_valid, msg = validator.validate_dossier(valid_dossier)
    assert is_valid, f"Expected valid dossier, got error: {msg}"
