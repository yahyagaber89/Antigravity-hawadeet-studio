"""Contract tests for The Guardian Agent (ComplianceAuditReport schema)."""

from studio.contracts.csuite import ComplianceAuditReport
from studio.contracts.validator import SchemaValidator


def test_guardian_compliance_audit_report_schema():
    validator = SchemaValidator()
    payload = {
        "script_id": "SCRIPT-2026-SWVL",
        "audit_timestamp": "2026-10-31T18:00:00Z",
        "approved": False,
        "societal_value_passed": True,
        "defamation_flags": [
            {
                "block_id": 8,
                "flagged_text": "الرئيس التنفيذي ضلل المستثمرين وتلاعب بالحسابات",
                "risk_level": "High",
                "neutralized_rewrite": "بحسب إفصاحات هيئة الأوراق المالية والبورصات الأمريكية، واجهت الإدارة التنفيذية انتقادات حادة لغياب الشفافية في توقعات التدفقات النقدية",
                "verified_regulatory_source": "https://www.sec.gov/edgar/browse/?CIK=0001859981",
            }
        ],
        "fair_use_audit": {
            "all_broll_open_source": True,
            "founder_portraits_static_slideshow": True,
            "notes": "All media sourced from Wikimedia Commons; zero artificial animation of Yahya.",
        },
        "mandatory_edits": [
            "Apply neutralized rewrite for block 8 before releasing script to Virtual Director."
        ],
    }
    is_valid, msg = validator.validate_compliance_audit_report(payload)
    assert is_valid, f"Compliance audit report contract failed: {msg}"

    model = ComplianceAuditReport.model_validate(payload)
    assert model.script_id == "SCRIPT-2026-SWVL"
    assert model.approved is False
    assert len(model.defamation_flags) == 1

