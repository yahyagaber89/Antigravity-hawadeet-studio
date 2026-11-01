"""The Guardian Agent: Chief Quality, Legal Compliance & Brand Reputation Firewall.

Responsibilities:
- Verify factual and statistical claims via verify_factual_claim(claim).
- Audit production_script.json for legal defamation and replace with SEC/EGX filing rewrites.
- Enforce Fair Use & Open-Source visual asset prompts (blocking Shutterstock, enforcing Wikimedia & static portraits per Law 2).
- Enforce the Societal Value Test & Academic Rigor (Constitution North Star).
- Possesses absolute veto power: approved=False halts the pipeline.
"""

from __future__ import annotations

import datetime
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from studio.contracts.csuite import ComplianceAuditReport, DefamationFlag, FairUseAudit
from studio.contracts.validator import SchemaValidator
import tools.skills as skills

logger = logging.getLogger("studio.agents.guardian")


class GuardianAgent:
    """Legal Defamation, Fair Use, and Quality Compliance Firewall."""

    def __init__(self, validator: Optional[SchemaValidator] = None):
        self.validator = validator or SchemaValidator()

    def verify_factual_claim(self, claim: str) -> Dict[str, Any]:
        """Skill binding: verify statistical or corporate claim against regulatory sources."""
        return skills.verify_factual_claim(claim)

    def audit_production_script(
        self,
        script_data: Dict[str, Any],
        script_id: str = "SCRIPT-2026-001",
    ) -> ComplianceAuditReport:
        """Thoroughly audit documentary script for legal defamation, visual licensing, and academic rigor."""
        now_iso = datetime.datetime.utcnow().isoformat() + "Z"
        defamation_flags: List[DefamationFlag] = []
        mandatory_edits: List[str] = []

        # Extract blocks or narrative text
        blocks = script_data.get("blocks", [])
        if not blocks and "content" in script_data:
            blocks = [{"block_id": 1, "text": script_data["content"], "visual_prompt": script_data.get("visual_prompt", "")}]

        open_source_broll = True
        static_slideshow_portraits = True
        fair_use_notes = "All media prompts conform to educational Fair Use and Wikimedia public domain."

        # Check each block
        for b in blocks:
            b_id = b.get("block_id", 1)
            text = b.get("text", "") or b.get("narration", "")
            vis = b.get("visual_prompt", "") or b.get("visual_cue", "")

            # 1. Defamation check
            verification = self.verify_factual_claim(text)
            if not verification.get("verified", True):
                flag = DefamationFlag(
                    block_id=b_id,
                    flagged_text=text[:120],
                    risk_level="High",
                    neutralized_rewrite=verification.get("suggested_neutralization", text),
                    verified_regulatory_source=verification.get("regulatory_source", "https://www.sec.gov/edgar"),
                )
                defamation_flags.append(flag)
                mandatory_edits.append(
                    f"Block {b_id}: Replace defamatory allegation with verified regulatory rewrite."
                )

            # 2. Fair Use visual check (Constitution Law 2)
            lower_vis = vis.lower()
            if "shutterstock" in lower_vis or "getty" in lower_vis or "istock" in lower_vis:
                open_source_broll = False
                mandatory_edits.append(
                    f"Block {b_id}: Bar commercial stock ({vis}). Replace with Wikimedia Commons archival footage."
                )
            if "deepfake" in lower_vis or "ai animate founder" in lower_vis or "talking head avatar" in lower_vis:
                static_slideshow_portraits = False
                mandatory_edits.append(
                    f"Block {b_id}: AI face animation prohibited. Replace with static photo slideshow."
                )

        # 3. Societal Value Test
        full_text = " ".join([b.get("text", "") for b in blocks])
        has_academic_depth = any(term in full_text for term in ["اقتصاديات", "حوكمة", "استراتيجية", "EBITDA", "هيكل", "قوائم", "نموذج"])
        societal_value_passed = True
        if full_text and not has_academic_depth:
            societal_value_passed = False
            mandatory_edits.append("Enrich narrative with MBA/DBA academic framework to satisfy Societal Value Test.")

        # Master Gate approval: Approved ONLY if zero high-risk defamation flags, compliant Fair Use, and societal value passed
        is_approved = (len(defamation_flags) == 0) and open_source_broll and static_slideshow_portraits and societal_value_passed

        report = ComplianceAuditReport(
            script_id=script_id,
            audit_timestamp=now_iso,
            approved=is_approved,
            societal_value_passed=societal_value_passed,
            defamation_flags=defamation_flags,
            fair_use_audit=FairUseAudit(
                all_broll_open_source=open_source_broll,
                founder_portraits_static_slideshow=static_slideshow_portraits,
                notes=fair_use_notes if open_source_broll else "Commercial stock detected and rejected.",
            ),
            mandatory_edits=mandatory_edits,
        )

        # Validate against schema
        is_valid, msg = self.validator.validate_compliance_audit_report(report.model_dump())
        if not is_valid:
            logger.error("Compliance audit report failed schema validation: %s", msg)
            raise ValueError(f"Compliance audit validation error: {msg}")

        return report

    def write_audit_report(
        self,
        script_data: Dict[str, Any],
        script_id: str = "SCRIPT-2026-001",
        output_path: Optional[str] = None,
    ) -> str:
        """Write compliance_audit_report.json artifact."""
        report = self.audit_production_script(script_data, script_id=script_id)
        path = Path(output_path or ".specify/compliance_audit_report.json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        logger.info("Saved compliance audit report to %s (Approved: %s)", path, report.approved)
        return str(path)

