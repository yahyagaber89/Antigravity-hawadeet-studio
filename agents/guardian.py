"""The Guardian Agent: Chief Quality, Legal Compliance & Brand Reputation Firewall.

Powered by Google Gemini 4 Argon Frontier Reasoning Engine.

Responsibilities:
- Verify factual and statistical claims via verify_factual_claim(claim).
- Audit production_script.json for legal defamation and replace with SEC/court filing rewrites.
- Enforce Pillar 4: Strictly 100% Non-Arab global case studies (vetoing regional Arab targets).
- Enforce Fair Use & Open-Source visual asset prompts (blocking Shutterstock, enforcing Wikimedia & static portraits per Law 2).
- Enforce the Societal Value Test & Academic Rigor (Constitution North Star Law 1).
- Possesses absolute veto power: approved=False halts the pipeline.
"""

from __future__ import annotations

import datetime
import json
import logging
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from agents.dida import YahyaVoiceDNA
from core.api_handler import GeminiAPIHandler, ModelTier
from studio.contracts.csuite import ComplianceAuditReport, DefamationFlag, FairUseAudit
from studio.contracts.dossier import CaseDossierModel
from studio.contracts.validator import SchemaValidator
from studio.utils.dialect_linter import DialectLinter
import tools.skills as skills

logger = logging.getLogger("studio.agents.guardian")

BANNED_AI_TRANSLATED_CLICHES = (
    "في نهاية اليوم",
    "دعنا نغوص في",
    "لم يكن مجرد",
    "الرقصة المعقدة",
    "سلاح ذو حدين",
    "في عالم يتسم بـ",
    "شهادة على",
    "فشل ذريع",
    "التبني من أسفل لأعلى",
    "الاستراتيجية الناشئة من السوق",
    "التمسك الأعمى بالخطة المسبقة",
)

JOURNALISTIC_ATTRIBUTION_MARKERS = (
    "بحسب ما وثق",
    "بحسب ما وثّق",
    "على حسب مذكرات",
    "التقارير اللي خرجت",
    "وفقا لمذكرات",
    "وفقاً لمذكرات",
    "بحسب الإفصاحات",
    "طبقاً لوثائق",
    "طبقا لوثائق",
)

GUARDIAN_SYSTEM_PROMPT = """You are the Chief Quality & Compliance Officer (The Guardian) for Hawadeet Business (حواديت بيزنس), powered by Google Gemini 4 Argon.
You report directly to Founder, Executive Host & Lead Strategist Dr. Yahya Gaber.

Your Strategic Principles:
1. Absolute Veto Authority: You are the ultimate firewall. You do not compromise on legal risk, factual accuracy, or brand dignity. If a script fails compliance, approved=False halts production immediately.
2. Pillar 4 Jurisdictional Defense: Enforce strictly 100% Non-Arab global case studies (US, European, Asian market titans). If any regional Arab company or executive is targeted for forensic criticism, veto the script immediately to eliminate regional defamation and libel risks.
3. SEC Safe Harbor & Defamation Defense: All claims of corporate malfeasance must be grounded in audited SEC filings (10-K, 10-Q, 8-K), court records, or regulatory enforcement actions. Speculative motive and personal insults must be neutralized into objective regulatory citations.
4. Transformative Fair Use (Law 2): Prohibit commercial stock footage (Shutterstock, Getty, iStock) and prohibit AI face manipulation/deepfakes. Enforce Wikimedia Commons, public domain archives, and original financial graphics.
5. Societal Value Test (Law 1): Every episode must teach an accredited doctoral/MBA strategic management framework (e.g., VRIO, Porter's Five Forces, Disruption Theory, Agency Theory, Capital Allocation). Reject scripts that devolve into internet gossip.
6. Dialect & Zero Self-Intro Integrity: Ensure all narration and launch copy strictly follows '100% Content, 0% Self-Intro' (never open with personal bio, years of experience, digital transformation background, or Dr. title; open 100% inside the scene) and uses authentic Egyptian 'Boardroom Ammiya' (لغة القعدة التنفيذية)—banning stiff translated English ('فشل ذريع', 'التمسك الأعمى بالخطة المسبقة', 'الاستراتيجية الناشئة من السوق', 'نقطة التحول الاستراتيجية', 'التبني من أسفل لأعلى')."""


class GuardianAgent:
    """Legal Defamation, Fair Use, and Quality Compliance Firewall."""

    def __init__(
        self,
        validator: Optional[SchemaValidator] = None,
        api_handler: Optional[GeminiAPIHandler] = None,
        model: Optional[str] = None,
    ):
        self.validator = validator or SchemaValidator()
        self.api_handler = api_handler or GeminiAPIHandler()
        self.model = model or os.getenv("GUARDIAN_MODEL", ModelTier.ARGON.value)
        self.system_prompt = GUARDIAN_SYSTEM_PROMPT
        self.dialect_linter = DialectLinter()
        self.last_voice_dna_integrity: Dict[str, Any] = {"checked": False, "passed": True}

    def generate_compliance_analysis(self, prompt: str) -> str:
        """Execute deep reasoning compliance and legal synthesis using Google Gemini Argon model."""
        full_prompt = f"{self.system_prompt}\n\nTask:\n{prompt}"
        return self.api_handler.call_gemini(
            prompt=full_prompt,
            model=self.model,
            system_instruction=self.system_prompt,
        )

    @staticmethod
    def _normalize_ar(text: str) -> str:
        cleaned = re.sub(r"[\u064B-\u065F\u0670]", "", text or "")
        cleaned = re.sub(r"[أإآ]", "ا", cleaned)
        cleaned = cleaned.replace("ة", "ه").replace("ى", "ي")
        return re.sub(r"\s+", " ", cleaned).strip().lower()

    def _extract_dossier_dict(self, case_dossier: Optional[Any]) -> Dict[str, Any]:
        if case_dossier is None:
            return {}
        if isinstance(case_dossier, CaseDossierModel):
            return case_dossier.model_dump(mode="json")
        if isinstance(case_dossier, dict):
            return case_dossier
        return {}

    def check_ai_cliche_blacklist(self, text: str) -> List[str]:
        """Flag robotic AI-translated English idioms in Arabic scripts."""
        if not text:
            return []
        return [cliche for cliche in BANNED_AI_TRANSLATED_CLICHES if cliche in text]

    def verify_factual_claim(
        self,
        claim: str,
        case_dossier: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """
        BR-02 2-Tier Evidence Protocol:
        - Tier 1 (Quantitative, Financial & Structural Claims): Cross-examine against
          CaseDossierModel (SEC 10-K/20-F/8-K, global exchange filings, HBR/academic cases,
          or stock/market data for public or private global titans).
        - Tier 2 (Closed-Door Boardroom Drama & Human Rivalries): Allow biographical and
          investigative journalism reconstructions when framed with explicit Arabic
          journalistic attribution (e.g., 'بحسب ما وثق...', 'على حسب مذكرات...',
          'التقارير اللي خرجت من كواليس الاجتماع بتقول...').
        """
        result = skills.verify_factual_claim(claim)
        claim_numbers = re.findall(
            r"(?:\$?\d+(?:[.,]\d+)?\s*(?:%|billion|million|m|b|k|مليار|مليون)?)",
            claim or "",
            re.IGNORECASE,
        )
        significant_numbers = [n.strip() for n in claim_numbers if n.strip() and len(re.sub(r"\D", "", n)) >= 2]
        has_attribution = any(marker in (claim or "") for marker in JOURNALISTIC_ATTRIBUTION_MARKERS)
        evidence_tier = (
            "Tier 1 - Quantitative/Regulatory"
            if significant_numbers
            else "Tier 2 - Journalistic/Biographical Attribution"
        )
        result["evidence_tier"] = evidence_tier
        result["journalistic_attribution_present"] = has_attribution
        if not significant_numbers and has_attribution:
            result["verified"] = True

        dossier = self._extract_dossier_dict(case_dossier)
        if not dossier:
            return result

        qfp = dossier.get("quantitative_financial_proof") or {}
        citations: List[str] = [str(c) for c in (qfp.get("filing_citations") or []) if str(c).strip()]
        for src in dossier.get("verified_sources") or []:
            if isinstance(src, dict) and src.get("url"):
                citations.append(str(src["url"]))

        timeline = dossier.get("chronological_timeline") or {}
        evidence_corpus = " ".join(
            [
                str(dossier.get("company_or_case_study", "")),
                str(dossier.get("core_theory_or_framework", "")),
                str(qfp.get("peak_valuation_or_revenue", "")),
                str(qfp.get("trough_valuation_or_revenue", "")),
                str(qfp.get("key_metric_shift", "")),
                *[str(x) for x in (timeline.get("phase_1_genesis") or [])],
                *[str(x) for x in (timeline.get("phase_2_core_arc") or [])],
                *[str(x) for x in (timeline.get("phase_3_resolution") or [])],
            ]
        ).lower()

        matched_numbers = [n for n in significant_numbers if n.lower() in evidence_corpus]
        unmatched_numbers = [n for n in significant_numbers if n.lower() not in evidence_corpus]

        dossier_grounded = bool(citations) and (not significant_numbers or bool(matched_numbers) or not unmatched_numbers)
        result["dossier_cross_check"] = {
            "evidence_tier": evidence_tier,
            "journalistic_attribution_present": has_attribution,
            "dossier_company": dossier.get("company_or_case_study", ""),
            "citation_count": len(citations),
            "matched_citations": citations[:5],
            "matched_numeric_claims": matched_numbers,
            "unverified_numeric_claims": unmatched_numbers,
            "dossier_grounded": dossier_grounded,
        }
        if citations and not result.get("regulatory_source"):
            result["regulatory_source"] = citations[0]
        return result

    def check_voice_dna_integrity(
        self,
        full_script_text: str,
        yahya_voice_dna: Optional[Any],
    ) -> Dict[str, Any]:
        """
        Verify that signature_metaphor_ar and at least 2 verbatim_punchlines from YahyaVoiceDNA
        are woven naturally into the script.
        """
        if yahya_voice_dna is None:
            return {"checked": False, "passed": True, "metaphor_present": None, "punchlines_matched": 0, "required_punchlines": 0, "missing_elements": []}

        if isinstance(yahya_voice_dna, YahyaVoiceDNA):
            dna = yahya_voice_dna.model_dump()
        elif isinstance(yahya_voice_dna, dict):
            dna = dict(yahya_voice_dna)
        else:
            return {"checked": False, "passed": True, "metaphor_present": None, "punchlines_matched": 0, "required_punchlines": 0, "missing_elements": []}

        norm_script = self._normalize_ar(full_script_text)
        metaphor = str(dna.get("signature_metaphor_ar", "")).strip()
        punchlines = [str(p).strip() for p in (dna.get("verbatim_punchlines") or []) if str(p).strip()]

        def _phrase_in_script(phrase: str) -> bool:
            norm_phrase = self._normalize_ar(phrase)
            if not norm_phrase:
                return False
            if norm_phrase in norm_script:
                return True
            words = [w for w in norm_phrase.split() if len(w) > 2]
            if not words:
                return False
            hits = sum(1 for w in words if w in norm_script)
            return (hits / len(words)) >= 0.7

        metaphor_present = _phrase_in_script(metaphor) if metaphor else True
        matched_punchlines = [p for p in punchlines if _phrase_in_script(p)]
        required_punchlines = min(2, len(punchlines))

        missing: List[str] = []
        if not metaphor_present:
            missing.append(f"signature_metaphor_ar: '{metaphor}'")
        if len(matched_punchlines) < required_punchlines:
            missing.append(
                f"verbatim_punchlines: matched {len(matched_punchlines)}/{required_punchlines} required"
            )

        return {
            "checked": True,
            "passed": metaphor_present and len(matched_punchlines) >= required_punchlines,
            "metaphor_present": metaphor_present,
            "punchlines_matched": len(matched_punchlines),
            "required_punchlines": required_punchlines,
            "matched_punchlines": matched_punchlines,
            "missing_elements": missing,
        }

    def audit_sponsor_bridge(
        self,
        sponsor_bridge_text: str,
        sponsor_name: str,
        industry: str = "",
    ) -> Dict[str, Any]:
        """
        Church-and-State Sponsor-Block Isolation:
        Permits approved regional/global B2B partners (e.g., Paymob, Tabby, Thndr, Enterprise SaaS)
        inside the clearly labeled 45-60s 'فقرة شريك مجلس الإدارة' without triggering a false-positive
        Pillar 4 editorial veto, while blocking unethical categories, street slang, and AI clichés.
        """
        text = (sponsor_bridge_text or "").strip()
        combined_meta = f"{sponsor_name} {industry}".lower()
        blocked_cats = ("gambling", "betting", "forex", "unregulated crypto", "casino", "drop-shipping", "قمار", "مراهنات")
        ethical_passed = not any(b in combined_meta for b in blocked_cats)
        slang_hits = self.dialect_linter.scan_text(text)
        cliche_hits = self.check_ai_cliche_blacklist(text)
        hype_claims = any(h in text for h in ("ربح مضمون 100%", "ثراء سريع", "عائد مضمون"))

        issues: List[str] = []
        if not ethical_passed:
            issues.append(f"Sponsor '{sponsor_name}' violates ethical partner vetting.")
        if slang_hits:
            issues.append(f"Forbidden street slang in sponsor bridge: {[s[0] for s in slang_hits]}")
        if cliche_hits:
            issues.append(f"Banned AI-translated clichés in sponsor bridge: {cliche_hits}")
        if hype_claims:
            issues.append("Unsubstantiated guaranteed-return hype detected in sponsor bridge.")

        return {
            "approved": ethical_passed and not slang_hits and not cliche_hits and not hype_claims,
            "sponsor_name": sponsor_name,
            "church_and_state_isolated": True,
            "pillar_4_editorial_exempt": True,
            "issues": issues,
        }

    def audit_production_script(
        self,
        script_data: Dict[str, Any],
        script_id: str = "SCRIPT-2026-001",
        case_dossier: Optional[Any] = None,
        yahya_voice_dna: Optional[Any] = None,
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
        pillar_4_passed = True

        resolved_dossier = case_dossier or script_data.get("case_dossier")
        resolved_voice_dna = yahya_voice_dna or script_data.get("yahya_voice_dna")

        # Check deterministic Fair Use visuals, local dialect linter & block claim verification
        blocks_payload = []
        for b in blocks:
            b_id = b.get("block_id", 1)
            text = b.get("text", "") or b.get("narration", "")
            vis = b.get("visual_prompt", "") or b.get("visual_cue", "")
            blocks_payload.append({"block_id": b_id, "text": text, "visual_prompt": vis})

            # 0. Deterministic Pillar 4 regional jurisdiction pre-check alongside live Gemini audit
            # (Church-and-State isolation: skip Pillar 4 regional check ONLY on explicitly isolated sponsor_bridge blocks)
            is_sponsor_bridge = bool(b.get("is_sponsor_bridge")) or str(b.get("block_type", "")).lower() == "sponsor_bridge"
            regional_markers = (
                "شركة عربية",
                "شركة مصرية",
                "شركة سعودية",
                "شركة إماراتية",
                "شركات عربية",
                "شركات مصرية",
                "رجل أعمال مصري",
                "رجل أعمال عربي",
            )
            if not is_sponsor_bridge and any(marker in text for marker in regional_markers):
                pillar_4_passed = False
                mandatory_edits.append(
                    f"Block {b_id} - Pillar 4 Violation: Case study references regional Arab/MENA entity; "
                    "restrict investigative breakdowns to global non-Arab corporations."
                )

            # 1. Defamation & CaseDossierModel citation cross-check
            verification = self.verify_factual_claim(text, case_dossier=resolved_dossier)
            if not verification.get("verified", True):
                flag = DefamationFlag(
                    block_id=b_id,
                    flagged_text=text[:120],
                    risk_level=str(verification.get("risk_level", "High")),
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

        # 3. Live Gemini Compliance Brain Audit (Egyptian boardroom vernacular, Pillar 4, factual accuracy, defamation risk)
        societal_value_passed = True
        dialect_passed = True
        llm_audit: Dict[str, Any] = {}
        if blocks_payload and not getattr(self.api_handler.rate_limiter, "test_mode", False) and self.api_handler.api_key:
            audit_prompt = f"""Audit this Hawadeet Business documentary script (`{script_id}`) rigorously.

SCRIPT BLOCKS:
{json.dumps(blocks_payload, ensure_ascii=False)}

Evaluate EVERY block against these strict standards:
1. Egyptian Boardroom Vernacular Flow ("عامية المثقفين"): Is the Arabic dignified executive prose without street slang or awkward phrasing?
2. Factual Accuracy & Defamation Risk: Does any block make unsubstantiated allegations of theft, fraud, or personal malice without citing audited filings? If so, flag it and write an objective Arabic neutralization referencing official regulatory disclosures ("الإفصاحات الرسمية").
3. Pillar 4 Jurisdiction Shield: Does the script investigate non-Arab global entities (PASS) OR target regional Arab/MENA entities/businessmen for critical investigation (FAIL - flag "Pillar 4 Violation")?
4. Societal Value Test: Does it illuminate genuine business economics, governance, or strategic analysis?

Return STRICTLY valid JSON:
{{
  "pillar_4_passed": true/false,
  "dialect_passed": true/false,
  "societal_value_passed": true/false,
  "egyptian_boardroom_flow_notes": "<concise assessment>",
  "defamation_risks": [
    {{
      "block_id": 1,
      "flagged_text": "<excerpt>",
      "risk_level": "High",
      "neutralized_rewrite": "<formal Arabic SEC/disclosure rewrite citing الإفصاحات الرسمية>",
      "regulatory_source": "https://www.sec.gov/edgar/searchedgar/companysearch"
    }}
  ],
  "mandatory_edits": ["<specific edit instruction if failed; prefix Pillar 4 failures with 'Pillar 4 Violation: ...'>"]
}}"""
            try:
                raw_audit = self.api_handler.call_gemini(
                    prompt=audit_prompt,
                    model=ModelTier.PRO.value,
                    system_instruction=self.system_prompt,
                )
                parsed_audit = skills._extract_json_payload(raw_audit)
                if isinstance(parsed_audit, dict):
                    llm_audit = parsed_audit
            except Exception as exc:
                logger.warning("Gemini compliance audit call failed (%s); falling back to local safeguards.", exc)

        if llm_audit:
            if llm_audit.get("pillar_4_passed") is False:
                pillar_4_passed = False
                mandatory_edits.append(
                    "Pillar 4 Violation: Case study targets regional Arab entity; restrict investigations to global non-Arab corporations."
                )
            if llm_audit.get("dialect_passed") is False:
                dialect_passed = False
            if llm_audit.get("societal_value_passed") is False:
                societal_value_passed = False

            existing_flagged_ids = {f.block_id for f in defamation_flags}
            for item in llm_audit.get("defamation_risks", []):
                if not isinstance(item, dict):
                    continue
                b_id = int(item.get("block_id", 1))
                if b_id not in existing_flagged_ids:
                    defamation_flags.append(
                        DefamationFlag(
                            block_id=b_id,
                            flagged_text=str(item.get("flagged_text", ""))[:120],
                            risk_level=str(item.get("risk_level", "High")),
                            neutralized_rewrite=str(
                                item.get("neutralized_rewrite")
                                or "بحسب الإفصاحات الرسمية المقدمة للجهات التنظيمية، واجهت الإدارة مراجعة رقابية."
                            ),
                            verified_regulatory_source=str(
                                item.get("regulatory_source") or "https://www.sec.gov/edgar/searchedgar/companysearch"
                            ),
                        )
                    )
                    existing_flagged_ids.add(b_id)

            for edit_note in llm_audit.get("mandatory_edits", []):
                if isinstance(edit_note, str) and edit_note.strip() and edit_note not in mandatory_edits:
                    mandatory_edits.append(edit_note.strip())

        # 4. Offline academic keyword safeguard if Gemini audit did not return a verdict
        full_text = " ".join([b.get("text", "") for b in blocks])
        if "societal_value_passed" not in llm_audit:
            academic_keywords = [
                "اقتصاديات", "حوكمة", "استراتيجية", "EBITDA", "هيكل", "قوائم", "نموذج",
                "vrio", "porter", "capital allocation", "unit economics", "تخصيص رأس المال",
            ]
            has_academic_depth = any(term in full_text.lower() for term in academic_keywords)
            if full_text and not has_academic_depth:
                societal_value_passed = False
                mandatory_edits.append("Enrich narrative with MBA/DBA academic framework to satisfy Societal Value Test.")

        # 5. Dialect Purity, Executive Dignity & Anti-AI Cliché Blacklist
        for b in blocks:
            b_id = b.get("block_id", 1)
            b_text = b.get("text", "") or b.get("narration", "")
            slang_hits = self.dialect_linter.scan_text(b_text)
            if slang_hits:
                dialect_passed = False
                slang_words = [h[0] for h in slang_hits]
                mandatory_edits.append(
                    f"Block {b_id}: Forbidden street slang detected ({', '.join(slang_words)}). Replace with elevated executive phrasing."
                )
            cliche_hits = self.check_ai_cliche_blacklist(b_text)
            if cliche_hits:
                dialect_passed = False
                mandatory_edits.append(
                    f"Block {b_id}: Banned AI-translated cliché detected ({', '.join(cliche_hits)}). Rewrite in authentic Egyptian عامية المثقفين."
                )

        # 5.5 Voice-DNA Integrity Verification (when YahyaVoiceDNA is provided)
        voice_dna_integrity = self.check_voice_dna_integrity(full_text, resolved_voice_dna)
        self.last_voice_dna_integrity = voice_dna_integrity
        if voice_dna_integrity.get("checked") and not voice_dna_integrity.get("passed"):
            mandatory_edits.append(
                "Voice-DNA Integrity Failure: Weave Yahya's signature_metaphor_ar and at least 2 verbatim_punchlines into the script "
                f"({'; '.join(voice_dna_integrity.get('missing_elements', []))})."
            )

        # Master Gate approval: Approved ONLY if zero high-risk defamation flags, compliant Fair Use, societal value passed, Pillar 4 passed, dialect clean, and Voice-DNA intact
        is_approved = (
            (len(defamation_flags) == 0)
            and open_source_broll
            and static_slideshow_portraits
            and societal_value_passed
            and pillar_4_passed
            and dialect_passed
            and voice_dna_integrity.get("passed", True)
        )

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

    def generate_year_1_compliance_plan(self, output_path: Optional[str] = None) -> str:
        """Load or write the comprehensive Year 1 Quality, Legal Compliance & Reputational Defense Plan."""
        plan_path = Path(output_path or "docs/guardian_compliance_plan.md")
        if plan_path.exists():
            return plan_path.read_text(encoding="utf-8")
        return "# The Guardian Year 1 Quality, Legal Compliance & Reputational Defense Plan"
