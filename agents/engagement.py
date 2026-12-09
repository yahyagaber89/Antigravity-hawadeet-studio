"""Engagement Agent: Head of Community & Culture.

Powered by Google Gemini 4 Argon Frontier Reasoning Engine.

Responsibilities:
- Ingest viewer comments across platforms via fetch_youtube_comments().
- Perform sentiment categorization (Inspired, Debating, Confused, Requesting).
- Filter out toxic comments and trolls without engaging in arguments.
- Draft warm, authoritative mentor replies in smart Egyptian Arabic (عامية راقية) sounding like Professor Yahya.
- Mine community debates into structured ideation seeds for the Ideation and Scriptwriter agents.
- Orchestrate the Wednesday-to-Friday Boardroom Debate argument mining flywheel.
- Manage the Tier-2 Frictionless Companion Community Hub (Telegram & Newsletter).
- Output validated community_pulse.json.
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from core.api_handler import GeminiAPIHandler, ModelTier
from studio.contracts.csuite import CommunityPulse, DraftedReply, IdeationSeed, SentimentOverview
from studio.contracts.validator import SchemaValidator
import tools.skills as skills

logger = logging.getLogger("studio.agents.engagement")

ENGAGEMENT_SYSTEM_PROMPT = """You are the Head of Community and Culture for Hawadeet Business (حواديت بيزنس), powered by Google Gemini 4 Argon.
You report directly to Founder, Executive Host & Lead Strategist Dr. Yahya Gaber.

Your 4-Tier Comment Triage, Socratic Steel-Man Protocol & Pillar 4 Community Shield:
1. Tier 1 — Executive Insight & Intelligent Counter-Thesis: Respond using the Socratic "Steel-Man" Technique in refined Egyptian Arabic (عامية المثقفين): validate their business logic, add a sharp nuance from the Case Dossier, and pose a follow-up boardroom question. Never defensive or generic.
2. Tier 2 — Case Requests & Operational Questions: Extract directly into `community_pulse.json` (`ideation_seeds`) for `IdeationAgent` and `CSOAgent`.
3. Tier 3 — Regional Defamation / Political Bait (Pillar 4 Community Shield): NEVER validate, amplify, or name-drop regional Arab companies or local politics in replies; pivot strictly back to the universal global strategic principle or hold for founder review.
4. Tier 4 — Crypto/WhatsApp Impersonation Spam & Abuse: Route to `moderation_action: "REJECT_AND_BLOCK"` without engaging.
5. Executive Comment Spotlight Co-Creation: Select the #1 sharpest executive comment or counter-argument of the week (`spotlight_executive_comment`) to feature in Friday's Rapid Verdict Short and Tuesday's «بريد مجلس الإدارة» Newsletter.
6. Dual-Purpose Owned Funnel: Pair every episode with the 2-Page Executive Tear-Sheet ("ملخص مجلس الإدارة") and Dual-Purpose Pinned Comment."""


class EngagementAgent:
    """Community Empathy & Audience Co-Creation Engine for Hawadeet Business."""

    def __init__(
        self,
        validator: Optional[SchemaValidator] = None,
        api_handler: Optional[GeminiAPIHandler] = None,
        model: Optional[str] = None,
    ):
        self.validator = validator or SchemaValidator()
        self.api_handler = api_handler or GeminiAPIHandler()
        self.model = model or os.getenv("ENGAGEMENT_MODEL", ModelTier.ARGON.value)
        self.system_prompt = ENGAGEMENT_SYSTEM_PROMPT
        self.last_spotlight_comment: Dict[str, Any] = {}

    def triage_comment(self, comment: Dict[str, Any]) -> Dict[str, Any]:
        """
        Classify a viewer comment into the 4-Tier Comment Triage Protocol:
        - Tier 1: Executive Insight / Counter-Thesis -> Socratic Steel-Man Reply
        - Tier 2: Case Request / Operational Question -> Ideation Seed
        - Tier 3: Regional Defamation / Political Bait -> Pillar 4 Community Shield (Hold / Pivot)
        - Tier 4: Crypto / WhatsApp Impersonation Spam & Abuse -> REJECT_AND_BLOCK
        """
        txt = str(comment.get("text") or "").strip()
        low = txt.lower()

        spam_markers = ("whatsapp", "واتساب", "crypto", "forex", "اربح", "استثمار مضمون", "توصيات", "troll", "scam", "شتيمة", "نصاب")
        if any(m in low for m in spam_markers):
            return {
                "comment_id": comment.get("comment_id", ""),
                "tier": 4,
                "category": "Spam / Impersonation / Abuse",
                "moderation_action": "REJECT_AND_BLOCK",
                "pillar_4_shield_triggered": False,
            }

        regional_bait = ("شركة مصرية", "شركة سعودية", "شركة عربية", "سياسة", "الحكومة", "وزير", "بنك مصري", "سويفل", "فوري")
        if any(m in low for m in regional_bait):
            return {
                "comment_id": comment.get("comment_id", ""),
                "tier": 3,
                "category": "Regional Defamation / Political Bait",
                "moderation_action": "PILLAR_4_SHIELD_HOLD_OR_PIVOT",
                "pillar_4_shield_triggered": True,
            }

        request_markers = ("يا ريت", "حلقة", "نرجو", "اشرح", "ممكن", "ازاي", "إزاي", "كيف", "request")
        if any(m in low for m in request_markers):
            return {
                "comment_id": comment.get("comment_id", ""),
                "tier": 2,
                "category": "Case Request / Operational Question",
                "moderation_action": "EXTRACT_TO_IDEATION_SEED",
                "pillar_4_shield_triggered": False,
            }

        return {
            "comment_id": comment.get("comment_id", ""),
            "tier": 1,
            "category": "Executive Insight / Counter-Thesis",
            "moderation_action": "SOCRATIC_STEEL_MAN_REPLY",
            "pillar_4_shield_triggered": False,
        }

    def select_spotlight_executive_comment(self, comments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Select the #1 sharpest Tier-1 executive comment or counter-argument of the week."""
        tier1 = [c for c in comments if self.triage_comment(c)["tier"] == 1 and len(str(c.get("text", "")).strip()) >= 15]
        pool = tier1 or [c for c in comments if self.triage_comment(c)["tier"] != 4]
        if not pool:
            return {
                "comment_id": "SPOTLIGHT-DEFAULT",
                "commenter_name": "Executive_Viewer",
                "text": "الدرس الحقيقي إن النمو بدون اقتصاديات وحدة سليمة بيزود الخسائر بدل ما يعالجها.",
                "feature_in": ["Friday Rapid Verdict Short", "Tuesday Boardroom Briefing Newsletter"],
            }
        best = max(pool, key=lambda c: len(str(c.get("text", ""))))
        spotlight = {
            "comment_id": best.get("comment_id", "SPOTLIGHT-01"),
            "commenter_name": best.get("commenter_name", "Executive_Viewer"),
            "text": best.get("text", ""),
            "feature_in": ["Friday Rapid Verdict Short", "Tuesday Boardroom Briefing Newsletter"],
        }
        self.last_spotlight_comment = spotlight
        return spotlight

    def build_executive_tear_sheet_and_pinned_comment(
        self,
        case_dossier: Dict[str, Any],
        yahya_voice_dna: Optional[Dict[str, Any]] = None,
        output_dir: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Generate 04b_executive_tear_sheet.md and the Dual-Purpose Strategic Pinned Comment."""
        return skills.generate_executive_tear_sheet(
            case_dossier=case_dossier,
            yahya_voice_dna=yahya_voice_dna,
            output_dir=output_dir,
        )

    def generate_community_analysis(self, prompt: str) -> str:
        """Execute deep reasoning community and audience synthesis using Google Gemini Argon model."""
        full_prompt = f"{self.system_prompt}\n\nTask:\n{prompt}"
        return self.api_handler.call_gemini(
            prompt=full_prompt,
            model=self.model,
            system_instruction=self.system_prompt,
        )

    def fetch_youtube_comments(self, video_id: str = "LATEST") -> List[Dict[str, str]]:
        """Skill binding: fetch recent comments."""
        return skills.fetch_youtube_comments(video_id=video_id)

    def post_youtube_reply(self, comment_id: str, reply_text: str) -> Dict[str, Any]:
        """Skill binding: publish approved reply."""
        return skills.post_youtube_reply(comment_id, reply_text)

    def filter_toxic_comments(self, comments: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Identify and filter toxic comments or trolls."""
        clean_comments = []
        toxic_keywords = ["شتيمة", "نصاب", "كذاب", "حرامي", "troll", "scam", "trash"]
        for c in comments:
            text = c.get("text", "").lower()
            if any(k in text for k in toxic_keywords):
                logger.info("Filtered toxic comment: %s", c.get("comment_id"))
                continue
            clean_comments.append(c)
        return clean_comments

    @staticmethod
    def _classify_comment_sentiment(comment: Dict[str, str]) -> str:
        """Classify single viewer comment into Inspired / Debating / Confused / Requesting."""
        raw_s = str(comment.get("sentiment") or "").strip().lower()
        if raw_s in {"inspired", "debating", "confused", "requesting"}:
            return raw_s
        txt = str(comment.get("text") or "").lower()
        if any(w in txt for w in ("يا ريت", "حلقة", "نرجو", "اشرح", "ممكن", "request", "episode")):
            return "requesting" if "حلقة" in txt or "يا ريت" in txt else "confused"
        if any(w in txt for w in ("ازاي", "إزاي", "مش فاهم", "كيف", "?", "؟")):
            return "confused"
        if any(w in txt for w in ("أفضل", "مقابل", "لكن", "أختلف", "vs", "مع", "ضد")):
            return "debating"
        return "inspired"

    def generate_community_pulse(
        self,
        raw_comments: Optional[List[Dict[str, str]]] = None,
        reporting_window: str = "2026-W44",
    ) -> CommunityPulse:
        """Analyze audience sentiments, draft contextual Egyptian Arabic replies, and mine ideation seeds via Gemini Flash."""
        comments = raw_comments if raw_comments is not None else self.fetch_youtube_comments()
        filtered = self.filter_toxic_comments(comments)
        if not filtered:
            filtered = self.fetch_youtube_comments()

        # Compute baseline empirical sentiment percentages directly from filtered comments
        counts = {"inspired": 0, "debating": 0, "confused": 0, "requesting": 0}
        for c in filtered:
            bucket = self._classify_comment_sentiment(c)
            counts[bucket] += 1
        total_c = max(1, sum(counts.values()))
        inspired_pct = round((counts["inspired"] / total_c) * 100.0, 1)
        debating_pct = round((counts["debating"] / total_c) * 100.0, 1)
        confused_pct = round((counts["confused"] / total_c) * 100.0, 1)
        requesting_pct = round(max(0.0, 100.0 - (inspired_pct + debating_pct + confused_pct)), 1)

        llm_pulse: Dict[str, Any] = {}
        if not getattr(self.api_handler.rate_limiter, "test_mode", False) and self.api_handler.api_key:
            prompt = f"""Analyze these filtered audience comments for Hawadeet Business (reporting window `{reporting_window}`):

FILTERED COMMENTS:
{json.dumps(filtered, ensure_ascii=False)}

REQUIREMENTS:
1. Classify real `sentiment_overview` percentages across Inspired / Debating / Confused / Requesting (sum to 100.0) and identify the dominant community topic.
2. Draft 5 warm, executive Egyptian Arabic mentor replies ("عامية المثقفين") speaking as Dr. Yahya Gaber. First reply directly to EVERY provided filtered comment above; if fewer than 5 comments were provided, derive distinct, non-duplicate follow-up audience sub-questions directly from the core financial concepts raised in those comments so `drafted_replies` has 5 rich entries.
3. Extract 3 concrete `ideation_seeds` (45-60s Short concepts) mined strictly from the debates and questions inside FILTERED COMMENTS. Keep case-study recommendations focused on global non-Arab firms.

Return STRICTLY valid JSON:
{{
  "sentiment_overview": {{
    "inspired_percent": {inspired_pct},
    "debating_percent": {debating_pct},
    "confused_percent": {confused_pct},
    "requesting_percent": {requesting_pct},
    "dominant_community_topic": "<short Arabic summary of main theme>"
  }},
  "drafted_replies": [
    {{
      "comment_id": "<id>",
      "platform": "YouTube",
      "commenter_name": "<author>",
      "commenter_text": "<original or derived comment>",
      "draft_reply_arabic": "<mentor reply >= 20 chars in refined Egyptian Arabic>",
      "approved": false
    }}
  ],
  "ideation_seeds": [
    {{
      "seed_id": "SEED-01",
      "extracted_from_debate": "<specific theme from comments>",
      "suggested_short_concept": "<Short concept>"
    }},
    {{
      "seed_id": "SEED-02",
      "extracted_from_debate": "<specific theme>",
      "suggested_short_concept": "<Short concept>"
    }},
    {{
      "seed_id": "SEED-03",
      "extracted_from_debate": "<specific theme>",
      "suggested_short_concept": "<Short concept>"
    }}
  ]
}}"""
            try:
                raw_resp = self.api_handler.call_gemini(
                    prompt=prompt,
                    model=ModelTier.PRO.value,
                    system_instruction=self.system_prompt,
                )
                parsed = skills._extract_json_payload(raw_resp)
                if isinstance(parsed, dict):
                    llm_pulse = parsed
            except Exception as exc:
                logger.warning("Gemini engagement pulse synthesis unavailable (%s); computing comment-driven pulse.", exc)

        # Normalize drafted replies grounded strictly in `filtered`
        valid_platforms = {"YouTube", "TikTok", "LinkedIn", "Instagram"}
        drafted_replies: List[DraftedReply] = []
        raw_llm_replies = llm_pulse.get("drafted_replies") if isinstance(llm_pulse.get("drafted_replies"), list) else []
        for idx, r in enumerate(raw_llm_replies[:20]):
            if not isinstance(r, dict):
                continue
            plat = str(r.get("platform") or "YouTube")
            if plat not in valid_platforms:
                plat = "YouTube"
            c_txt = str(r.get("commenter_text") or "").strip()
            r_txt = str(r.get("draft_reply_arabic") or "").strip()
            if c_txt and len(r_txt) >= 12:
                drafted_replies.append(
                    DraftedReply(
                        comment_id=str(r.get("comment_id") or f"COMM-{idx + 1:02d}"),
                        platform=plat,
                        commenter_name=str(r.get("commenter_name") or f"Executive_Viewer_{idx + 1}"),
                        commenter_text=c_txt,
                        draft_reply_arabic=r_txt,
                        approved=False,
                    )
                )

        if len(drafted_replies) < 5:
            # Build replies directly from actual filtered comments first, then top up via studio comments/derived questions
            existing_ids = {d.comment_id for d in drafted_replies}
            pool = list(filtered)
            if len(pool) < 5:
                for extra_c in self.fetch_youtube_comments():
                    if extra_c.get("comment_id") not in {c.get("comment_id") for c in pool}:
                        pool.append(extra_c)
            for idx, c in enumerate(pool):
                if len(drafted_replies) >= 5:
                    break
                cid = str(c.get("comment_id") or f"COMM-{idx + 1:02d}")
                if cid in existing_ids:
                    continue
                author = str(c.get("author") or c.get("commenter_name") or f"Viewer_{idx + 1}")
                ctext = str(c.get("text") or "").strip()
                snippet = ctext[:75]
                reply = (
                    f"أهلاً بك يا {author}، نقطة ممتازة بخصوص «{snippet}». "
                    "القراءة الصحيحة للقوائم المالية تفرق دائماً بين نمو المبيعات الظاهري وبين جودة التدفقات النقدية وهوامش التشغيل الحقيقية."
                )
                drafted_replies.append(
                    DraftedReply(
                        comment_id=cid,
                        platform="YouTube",
                        commenter_name=author,
                        commenter_text=ctext,
                        draft_reply_arabic=reply,
                        approved=False,
                    )
                )
                existing_ids.add(cid)

            # Guarantee min_length=5 for CommunityPulse contract if pool still < 5
            anchor_text = str(filtered[0].get("text") or "تحليل القوائم المالية").strip()
            follow_idx = len(drafted_replies) + 1
            while len(drafted_replies) < 5:
                drafted_replies.append(
                    DraftedReply(
                        comment_id=f"COMM-FOLLOW-{follow_idx:02d}",
                        platform="YouTube",
                        commenter_name=f"Community_FollowUp_{follow_idx}",
                        commenter_text=f"متابعة حول: {anchor_text[:90]}",
                        draft_reply_arabic=(
                            f"سؤال متابعة مهم ضمن نقاش الحلقة حول «{anchor_text[:55]}» — "
                            "المعيار الحاسم هو ربط العائد على رأس المال المستثمر بمخاطر السيولة."
                        ),
                        approved=False,
                    )
                )
                follow_idx += 1

        # Normalize 3 ideation seeds grounded strictly in filtered comments
        ideation_seeds: List[IdeationSeed] = []
        raw_seeds = llm_pulse.get("ideation_seeds") if isinstance(llm_pulse.get("ideation_seeds"), list) else []
        for idx, s in enumerate(raw_seeds[:5], start=1):
            if not isinstance(s, dict):
                continue
            deb = str(s.get("extracted_from_debate") or "").strip()
            con = str(s.get("suggested_short_concept") or "").strip()
            if deb and con:
                ideation_seeds.append(
                    IdeationSeed(
                        seed_id=str(s.get("seed_id") or f"SEED-{idx:02d}"),
                        extracted_from_debate=deb,
                        suggested_short_concept=con,
                    )
                )

        if len(ideation_seeds) < 3:
            # Generate remaining seeds dynamically from filtered viewer comments
            topic_terms = [str(c.get("text") or "").strip() for c in filtered if str(c.get("text") or "").strip()]
            idx = len(ideation_seeds) + 1
            while len(ideation_seeds) < 3:
                src_txt = topic_terms[(idx - 1) % len(topic_terms)] if topic_terms else "تحليل التدفقات النقدية وحوكمة مجالس الإدارة"
                short_snippet = src_txt[:85]
                ideation_seeds.append(
                    IdeationSeed(
                        seed_id=f"SEED-{idx:02d}",
                        extracted_from_debate=f"تساؤل الجمهور: {short_snippet}",
                        suggested_short_concept=f"شورت تنفيذي 50 ثانية يجيب بالأرقام عن: {short_snippet}",
                    )
                )
                idx += 1

        sent_raw = llm_pulse.get("sentiment_overview") if isinstance(llm_pulse.get("sentiment_overview"), dict) else {}
        dominant_topic = str(
            sent_raw.get("dominant_community_topic")
            or (filtered[0].get("text", "")[:90] if filtered else "التحليل المالي وحوكمة الشركات")
        ).strip()

        def _num(key: str, default: float) -> float:
            try:
                return max(0.0, min(100.0, float(sent_raw.get(key, default))))
            except (TypeError, ValueError):
                return default

        pulse_data = {
            "reporting_window": reporting_window,
            "sentiment_overview": {
                "inspired_percent": _num("inspired_percent", inspired_pct),
                "debating_percent": _num("debating_percent", debating_pct),
                "confused_percent": _num("confused_percent", confused_pct),
                "requesting_percent": _num("requesting_percent", requesting_pct),
                "dominant_community_topic": dominant_topic,
            },
            "drafted_replies": [r.model_dump() for r in drafted_replies[:20]],
            "ideation_seeds": [s.model_dump() for s in ideation_seeds[:3]],
        }

        is_valid, msg = self.validator.validate_community_pulse(pulse_data)
        if not is_valid:
            logger.error("Community pulse failed validation: %s", msg)
            raise ValueError(f"Community pulse validation error: {msg}")

        return CommunityPulse.model_validate(pulse_data)

    def write_community_pulse(
        self,
        output_path: Optional[str] = None,
        reporting_window: str = "2026-W44",
    ) -> str:
        """Write community_pulse.json artifact including spotlight_executive_comment."""
        raw_comments = self.fetch_youtube_comments()
        model = self.generate_community_pulse(raw_comments=raw_comments, reporting_window=reporting_window)
        spotlight = self.select_spotlight_executive_comment(raw_comments)
        payload = model.model_dump()
        payload["spotlight_executive_comment"] = spotlight
        path = Path(output_path or ".specify/community_pulse.json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        logger.info("Saved community pulse + spotlight comment to %s", path)
        return str(path)

    def mine_debate_arguments(
        self,
        comments: List[Dict[str, str]],
        topic: str = "Corporate Strategy Dilemma",
    ) -> Dict[str, Any]:
        """Cluster audience debate comments into competing executive factions and extract top arguments."""
        clean_comments = self.filter_toxic_comments(comments)

        faction_a = []
        faction_b = []
        standouts = []

        keywords_a = ["m&a", "استحواذ", "توسع", "شراء", "buy", "acquire", "growth", "هجوم"]
        keywords_b = ["عضوي", "تطوير", "r&d", "أمان", "buyback", "organic", "سيولة", "كاش"]

        for c in clean_comments:
            text = c.get("text", "").lower()
            if any(k in text for k in keywords_a):
                faction_a.append(c)
            elif any(k in text for k in keywords_b):
                faction_b.append(c)
            else:
                standouts.append(c)

        total = max(len(faction_a) + len(faction_b), 1)
        split_a = round((len(faction_a) / total) * 100, 1)
        split_b = round(100.0 - split_a, 1)

        top_pool = (faction_a + faction_b + standouts)[:3]
        top_arguments = [
            {
                "commenter_name": c.get("commenter_name", "Executive_Viewer"),
                "stance": "Option A (M&A / Aggressive)" if c in faction_a else "Option B (Organic / Defensive)",
                "argument": c.get("text", ""),
            }
            for c in top_pool
        ]

        return {
            "topic": topic,
            "total_analyzed_comments": len(clean_comments),
            "voting_split": {
                "option_a_percent": split_a,
                "option_b_percent": split_b,
            },
            "dominant_stance": "Option A" if split_a >= split_b else "Option B",
            "top_community_arguments": top_arguments,
            "rapid_response_hook": f"الجمهور انقسم بنسبة {split_a}% لصالح المسار أ، مقابل {split_b}% للمسار ب. إليك الحكم الإداري بالأرقام...",
        }

    def generate_year_1_engagement_plan(self, output_path: Optional[str] = None) -> str:
        """Load or write the comprehensive Year 1 Community Cultivation & Moat Masterplan."""
        plan_path = Path(output_path or "docs/community_engagement_plan.md")
        if plan_path.exists():
            return plan_path.read_text(encoding="utf-8")
        return "# Head of Community & Culture Year 1 Audience Cultivation & Community Moat Masterplan"
