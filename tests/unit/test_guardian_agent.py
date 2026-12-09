"""Unit tests for The Guardian Agent (Defamation, Fair Use, Societal Value)."""

from pathlib import Path
from agents.guardian import GuardianAgent


def test_guardian_flags_defamation_and_blocks_script():
    guardian = GuardianAgent()
    risky_script = {
        "blocks": [
            {
                "block_id": 1,
                "text": "الرئيس التنفيذي سرق أموال الشركة واحتال على المستثمرين في جولة التمويل",
                "visual_prompt": "Wikimedia Commons archive photo of founder",
            }
        ]
    }
    report = guardian.audit_production_script(risky_script, script_id="SCRIPT-RISK-01")
    assert report.approved is False
    assert len(report.defamation_flags) == 1
    assert "إفصاحات" in report.defamation_flags[0].neutralized_rewrite
    assert len(report.mandatory_edits) >= 1


def test_guardian_flags_commercial_stock_per_law_2():
    guardian = GuardianAgent()
    commercial_stock_script = {
        "blocks": [
            {
                "block_id": 1,
                "text": "تحليل هيكل رأس المال واقتصاديات الوحدة في الشركات الناشئة",
                "visual_prompt": "Download Shutterstock image of happy business team in modern office",
            }
        ]
    }
    report = guardian.audit_production_script(commercial_stock_script, script_id="SCRIPT-STOCK-01")
    assert report.approved is False
    assert report.fair_use_audit.all_broll_open_source is False
    assert any("commercial stock" in e.lower() for e in report.mandatory_edits)


def test_guardian_approves_rigorous_compliant_script(tmp_path):
    guardian = GuardianAgent()
    clean_script = {
        "blocks": [
            {
                "block_id": 1,
                "text": "وفقاً لتقارير الإفصاح المالي، بلغت خسائر الشركة التشغيلية 120 مليون دولار نتيجة خلل في اقتصاديات الوحدة ونموذج التسعير.",
                "visual_prompt": "Wikimedia Commons public domain historical graph of Nasdaq index",
            }
        ]
    }
    out_file = tmp_path / "compliance_audit_report.json"
    saved = guardian.write_audit_report(clean_script, script_id="SCRIPT-CLEAN-01", output_path=str(out_file))
    assert Path(saved).exists()

    report = guardian.audit_production_script(clean_script, script_id="SCRIPT-CLEAN-01")
    assert report.approved is True
    assert report.societal_value_passed is True
    assert len(report.defamation_flags) == 0


def test_guardian_blocks_pillar_4_regional_violation():
    guardian = GuardianAgent()
    regional_script = {
        "blocks": [
            {
                "block_id": 1,
                "text": "تحليل أزمة حوكمة الشركات في شركة مصرية ناشئة وفق نموذج اقتصاديات الوحدة.",
                "visual_prompt": "Wikimedia Commons archive photo",
            }
        ]
    }
    report = guardian.audit_production_script(regional_script, script_id="SCRIPT-PILLAR4-01")
    assert report.approved is False
    assert any("Pillar 4 Violation" in e for e in report.mandatory_edits)


def test_guardian_blocks_street_slang_dialect_violation():
    guardian = GuardianAgent()
    slang_script = {
        "blocks": [
            {
                "block_id": 1,
                "text": "يا أسطى المؤسس ده هبد كلام مش مظبوط في اقتصاديات الوحدة.",
                "visual_prompt": "Wikimedia Commons archive photo",
            }
        ]
    }
    report = guardian.audit_production_script(slang_script, script_id="SCRIPT-SLANG-01")
    assert report.approved is False
    assert any("Forbidden street slang" in e for e in report.mandatory_edits)


def test_guardian_year_1_compliance_plan():
    guardian = GuardianAgent()
    plan = guardian.generate_year_1_compliance_plan()
    assert "The Guardian Year 1 Quality" in plan
    assert "Defamation" in plan
    assert "Fair Use" in plan

