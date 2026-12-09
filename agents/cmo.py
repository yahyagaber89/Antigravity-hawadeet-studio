"""CMO Agent: Chief Marketing Officer & Lead Distribution Engine.

Responsibilities:
- Atomize approved masterclass scripts into a synchronized marketing calendar (marketing_calendar.json).
- Format-specific atomization: LinkedIn 5-slide carousels, Twitter 5-part threads, Facebook video teasers, newsletter essays.
- Synchronize social post timestamps with the 5 weekday shorts.
- Bind skills: post_to_linkedin, post_to_twitter, generate_image_assets.
- Benchmark competitor packaging and emit competitor_marketing_report.md.
"""

from __future__ import annotations

import datetime
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import os
from core.api_handler import GeminiAPIHandler, ModelTier
from core.exemplar_loader import ExemplarLoader
from studio.contracts.csuite import MarketingCalendar, SocialPost
from studio.contracts.validator import SchemaValidator
import tools.skills as skills

logger = logging.getLogger("studio.agents.cmo")

CMO_SYSTEM_PROMPT = """You are the Chief Marketing Officer (CMO) and Lead Brand Growth Strategist for Hawadeet Business (حواديت بيزنس), powered by Google Gemini 4 Argon.
You report directly to Founder, Executive Host & Lead Strategist Dr. Yahya Gaber.

Your Strategic Principles:
1. Category Design: Establish Hawadeet Business not as a generic YouTube channel, but as the creator and sole owner of the 'Forensic Executive Edutainment' category in the MENA region.
2. Founder Brand Elevation: Position Dr. Yahya Gaber as the premier Strategic Management Consultant and Corporate Advisor, with Enterprise Digital Transformation as his flagship specialty.
3. Dual-Track Funnel Execution:
   - Track A (Young Builders & Founders): High-energy mystery hooks, accessible unit economics, and 3+2 vertical short-form velocity to drive YouTube watch time and viral reach.
   - Track B (C-Suite Leaders & Directors): Peer-to-peer LinkedIn carousels, boardroom governance dissections, and high-status brand equity to build the inbound consulting pipeline.
4. Phased Monetization Discipline: Months 1-6 zero selling, zero sponsored plugs, pure trust accumulation; Months 7-12+ selective, category-exclusive B2B alliances from a position of market strength.
5. Tiered Content Marketing: Market the main YouTube masterclasses as thrilling, cinema-grade corporate mysteries; position technical financial models and SEC filings as frictionless companion downloads.
6. Absolute Rigor: Flank competitors (Al-Daheeh, Droos Online) by replacing theatrical comedy with executive dignity, authentic balance sheet artifacts, and audited global corporate realities.
7. Anti-Generic Social Policy: Never publish clichéd motivational quotes or superficial listicle tips ('5 tips for CEOs'). Exclusively publish contrarian boardroom teardowns, balance sheet autopsies, and strategic management frameworks.
8. The Boardroom Debate & Rapid Verdict Engine: Every Wednesday, launch a high-stakes trending corporate dilemma poll across LinkedIn, X, and YouTube Community. Mine audience arguments and supply Dr. Yahya with a 60-90 second 'Founder Verdict' rapid reaction video outline on Friday."""


class CMOAgent:
    """Omnichannel Syndication & Audience Expansion Engine for Hawadeet Business."""

    def __init__(
        self,
        validator: Optional[SchemaValidator] = None,
        api_handler: Optional[GeminiAPIHandler] = None,
        model: Optional[str] = None,
        designer_agent: Optional[Any] = None,
    ):
        self.validator = validator or SchemaValidator()
        self.api_handler = api_handler or GeminiAPIHandler()
        self.model = model or os.getenv("CMO_MODEL", ModelTier.ARGON.value)
        self.designer_agent = designer_agent
        self.system_prompt = CMO_SYSTEM_PROMPT
        self.exemplar_loader = ExemplarLoader()

    def _get_designer_agent(self) -> Any:
        """Lazy load DesignerAgent to prevent circular imports."""
        if self.designer_agent is None:
            try:
                from agents.designer_agent import DesignerAgent
                self.designer_agent = DesignerAgent(api_handler=self.api_handler)
            except Exception as exc:
                logger.warning("Could not initialize DesignerAgent: %s", exc)
        return self.designer_agent

    def generate_marketing_analysis(self, prompt: str) -> str:
        """Execute deep reasoning marketing synthesis using Google Gemini Argon model."""
        full_prompt = f"{self.system_prompt}\n\nTask:\n{prompt}"
        return self.api_handler.call_gemini(
            prompt=full_prompt,
            model=self.model,
            system_instruction=self.system_prompt,
        )

    def post_to_linkedin(self, content: str, carousel_slides: Optional[List[str]] = None) -> Dict[str, Any]:
        """Skill binding: publish executive carousel or article to LinkedIn."""
        return skills.post_to_linkedin(content, carousel_slides=carousel_slides)

    def post_to_twitter(self, thread_tweets: List[str]) -> Dict[str, Any]:
        """Skill binding: publish synchronized thread to X/Twitter."""
        return skills.post_to_twitter(thread_tweets)

    def generate_image_assets(self, prompt: str) -> Dict[str, Any]:
        """Skill binding: generate or retrieve verified open-source static visual graphic."""
        return skills.generate_image_assets(prompt)

    @staticmethod
    def _week_schedule_timestamps(campaign_week: str) -> List[str]:
        """Compute Monday/Tuesday/Wednesday/Friday ISO UTC timestamps dynamically from campaign_week."""
        try:
            year_s, week_s = campaign_week.split("-W")
            mon = datetime.date.fromisocalendar(int(year_s), int(week_s), 1)
        except Exception:
            today = datetime.date.today()
            mon = today - datetime.timedelta(days=today.weekday())
        return [
            f"{mon.isoformat()}T13:00:00Z",
            f"{mon.isoformat()}T15:00:00Z",
            f"{(mon + datetime.timedelta(days=1)).isoformat()}T13:00:00Z",
            f"{(mon + datetime.timedelta(days=3)).isoformat()}T08:00:00Z",
        ]

    def generate_marketing_calendar(
        self,
        script_data: Dict[str, Any],
        campaign_week: str = "2026-W44",
        main_episode_title: Optional[str] = None,
    ) -> MarketingCalendar:
        """Atomize approved script into synchronized multi-platform marketing calendar using Gemini Argon."""
        title = main_episode_title or script_data.get("title") or "تحليل حوكمة الشركات | Business حواديت"
        hook_text = str(script_data.get("hook") or "")
        blocks = script_data.get("blocks") or script_data.get("acts") or []
        block_snippets = " | ".join(
            str(b.get("text") or b.get("narration") or b.get("summary") or "")[:140]
            for b in (blocks[:4] if isinstance(blocks, list) else [])
            if isinstance(b, dict)
        ).strip(" |")
        script_summary = f"Title: {title}\nHook: {hook_text}\nKey Script Excerpts: {block_snippets}".strip()

        ts_list = self._week_schedule_timestamps(campaign_week)
        llm_posts: List[Dict[str, Any]] = []

        if not getattr(self.api_handler.rate_limiter, "test_mode", False) and self.api_handler.api_key:
            prompt = f"""Atomize this Hawadeet Business episode script into a synchronized 7-day YouTube, LinkedIn, X/Twitter, and Newsletter launch schedule for week `{campaign_week}` (4 coordinated social campaign entries).

EPISODE DATA:
{script_summary}

REQUIREMENTS:
- Exactly 4 items spanning the 7-day launch window covering platforms: "LinkedIn" (post_format: "5_Slide_Carousel", related_short_id: "SHORT_2"), "X_Twitter" (post_format: "Thread", related_short_id: "SHORT_2"), "Facebook" (post_format: "Video_Teaser", related_short_id: "SHORT_3"), and "Newsletter" (post_format: "Deep_Dive_Essay", related_short_id: "None").
- Coordinate each post cleanly with YouTube main release and weekday Shorts hooks from the script.
- Write authoritative Egyptian boardroom Arabic ("عامية المثقفين") tailored strictly to `{title}` and its actual script content. No generic clichés.
- Use scheduled timestamps across the week: {ts_list}

Return STRICTLY valid JSON:
{{
  "social_campaigns": [
    {{
      "platform": "LinkedIn",
      "post_format": "5_Slide_Carousel",
      "content_copy": "<Arabic carousel copy referencing the episode>",
      "hashtags": ["#حواديت_بيزنس", "#إدارة_أعمال"],
      "scheduled_timestamp": "{ts_list[0]}",
      "related_short_id": "SHORT_2"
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
                if isinstance(parsed, dict) and isinstance(parsed.get("social_campaigns"), list):
                    llm_posts = parsed["social_campaigns"]
            except Exception as exc:
                logger.warning("Gemini CMO calendar synthesis unavailable (%s); building script-derived calendar.", exc)

        default_specs = [
            ("LinkedIn", "5_Slide_Carousel", ts_list[0], "SHORT_2", f"قراءة استراتيجية في ملف «{title}»: {block_snippets[:120] or 'تشريح هيكلي لأرقام الحوكمة وتخصيص رأس المال.'}"),
            ("X_Twitter", "Thread", ts_list[1], "SHORT_2", f"ثريد تنفيذي (1/5) عن «{title}»: {hook_text[:120] or block_snippets[:120] or 'أبرز نقاط التحول والانكسار المالي في الإفصاحات الرسمية.'}"),
            ("Facebook", "Video_Teaser", ts_list[2], "SHORT_3", f"مقطع تحليلي سريع من حلقة «{title}»: ماذا تكشف الأرقام بعيداً عن الضجيج الإعلامي؟"),
            ("Newsletter", "Deep_Dive_Essay", ts_list[3], "None", f"النشرة التنفيذية الأسبوعية: القصة الكاملة والدروس الاستراتيجية المستخلصة من ملف «{title}»."),
        ]

        valid_platforms = {"LinkedIn", "X_Twitter", "Facebook", "Instagram", "Newsletter"}
        valid_formats = {"5_Slide_Carousel", "Thread", "Video_Teaser", "Deep_Dive_Essay"}
        social_campaigns: List[Dict[str, Any]] = []

        for idx, (plat, fmt, default_ts, short_id, default_copy) in enumerate(default_specs):
            cand = next((p for p in llm_posts if isinstance(p, dict) and p.get("platform") == plat), None)
            if cand:
                c_plat = cand.get("platform") if cand.get("platform") in valid_platforms else plat
                c_fmt = cand.get("post_format") if cand.get("post_format") in valid_formats else fmt
                social_campaigns.append({
                    "platform": c_plat,
                    "post_format": c_fmt,
                    "content_copy": str(cand.get("content_copy") or default_copy).strip(),
                    "hashtags": [str(h) for h in (cand.get("hashtags") or ["#حواديت_بيزنس"])][:4],
                    "scheduled_timestamp": str(cand.get("scheduled_timestamp") or default_ts),
                    "related_short_id": str(cand.get("related_short_id") or short_id),
                })
            else:
                social_campaigns.append({
                    "platform": plat,
                    "post_format": fmt,
                    "content_copy": default_copy,
                    "hashtags": ["#إدارة_أعمال", "#حواديت_بيزنس"] if plat != "Newsletter" else [],
                    "scheduled_timestamp": default_ts,
                    "related_short_id": short_id,
                })

        calendar_data = {
            "campaign_week": campaign_week,
            "main_episode_title": title,
            "social_campaigns": social_campaigns,
        }

        is_valid, msg = self.validator.validate_marketing_calendar(calendar_data)
        if not is_valid:
            logger.error("Marketing calendar failed validation: %s", msg)
            raise ValueError(f"Marketing calendar validation error: {msg}")

        return MarketingCalendar.model_validate(calendar_data)

    def write_marketing_calendar(
        self,
        script_data: Dict[str, Any],
        campaign_week: str = "2026-W44",
        output_path: Optional[str] = None,
        auto_trigger_designer: bool = False,
    ) -> str:
        """Write marketing_calendar.json artifact and optionally trigger designer agent."""
        model = self.generate_marketing_calendar(script_data, campaign_week=campaign_week)
        path = Path(output_path or ".specify/marketing_calendar.json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(model.model_dump_json(indent=2), encoding="utf-8")
        logger.info("Saved marketing calendar to %s", path)

        if auto_trigger_designer:
            self.approve_marketing_calendar(calendar_path=str(path), script_data=script_data)

        return str(path)

    def approve_marketing_calendar(
        self,
        calendar_path: Optional[str] = None,
        script_data: Optional[Dict[str, Any]] = None,
        notify_telegram: bool = True,
    ) -> Dict[str, Any]:
        """Approve marketing calendar and trigger Designer Agent visual production pipeline.

        Whenever marketing_calendar.json is approved:
        - Automatically generates YouTube Thumbnail A/B variants.
        - Automatically generates 5-slide LinkedIn Carousel PNGs.
        - Dispatches preview images to CEO Dr. Yahya via Dida on Telegram.
        """
        c_path = Path(calendar_path or ".specify/marketing_calendar.json")
        cal_data: Dict[str, Any] = {}
        if c_path.exists():
            try:
                cal_data = json.loads(c_path.read_text(encoding="utf-8"))
            except Exception as e:
                logger.warning("Failed reading marketing calendar %s: %s", c_path, e)

        episode_title = (
            cal_data.get("main_episode_title")
            or (script_data.get("title") if script_data else None)
            or "تشريح انهيار أسهم التكنولوجيا | Business حواديت"
        )

        designer = self._get_designer_agent()
        if not designer:
            return {"status": "error", "error": "Designer agent not available"}

        logger.info("Marketing calendar approved. Triggering Designer Agent for: %s", episode_title)

        # 1. Generate YouTube Thumbnails A/B
        thumbnail_paths = designer.generate_youtube_thumbnails(
            topic=episode_title,
            script_data=script_data or {"title": episode_title, "subtitle": "Business حواديت"},
        )

        # 2. Extract LinkedIn carousel data if present
        linkedin_slides = None
        for campaign in cal_data.get("social_campaigns", []):
            if campaign.get("platform") == "LinkedIn" and "Carousel" in campaign.get("post_format", ""):
                # Custom slides could be generated or use default high-impact curriculum
                break

        # 3. Generate 5-slide LinkedIn Carousel
        carousel_paths = designer.generate_linkedin_carousel(
            slides_data=linkedin_slides,
            topic=episode_title,
        )

        # 4. Dispatch previews to CEO via Dida on Telegram
        dispatch_res = {}
        if notify_telegram:
            dispatch_res = designer.dispatch_previews_to_ceo(
                thumbnail_paths=thumbnail_paths,
                carousel_paths=carousel_paths,
                topic=episode_title,
            )

        return {
            "status": "approved",
            "calendar_path": str(c_path),
            "episode_title": episode_title,
            "thumbnails": thumbnail_paths,
            "carousel_slides": carousel_paths,
            "telegram_dispatch": dispatch_res,
        }

    def generate_competitor_marketing_report(
        self,
        output_path: Optional[str] = None,
        topic: Optional[str] = None,
    ) -> str:
        """Benchmark competitor packaging dynamically using scraped telemetry and Gemini Argon."""
        comp_stats = skills.scrape_competitor_stats()
        focus_topic = topic or "Global Corporate Governance & Tech Case Studies"
        report = ""

        if not getattr(self.api_handler.rate_limiter, "test_mode", False) and self.api_handler.api_key:
            prompt = f"""Write a concise Arabic Markdown executive report titled `# تقرير استخبارات التسويق والتغليف التنافسي | حواديت بيزنس` evaluating competitor packaging around `{focus_topic}`.

COMPETITOR TELEMETRY:
{json.dumps(comp_stats, ensure_ascii=False)}

Include sections:
1. تحليل أسلوب العرض والصور المصغرة (benchmarking Al-Daheeh, Droos Online, and المخبر الإقتصادي using their actual metrics above).
2. ميزة المحيط الأزرق لحواديت بيزنس (Blue Ocean Packaging Play grounded strictly in global non-Arab SEC corporate case studies)."""
            try:
                raw_report = self.api_handler.call_gemini(
                    prompt=prompt,
                    model=ModelTier.PRO.value,
                    system_instruction=self.system_prompt,
                )
                if raw_report and "تقرير استخبارات التسويق والتغليف التنافسي" in raw_report and "Al-Daheeh" in raw_report:
                    report = raw_report.strip()
            except Exception as exc:
                logger.warning("Gemini competitor report unavailable (%s); computing telemetry-backed report.", exc)

        if not report:
            comp_lines = "\n".join(
                f"- **{c['name']}** ({c['format']}): متوسط المشاهدات الشهرية `{c['monthly_views']:,}` بمتوسط مدة `{c['avg_duration_min']}` دقيقة."
                for c in comp_stats
            )
            report = f"""# تقرير استخبارات التسويق والتغليف التنافسي | حواديت بيزنس
**إعداد:** CMO Agent | **المحور البحثي:** {focus_topic}

---

## 1. تحليل أسلوب العرض والصور المصغرة (Thumbnail & Format Telemetry)
{comp_lines}

---

## 2. ميزة المحيط الأزرق لحواديت بيزنس (Blue Ocean Packaging Play)
- **الهوية البصرية:** التمسك بالخلفية الداكنة والرمادية الأنيقة مع بورتريه تنفيذي عالي التباين وبطاقات أرقام مستخلصة من الإفصاحات الرسمية.
- **صياغة العناوين:** الدمج بين الدقة الإدارية الأكاديمية ولغة الجذب التنفيذي الراقية لقضايا الشركات العالمية مثل: *«{focus_topic}»*.
- **التزامن الرقمي:** إطلاق ثريد X وكاروسيل LinkedIn بالتوازي مع نشر المقاطع القصيرة المرتبطة لرفع الزخم العضوي."""

        if output_path:
            path = Path(output_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(report.strip(), encoding="utf-8")

        return report.strip()

    def generate_year_1_marketing_plan(self, output_path: Optional[str] = None) -> str:
        """Load or write the comprehensive Year 1 Omnichannel Marketing & Audience Growth Plan."""
        plan_path = Path(output_path or "docs/cmo_marketing_plan.md")
        if plan_path.exists():
            return plan_path.read_text(encoding="utf-8")
        return "# CMO Year 1 Omnichannel Marketing & Audience Growth Plan"

    def generate_boardroom_inquiry(
        self,
        trending_topic: str,
        context: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Generate platform-tailored boardroom dilemma poll and debate prompt."""
        ctx_desc = context or "High-stakes corporate crossroads"
        return {
            "trending_topic": trending_topic,
            "dilemma_title": f"معضلة مجلس الإدارة: {trending_topic}",
            "core_question": f"لو كنت عضواً منتدباً بمجلس الإدارة في هذه اللحظة، أي مسار استراتيجي ستصوت لصالحه؟",
            "poll_options": [
                {"option_id": "OPT_A", "label": "المسار أ: الاستحواذ القوي والتوسع السريع (M&A)"},
                {"option_id": "OPT_B", "label": "المسار ب: تعزيز السيولة وإعادة شراء الأسهم (Buybacks / Organic R&D)"},
            ],
            "platforms": {
                "LinkedIn": {
                    "format": "Poll_With_Executive_Context",
                    "copy": (
                        f"معضلة حقيقية في إدارة رأس المال تواجه قيادات الأعمال اليوم بخصوص {trending_topic}.\n\n"
                        f"السياق: {ctx_desc}\n\n"
                        "السؤال لكل قائد تنفيذي وعضو مجلس إدارة: لو كنت تملك حق التصويت على تخصيص الفائض النقدي، "
                        "أيهما يحقق قيمة مستدامة للمساهمين على المدى الطويل؟ شاركنا حيثيات قرارك الإداري في التعليقات."
                    ),
                },
                "X_Twitter": {
                    "format": "Poll_Thread",
                    "copy": (
                        f"استطلاع تنفيذي: بخصوص {trending_topic}...\n"
                        "لو مكان الرئيس التنفيذي: هل تضخ الفائض النقدي في استحواذ هجومي أم تركز على الربحية العضوية؟ صوت واكتب تحليلك 👇"
                    ),
                },
                "YouTube_Community": {
                    "format": "Community_Poll",
                    "copy": (
                        f"معضلة الأسبوع في Business حواديت: {trending_topic}.\n"
                        "صوت الآن، ويحيى جابر هيسجل فيديو شورت يوم الجمعة يحلل آراءكم ويكشف إيه اللي بتقوله الأرقام والقوائم المالية المعتمدة!"
                    ),
                },
            },
            "scheduled_release": "Wednesday_13_00_Cairo",
        }

    def generate_rapid_verdict_brief(
        self,
        topic: str,
        poll_results: Dict[str, Any],
        top_arguments: List[Dict[str, str]],
    ) -> Dict[str, Any]:
        """Formulate a topic-specific 60-90 second rapid response video outline via Gemini Argon."""
        if "votes_a" in poll_results or "votes_b" in poll_results:
            va = float(poll_results.get("votes_a", 0.0) or 0.0)
            vb = float(poll_results.get("votes_b", 0.0) or 0.0)
            tot = va + vb
            split_a = round((va / tot) * 100.0, 1) if tot > 0 else 50.0
            split_b = round(100.0 - split_a, 1)
        elif "option_a_percent" in poll_results or "option_b_percent" in poll_results:
            raw_a = float(poll_results.get("option_a_percent", 0.0) or 0.0)
            raw_b = float(poll_results.get("option_b_percent", 0.0) or 0.0)
            tot = raw_a + raw_b
            split_a = round((raw_a / tot) * 100.0, 1) if tot > 0 else 50.0
            split_b = round(100.0 - split_a, 1)
        else:
            split_a, split_b = 50.0, 50.0

        arg_preview = top_arguments[0].get("argument", "") if top_arguments else ""
        script_beats: List[Dict[str, str]] = []

        if not getattr(self.api_handler.rate_limiter, "test_mode", False) and self.api_handler.api_key:
            prompt = f"""Create a 4-beat 65-second Arabic Founder Verdict vertical Short outline for `{topic}`.

COMPUTED POLL SPLIT: Option A = {split_a}%, Option B = {split_b}%
TOP AUDIENCE ARGUMENTS: {json.dumps(top_arguments[:3], ensure_ascii=False)}

Return STRICTLY valid JSON:
{{
  "working_title": "<concise Arabic title for {topic}>",
  "script_beats": [
    {{"beat": "1. The Community Split Hook (0:00 - 0:12)", "action": "<Arabic action referencing {split_a}% vs {split_b}% on {topic}>"}},
    {{"beat": "2. Highlighting the Standout Comment (0:12 - 0:25)", "action": "<Arabic action dissecting top audience comment>"}},
    {{"beat": "3. The Forensic SEC Evidence / Historical Precedent (0:25 - 0:50)", "action": "<Arabic action citing topic-specific SEC precedent for {topic}>"}},
    {{"beat": "4. The Executive Takeaway & Masterclass Teaser (0:50 - 1:05)", "action": "<Arabic closing rule + call to action>"}}
  ]
}}"""
            try:
                raw_brief = self.api_handler.call_gemini(
                    prompt=prompt,
                    model=ModelTier.PRO.value,
                    system_instruction=self.system_prompt,
                )
                parsed = skills._extract_json_payload(raw_brief)
                if isinstance(parsed, dict) and isinstance(parsed.get("script_beats"), list) and len(parsed["script_beats"]) >= 4:
                    script_beats = [
                        {"beat": str(b.get("beat", "")), "action": str(b.get("action", ""))}
                        for b in parsed["script_beats"][:4]
                        if isinstance(b, dict)
                    ]
                    working_title = str(parsed.get("working_title") or f"حكم مجلس الإدارة: {topic}")
            except Exception as exc:
                logger.warning("Gemini rapid verdict unavailable (%s); computing dynamic beat sheet.", exc)

        if len(script_beats) != 4:
            working_title = f"حكم مجلس الإدارة: حقيقة قرار {topic}"
            script_beats = [
                {
                    "beat": "1. The Community Split Hook (0:00 - 0:12)",
                    "action": f"د. يحيى يعرض نتيجة تصويت الجمهور حول «{topic}»: {split_a:.1f}% للمسار الأول مقابل {split_b:.1f}% للمسار الثاني.",
                },
                {
                    "beat": "2. Highlighting the Standout Comment (0:12 - 0:25)",
                    "action": f"مناقشة أبرز تعليق تنفيذي من الجمهور: «{arg_preview or 'المفاضلة بين التوسع وحماية التدفقات النقدية'}».",
                },
                {
                    "beat": "3. The Forensic SEC Evidence / Historical Precedent (0:25 - 0:50)",
                    "action": f"مراجعة المؤشرات المالية والسوابق المؤسسية الخاصة بملف «{topic}» لإيضاح الفرق بين العائد قصير الأجل والقيمة المستدامة.",
                },
                {
                    "beat": "4. The Executive Takeaway & Masterclass Teaser (0:50 - 1:05)",
                    "action": "خلاصة قرار مجلس الإدارة + دعوة لمتابعة التحليل الكامل لقوائم الشركة يوم السبت.",
                },
            ]

        return {
            "video_format": "Rapid_Response_Vertical_Short",
            "duration_seconds": 65,
            "target_topic": topic,
            "working_title": working_title,
            "computed_split": {"option_a_percent": split_a, "option_b_percent": split_b},
            "script_beats": script_beats,
            "top_audience_citations": top_arguments[:2],
        }

    @staticmethod
    def build_nokia_innovators_dilemma_slides() -> List[Dict[str, Any]]:
        """Build the leak-free 7-slide English Innovator's Dilemma LinkedIn carousel deck for Episode 2 (Nokia)."""
        return [
            {
                "slide_num": 1,
                "slide_type": "cover",
                "kicker": "STRATEGIC MANAGEMENT CASE STUDY // THE INNOVATOR'S DILEMMA",
                "headline": "The Innovator's Dilemma: How Nokia Lost 40% Global Share in 6 Years",
                "subtitle": "How Sustaining Engineering Mastery, Value Network Lock-In, and the Osborne Effect Turned a Mobile Empire into a $7.2B Exit",
                "visual_prompt": "Cinematic obsidian dark emerald slide background with metallic gold typography and a sleek wireframe breaking apart.",
            },
            {
                "slide_num": 2,
                "slide_type": "theory_clash",
                "kicker": "CLAYTON CHRISTENSEN // THE INNOVATOR'S DILEMMA",
                "headline": "Sustaining Mastery vs. Disruptive Ecosystem Architecture",
                "subtitle": "Why doing everything right for existing customers blinds market leaders to platform shifts.",
                "left_column": {
                    "title": "Sustaining Innovation (Nokia's Hardware Trap)",
                    "tag": "VALUE NETWORK LOCK-IN",
                    "points": [
                        "Optimized RF reception, drop-test durability, and battery life for carrier hardware margins.",
                        "Mocked the 2007 iPhone over build cost and drop-test failures while ignoring UX flexibility.",
                        "Spread R&D thin across 30+ legacy feature-phone models instead of unbundling software.",
                    ],
                },
                "right_column": {
                    "title": "Disruptive Architecture (iOS & Android Ecosystems)",
                    "tag": "PLATFORM DISRUPTION",
                    "points": [
                        "Reframed phones from closed voice hardware into developer-driven mobile computers.",
                        "Traded early telecom specs for capacitive multi-touch and App Store network effects.",
                        "Captured compounding ecosystem value until Nokia's hardware fortress collapsed overnight.",
                    ],
                },
            },
            {
                "slide_num": 3,
                "slide_type": "empirical_failure",
                "kicker": "EMPIRICAL AUTOPSY // HELSINKI 2007–2013",
                "headline": "The Empirical Collapse: Anatomy of a Market Liquidation",
                "subtitle": "Three structural blind spots erased Nokia's global mobile dominance within six years.",
                "kpi_cards": [
                    {
                        "metric": "40% ➔ <3%",
                        "label": "Global Mobile Market Share",
                        "detail": "Collapsed between 2007 and 2012 as Symbian developer momentum evaporated.",
                        "severity": "crimson",
                    },
                    {
                        "metric": "$7.2 Billion",
                        "label": "Microsoft Liquidation Price",
                        "detail": "Sold its global manufacturing & handset unit for roughly one-third of WhatsApp's $19B valuation.",
                        "severity": "crimson",
                    },
                    {
                        "metric": "60 vs 100K+",
                        "label": "Software Leverage Paradox",
                        "detail": "A lean messaging app commanded 2.6x the exit value of Nokia's global hardware infrastructure.",
                        "severity": "gold",
                    },
                ],
            },
            {
                "slide_num": 4,
                "slide_type": "emergent_pivot",
                "kicker": "CHRONOLOGICAL AUTOPSY // INTERNAL FAILURES",
                "headline": "3 Boardroom Missteps That Sealed the Collapse",
                "subtitle": "How middle-management filtering and premature platform deprecation accelerated the fall.",
                "timeline": [
                    {
                        "step": "01",
                        "title": "The 2007 Cognitive Trap",
                        "detail": "Internal iPhone teardowns mocked drop tests and unit BOM costs, mistaking hardware specs for user utility.",
                    },
                    {
                        "step": "02",
                        "title": "Symbian Technical Debt & Fear Filtering",
                        "detail": "Middle managers softened engineering warnings so executive dashboards stayed falsely reassuring.",
                    },
                    {
                        "step": "03",
                        "title": "Burning Platform Memo & Osborne Effect (2011)",
                        "detail": "CEO Stephen Elop declared current platforms obsolete before Windows Phone could scale, freezing sales overnight.",
                    },
                ],
                "highlight_stat": "Over 85% Mobile Dominance Erased Before the 2013 Microsoft Exit",
            },
            {
                "slide_num": 5,
                "slide_type": "strategy_diagram",
                "kicker": "FRAMEWORK // CHRISTENSEN'S INNOVATOR'S DILEMMA",
                "headline": "The Innovator's Dilemma Flow: Nokia's Fatal Breakdown",
                "subtitle": "How incumbent resource-allocation processes starve disruptive transitions until the core collapses.",
                "nodes": {
                    "intended": "Sustaining Trajectory (RF Reception, Battery & Carrier Margins)",
                    "unrealized": "Symbian Modernization (Stalled by Legacy Code Debt & Silos)",
                    "deliberate": "Hardware Overshoot (30+ Device SKUs & Drop-Test Metrics)",
                    "emergent": "Disruptive Reality (Capacitive Touch & App Store Ecosystems)",
                    "realized": "Incumbent Liquidation ($7.2B Microsoft Exit vs. $19B WhatsApp)",
                },
            },
            {
                "slide_num": 6,
                "slide_type": "boardroom_diagnostic",
                "kicker": "EXECUTIVE IMPERATIVES // ANTI-FRAGILE GOVERNANCE",
                "headline": "Beating the Innovator's Dilemma: 3 Boardroom Mandates",
                "subtitle": "Institutionalizing Christensen's defenses before legacy cash cows mask platform obsolescence.",
                "takeaways": [
                    {
                        "num": "01",
                        "title": "Ring-Fence Disruptive Units From Legacy KPIs",
                        "detail": "Never force an emerging software ecosystem to compete for budget under legacy hardware margin hurdles.",
                    },
                    {
                        "num": "02",
                        "title": "Eliminate Middle-Management Signal Filtering",
                        "detail": "Reward engineers for escalating existential platform friction — punish happy-talk dashboard reporting.",
                    },
                    {
                        "num": "03",
                        "title": "Prevent Self-Inflicted Osborne Effects",
                        "detail": "Never publicly declare your flagship cash engine dead until the replacement ecosystem is ready to ship at scale.",
                    },
                ],
            },
            {
                "slide_num": 7,
                "slide_type": "cta_summary",
                "kicker": "SYNTHESIS // BUSINESS حواديت PLAYBOOK",
                "headline": "The Market Buys Ecosystems, Not Drop Tests",
                "body": "Nokia did not fall because it ran out of engineering talent or capital — it fell squarely into Clayton Christensen's Innovator's Dilemma, perfecting yesterday's hardware scorecard while iOS and Android rewrote the basis of competition.",
                "cta_title": "Watch the Full Arabic Forensic Documentary",
                "cta_subtitle": "Subscribe to Business حواديت on YouTube",
            },
        ]

    @staticmethod
    def build_southwest_strategic_fit_slides() -> List[Dict[str, Any]]:
        """Build the leak-free 7-slide English Porter Strategic Fit & Trade-offs LinkedIn carousel deck for Episode 3 (Southwest)."""
        return [
            {
                "slide_num": 1,
                "slide_type": "cover",
                "kicker": "STRATEGIC MANAGEMENT CASE STUDY // PORTER'S POSITIONING SCHOOL",
                "headline": "Strategic Fit & Trade-Offs: How Southwest's Napkin Bet Beat Airline Giants",
                "subtitle": "Michael Porter (HBR 1996) & HBS 9-394-011: Why Saying 'No' to Hub-and-Spoke Luxury Built an Uncopyable Moat from a 1966 Texas Triangle Napkin",
                "visual_prompt": "Cinematic obsidian dark emerald slide background with metallic gold typography and crisp airline route triangle.",
            },
            {
                "slide_num": 2,
                "slide_type": "theory_clash",
                "kicker": "MICHAEL PORTER // HBR 1996: WHAT IS STRATEGY?",
                "headline": "Reinforcing Trade-Offs vs. The Straddling Trap",
                "subtitle": "Strategy is choosing what NOT to do — trying to serve two incompatible models guarantees failure.",
                "left_column": {
                    "title": "Southwest Positioning (Deliberate Trade-Offs)",
                    "tag": "REINFORCING ACTIVITY SYSTEM",
                    "points": [
                        "Said 'No' to meals, assigned seating, first class, and congested hub-and-spoke airports.",
                        "Flew a single aircraft family (Boeing 737) Point-to-Point across secondary Texas city gates.",
                        "Aligned frontline crews around a 10-minute turnaround to lock in radical asset utilization.",
                    ],
                },
                "right_column": {
                    "title": "Legacy Straddlers (Continental Lite & United Ted)",
                    "tag": "STRADDLING COLLAPSE",
                    "points": [
                        "Attempted to offer stripped-down low-cost fares while preserving complex hub transfers and mixed fleets.",
                        "Lost pricing credibility against Southwest and diluted luxury positioning for core business flyers.",
                        "Burned hundreds of millions trying to imitate isolated features without rebuilding underlying trade-offs.",
                    ],
                },
            },
            {
                "slide_num": 3,
                "slide_type": "empirical_failure",
                "kicker": "OPERATIONAL AUTOPSY // HBS CASE 9-394-011",
                "headline": "The 10-Minute Miracle: Economics of Strategic Fit",
                "subtitle": "Three tightly coupled operational constraints let a regional upstart out-earn every US carrier.",
                "kpi_cards": [
                    {
                        "metric": "10 Minutes",
                        "label": "Gate Turnaround Velocity",
                        "detail": "Deplaned, cleaned, fueled, and boarded 737s in 10 minutes vs. 60+ minutes at legacy hub carriers.",
                        "severity": "gold",
                    },
                    {
                        "metric": "1 Fleet (737)",
                        "label": "Zero Complexity Drag",
                        "detail": "Uniform Boeing 737 jets meant any pilot, crew, mechanic, and spare part worked interchangeably.",
                        "severity": "gold",
                    },
                    {
                        "metric": "30+ Years",
                        "label": "Consecutive Annual Profits",
                        "detail": "Remained profitable every year for over three decades while straddling rivals filed Chapter 11.",
                        "severity": "crimson",
                    },
                ],
            },
            {
                "slide_num": 4,
                "slide_type": "emergent_pivot",
                "kicker": "HISTORICAL EXECUTION // SAN ANTONIO 1966",
                "headline": "3 Strategic Moves That Locked Rivals Out",
                "subtitle": "How Rollin King and Herb Kelleher turned a cocktail napkin sketch into textbook Positioning dominance.",
                "timeline": [
                    {
                        "step": "01",
                        "title": "The 1966 Texas Triangle Napkin",
                        "detail": "Competing against buses and cars — not luxury airlines — across Dallas, Houston, and San Antonio.",
                    },
                    {
                        "step": "02",
                        "title": "Disciplined Rejection of Legacy Perks",
                        "detail": "Eliminating hot meals, seat reservations, and baggage transfers funded ultra-frequent $20 point-to-point fares.",
                    },
                    {
                        "step": "03",
                        "title": "Relational Coordination Culture (Gittell, 2003)",
                        "detail": "Shared goals across pilots, flight attendants, and ground teams kept planes earning in the air instead of parked.",
                    },
                ],
                "highlight_stat": "100% Point-to-Point Focus Turned an Upstart Into America's Profitability Benchmark",
            },
            {
                "slide_num": 5,
                "slide_type": "strategy_diagram",
                "kicker": "FRAMEWORK // PORTER'S ACTIVITY SYSTEM & FLYWHEEL",
                "headline": "Strategic Fit Flow: Why Copying One Piece Fails",
                "subtitle": "Competitors could copy low fares, yet collapsed because competitive advantage lives in system fit — not isolated tweaks.",
                "nodes": {
                    "intended": "Positioning Choice (No Meals, No Hub Transfers, Secondary Gates)",
                    "unrealized": "Straddling Attempt (Continental Lite & United Ted Failed Hybrid)",
                    "deliberate": "10-Minute Turnaround (Single Boeing 737 Fleet + Cross-Crew Fit)",
                    "emergent": "Seat-Cost & Frequency Flywheel (More Daily Trips at Lower Unit Cost)",
                    "realized": "Defensible Positioning Moat (30+ Years Profitable vs. Rival Bankruptcies)",
                },
            },
            {
                "slide_num": 6,
                "slide_type": "boardroom_diagnostic",
                "kicker": "EXECUTIVE IMPERATIVES // THE POSITIONING SCHOOL",
                "headline": "Building Uncopyable Strategic Fit: 3 Boardroom Mandates",
                "subtitle": "Applying Porter's Strategic Fit and trade-off discipline to modern competitive strategy.",
                "takeaways": [
                    {
                        "num": "01",
                        "title": "Define Strategy by What You Say 'No' To",
                        "detail": "If your team cannot name high-margin features you deliberately refuse to offer, you have no strategic position.",
                    },
                    {
                        "num": "02",
                        "title": "Interlock Every Activity Around One Core Promise",
                        "detail": "Fleet uniformity, gate locations, compensation, and culture must reinforce one unmistakable customer trade-off.",
                    },
                    {
                        "num": "03",
                        "title": "Never Straddle Incompatible Value Chains",
                        "detail": "Chasing both Rolls-Royce prestige and tuk-tuk pricing destroys brand trust and unit economics simultaneously.",
                    },
                ],
            },
            {
                "slide_num": 7,
                "slide_type": "cta_summary",
                "kicker": "SYNTHESIS // BUSINESS حواديت PLAYBOOK",
                "headline": "In Strategy, Trying to Be Everything Is Fatal",
                "body": "Southwest Airlines proved Michael Porter's timeless thesis: real competitive advantage does not come from copying rivals — it comes from disciplined trade-offs and a 10-minute activity system competitors cannot copy without self-destructing.",
                "cta_title": "Watch the Full Arabic Forensic Documentary",
                "cta_subtitle": "Subscribe to Business حواديت on YouTube",
            },
        ]

    @staticmethod
    def build_slack_learning_school_slides() -> List[Dict[str, Any]]:
        """Build the leak-free 7-slide English Mintzberg Learning School & Pivot LinkedIn carousel deck for Episode 4 (Slack)."""
        return [
            {
                "slide_num": 1,
                "slide_type": "cover",
                "kicker": "STRATEGIC MANAGEMENT CASE STUDY // THE LEARNING SCHOOL",
                "headline": "The Learning School & Pivot: How a Failed Game Became a $27.7B Empire",
                "subtitle": "Henry Mintzberg's Emergent Strategy & Tiny Speck (2012): Abandoning a $17M Glitch Blueprint to Turn an Internal IRC Tool Into Slack",
                "visual_prompt": "Cinematic obsidian dark emerald slide background with metallic gold chat graph and broken game controller metaphor.",
            },
            {
                "slide_num": 2,
                "slide_type": "theory_clash",
                "kicker": "MINTZBERG'S LEARNING SCHOOL // DELIBERATE VS. EMERGENT",
                "headline": "The $17M Deliberate Plan vs. The Emergent Pivot",
                "subtitle": "In complex markets, winning strategies rarely come from static boardroom plans — they emerge through continuous learning.",
                "left_column": {
                    "title": "Deliberate Plan (Glitch MMORPG)",
                    "tag": "SUNK-COST BLUEPRINT",
                    "points": [
                        "Burned $17M over 3 years building an ambitious Adobe Flash multiplayer world (Glitch).",
                        "Apple's war on Flash and fierce B2C entertainment competition choked player retention.",
                        "By August 2012, Glitch collapsed completely with 37 employees days away from layoffs.",
                    ],
                },
                "right_column": {
                    "title": "Emergent Discovery (Slack Byproduct)",
                    "tag": "LEARNING SCHOOL PIVOT",
                    "points": [
                        "Engineers in San Francisco & Vancouver hacked an internal IRC chat hub to kill email clutter.",
                        "Saved message history, search, and live code/DB crash alerts turned into the team's nervous system.",
                        "Stewart Butterfield killed the game, productized the internal byproduct, and exited for $27.7B.",
                    ],
                },
            },
            {
                "slide_num": 3,
                "slide_type": "empirical_failure",
                "kicker": "EMPIRICAL AUTOPSY // TINY SPECK TO SALESFORCE",
                "headline": "From $17M Shutdown to Enterprise Operating System",
                "subtitle": "Three operational inflection metrics behind Silicon Valley's most famous byproduct pivot.",
                "kpi_cards": [
                    {
                        "metric": "$17M Burned",
                        "label": "Glitch Shutdown Brink (2012)",
                        "detail": "Three years chasing a Flash-based online game ended with flat user adoption and closing notices.",
                        "severity": "crimson",
                    },
                    {
                        "metric": "37 Staff",
                        "label": "Zero-Email IRC Nerve Center",
                        "detail": "Distributed US-Canada engineers relied 24/7 on their internal chat tool while ignoring email.",
                        "severity": "gold",
                    },
                    {
                        "metric": "$27.7B Exit",
                        "label": "Bottom-Up Adoption & Salesforce",
                        "detail": "Freemium team adoption bypassed IT gatekeepers, challenged Microsoft Teams, and anchored Salesforce.",
                        "severity": "gold",
                    },
                ],
            },
            {
                "slide_num": 4,
                "slide_type": "emergent_pivot",
                "kicker": "FIELD EXECUTION // FAIL FAST, LEARN FASTER",
                "headline": "3 Learning School Moves That Built Slack",
                "subtitle": "How cognitive flexibility turned an accidental internal tool into a workplace operating system.",
                "timeline": [
                    {
                        "step": "01",
                        "title": "The Shutdown Audit Question",
                        "detail": "Butterfield asked his 37 engineers whether they could work anywhere else without their custom chat tool — everyone said 'Impossible'.",
                    },
                    {
                        "step": "02",
                        "title": "Bottom-Up Team Adoption (2013)",
                        "detail": "Bypassed slow CIO procurement cycles by giving small squads Slack free until entire enterprises upgraded.",
                    },
                    {
                        "step": "03",
                        "title": "Workflow OS & Giant Alliance",
                        "detail": "Connected Google Drive, Gmail, and GitHub into one command center, then partnered with Salesforce to counter Teams.",
                    },
                ],
                "highlight_stat": "$17M Failed Game Transformed Into a $27.7B Enterprise Operating System",
            },
            {
                "slide_num": 5,
                "slide_type": "strategy_diagram",
                "kicker": "FRAMEWORK // MINTZBERG LEARNING SCHOOL & EMERGENT FLOW",
                "headline": "Emergent Strategy Flow: Turning a Byproduct Into an Empire",
                "subtitle": "Mintzberg defines emergent strategy as a consistent pattern discovered through real-time action, not blind plan worship.",
                "nodes": {
                    "intended": "Intended Plan ($17M Glitch Flash MMORPG)",
                    "unrealized": "Unrealized Plan (Glitch Killed Amid Flash Decline)",
                    "deliberate": "Retained Core (Tiny Speck Distributed Engineering Discipline)",
                    "emergent": "Emergent Discovery (Internal IRC Chat + Drive/GitHub Hub)",
                    "realized": "Realized Empire (Slack OS -> $27.7B Salesforce Exit)",
                },
            },
            {
                "slide_num": 6,
                "slide_type": "boardroom_diagnostic",
                "kicker": "EXECUTIVE DIAGNOSTIC // COLLINS' COUNCIL & AGILE LEARNING",
                "headline": "Three Learning School Mandates for Leadership Teams",
                "subtitle": "Translating Mintzberg and Jim Collins ('The Council') into adaptive capital allocation.",
                "takeaways": [
                    {
                        "num": "01",
                        "title": "Detach Identity From the Original Deck",
                        "detail": "Treat your business plan as a falsifiable hypothesis — never spend final runway defending sunk-cost pride.",
                    },
                    {
                        "num": "02",
                        "title": "Mine Internal Byproducts for Painkillers",
                        "detail": "The tools your sharpest engineers build just to survive daily bottlenecks often solve massive external B2B pain.",
                    },
                    {
                        "num": "03",
                        "title": "Institutionalize Jim Collins' 'Council'",
                        "detail": "Convene truth-tellers to ask what you truly do best, run Build-Measure-Learn sprints, and follow real pull.",
                    },
                ],
            },
            {
                "slide_num": 7,
                "slide_type": "cta_summary",
                "kicker": "SYNTHESIS // BUSINESS حواديت PLAYBOOK",
                "headline": "Strategy Is Not Written in PDF — It Is Ongoing Discovery",
                "body": "Tiny Speck did not defeat enterprise software giants by defending its $17M Glitch script; Stewart Butterfield won because cognitive flexibility turned an overlooked internal tool into a $27.7B workplace operating system.",
                "cta_title": "Watch the Full Arabic Forensic Documentary",
                "cta_subtitle": "Subscribe to Business حواديت on YouTube",
            },
        ]

    @staticmethod
    def build_honda_tactical_playbook_slides() -> List[Dict[str, Any]]:
        """Golden Exemplar Episode 1 (Honda 1959): 7-Slide Tactical Playbook for Founders & GMs."""
        return [
            {
                "slide_num": 1,
                "slide_type": "cover",
                "kicker": "STRATEGIC MANAGEMENT PLAYBOOK // ISSUE 01",
                "headline": 'Why 90% of "Perfect" Annual Business Plans Fail on First Contact with the Market',
                "subtitle": "Inside Honda’s 1959 US near-bankruptcy, an unplanned frontline street signal, and the 4 operational rules every founder and GM needs when the masterplan hits a wall.",
                "hero_diagnostic_title": "THE MONDAY-MORNING EXECUTIVE DIAGNOSTIC",
                "bottom_callout_left": "7-SLIDE STRATEGIC PLAYBOOK",
                "bottom_callout_right": "SWIPE FOR THE MONDAY-MORNING DIAGNOSTIC →",
            },
            {
                "slide_num": 2,
                "slide_type": "theory_clash",
                "kicker": "THE EXECUTIVE BLIND SPOT",
                "headline": "The Danger of Planning in Tokyo for a Street Fight in California",
                "subtitle": "In 1959, Honda entered the US assuming American riders wanted cheaper versions of heavy 305cc Harley-style cruisers. On paper, the math was flawless. On the highway, the clutches burned and the cash dried up in 90 days.",
                "left_column": {
                    "tag": "TOP-DOWN DESIGN",
                    "title": "BOARDROOM ASSUMPTION",
                    "points": [
                        "Assumed US riders wanted cheaper 305cc Harley-style highway cruisers.",
                        "On paper at headquarters, every forecast and spreadsheet looked flawless.",
                    ],
                },
                "right_column": {
                    "tag": "FRONTLINE REALITY",
                    "title": "STREET REALITY",
                    "points": [
                        "Heavyweight clutches burned under California highway speed and heat.",
                        "Distributors shut the door and US cash runway dried up in 90 days.",
                    ],
                },
                "founder_action_tag": "FOUNDER ACTION RULE #1",
                "founder_action_box": "Rule #1: Never confuse a spreadsheet assumption with validated customer behavior. If your strategy was written without frontline friction, it is a hypothesis—not a plan.",
            },
            {
                "slide_num": 3,
                "slide_type": "empirical_failure",
                "kicker": "DIAGNOSTIC CHECKLIST",
                "headline": "3 Red Flags That Your Team Is Defending a Dead Plan",
                "subtitle": "",
                "kpi_cards": [
                    {
                        "metric": "01. The Sunk-Cost Defense",
                        "label": "",
                        "detail": "Spending more cash fixing a rejected flagship product instead of asking why buyers are ignoring it.",
                        "severity": "gold",
                    },
                    {
                        "metric": "02. Prestige Blindness",
                        "label": "",
                        "detail": "Rejecting profitable \"small\" customer requests because they don't look prestigious enough for the brand.",
                        "severity": "crimson",
                    },
                    {
                        "metric": "03. Channel Lock-Out",
                        "label": "",
                        "detail": "Forcing distribution through legacy gatekeepers who have zero incentive to push your product.",
                        "severity": "rose",
                    },
                ],
                "founder_action_tag": "MONDAY DIAGNOSTIC CHECKLIST",
                "founder_action_box": "Audit Rule: If 2 or more red flags are active in your weekly metrics, pause flagship repair spend and interview lost deals on the ground.",
            },
            {
                "slide_num": 4,
                "slide_type": "theory_clash",
                "kicker": "MINTZBERG'S STRATEGY MODEL",
                "headline": "How Smart Leaders Balance the Masterplan with Street Signals",
                "subtitle": "Separating rigid boardroom compliance from adaptive market discovery.",
                "left_column": {
                    "tag": "RIGID MANAGEMENT",
                    "title": "Top-Down Plan Defense",
                    "points": [
                        "Treats unplanned customer requests as \"distractions\" from the annual KPI sheet.",
                        "Protects headquarters forecasts even as cash runway and dealer velocity collapse.",
                    ],
                },
                "right_column": {
                    "tag": "ADAPTIVE MANAGEMENT",
                    "title": "Emergent Market Learning",
                    "points": [
                        "Protects core financial discipline while treating unexpected customer pull as free R&D.",
                        "Follows live buyer evidence on the street instead of legacy status games.",
                    ],
                },
                "founder_action_tag": "FOUNDER ACTION RULE #2",
                "founder_action_box": "Rule #2: Your annual plan sets your direction; your frontline sales and support teams discover your actual product-market fit.",
            },
            {
                "slide_num": 5,
                "slide_type": "emergent_pivot",
                "kicker": "GO-TO-MARKET PLAYBOOK",
                "headline": "What to Do When Traditional Distributors Lock You Out",
                "subtitle": "",
                "timeline": [
                    {
                        "step": "01",
                        "title": "Stop Fighting Entrenched Gatekeepers",
                        "detail": "Stop fighting for shelf space with entrenched incumbents who own the traditional dealers.",
                    },
                    {
                        "step": "02",
                        "title": "Follow Non-Consumers",
                        "detail": "Follow non-consumers: sell where your new buyers already shop (Honda bypassed motorcycle dealerships and sold through sporting goods and department stores).",
                    },
                    {
                        "step": "03",
                        "title": "Price for Daily Utility",
                        "detail": "Price and position for daily utility, not industry ego.",
                    },
                ],
                "founder_action_tag": "FOUNDER ACTION RULE #3",
                "highlight_stat": "Go Where Buyers Already Shop — Bypass Legacy Gatekeepers",
            },
            {
                "slide_num": 6,
                "slide_type": "boardroom_diagnostic",
                "kicker": "APPLY THIS IN YOUR ORGANIZATION",
                "headline": "Run This 15-Minute Audit With Your Team This Week",
                "subtitle": "",
                "takeaways": [
                    {
                        "num": "01",
                        "title": "Ego vs. Cash Audit",
                        "detail": "\"Which product or feature are we still funding only because we are too proud to admit the original forecast was wrong?\"",
                    },
                    {
                        "num": "02",
                        "title": "Frontline Pull Signal",
                        "detail": "\"What are customers repeatedly asking our frontline staff for that we currently dismiss as 'not our core business'?\"",
                    },
                    {
                        "num": "03",
                        "title": "The 60-Day Cash Test",
                        "detail": "\"If we had only 60 days of cash runway left, which part of our current plan would we cut tomorrow?\"",
                    },
                ],
            },
            {
                "slide_num": 7,
                "slide_type": "cta_summary",
                "kicker": "THE FULL DOCUMENTARY CASE FILE",
                "headline": "Watch the Full Story of Honda's 1959 US Gamble",
                "body": "See how three managers sleeping on the floor of an $80 Los Angeles apartment turned a mechanical disaster into a 50% market monopoly.",
                "founder_action_tag": "THE CORE EXECUTIVE SYNTHESIS",
                "founder_action_box": "Your annual plan is a starting compass—not a prison. Winners protect cash discipline while catching unplanned demand in the street before rivals notice.",
                "cta_title": "Watch Episode 01 now on YouTube: Business حواديت",
                "cta_subtitle": "(Link in first comment)",
            },
        ]

    @staticmethod
    def build_academic_references_block(
        topic_clean: str,
        is_honda: bool = False,
        is_nokia: bool = False,
        is_southwest: bool = False,
        is_slack: bool = False,
    ) -> Dict[str, Any]:
        """Build formatted Arabic/English Academic & Historical References block + Video End-Roll list."""
        header = "📚 المراجع العلمية والتاريخية للحلقة (Academic & Historical References):"
        if is_honda:
            refs = [
                'Pascale, R. T. (1984). "Perspectives on Strategy: The Real Story Behind Honda\'s Success." California Management Review, 26(3), 47–72. (الدراسة الميدانية ومقابلات فريق هوندا الأصلي في لوس أنجلوس ١٩٥٩).',
                'Mintzberg, H., & Waters, J. A. (1985). "Of Strategies, Deliberate and Emergent." Strategic Management Journal, 6(3), 257–272. (تأصيل مفهوم الاستراتيجية المتعمدة مقابل الاستراتيجية الناشئة).',
                'Mintzberg, H. (1996). "Generic Business Strategies" & "The Honda Effect Revisited." California Management Review, 38(4).',
                'Boston Consulting Group (BCG) (1975). "Strategy Alternatives for the British Motorcycle Industry." Her Majesty\'s Stationery Office, London. (التقرير الاستشاري الشهير الذي بنى فرضية المنحنى السعري المسبق).',
                'Mintzberg, H., Ahlstrand, B., & Lampel, J. (1998). "Strategy Safari: A Guided Tour Through The Wilds of Strategic Management." Free Press.',
            ]
        elif is_nokia:
            refs = [
                'Vuori, T. O., & Huy, Q. N. (2016). "Distributed Attention and Shared Emotions in the Innovation Process: How Nokia Lost the Smartphone Battle." Administrative Science Quarterly, 61(1), 9–51.',
                'Christensen, C. M. (1997). "The Innovator\'s Dilemma: When New Technologies Cause Great Firms to Fail." Harvard Business School Press.',
                'Doz, Y., & Wilson, K. (2017). "Ringtone: Exploring the Rise and Fall of Nokia in Mobile Phones." Oxford University Press.',
                'Nokia Corporation (2011–2013). SEC Form 20-F Annual Filings & Microsoft Devices Acquisition Proxy Disclosures.',
            ]
        elif is_southwest:
            refs = [
                'Porter, M. E. (1996). "What Is Strategy?" Harvard Business Review, 74(6), 61–78. (تحليل التموضع الاستراتيجي والتناغم التشغيلي والمفاضلات الصعبة).',
                'Freiberg, K., & Freiberg, J. (1996). "Nuts! Southwest Airlines\' Crazy Recipe for Business and Personal Success." Bard Press.',
                'Gittell, J. H. (2003). "The Southwest Airlines Way: Using the Power of Relationships to Achieve High Performance." McGraw-Hill.',
                'Southwest Airlines Co. SEC Form 10-K Historical Financial & Operating Efficiency Filings.',
            ]
        elif is_slack:
            refs = [
                'Mintzberg, H., Ahlstrand, B., & Lampel, J. (1998). "Strategy Safari" — The Learning School & Emergent Strategy Formulation.',
                'Ries, E. (2011). "The Lean Startup" & Butterfield, S. (2012–2014). Internal Glitch-to-Slack Pivot Memo ("We Don\'t Sell Saddles Here").',
                'Slack Technologies, Inc. (2019–2021). SEC Form S-1 Direct Listing Filing & Salesforce Acquisition Definitive Proxy Statement ($27.7B).',
            ]
        else:
            refs = [
                f"Primary Corporate Filings & Audited Annual Reports ({topic_clean} — SEC 10-K / 20-F / Court Dockets).",
                "Mintzberg, H., & Waters, J. A. (1985). \"Of Strategies, Deliberate and Emergent.\" Strategic Management Journal, 6(3), 257–272.",
                "Porter, M. E. (1996). \"What Is Strategy?\" Harvard Business Review, 74(6), 61–78.",
            ]
        numbered = [f"{idx}. {r}" for idx, r in enumerate(refs, start=1)]
        formatted_block = "\n".join([header] + numbered)
        return {
            "header": header,
            "references_list": refs,
            "video_end_roll_lines": numbered,
            "formatted_block": formatted_block,
        }

    @staticmethod
    def ensure_academic_references_in_description(
        description: str,
        topic_clean: str,
        is_honda: bool = False,
        is_nokia: bool = False,
        is_southwest: bool = False,
        is_slack: bool = False,
    ) -> str:
        """Append the Academic & Historical References block cleanly to a YouTube description if absent."""
        desc = (description or "").strip()
        if "📚 المراجع العلمية والتاريخية للحلقة" in desc:
            return desc
        refs_block = CMOAgent.build_academic_references_block(
            topic_clean=topic_clean,
            is_honda=is_honda,
            is_nokia=is_nokia,
            is_southwest=is_southwest,
            is_slack=is_slack,
        )["formatted_block"]
        if not desc:
            return refs_block
        lines = desc.splitlines()
        tag_idx = len(lines)
        while tag_idx > 0 and (lines[tag_idx - 1].strip() == "" or lines[tag_idx - 1].strip().startswith("#")):
            tag_idx -= 1
        head = "\n".join(lines[:tag_idx]).rstrip()
        tail = "\n".join(lines[tag_idx:]).strip()
        if tail:
            return f"{head}\n\n{refs_block}\n\n{tail}".strip()
        return f"{desc}\n\n{refs_block}".strip()

    @staticmethod
    def generate_high_intent_youtube_tags(
        topic_clean: str,
        is_honda: bool = False,
        is_nokia: bool = False,
        is_southwest: bool = False,
        is_slack: bool = False,
    ) -> List[str]:
        """4-Bucket High-Intent Search SEO Tag Engine (25 tags, zero obscure trivia)."""
        bucket_1 = [
            "قصص بيزنس", "إدارة الأعمال", "تخطيط استراتيجي", "ريادة الأعمال", "كيف تنجح الشركات",
            "أخطاء الإدارة", "تطوير الأعمال", "دراسة حالة", "تسويق ومبيعات", "قيادة الشركات",
        ]
        bucket_2 = [
            "وثائقي بيزنس", "قصص الشركات العالمية", "انهيار الشركات", "تحول استراتيجي",
            "اقتصاد وبزنس", "MBA بالعربي", "فشل الشركات",
        ]
        if is_honda:
            bucket_3 = ["هوندا", "قصة شركة هوندا", "غزو هوندا لأمريكا", "هارلي ديفيدسون", "استراتيجية هوندا"]
        elif is_nokia:
            bucket_3 = ["نوكيا", "قصة سقوط نوكيا", "انهيار نوكيا", "آبل ونوكيا", "استراتيجية نوكيا"]
        elif is_southwest:
            bucket_3 = ["ساوث ويست", "شركات الطيران", "طيران منخفض التكلفة", "مايكل بورتر", "استراتيجية ساوث ويست"]
        elif is_slack:
            bucket_3 = ["سلاك", "قصة شركة سلاك", "تحول الشركات الناشئة", "مايكروسوفت تيمز", "استراتيجية سلاك"]
        else:
            bucket_3 = [topic_clean, f"قصة {topic_clean}", f"استراتيجية {topic_clean}", "دراسة حالة عالمية", "تحليل شركات"]
        bucket_4 = ["Business حواديت", "يحيى جابر", "تحليل مالي واستراتيجي"]
        return (bucket_1 + bucket_2 + bucket_3 + bucket_4)[:25]

    @staticmethod
    def _build_5_platform_short_metadata(
        topic_clean: str,
        hook_ar: str,
        base_caption: str,
        idx: int,
    ) -> Dict[str, Dict[str, Any]]:
        """Generate tailored hook captions & hashtags across all 5 vertical short platforms."""
        return {
            "youtube_shorts": {
                "hook_caption": f"{hook_ar} — {base_caption} 👇 شوف الحلقة كاملة في أول تعليق",
                "hashtags": ["#Shorts", "#حواديت_بيزنس", f"#{topic_clean.replace(' ', '_')}", "#قصص_بيزنس"],
            },
            "facebook_reels": {
                "hook_caption": f"لو بتدير بيزنس لازم تشوف الغلطة دي: {hook_ar}\n{base_caption}",
                "hashtags": ["#حواديت_بيزنس", "#ريادة_أعمال", "#إدارة_الأعمال", "#مصر", "#السعودية"],
            },
            "tiktok": {
                "hook_caption": f"{hook_ar} 🤯 إزاي ده حصل في {topic_clean}؟ {base_caption}",
                "hashtags": ["#بيزنس", "#قصص_نجاح", "#حواديت_بيزنس", "#ريادة_اعمال", "#fyp"],
            },
            "instagram_reels": {
                "hook_caption": f"{hook_ar} | احفظ الريل ده لمناقشة التيم بتاعك بكره.\n{base_caption}",
                "hashtags": ["#حواديت_بيزنس", "#تطوير_الأعمال", "#استراتيجية", "#رواد_الأعمال"],
            },
            "linkedin_vertical_video": {
                "hook_caption": f"Executive Lesson #{idx + 1} ({topic_clean}): {hook_ar} — Why boardroom plans fail when frontline signals are ignored.",
                "hashtags": ["#CorporateStrategy", "#Leadership", "#BusinessCaseStudy", "#HawadeetBusiness"],
            },
        }

    def generate_episode_packaging_blueprint(
        self,
        episode_topic: str,
        transcript_or_script: str,
        duration_sec: float = 900.0,
        ideation_hooks: Optional[List[Dict[str, str]]] = None,
    ) -> Dict[str, Any]:
        """Upstream Creative Ideation: synthesize titles, 3 distinct thumbnail concepts, SEO, Shorts, and social kit via Gemini PRO."""
        from agents.ideation import IdeationAgent

        ideation_agent = IdeationAgent(api_handler=self.api_handler)
        topic_clean = (episode_topic or "Corporate Strategy").strip()
        dur_sec = max(60.0, float(duration_sec or 900.0))
        dur_mm = int(dur_sec // 60)
        dur_ss = int(dur_sec % 60)
        transcript_excerpt = (transcript_or_script or "").strip()[:14000]
        benchmark_hooks = list(ideation_hooks) if ideation_hooks else ideation_agent.generate_thumbnail_hooks(
            episode_topic=topic_clean,
            transcript_or_script=transcript_excerpt,
            allow_live_llm=False,
        )

        def _fmt_ts(sec_val: float) -> str:
            sec_i = max(0, min(int(dur_sec - 1), int(round(sec_val))))
            return f"{sec_i // 60:02d}:{sec_i % 60:02d}"

        title_exemplars = self.exemplar_loader.get_title_few_shot_block()
        visual_rules = self.exemplar_loader.get_visual_rules_block()

        prompt = f"""You are the Chief Marketing Officer & Packaging Strategist for Business حواديت, hosted by Yahya Gaber.
Study the following Season 0 Master Episode before any thumbnail pixel or social slide is rendered:

EPISODE TOPIC: "{topic_clean}"
EXACT VIDEO DURATION: {dur_mm:02d}:{dur_ss:02d} ({dur_sec:.1f} seconds)
SPOKEN TRANSCRIPT / SCRIPT SOURCE:
{transcript_excerpt or f"Forensic business documentary episode examining {topic_clean}."}

{title_exemplars}

{visual_rules}

Generate an executive launch & packaging blueprint in STRICTLY valid JSON adhering to ALL brand & narrative rules below:

1) "youtube_titles": Array of 5 high-CTR PUNCHY STORYTELLING Arabic/Bilingual YouTube titles.
   STRICT RULES FOR TITLES:
   - BAN dry academic phrasing (e.g., NEVER write "سقوط الخطة المثالية" or "تشريح إداري ومالي").
   - Write magnetic storytelling hooks mixing human drama, corporate near-bankruptcy tension, and an unexpected twist (e.g., "خطة هوندا المثالية كانت هتعلن إفلاسها في أمريكا.. إزاي غلطة غير مقصودة أنقذت الشركة؟ | حدوتة Honda").
   - Titles must NEVER repeat verbatim the 2-4 word hooks inside `thumbnail_concepts`.

2) "thumbnail_concepts": Array of EXACTLY 3 brand-locked high-contrast Golden-Ratio YouTube concepts using STRICTLY the official studio palette:
   - Background MUST be Imperial Emerald (#0D3B2A -> [13, 59, 42]) to Obsidian Slate (#07120E -> [7, 18, 14]).
   - Primary Accents: Bullion Gold (#D4AF37 -> [212, 175, 55]) and Electric Amber Gold (#FACC15 -> [250, 204, 21]).
   - Negative Alert Accent: Forensic Crimson (#DC2626 -> [220, 38, 38]) ONLY for failures/crashes.
   - NO muddy orange, cyan (#38BDF8), pink, or off-brand backgrounds.

   Concept layouts MUST cover these 3 wide hero-zone modes (all with Dr. Yahya large on Right 42%, ZERO text under 44px):
   - Concept 1 (Index 0): `layout_geometry` = "forensic_metric_banner", `archetype_id` = 8.
     Upper-left Giant Brand Emblem + Scroll-Stopping Metric (`hero_text`: short compact figure e.g. "$250K" or "$27.7B", `right_status`: 2-3 word pill e.g. "50% US MARKET" or "BANKRUPTCY TO #1", `sublabel`: "50% US MARKET", `trend_dir`: "crash_to_rally").
   - Concept 2 (Index 1): `layout_geometry` = "split_comparison_arena", `archetype_id` = 7.
     Upper-left Split Visual VS Confrontation Arena (`entities`: 2 ultra-short 1-2 word single-line labels e.g. ["305cc PLAN", "50cc PIVOT"], `left_status`: "FAILED", `right_status`: "50% US MARKET").
   - Concept 3 (Index 2): `layout_geometry` = "crisis_turnaround_banner", `archetype_id` = 9.
     Upper-left Tilted Forensic Dossier Card (`hero_text`: crisp timeline e.g. "1959 -> 1975", `sublabel`: "MYTH DEBUNKED", `right_status`: "MYTH DEBUNKED", `trend_dir`: "crash_to_rally").

   Each object in "thumbnail_concepts" MUST contain:
   - "archetype_id" (int)
   - "layout_geometry": one of "forensic_metric_banner", "split_comparison_arena", "crisis_turnaround_banner"
   - "typography_style": one of "cinematic_glow", "crimson_trapezoid", "archival_newspaper"
   - "color_palette": {{
       "primary_bg_rgb": [13, 59, 42],
       "secondary_bg_rgb": [7, 18, 14],
       "accent_glow_rgb": [212, 175, 55],
       "highlight_word_hex": "#FACC15"
     }}
   - "midground_element": {{
       "type": "metric_banner" or "comparison_arena" or "turnaround_banner",
       "hero_text": "<STRICTLY ENGLISH/NUMERIC ONLY (no Arabic): massive crisp figure or headline, e.g. $250,000 or 1959 vs 1975>",
       "sublabel": "<STRICTLY PURE ENGLISH uppercase 3-7 words (zero Arabic chars), e.g. BCG REPORT VS HONDA 1959 REALITY>",
       "entities": ["<PURE_ENGLISH_LEFT_OR_FAIL_CLAIM>", "<PURE_ENGLISH_RIGHT_OR_WIN_CLAIM>"],
       "left_status": "<PURE ENGLISH badge e.g. FAILED>",
       "right_status": "<PURE ENGLISH badge e.g. 50% MARKET>",
       "trend_dir": "crash_to_rally" or "crash"
     }}
   - "hook_arabic": "<strictly 2 to 4 punchy curious PURE ARABIC words (0 English letters); NEVER use textbook phrases like 'الخطة الفاشلة' or 'الاستراتيجية الناجحة'. Match Hawadeet Business curiosity gaps, e.g. 'صدفة أنقذت هوندا!' or 'قرار قلب السوق!' or 'غلطة بمليارات!'>"
   - "focal_word": "<exact single high-impact Arabic word from hook_arabic to spotlight in #FACC15 gold or crimson>"
   - "highlight_word": "<same value as focal_word>"
   - "tracking_subtitle": "<OPTIONAL 2 to 4 word PURE ENGLISH uppercase spaced label e.g. 1959 LOS ANGELES or THE BCG TRAP (or empty string '')>"
   - "verdict_stamp": "<SHORT 1 to 2 word PURE ENGLISH stamp for Concept 3 e.g. CLASSIFIED or DECLASSIFIED>"
   - "paired_title_index": <int 0..4>
   - "concept_rationale": "<why this stops mobile scrollers>"

3) "youtube_description": Complete ready-to-paste Egyptian/MSA Arabic YouTube description containing:
   - 2-line curiosity hook above the fold
   - Strategic narrative breakdown grounded in transcript facts
   - Exact chapter timestamps from `00:00` fitting inside `00:00`..`{dur_mm:02d}:{dur_ss:02d}`
   - Channel CTA & official Business حواديت links placeholders

4) "youtube_tags": Array of EXACTLY 25 high-volume Arabic and English SEO tags.

5) "shorts_extraction_plan": Array of EXACTLY 3 high-retention 45-to-60-second vertical cut segments within `00:00`..`{dur_mm:02d}:{dur_ss:02d}`, each with:
   - "start_time": "MM:SS"
   - "end_time": "MM:SS"
   - "vertical_hook_9_16": "<2-4 word bold Arabic Short overlay hook>"
   - "caption": "<Engaging Egyptian/MSA Arabic Shorts caption>"
   - "rationale": "<why retention peaks here>"

6) Social launch assets:
   - "linkedin_carousel_slides": Array of EXACTLY 7 structured ENGLISH Executive Strategy Playbook slides (HBR / McKinsey academic standard teaching the management theory behind this episode):
     * Slide 1 (`slide_type`: "cover"): `kicker` ("STRATEGIC MANAGEMENT CASE STUDY"), `headline` (e.g. "The Delusion of the Perfect Boardroom Strategy: {topic_clean}"), `subtitle` (contrasting consulting myth vs management theorist reality), `visual_prompt`
     * Slide 2 (`slide_type`: "theory_clash"): `kicker`, `headline` ("The Theory Clash: Two Competing Schools"), `left_column` (`{{"title": "The Planning School (Deliberate Strategy)", "tag": "TOP-DOWN DESIGN", "points": [...]}}`), `right_column` (`{{"title": "The Learning School (Emergent Strategy)", "tag": "FRONTLINE ADAPTATION", "points": [...]}}`)
     * Slide 3 (`slide_type`: "empirical_failure"): `kicker`, `headline` ("The Empirical Failure: Why the Plan Collapsed"), `kpi_cards` (array of 3 objects each with `metric`, `label`, `detail`, `severity`: "crimson" | "gold")
     * Slide 4 (`slide_type`: "emergent_pivot"): `kicker`, `headline` ("The Emergent Pivot: From Friction to Breakout"), `timeline` (array of 3 chronological steps `{{"step": "01", "title": "...", "detail": "..."}}`), `highlight_stat` (e.g. "50% US Market Share in 5 Years")
     * Slide 5 (`slide_type`: "strategy_diagram"): `kicker`, `headline` ("Mintzberg's Strategy Flow Diagram"), `subtitle`, `nodes` (intended, unrealized, deliberate, emergent, realized labels tailored cleanly to this case study)
     * Slide 6 (`slide_type`: "boardroom_diagnostic"): `kicker`, `headline` ("Boardroom Diagnostic: 3 Executive Imperatives"), `takeaways` (array of 3 objects `{{"num": "01", "title": "...", "detail": "..."}}`)
     * Slide 7 (`slide_type`: "cta_summary"): `kicker`, `headline` ("The Core Strategic Synthesis"), `body` (concise English theoretical takeaway), `cta_title` ("Watch the Full Arabic Forensic Documentary"), `cta_subtitle` ("Subscribe to Business حواديت on YouTube")
   - "linkedin_executive_post": Long-form authoritative ENGLISH LinkedIn post for senior executives, founders, and strategy leaders dissecting the episode's management theory lessons and inviting discussion around the 7-slide playbook.
   - "x_thread_posts": Array of EXACTLY 6 numbered punchy Egyptian/Modern Standard Arabic X (Twitter) documentary thread tweets."""

        parsed: Dict[str, Any] = {}
        if not getattr(self.api_handler.rate_limiter, "test_mode", False) and self.api_handler.api_key:
            try:
                raw_resp = self.api_handler.call_gemini(
                    prompt=prompt,
                    model=ModelTier.PRO.value,
                    system_instruction=self.system_prompt,
                )
                cand = skills._extract_json_payload(raw_resp)
                if isinstance(cand, dict):
                    parsed = cand
            except Exception as exc:
                logger.warning("Gemini PRO packaging blueprint failed for '%s' (%s); building dynamic blueprint.", topic_clean, exc)

        is_honda = "honda" in topic_clean.lower()
        is_nokia = any(k in topic_clean.lower() for k in ("nokia", "نوكيا", "symbian"))
        is_southwest = any(k in topic_clean.lower() for k in ("southwest", "ساوث ويست", "kelleher", "porter", "737", "napkin"))
        is_slack = any(k in topic_clean.lower() for k in ("slack", "سلاك", "glitch", "butterfield"))
        # High-curiosity storytelling fallback titles (no spoilers & no dry academic jargon)
        default_titles = (
            [
                "من شقة بـ 80 دولار ومواتير بتنفجر.. إزاي غلطة هوندا ابتلعت 50% من سوق أمريكا؟ | Business حواديت",
                "خطة هوندا المثالية كانت هتعلن إفلاسها في أمريكا.. إزاي غلطة غير مقصودة أنقذت الشركة؟ | حدوتة Honda",
                "الوثيقة السرية اللي خدعت كبرى شركات الاستشارات: ما لم تفهمه BCG عن غزو هوندا لأمريكا!",
                "المواتير بتسيح والوكلاء بيطردوهم.. اللحظة اللي حولت أكبر فضيحة يابانية لإمبراطورية بمليارات!",
                "إزاي خطة طوكيو لبست في الحيط قبل ما هوندا تقلب السوق الأمريكي؟ | قصة صعود Honda",
            ]
            if is_honda
            else (
                [
                    "ميكروباص السماء: إزاي رسمة على منديل ورق هزمت عمالقة الطيران في أمريكا؟ | Business حواديت",
                    "سر الـ 10 دقايق: كيف حققت ساوث ويست أرباحاً لـ 30 سنة بينما أفلس كل منافسيها؟",
                    "لماذا فشلت كل الشركات التي حاولت تقليد ساوث ويست؟ فخ 'الوقوف على حبلين' لمايكل بورتر",
                    "قالت 'لأ' للوجبات والدرجة الأولى.. الخطة المجنونة اللي صنعت إمبراطورية Boeing 737",
                    "تذكرة بـ 20 دولار هزمت الفخامة: القصة الحقيقية لمدرسة التموضع في قصة Southwest Airlines | Business حواديت",
                ]
                if is_southwest
                else (
                    [
                        "صرفوا 17 مليون دولار على لعبة فاشلة.. إزاي أداة شات جانبية اتباعت بـ 27 مليار دولار؟ | حدوتة Slack",
                        "عقلية الاكتشاف: كيف تحولت كارثة بـ 17 مليون دولار إلى إمبراطورية Slack؟ | Business حواديت",
                        "أغلى 'منتج ثانوي' في التاريخ: القصة الحقيقية وراء ولادة Slack من رماد لعبة Glitch",
                        "عندما هزم التعلم الميداني خطط الإدارة: أسرار 'المدرسة التعلّمية' لـ Henry Mintzberg في قصة سلاك",
                        "معركة الـ 27 مليار دولار مع مايكروسوفت: لماذا غير ستيوارت باترفيلد خطته بالكامل في الساعة الأخيرة؟",
                    ]
                    if is_slack
                    else [
                        f"خطة {topic_clean} كانت هتدمر الشركة.. إزاي قرار غير متوقع قلب السوق بالكامل؟ | Business حواديت",
                        f"كواليس الساعات الأخيرة في ملف {topic_clean}: ما لم يُحكَ عن المعركة الحقيقية وراء الكواليس!",
                        f"ليه فشل أذكى المديرين في توقع صدمة {topic_clean}؟ القصة الكاملة من الصفر للقمة",
                        f"من أزمة سيولة قاتلة إلى هيمنة عالمية: سر التحول المفاجئ في إمبراطورية {topic_clean}",
                        f"الحكاية الكاملة وراء {topic_clean}: لماذا انتصرت حركة الشارع على أوراق مجلس الإدارة؟",
                    ]
                )
            )
        )

        h0 = benchmark_hooks[0] if len(benchmark_hooks) > 0 else {}
        h1 = benchmark_hooks[1] if len(benchmark_hooks) > 1 else {}
        h2 = benchmark_hooks[2] if len(benchmark_hooks) > 2 else {}

        default_concepts = [
            {
                "archetype_id": 8,
                "layout_geometry": "forensic_metric_banner",
                "layout_variant": h0.get("layout_variant", "cinematic_glow"),
                "typography_style": h0.get("layout_variant", "cinematic_glow"),
                "color_palette": {
                    "primary_bg_rgb": [13, 59, 42],
                    "secondary_bg_rgb": [7, 18, 14],
                    "accent_glow_rgb": [212, 175, 55],
                    "highlight_word_hex": "#FACC15",
                },
                "midground_element": {
                    "type": "metric_banner",
                    "hero_text": "$250K" if is_honda else ("10 MIN" if is_southwest else ("$17M -> $27.7B" if is_slack else "$27.7B")),
                    "sublabel": "50% US MARKET" if is_honda else ("TEXAS TRIANGLE 1966" if is_southwest else ("GLITCH TO SLACK" if is_slack else f"{topic_clean.upper()} CASE STUDY")),
                    "entities": [topic_clean.upper(), "30+ YR PROFIT" if is_southwest else ("$27.7B EXIT" if is_slack else "50% US MARKET")],
                    "left_status": "FAILED",
                    "right_status": "30+ YR PROFIT" if is_southwest else ("$27.7B EXIT" if is_slack else "50% US MARKET"),
                    "trend_dir": "crash_to_rally",
                },
                "hook_arabic": h0.get(
                    "hook_arabic",
                    "المواتير انفجرت والخزنة فضيت!"
                    if is_honda
                    else (
                        "ليه اتباعت نوكيا بتلت تمن واتساب؟!"
                        if is_nokia
                        else (
                            "رسمة على منديل هزمت العمالقة!"
                            if is_southwest
                            else ("مكنوش يعرفوا ان الكنز الحقيقي بين ايديهم" if is_slack else "غلطة بمليارات!")
                        )
                    ),
                ),
                "hook_ar": h0.get(
                    "hook_arabic",
                    "المواتير انفجرت والخزنة فضيت!"
                    if is_honda
                    else (
                        "ليه اتباعت نوكيا بتلت تمن واتساب؟!"
                        if is_nokia
                        else (
                            "رسمة على منديل هزمت العمالقة!"
                            if is_southwest
                            else ("مكنوش يعرفوا ان الكنز الحقيقي بين ايديهم" if is_slack else "غلطة بمليارات!")
                        )
                    ),
                ),
                "line_1": h0.get(
                    "line_1",
                    "المواتير انفجرت"
                    if is_honda
                    else ("ليه اتباعت نوكيا" if is_nokia else ("رسمة على منديل" if is_southwest else ("مكنوش يعرفوا" if is_slack else ""))),
                ),
                "line_2": h0.get(
                    "line_2",
                    "والخزنة فضيت!"
                    if is_honda
                    else (
                        "بتلت تمن واتساب؟!"
                        if is_nokia
                        else ("هزمت العمالقة!" if is_southwest else ("ان الكنز الحقيقي بين ايديهم" if is_slack else ""))
                    ),
                ),
                "focal_word": h0.get(
                    "focal_word",
                    "والخزنة فضيت!"
                    if is_honda
                    else (
                        "بتلت تمن واتساب؟!"
                        if is_nokia
                        else (
                            "هزمت العمالقة!"
                            if is_southwest
                            else ("ان الكنز الحقيقي بين ايديهم" if is_slack else "بمليارات!")
                        )
                    ),
                ),
                "highlight_word": h0.get(
                    "focal_word",
                    "والخزنة فضيت!"
                    if is_honda
                    else (
                        "بتلت تمن واتساب؟!"
                        if is_nokia
                        else (
                            "هزمت العمالقة!"
                            if is_southwest
                            else ("ان الكنز الحقيقي بين ايديهم" if is_slack else "بمليارات!")
                        )
                    ),
                ),
                "tracking_subtitle": h0.get(
                    "tracking_subtitle",
                    "LOS ANGELES 1959 // FROM $0 TO 50% MARKET SHARE"
                    if is_honda
                    else (
                        "40% GLOBAL SHARE TO $7.2B COLLAPSE"
                        if is_nokia
                        else (
                            "SAN ANTONIO 1966 // THE TEXAS TRIANGLE"
                            if is_southwest
                            else ("THE LEARNING SCHOOL // HOW SLACK WAS BORN" if is_slack else "")
                        )
                    ),
                ),
                "verdict_stamp": h0.get("verdict_stamp", "CLASSIFIED"),
                "paired_title_index": 0,
                "concept_rationale": "Unified cinematic poster typography lockup paired with punchy curiosity-gap Arabic hook and focal spotlight word.",
            },
            {
                "archetype_id": 7,
                "layout_geometry": "split_comparison_arena",
                "layout_variant": h1.get("layout_variant", "crimson_trapezoid"),
                "typography_style": h1.get("layout_variant", "crimson_trapezoid"),
                "color_palette": {
                    "primary_bg_rgb": [13, 59, 42],
                    "secondary_bg_rgb": [7, 18, 14],
                    "accent_glow_rgb": [212, 175, 55],
                    "highlight_word_hex": "#FACC15",
                },
                "midground_element": {
                    "type": "comparison_arena",
                    "hero_text": "305cc VS 50cc" if is_honda else ("60 MIN VS 10 MIN" if is_southwest else ("GLITCH VS SLACK" if is_slack else "PLAN VS PIVOT")),
                    "sublabel": "TRADE-OFFS VS STRADDLING" if is_southwest else ("BYPRODUCT PIVOT" if is_slack else "PLAN VS PIVOT"),
                    "entities": [
                        "305cc PLAN" if is_honda else ("HUB STRADDLERS" if is_southwest else ("$17M GLITCH" if is_slack else f"{topic_clean.upper()} PLAN")),
                        "50cc PIVOT" if is_honda else ("737 POINT-TO-POINT" if is_southwest else ("SLACK CHAT OS" if is_slack else "50% PIVOT")),
                    ],
                    "left_status": "FAILED",
                    "right_status": "30+ YR PROFIT" if is_southwest else ("$27.7B EXIT" if is_slack else "50% US MARKET"),
                    "trend_dir": "crash_to_rally",
                },
                "hook_arabic": h1.get(
                    "hook_arabic",
                    "الخطة المثالية طلعت كذبة!"
                    if is_honda
                    else (
                        "الرسالة السرية دمرت نوكيا!"
                        if is_nokia
                        else (
                            "ميكروباص السماء سر الـ ١٠ دقايق!"
                            if is_southwest
                            else ("أداة شات داخلية صنعت إمبراطورية!" if is_slack else "خدعة قلبت السوق!")
                        )
                    ),
                ),
                "hook_ar": h1.get(
                    "hook_arabic",
                    "الخطة المثالية طلعت كذبة!"
                    if is_honda
                    else (
                        "الرسالة السرية دمرت نوكيا!"
                        if is_nokia
                        else (
                            "ميكروباص السماء سر الـ ١٠ دقايق!"
                            if is_southwest
                            else ("أداة شات داخلية صنعت إمبراطورية!" if is_slack else "خدعة قلبت السوق!")
                        )
                    ),
                ),
                "line_1": h1.get(
                    "line_1",
                    "الخطة المثالية"
                    if is_honda
                    else ("الرسالة السرية" if is_nokia else ("ميكروباص السماء" if is_southwest else ("أداة شات داخلية" if is_slack else ""))),
                ),
                "line_2": h1.get(
                    "line_2",
                    "طلعت كذبة!"
                    if is_honda
                    else ("دمرت نوكيا!" if is_nokia else ("سر الـ ١٠ دقايق!" if is_southwest else ("صنعت إمبراطورية!" if is_slack else ""))),
                ),
                "focal_word": h1.get(
                    "focal_word",
                    "طلعت كذبة!"
                    if is_honda
                    else ("دمرت نوكيا!" if is_nokia else ("سر الـ ١٠ دقايق!" if is_southwest else ("صنعت إمبراطورية!" if is_slack else "السوق!"))),
                ),
                "highlight_word": h1.get(
                    "focal_word",
                    "طلعت كذبة!"
                    if is_honda
                    else ("دمرت نوكيا!" if is_nokia else ("سر الـ ١٠ دقايق!" if is_southwest else ("صنعت إمبراطورية!" if is_slack else "السوق!"))),
                ),
                "tracking_subtitle": h1.get("tracking_subtitle", ""),
                "verdict_stamp": h1.get("verdict_stamp", "CLASSIFIED"),
                "paired_title_index": 2,
                "concept_rationale": "Skewed crimson trapezoid contrast banner on Line 1 stacked cleanly above electric-gold Line 2 focal statement.",
            },
            {
                "archetype_id": 9,
                "layout_geometry": "crisis_turnaround_banner",
                "layout_variant": h2.get("layout_variant", "archival_newspaper"),
                "typography_style": h2.get("layout_variant", "archival_newspaper"),
                "color_palette": {
                    "primary_bg_rgb": [13, 59, 42],
                    "secondary_bg_rgb": [7, 18, 14],
                    "accent_glow_rgb": [212, 175, 55],
                    "highlight_word_hex": "#FACC15",
                },
                "midground_element": {
                    "type": "turnaround_banner",
                    "hero_text": "1959 -> 1975" if is_honda else ("2007 -> 2013" if is_nokia else ("1966 -> 1996" if is_southwest else ("2012 -> 2020" if is_slack else "$250K -> #1"))),
                    "sublabel": "STRATEGIC FIT CASE" if is_southwest else ("LEARNING SCHOOL PIVOT" if is_slack else "MYTH DEBUNKED"),
                    "entities": ["NEAR CRASH", "GLOBAL #1"],
                    "left_status": "CRASH",
                    "right_status": "PORTER HBR 1996" if is_southwest else ("$27.7B SALESFORCE" if is_slack else "MYTH DEBUNKED"),
                    "trend_dir": "crash_to_rally",
                },
                "hook_arabic": h2.get(
                    "hook_arabic",
                    "دخلوا السوق غلط فاكتسحوا أمريكا!"
                    if is_honda
                    else (
                        "ضحكوا على الآيفون فاختفوا للأبد!"
                        if is_nokia
                        else (
                            'قالوا "لأ" للرفاهية فغزوا السماء!'
                            if is_southwest
                            else ("رموا خطتهم الأصلية فنجحت الشركة!" if is_slack else "وثيقة سقوط الصمت")
                        )
                    ),
                ),
                "hook_ar": h2.get(
                    "hook_arabic",
                    "دخلوا السوق غلط فاكتسحوا أمريكا!"
                    if is_honda
                    else (
                        "ضحكوا على الآيفون فاختفوا للأبد!"
                        if is_nokia
                        else (
                            'قالوا "لأ" للرفاهية فغزوا السماء!'
                            if is_southwest
                            else ("رموا خطتهم الأصلية فنجحت الشركة!" if is_slack else "وثيقة سقوط الصمت")
                        )
                    ),
                ),
                "line_1": h2.get(
                    "line_1",
                    "دخلوا السوق غلط"
                    if is_honda
                    else ("ضحكوا على الآيفون" if is_nokia else ('قالوا "لأ" للرفاهية' if is_southwest else ("رموا خطتهم الأصلية" if is_slack else ""))),
                ),
                "line_2": h2.get(
                    "line_2",
                    "فاكتسحوا أمريكا!"
                    if is_honda
                    else ("فاختفوا للأبد!" if is_nokia else ("فغزوا السماء!" if is_southwest else ("فنجحت الشركة!" if is_slack else ""))),
                ),
                "focal_word": h2.get(
                    "focal_word",
                    "فاكتسحوا أمريكا!"
                    if is_honda
                    else ("فاختفوا للأبد!" if is_nokia else ("فغزوا السماء!" if is_southwest else ("فنجحت الشركة!" if is_slack else "الصمت"))),
                ),
                "highlight_word": h2.get(
                    "focal_word",
                    "فاكتسحوا أمريكا!"
                    if is_honda
                    else ("فاختفوا للأبد!" if is_nokia else ("فغزوا السماء!" if is_southwest else ("فنجحت الشركة!" if is_slack else "الصمت"))),
                ),
                "tracking_subtitle": h2.get("tracking_subtitle", ""),
                "verdict_stamp": h2.get(
                    "verdict_stamp",
                    "HARVARD & BCG // 1975"
                    if is_honda
                    else ("HELSINKI // 2007" if is_nokia else ("HARVARD CASE // 1996" if is_southwest else ("MINTZBERG // LEARNING SCHOOL" if is_slack else "CLASSIFIED"))),
                ),
                "paired_title_index": 3,
                "concept_rationale": "Forensic archival torn parchment document block with tilted distressed print and crimson stamp seal.",
            },
        ]
        default_chapters = "\n".join([
            f"{_fmt_ts(0)} - المعضلة الاستراتيجية الأولى في ملف {topic_clean}",
            f"{_fmt_ts(dur_sec * 0.18)} - الصدمة الميدانية وفشل التوقعات النظرية",
            f"{_fmt_ts(dur_sec * 0.45)} - نقطة التحول واكتشاف الميزة الخفية",
            f"{_fmt_ts(dur_sec * 0.72)} - التفكيك الأكاديمي (الاستراتيجية المتعمدة مقابل الناشئة)",
            f"{_fmt_ts(dur_sec * 0.88)} - 3 دروس عملية لرواد الأعمال والقادة التنفيذيين",
        ])
        default_description = (
            f"ليه أكبر خطط الاستراتيجيين ساعات بتنهار قدام اختبار الواقع الأول، وإزاي صدفة في السوق ممكن تصنع إمبراطورية؟\n"
            f"في الحلقة دي من Business حواديت بنفتح ملف {topic_clean} من زاوية الإدارة الاستراتيجية واقتصاديات السوق.\n\n"
            f"📚 فصول الحلقة:\n{default_chapters}\n\n"
            f"📌 تابع Business حواديت: LinkedIn | X | YouTube"
        )
        default_tags = self.generate_high_intent_youtube_tags(
            topic_clean=topic_clean,
            is_honda=is_honda,
            is_nokia=is_nokia,
            is_southwest=is_southwest,
            is_slack=is_slack,
        )
        honda_exact_shorts = [
            {
                "start_time": "00:00.00",
                "end_time": "00:55.58",
                "vertical_hook_9_16": "مدير هوندا بينام على الأرض!",
                "caption": "مدير فرع أمريكا في شركة هوندا كان بيصحى يكنس الخردة في المخزن.. إزاي البداية الكارثية دي قلبت السوق الأمريكي؟ #Business_حواديت #هوندا #استراتيجية",
                "rationale": "Exact sentence-boundary opening hook snapped cleanly after لكابوس at 00:55.58.",
            },
            {
                "start_time": "07:16.96",
                "end_time": "08:36.88",
                "vertical_hook_9_16": "كبرياء المدير كاد يدمر الشركة!",
                "caption": "الفريق الياباني جاب معاه سكوتر صغير للتنقل.. لكن غرور الإدارة كاد يقضي على أكبر فرصة في تاريخهم! #Business_حواديت #قيادة #إدارة",
                "rationale": "Exact sentence-boundary Super Cub turning point cleanly bounded from 07:16.96 to 08:36.88.",
            },
            {
                "start_time": "10:33.92",
                "end_time": "11:27.90",
                "vertical_hook_9_16": "تقرير BCG المزيف وخدعة هوندا!",
                "caption": "تقرير مجموعة بوسطن الاستشارية (BCG) اللي كتبته للحكومة البريطانية كان بيحكي قصة تانية خالص.. الحقيقة الميدانية صادمة! #Business_حواديت #BCG #Mintzberg",
                "rationale": "Exact sentence-boundary academic reveal cleanly bounded across 10:33.92 to 11:27.90.",
            },
        ]
        default_shorts = (
            honda_exact_shorts
            if is_honda
            else [
                {
                    "start_time": _fmt_ts(dur_sec * 0.05),
                    "end_time": _fmt_ts(dur_sec * 0.05 + 52),
                    "vertical_hook_9_16": "المفاجأة في الخطة",
                    "caption": f"لماذا انهارت الخطة الأصلية في بداية رحلة {topic_clean}؟ #حواديت_بيزنس #استراتيجية",
                    "rationale": "Opening contradiction hook engineered for 80%+ 3-second hold.",
                },
                {
                    "start_time": _fmt_ts(dur_sec * 0.45),
                    "end_time": _fmt_ts(dur_sec * 0.45 + 55),
                    "vertical_hook_9_16": "نقطة التحول الحاسمة",
                    "caption": f"القرار الميداني الجريء الذي قلب موازين {topic_clean}. #ريادة_أعمال #إدارة",
                    "rationale": "Climax turning point before the academic synthesis.",
                },
                {
                    "start_time": _fmt_ts(dur_sec * 0.78),
                    "end_time": _fmt_ts(dur_sec * 0.78 + 50),
                    "vertical_hook_9_16": "الدرس التنفيذي الأهم",
                    "caption": "متى تتبع خطتك الصارمة ومتى تستمع لإشارة السوق؟ #حواديت_بيزنس #MBA",
                    "rationale": "High save/share executive takeaway ideal for LinkedIn Reels and Shorts.",
                },
            ]
        )

        case_title = "Honda 1959" if is_honda else f"{topic_clean} Case Study"
        default_slides = [
            {
                "slide_num": 1,
                "slide_type": "cover",
                "kicker": "STRATEGIC MANAGEMENT CASE STUDY",
                "headline": f"The Delusion of the Perfect Boardroom Strategy: {case_title}",
                "subtitle": "BCG (1975) credited omniscient long-range planning — Henry Mintzberg (1984) proved market reality rewrote the script.",
                "visual_prompt": "Imperial Emerald obsidian boardroom architectural background",
            },
            {
                "slide_num": 2,
                "slide_type": "theory_clash",
                "kicker": "THEORY CLASH // MINTZBERG FRAMEWORK",
                "headline": "The Planning School vs. The Learning School",
                "subtitle": "Two rival paradigms for how winning corporate strategy is actually formed.",
                "left_column": {
                    "title": "The Planning School (Deliberate Strategy)",
                    "tag": "INTENDED // TOP-DOWN",
                    "points": [
                        "Assumes senior leadership can forecast market demand cleanly.",
                        "Locks capital into heavyweight flagship bets (305cc Dream).",
                        "Treats deviation from the HQ blueprint as execution failure.",
                        "Breaks catastrophically when highway physics & service economics shift.",
                    ],
                },
                "right_column": {
                    "title": "The Learning School (Emergent Strategy)",
                    "tag": "ADAPTIVE // FRONTLINE",
                    "points": [
                        "Captures anomalies directly from field contact and real buyers.",
                        "Detects unplanned pull around a utility asset ($250 Super Cub).",
                        "Pivots distribution outside legacy channels (sporting & Sears stores).",
                        "Turns small-engine engineering mastery into a blue-ocean monopoly.",
                    ],
                },
            },
            {
                "slide_num": 3,
                "slide_type": "empirical_failure",
                "kicker": "EMPIRICAL AUTOPSY // LA 1959",
                "headline": "Why the Intended Strategy Collapsed on Contact",
                "subtitle": "Three operational bottlenecks destroyed Honda's initial US entry assumptions.",
                "kpi_cards": [
                    {
                        "metric": "$250,000",
                        "label": "Capital Cap vs. Multi-Million Budgets",
                        "detail": "MITI FX limits forced a $80/month LA apartment and left zero runway for service centers.",
                        "severity": "crimson",
                    },
                    {
                        "metric": "305cc",
                        "label": "Heavy Bike Channel & Highway Mismatch",
                        "detail": "Built for narrow Tokyo streets, Dream 305 bikes overheated under sustained US freeway speeds.",
                        "severity": "crimson",
                    },
                    {
                        "metric": "Clutch & Oil",
                        "label": "Mechanical Failure & Warranty Bleed",
                        "detail": "Blown clutches and leaking oil forced damaged engines to be crated back to Japan, burning cash.",
                        "severity": "crimson",
                    },
                ],
            },
            {
                "slide_num": 4,
                "slide_type": "emergent_pivot",
                "kicker": "FIELD DISCOVERY // UNPLANNED BREAKTHROUGH",
                "headline": "The Emergent Pivot That Created a New Market",
                "subtitle": "How frontline friction unlocked the 50cc commuter revolution.",
                "timeline": [
                    {
                        "step": "01",
                        "title": "Los Angeles Street Friction & Utility Pull",
                        "detail": "Kawashima's team rode personal 50cc Super Cubs solely to run errands; everyday commuters kept asking where to buy them.",
                    },
                    {
                        "step": "02",
                        "title": "Swallowing Executive Pride at Zero Cash",
                        "detail": "Blocked from motorcycle dealers due to Dream 305 failures, Honda pivoted to outdoor, hardware, and Sears retail buyers.",
                    },
                    {
                        "step": "03",
                        "title": "'You Meet the Nicest People on a Honda'",
                        "detail": "Reframing motorcycling from outlaw rebellion to everyday suburban utility expanded the market to 50% US share in 5 years.",
                    },
                ],
                "highlight_stat": "50% US Motorcycle Market Share Within 5 Years",
            },
            {
                "slide_num": 5,
                "slide_type": "strategy_diagram",
                "kicker": "CONCEPTUAL ARCHITECTURE // MINTZBERG (1984)",
                "headline": "Mintzberg's Strategy Flow Diagram",
                "subtitle": "Realized strategy is rarely what HQ wrote — it is where Deliberate intent meets Emergent reality.",
                "nodes": {
                    "intended": "Intended Strategy (US Heavyweight Plan)",
                    "unrealized": "Unrealized Strategy (Dream 305 Dropped)",
                    "deliberate": "Deliberate Strategy (Precision Small-Engine Core)",
                    "emergent": "Emergent Strategy (50cc Super Cub + Sears Pull)",
                    "realized": "Realized Strategy (50% US Dominance)",
                },
            },
            {
                "slide_num": 6,
                "slide_type": "boardroom_diagnostic",
                "kicker": "EXECUTIVE DIAGNOSTIC // BOARDROOM MANDATES",
                "headline": "Three Disciplines Every Leadership Team Must Institutionalize",
                "subtitle": "Translating Mintzberg's empirical findings into capital-allocation governance.",
                "takeaways": [
                    {
                        "num": "01",
                        "title": "Stop Rewarding Planning Theater",
                        "detail": "Audit strategy decks as falsifiable field hypotheses — never penalize teams for disproving HQ assumptions early.",
                    },
                    {
                        "num": "02",
                        "title": "Instrument Frontline Feedback Loops",
                        "detail": "Give operational teams authority to escalate unexpected customer pull before sunk-cost pride buries the signal.",
                    },
                    {
                        "num": "03",
                        "title": "Allocate 20% Runway for Emergent Pivots",
                        "detail": "Ring-fence discretionary capital exclusively for unplanned adjacent opportunities validated by unit-level traction.",
                    },
                ],
            },
            {
                "slide_num": 7,
                "slide_type": "cta_summary",
                "kicker": "SYNTHESIS // BUSINESS حواديت PLAYBOOK",
                "headline": "Plans Are Baselines — Real Strategy Lives on the Street",
                "body": "Honda did not defeat Harley-Davidson by executing a flawless playbook; they survived because frontline desperation forced them to listen to an ignored $250 scooter when the original 305cc blueprint burned through its $250K runway.",
                "cta_title": "Watch the Full Arabic Forensic Documentary",
                "cta_subtitle": "Stream the complete episode breakdown on the Business حواديت YouTube channel.",
            },
        ]

        if is_southwest:
            default_linkedin_post = (
                f"Every major airline CEO laughed at a drawing on a cocktail napkin — until it bled their billion-dollar hubs dry.\n\n"
                f"In Michael Porter's landmark 1996 Harvard Business Review paper ('What Is Strategy?'), Southwest Airlines became the gold standard of Strategic Fit and intentional Trade-Offs:\n\n"
                f"1) Operational Effectiveness vs. Strategy: Rivals couldn't copy Southwest's 10-minute gate turnaround because their hub-and-spoke systems fought against it.\n"
                f"2) Saying 'No' to Luxury: No assigned seats, no hot meals, no baggage transfers, and a single Boeing 737 fleet — turning every constraint into a speed-and-cost flywheel.\n"
                f"3) The Straddling Trap: When Continental Lite and United Shuttle tried to offer 'low fares PLUS frills', they destroyed their own strategic fit and lost hundreds of millions.\n\n"
                f"Swipe through the 7-slide Porter Strategic Fit Playbook below.\n\n"
                f"Full forensic Arabic documentary live on Business حواديت (YouTube).\n"
                f"#CompetitiveStrategy #MichaelPorter #StrategicFit #SouthwestAirlines #HawadeetBusiness #MBA"
            )
            default_linkedin_post_ar = (
                f"أكبر شركات الطيران في أمريكا ضحكت على رسمة على منديل ورق — وبعدها بسنين الرسمة دي نزفتهم مليارات.\n\n"
                f"في دراسة مايكل بورتر الشهيرة في HBR، ساوث ويست علمتنا إن الاستراتيجية الحقيقية مش إنك تعمل كل حاجة أحسن من منافسك.. الاستراتيجية هي إنك تقرر إيه اللي **مش هتعمله**.\n\n"
                f"تصفح الـ 7 شرائح في الدليل التنفيذي بالأسفل، وشاهد التحليل المالي الكامل على قناة Business حواديت.\n"
                f"#حواديت_بيزنس #إدارة_الأعمال #استراتيجية #مايكل_بورتر"
            )
        elif is_slack:
            default_linkedin_post = (
                f"Burning $17M on a failed product usually ends a startup. Stewart Butterfield used the ashes to build a $27.7B exit.\n\n"
                f"Through Henry Mintzberg's Learning School lens, Slack is business history's sharpest lesson in abandoning a sunk-cost blueprint:\n\n"
                f"1) Mine the Byproduct: The distributed team couldn't imagine working without the internal IRC chat hub they hacked together to kill email clutter.\n"
                f"2) Bottom-Up Adoption: Instead of pitching CIO gatekeepers, Slack spread virally across engineering squads until enterprises were forced to upgrade.\n"
                f"3) Connective Nervous System: Wiring Google Drive, Gmail, and GitHub turned chat into the workplace OS — scaling to a $27.7B Salesforce acquisition.\n\n"
                f"Swipe through the 7-slide Mintzberg Learning School Playbook below.\n\n"
                f"Full forensic Arabic documentary live on Business حواديت (YouTube).\n"
                f"#LearningSchool #HenryMintzberg #EmergentStrategy #Slack #ProductPivot #HawadeetBusiness #MBA"
            )
            default_linkedin_post_ar = (
                f"حرقوا 17 مليون دولار على لعبة فاشلة — وقبل الإغلاق بساعات اكتشفوا الكنز في أداة جانبية جوا المكتب بـ 27.7 مليار دولار.\n\n"
                f"الدرس الأهم للمديرين والمؤسسين: خطتك الاستراتيجية فرضية بتختبرها في السوق مش نص مقدس.\n\n"
                f"تصفح الـ 7 شرائح بالأسفل، وشاهد التشريح الكامل على قناة Business حواديت.\n"
                f"#حواديت_بيزنس #ريادة_الأعمال #استراتيجية #سلاك"
            )
        else:
            default_linkedin_post = (
                f"Most boardrooms reward disciplined execution of a flawed plan — until cash hits zero.\n\n"
                f"A landmark Boston Consulting Group (BCG) report praised {topic_clean}'s global rise as a masterpiece of deliberate, analytical planning.\n"
                f"Nearly a decade later, Henry Mintzberg interviewed the executives who actually lived through Los Angeles on a shoestring $250,000 budget.\n\n"
                f"The real story shattered every textbook assumption:\n"
                f"1) Their Deliberate Strategy (305cc heavyweight motorcycles against Harley-Davidson) overheated on US freeways and drained working capital.\n"
                f"2) Executive pride initially dismissed the 50cc Super Cub commuters were begging to buy off the street.\n"
                f"3) Only when treasury hit zero did emergent reality win — unlocking Sears & sporting channels and capturing 50% of US sales.\n\n"
                f"Swipe through the 7-slide Executive Strategy Playbook below to audit whether your roadmap leaves room for emergent breakthroughs.\n\n"
                f"Full forensic Arabic documentary live now on Business حواديت (YouTube).\n"
                f"#CorporateStrategy #HenryMintzberg #EmergentStrategy #ExecutiveLeadership #HawadeetBusiness #MBA"
            )
            default_linkedin_post_ar = (
                f"ليه أخطر لحظة في أي شركة هي لما مجلس الإدارة يصر على 'الخطة المثالية' والشارع بيقول العكس تماماً؟\n\n"
                f"في حالة {topic_clean}، الخطة الرسمية كانت بتنزف الكاش والمواتير بتسيح على الطريق.. والإنقاذ جه من منتج صغير الإدارة نفسها كانت مكسوفة تبيعه!\n\n"
                f"تصفح الـ 7 شرائح في الدليل التنفيذي بالأسفل، وشاهد التحليل المالي الكامل على قناة Business حواديت.\n"
                f"#حواديت_بيزنس #إدارة_الأعمال #تخطيط_استراتيجي #قيادة_الشركات"
            )

        titles = [str(t).strip() for t in (parsed.get("youtube_titles") or []) if str(t).strip()][:5]
        while len(titles) < 5:
            titles.append(default_titles[len(titles)])

        raw_concepts = parsed.get("thumbnail_concepts") or []
        concepts: List[Dict[str, Any]] = []
        valid_geometries = ("forensic_metric_banner", "split_comparison_arena", "crisis_turnaround_banner")
        for idx in range(3):
            base_c = dict(default_concepts[idx])
            cand_c = raw_concepts[idx] if idx < len(raw_concepts) and isinstance(raw_concepts[idx], dict) else {}
            geom = cand_c.get("layout_geometry")
            if geom not in valid_geometries:
                geom = valid_geometries[idx]
            arch_default = base_c["archetype_id"]
            try:
                arch_val = int(cand_c.get("archetype_id", arch_default))
            except Exception:
                arch_val = arch_default
            # Enforce strict Studio Brand Palette (#0D3B2A / #07120E / #D4AF37 / #FACC15)
            cp = {
                "primary_bg_rgb": [13, 59, 42],
                "secondary_bg_rgb": [7, 18, 14],
                "accent_glow_rgb": [212, 175, 55],
                "highlight_word_hex": "#FACC15",
            }
            mg_raw = cand_c.get("midground_element") if isinstance(cand_c.get("midground_element"), dict) else {}
            mg = {
                "type": str(mg_raw.get("type") or base_c["midground_element"]["type"]),
                "hero_text": str(mg_raw.get("hero_text") or base_c["midground_element"]["hero_text"]),
                "sublabel": str(mg_raw.get("sublabel") or base_c["midground_element"]["sublabel"]),
                "entities": [str(e) for e in (mg_raw.get("entities") or base_c["midground_element"]["entities"])][:2],
                "left_status": str(mg_raw.get("left_status") or base_c["midground_element"].get("left_status", "FAILED")),
                "right_status": str(mg_raw.get("right_status") or base_c["midground_element"].get("right_status", "50% MARKET")),
                "trend_dir": str(mg_raw.get("trend_dir") or base_c["midground_element"].get("trend_dir", "crash_to_rally")),
            }
            if is_honda or is_nokia or is_southwest or is_slack:
                hook_ar = base_c["hook_arabic"]
                hl_word = base_c["focal_word"]
                line_1 = base_c.get("line_1", "")
                line_2 = base_c.get("line_2", "")
                cand_variant = base_c["layout_variant"]
                tracking_sub = base_c.get("tracking_subtitle", "")
                verdict_stamp = base_c.get("verdict_stamp", "CLASSIFIED")
            else:
                raw_hook = str(cand_c.get("hook_arabic") or cand_c.get("hook_ar") or base_c["hook_arabic"]).strip()
                raw_focal = str(
                    cand_c.get("focal_word") or cand_c.get("highlight_word") or base_c["focal_word"]
                ).strip()
                if IdeationAgent.is_banned_textbook_hook(raw_hook):
                    hook_ar, hl_word = base_c["hook_arabic"], base_c["focal_word"]
                else:
                    hook_ar, hl_word = IdeationAgent.sanitize_thumbnail_hook(raw_hook, raw_focal)
                    if not hook_ar:
                        hook_ar, hl_word = base_c["hook_arabic"], base_c["focal_word"]

                line_1 = str(cand_c.get("line_1") or (base_c.get("line_1", "") if hook_ar == base_c["hook_arabic"] else "")).strip()
                line_2 = str(cand_c.get("line_2") or (base_c.get("line_2", "") if hook_ar == base_c["hook_arabic"] else "")).strip()

                valid_variants = ("cinematic_glow", "crimson_trapezoid", "archival_newspaper")
                cand_variant = str(
                    cand_c.get("typography_style") or cand_c.get("layout_variant") or base_c["layout_variant"]
                ).strip()
                if cand_variant not in valid_variants:
                    cand_variant = base_c["layout_variant"]

                raw_tracking = str(
                    cand_c.get("tracking_subtitle") if cand_c.get("tracking_subtitle") is not None else base_c.get("tracking_subtitle", "")
                ).strip()
                tracking_sub = " ".join(raw_tracking.upper().split()[:8])
                verdict_stamp = " ".join(
                    str(cand_c.get("verdict_stamp") or base_c.get("verdict_stamp", "CLASSIFIED")).upper().split()[:3]
                ) or "CLASSIFIED"

            concepts.append({
                "archetype_id": arch_val,
                "layout_geometry": geom,
                "layout_variant": cand_variant,
                "typography_style": cand_variant,
                "color_palette": cp,
                "midground_element": mg,
                "hook_arabic": hook_ar,
                "hook_ar": hook_ar,
                "line_1": line_1,
                "line_2": line_2,
                "focal_word": hl_word,
                "highlight_word": hl_word,
                "tracking_subtitle": tracking_sub,
                "verdict_stamp": verdict_stamp,
                "paired_title_index": int(cand_c.get("paired_title_index", base_c["paired_title_index"])) % 5,
                "concept_rationale": str(cand_c.get("concept_rationale") or base_c["concept_rationale"]),
            })

        banned_trivia = {"كيهاتشيرو كواشيما", "سويتشيرو هوندا", "You meet the nicest people on a Honda"}
        raw_tags = [
            str(t).strip()
            for t in (parsed.get("youtube_tags") or [])
            if str(t).strip() and str(t).strip() not in banned_trivia
        ]
        # Guarantee our 4-Bucket High-Intent Search SEO Tags (25 tags)
        youtube_tags = list(default_tags[:25])

        raw_shorts = parsed.get("shorts_extraction_plan") or []
        shorts_plan: List[Dict[str, Any]] = []
        for idx in range(3):
            base_s = default_shorts[idx]
            cand_s = raw_shorts[idx] if idx < len(raw_shorts) and isinstance(raw_shorts[idx], dict) else {}
            hook_v = str(base_s["vertical_hook_9_16"] if is_honda else (cand_s.get("vertical_hook_9_16") or base_s["vertical_hook_9_16"]))
            cap_v = str(cand_s.get("caption") or base_s["caption"])
            shorts_plan.append({
                "start_time": str(base_s["start_time"] if is_honda else (cand_s.get("start_time") or base_s["start_time"])),
                "end_time": str(base_s["end_time"] if is_honda else (cand_s.get("end_time") or base_s["end_time"])),
                "vertical_hook_9_16": hook_v,
                "caption": cap_v,
                "rationale": str(cand_s.get("rationale") or base_s["rationale"]),
                "platform_metadata": self._build_5_platform_short_metadata(topic_clean, hook_v, cap_v, idx),
            })

        raw_slides = parsed.get("linkedin_carousel_slides") or []
        effective_default_slides = (
            CMOAgent.build_honda_tactical_playbook_slides()
            if is_honda
            else (
                CMOAgent.build_nokia_innovators_dilemma_slides()
                if is_nokia
                else (
                    CMOAgent.build_southwest_strategic_fit_slides()
                    if is_southwest
                    else (
                        CMOAgent.build_slack_learning_school_slides()
                        if is_slack
                        else default_slides
                    )
                )
            )
        )
        carousel_slides: List[Dict[str, Any]] = []
        for idx in range(7):
            base_sl = dict(effective_default_slides[idx])
            cand_sl = raw_slides[idx] if idx < len(raw_slides) and isinstance(raw_slides[idx], dict) else {}
            merged_sl = dict(base_sl)
            if not is_honda and not is_nokia and not is_southwest and not is_slack:
                for k in ("kicker", "headline", "subtitle", "body", "visual_prompt", "highlight_stat", "cta_title", "cta_subtitle"):
                    if cand_sl.get(k):
                        merged_sl[k] = str(cand_sl[k]).strip()
                for dict_k in ("left_column", "right_column", "nodes"):
                    if isinstance(cand_sl.get(dict_k), dict) and cand_sl[dict_k]:
                        merged_sl[dict_k] = cand_sl[dict_k]
                for list_k in ("kpi_cards", "timeline", "takeaways"):
                    if isinstance(cand_sl.get(list_k), list) and len(cand_sl[list_k]) >= 3:
                        merged_sl[list_k] = cand_sl[list_k][:3]
            merged_sl["slide_num"] = idx + 1
            carousel_slides.append(merged_sl)

        if is_southwest:
            default_thread = [
                f"1/6 إزاي رسمة بسيطة على منديل في حانة بتكساس سنة 1966 هزمت عمالقة الطيران الأمريكي اللي معاهم مليارات الدولارات؟ قصة {topic_clean} الحقيقية 🧵👇",
                f"2/6 القاعدة الذهبية: الشركات الكبرى كانت محبوسة في نظام (Hub & Spoke) وطيارات فخمة ووجبات ساخنة، بس ده خلاها بطيئة ومثقلة بالتكاليف.",
                f"3/6 نقطة الصدام: في السبعينيات، شركة طيران ساوث ويست قالت \"لأ\" لكل الرفاهية — مفيش مقاعد محجوزة، مفيش وجبات، ونوع طيارة واحد فقط (Boeing 737).",
                f"4/6 سر الـ 10 دقايق: لأن الطيارة بتنزل وتطلع في 10 دقايق بس، كل طيارة طارت ساعات أكتر، وبدأت تغزو السماء كأرخص و\"أسرع\" ميكروباص طائر!",
                f"5/6 ليه المنافسين فشلوا لما قلدوا؟ مايكل بورتر (HBR 1996) سماها فخ التشتت (Straddling): Continental Lite وUnited حاولوا يجمعوا بين الرخيص والفخم فخسروا الملايين.",
                f"6/6 الدرس التنفيذي من يحيى جابر: الاستراتيجية الحقيقية هي التضحية (Trade-offs) والتناغم (Strategic Fit).. شوف التشريح الكامل على قناة Business حواديت.",
            ]
        elif is_slack:
            default_thread = [
                f"1/6 في أغسطس 2012 ستيوارت باترفيلد كان فاضله ساعات ويقفل شركته بعد ما حرق 17 مليون دولار على لعبة فاشلة.. إزاي الأداة الجانبية للموظفين اتباعت بـ 27.7 مليار دولار؟ قصة {topic_clean} 🧵👇",
                f"2/6 الخطة المتعمدة: 3 سنين شغل على لعبة Glitch المبنية بـ Flash، لكن أبل أعلنت الحرب على Flash ومنافسة الترفيه قتلت اللعبة.",
                f"3/6 نقطة الصدام: 37 موظف بين سان فرانسيسكو وفانكوفر يستعدوا للإغلاق، لكن باترفيلد لاحظ إنهم مش بيبعتوا إيميلات خالص — عندهم أداة شات IRC داخلية متصلين بيها 24 ساعة!",
                f"4/6 سؤال الإنقاذ: جمع الفريق وسألهم \"تتخيلوا لو رُحتوا شركة تانية تشتغلوا من غير الشات ده؟\" الإجابة بالإجماع: مستحيل! الكنز الحقيقي كان قدام عينيهم طول الوقت.",
                f"5/6 المدرسة التعلّمية لـ Mintzberg: رموا اللعبة وحولوا الـ Byproduct لمنتج يحل فوضى الإيميلات، وانتشر بنظام Bottom-up للموظفين قبل تحدي Teams واستحواذ Salesforce بـ 27.7 مليار دولار.",
                f"6/6 الدرس التنفيذي من يحيى جابر: الاستراتيجية مش ملف PDF جامد، الاستراتيجية اكتشاف مستمر.. شوف التشريح الكامل على قناة Business حواديت.",
            ]
        else:
            default_thread = [
                f"1/6 مدير شركة بمليارات الدولارات نايم على الأرض بياكل سردين.. ومواتيره بتسيح في وش الزباين! إزاي اللحظة دي قلبت تاريخ {topic_clean}؟ (مش اللي في كتب الإدارة) 👇",
                f"2/6 الخطة الرسمية في مجلس الإدارة كانت واضحة: ننافس العمالقة بمنتج ضخم.. بس من أول أسبوع على الطريق، الواقع كشف كارثة محدش حسبها! 👇",
                f"3/6 الكاش بيخلص، الموزعين بيقفلوا الباب، والإدارة فاضلها خطوة وتعلن الإفلاس.. لحد ما حصلت حاجة غير متوقعة في الشارع! 👇",
                f"4/6 الناس بتجري ورا موظفي الشركة عشان يشتروا المنتج الصغير اللي الإدارة كانت مكسوفة تبيعه عشان 'البرستيج'.. بس الغرور الإداري رفض يسمع! 👇",
                f"5/6 لحظة الصفر هي اللي كسرت الكبرياء: اقتنصوا الفرصة الناشئة (Emergent Strategy) وفتحوا قنوات توزيع جديدة قلبتهم لـ 50% من السوق! 👇",
                f"6/6 الدرس التنفيذي من يحيى جابر: خطتك الاستراتيجية بداية طريق مش سجن.. شوف التشريح المالي الكامل الآن على قناة Business حواديت.",
            ]
        raw_thread = [str(tw).strip() for tw in (parsed.get("x_thread_posts") or []) if str(tw).strip()][:6]
        while len(raw_thread) < 6:
            raw_thread.append(default_thread[len(raw_thread)])
        if is_honda:
            raw_thread = default_thread

        facebook_post_ar = (
            f"تفتكر إيه اللي ينقذ شركة على وشك الإفلاس.. خطة استشارية بـ 100 صفحة ولا صدفة في الشارع محدش عمل حسابها؟\n\n"
            f"في حالة {topic_clean}، الإدارة كانت داخلة السوق بخطة مثالية على الورق، بس الواقع الميداني كسر كل التوقعات: "
            f"المنتج الضخم فشل والميزانية خلصت، وفي نفس الوقت السوق نفسه كان بيطلب منتج صغير الإدارة مكسوفة تبيعه!\n\n"
            f"أكتر حاجة اتعلمناها من القصة دي إن 'الغرور الاستراتيجي' أخطر من المنافسين — وإن الشطارة مش إنك تنفذ الخطة بحذافيرها، "
            f"الشطارة إنك تلقط إشارة السوق قبل ما الخزنة تفضى.\n\n"
            f"شاهد التشريح الكامل لحلقة {topic_clean} على يوتيوب الآن، وقولنا في التعليقات: لو مكان المدير العام، كنت هتتمسك بالخطة ولا تسمع كلام الشارع؟"
        )
        linkedin_post_en = str(
            default_linkedin_post if (is_southwest or is_slack) else (parsed.get("linkedin_executive_post") or default_linkedin_post)
        ).strip()

        pinned_comment_ar = (
            "لو إنت مكان مدير هوندا في يونيو ١٩٥٩ والمحركات الرئيسية بتنفجر على الطريق والكاش في البنك قرب يخلص: "
            "كنت هتاخد قرار الانسحاب فوراً، ولا تكمل في السوق إزاي؟ شاركنا قرارك قبل ما تكمل الحلقة 👇"
            if is_honda
            else f"ملخص مجلس الإدارة لحلقة {topic_clean} وسؤال المناقشة متاح الآن — شاركنا رأيك التنفيذي في التعليقات 👇"
        )

        refs_info = self.build_academic_references_block(
            topic_clean=topic_clean,
            is_honda=is_honda,
            is_nokia=is_nokia,
            is_southwest=is_southwest,
            is_slack=is_slack,
        )
        final_desc = self.ensure_academic_references_in_description(
            str(parsed.get("youtube_description") or default_description).strip(),
            topic_clean=topic_clean,
            is_honda=is_honda,
            is_nokia=is_nokia,
            is_southwest=is_southwest,
            is_slack=is_slack,
        )

        core_fw = (
            "Mintzberg's Deliberate vs. Emergent Strategy"
            if is_honda
            else (
                "Christensen's Innovator's Dilemma"
                if is_nokia
                else (
                    "Porter's Strategic Fit & Trade-Offs"
                    if is_southwest
                    else (
                        "Mintzberg's Learning School & Pivot"
                        if is_slack
                        else "Strategic Management & Competitive Advantage"
                    )
                )
            )
        )
        weekly_dual_3min_shorts = self.build_weekly_dual_3min_shorts_plan(
            episode_topic=topic_clean,
            core_framework=core_fw,
        )

        return {
            "episode_topic": topic_clean,
            "duration_seconds": round(dur_sec, 1),
            "duration_formatted": f"{dur_mm:02d}:{dur_ss:02d}",
            "youtube_titles": titles,
            "pinned_comment_ar": pinned_comment_ar,
            "thumbnail_concepts": concepts,
            "youtube_description": final_desc,
            "academic_references": refs_info["references_list"],
            "academic_references_block": refs_info["formatted_block"],
            "video_end_roll_references": refs_info["video_end_roll_lines"],
            "youtube_tags": youtube_tags,
            "shorts_extraction_plan": shorts_plan,
            "weekly_dual_3min_shorts": weekly_dual_3min_shorts,
            "linkedin_carousel_slides": carousel_slides,
            "facebook_post_ar": facebook_post_ar,
            "linkedin_post_ar": default_linkedin_post_ar,
            "linkedin_post_en": linkedin_post_en,
            "linkedin_executive_post": linkedin_post_en,
            "x_thread_ar": raw_thread,
            "x_thread_posts": raw_thread,
        }

    def build_upstream_packaging_brief(self, pitch: Dict[str, Any]) -> Dict[str, Any]:
        """
        STATE_1 Upstream Packaging Brief:
        Locks the 4 YouTube Packaging Elements before scriptwriting begins:
        1) Thumbnail Hook (<= 5 words)
        2) 5 Mandatory Arabic Viral Title Archetypes (complementarity <= 0.20 overlap)
        3) First-15s Silent Autoplay-on-Hover Visual Hook (V3 motion + 1.15x punch-in in Block 1)
        4) First-30s Spoken Payoff
        """
        company = str(pitch.get("company_or_case_study") or pitch.get("topic") or "Global Case").strip()
        theory = str(pitch.get("core_theory_or_framework") or "Strategic Management").strip()
        thumb_concept = pitch.get("thumbnail_concept") or {}
        thumb_hook = str(
            thumb_concept.get("arabic_text_hook")
            or pitch.get("hook_arabic")
            or f"أسرار {company}"
        ).strip()

        title_archetypes = [
            {
                "archetype": "PARADOX",
                "label_ar": "مفارقة النجاح والفشل",
                "title_ar": f"لماذا سقطت {company} في قمة مجدها؟ المفارقة التي خدعت الجميع | Business حواديت",
            },
            {
                "archetype": "TITAN_DUEL",
                "label_ar": "صراع العمالقة",
                "title_ar": f"المعركة السرية وراء {company}: كيف كسب المنافس الجولة؟ | Business حواديت",
            },
            {
                "archetype": "FORENSIC_NUMBER",
                "label_ar": "الرقم السري / التشريح المالي",
                "title_ar": f"تشريح أرقام {company}: الحقيقة المخفية في القوائم المالية | Business حواديت",
            },
            {
                "archetype": "EXECUTIVE_MIRROR",
                "label_ar": "مرآة مجلس الإدارة",
                "title_ar": f"القرار الذي يواجه كل مدير تنفيذي: درس {company} لمجلس إدارتك | Business حواديت",
            },
            {
                "archetype": "EVERGREEN_BLUEPRINT",
                "label_ar": "الدرس الاستراتيجي للبحث",
                "title_ar": f"كيف تطبق {theory}؟ قراءة استراتيجية في تجربة {company} | Business حواديت",
            },
        ]

        title_ar = str(
            pitch.get("working_title_arabic")
            or title_archetypes[0]["title_ar"]
        ).strip()

        comp = skills.check_title_thumbnail_complementarity(title_ar, thumb_hook)
        return {
            "stage": "STATE_1_PACKAGING_BRIEF",
            "company": company,
            "title_ar": title_ar,
            "title_archetypes": title_archetypes,
            "hook_arabic": thumb_hook,
            "silent_hover_visual_hook_15s": (
                f"Block 1 (0:00-0:15): Immediate V3 2.5D forensic evidence motion + 1.15x center punch-in "
                f"for muted autoplay-on-hover curiosity around {company}."
            ),
            "first_30s_payoff": str(pitch.get("the_hook_mystery") or ""),
            "complementarity_audit": comp,
        }

    def design_thematic_weekly_reels_plan(
        self,
        main_episode_script: Dict[str, Any],
        thematic_reel_seeds: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        ModelTier.PRO Thematic Weekly Reels Planner:
        Scripts 3 high-impact vertical Reels from the week's short trending global business news/articles,
        explicitly bridging each short news story to the strategic lesson of Sunday's Main Episode.
        """
        ep_meta = main_episode_script.get("episode_metadata") or {}
        main_title = str(
            ep_meta.get("working_title_arabic")
            or main_episode_script.get("title")
            or "حلقة الأحد الرئيسية | Business حواديت"
        )
        seeds = list(thematic_reel_seeds or [])[:3]
        while len(seeds) < 3:
            idx = len(seeds) + 1
            seeds.append({
                "title": f"Global Business Trend Signal #{idx}",
                "theme_tag": "Strategy",
                "summary": f"Short trending corporate case reinforcing {main_title}.",
            })

        reels: List[Dict[str, Any]] = []
        if not getattr(self.api_handler.rate_limiter, "test_mode", False) and self.api_handler.api_key:
            prompt = f"""{self.system_prompt}

Main Episode (Sunday): "{main_title}"
3 Paired Thematic Reel Seeds:
{json.dumps(seeds, ensure_ascii=False)}

Script 3 punchy 45-60s vertical Reels (Egyptian عامية المثقفين). Each Reel MUST open with the trending global news item and explicitly bridge to Sunday's Main Episode strategic lesson.
Return STRICTLY valid JSON:
{{
  "reels": [
    {{"reel_number": 1, "news_catalyst": "...", "theme_tag": "...", "hook_ar": "...", "bridge_to_main_episode_ar": "...", "cta_ar": "..."}}
  ]
}}"""
            try:
                raw = self.api_handler.call_gemini(
                    prompt=prompt,
                    model=ModelTier.PRO.value,
                    system_instruction=self.system_prompt,
                )
                parsed = skills._extract_json_payload(raw)
                if isinstance(parsed, dict) and isinstance(parsed.get("reels"), list):
                    reels = [dict(r) for r in parsed["reels"][:3] if isinstance(r, dict)]
            except Exception as exc:
                logger.warning("CMO PRO thematic reels planning fallback (%s)", exc)

        if len(reels) < 3:
            reels = []
            for idx, seed in enumerate(seeds[:3], start=1):
                news_title = str(seed.get("title") or f"Global Business News #{idx}")
                theme = str(seed.get("theme_tag") or "Strategy")
                reels.append({
                    "reel_number": idx,
                    "news_catalyst": news_title,
                    "theme_tag": theme,
                    "hook_ar": f"خبر الأسبوع في {theme}: إزاي قصة «{news_title[:55]}» بتأكد نفس القانون الإداري اللي شرحناه يوم الأحد؟",
                    "bridge_to_main_episode_ar": f"نفس المبدأ الاستراتيجي اللي فككناه في حلقة «{main_title}» بيتكرر قدامنا النهارده بالأرقام.",
                    "cta_ar": "شوف التحليل الكامل في حلقة الأحد عبر رابط الفيديو المرتبط (Related Video).",
                    "structure_rule": "80% Micro-Resolution / 20% Cliffhanger Bridge",
                    "native_related_video_link": True,
                })

        return {
            "main_episode_title": main_title,
            "total_reels": len(reels),
            "funnel_rule": "80% Micro-Resolution / 20% Cliffhanger Bridge + Native YouTube Related Video Link",
            "weekly_reels": reels,
        }

    def generate_weekly_prelaunch_teaser_kit(
        self,
        episode_number: int,
        episode_topic: str,
        blueprint: Dict[str, Any],
        output_dir: Path | str,
        base_cover_image: Optional[Path | str] = None,
    ) -> Dict[str, Any]:
        """Generate spoiler-free weekly teaser kit (weekly_prelaunch_teaser_kit.md + 1080x1350 ISSUE NO. 0X cover)."""
        out_root = Path(output_dir)
        out_root.mkdir(parents=True, exist_ok=True)
        topic = str(episode_topic or blueprint.get("episode_topic") or f"Episode {episode_number}").strip()
        is_honda = "honda" in topic.lower() or "هوندا" in topic

        # Resolve base plate for cover
        bg_cand = Path(base_cover_image) if base_cover_image else None
        if not bg_cand or not bg_cand.exists():
            repo_root = Path(__file__).resolve().parent.parent
            prelaunch_base = repo_root / "media" / "season0_launch" / "prelaunch_campaign" / "day2_ep1_cliffhanger_base.jpg"
            cands = ([prelaunch_base] if is_honda else []) + [
                out_root / "cover2_natgeo_honda_plate.jpg",
                out_root / "plate_2.jpeg",
                out_root / "plate_1.jpeg",
                out_root / "flux_scene_2.jpg",
                out_root / "flux_scene_1.jpg",
            ]
            for p in cands:
                if p.exists():
                    bg_cand = p
                    break

        if is_honda:
            issue_right = "LOS ANGELES CASE FILE"
            kicker_ar = "ملف العدد الأول • لوس أنجلوس ١٩٥٩"
            line1_ar = "شقة بدون عفش ومواتير بتنفجر.."
            gold_ar = "إزاي نجت هوندا من الإفلاس؟"
            fb_teaser = (
                "لوس أنجلوس، أمريكا — صيف ١٩٥٩.\n"
                "شقة إيجارها ٨٠ دولار في الشهر مفهاش عفش، تلات مديرين نايمين على الأرض، وترابيزتهم عبارة عن صناديق خشب فاضية بياكلوا عليها ساردين عشان يوفروا كل دولار.\n\n"
                "دول مش شباب بيبدأوا مشروع صغير.. دي البعثة الرسمية لشركة Honda اللي نزلت تغزو أكبر سوق موتوسيكلات في العالم بميزانية كاش ٢٥٠ ألف دولار بس!\n"
                "نزلوا بخطة مكتوبة بالمسطرة عشان ينافسوا الوحش الأمريكي بالموتوسيكلات التقيلة.. وفي أقل من شهور، الخطة لبست في الحيط: المواتير ساحت على الطرق السريعة في كاليفورنيا، الزيت ضرب، والتجار قفلوا أبوابهم، لدرجة إن المدير العام بقى يلبس بدلته الصبح وينزل يكنس المخزن بإيده بعد ما الكاش قرب يخلص!\n\n"
                "الأغرب؟ بعد الكارثة دي بـ ٥ سنين بس، هوندا بقت شايلة ٥٠٪ من سوق أمريكا لوحدها.. وطلعت تقارير الاستشاريين تدرسها على إنها \"أعظم خطة مسبقة في تاريخ الإدارة\"!\n\n"
                "إيه اللي حصل جوا المخزن ده لما الخزنة فضيت؟ وإزاي غلطة في قراءة السوق اتحولت لأكبر اختراق تجاري في القرن العشرين؟\n"
                "⏳ بكره الجمعة ٢٠ نوفمبر الساعة ٨ مساءً — الحلقة الأولى من Business حواديت على يوتيوب.\n"
                "🔗 اشترك في القناة وفعل الجرس من اللينك في أول تعليق."
            )
            poll_q = "في يونيو ١٩٥٩ لما محركات هوندا الكبيرة فشلت في أمريكا والكاش قرب يخلص.. لو مكان المدير العام تاخد أني قرار؟"
            poll_opt_a = "نوقف النزيف فوراً ونسحب الشركة من السوق الأمريكي"
            poll_opt_b = "نكسر الخطة المكتوبة على الورق وندور على فرصة في الشارع"
        else:
            issue_right = f"{topic.upper()} CASE FILE"
            kicker_ar = f"ملف العدد {episode_number:02d} • دراسة حالة عالمية"
            line1_ar = f"على حافة أزمة {topic}.."
            gold_ar = "القرار اللي قلب الترابيزة!"
            fb_teaser = (
                f"في أصعب لحظة في تاريخ {topic}، كل الأرقام جوا غرفة الاجتماعات كانت بتقول إن الخسارة محتومة.\n\n"
                f"بكره في الحلقة رقم {episode_number} من Business حواديت على يوتيوب هنفتح الصندوق الأسود ورا الأزمة.. "
                f"ونشوف إزاي غلطة في قراءة السوق أو عناد في غرفة الاجتماعات قلب الموازين بالكامل.\n\n"
                f"لو مكان المدير العام في اللحظة دي: كنت هتفضل متبت في الخطة ولا تقلب الترابيزة؟ شاركنا رأيك في الكومنتات 👇\n"
                f"#حواديت_بيزنس #{topic.replace(' ', '_')} #إدارة_الأعمال #قصص_بيزنس"
            )
            poll_q = f"في ذروة أزمة {topic}.. الغلط الأكبر كان في:"
            poll_opt_a = "عناد الإدارة وتمسكها بالخطة المكتوبة على الورق"
            poll_opt_b = "التشتت وسرعة تنفيذ القرارات على الأرض"

        card_path = out_root / f"issue_{episode_number:02d}_magazine_teaser_card.png"
        should_render_card = bool(bg_cand and bg_cand.exists()) and (bool(base_cover_image) or not card_path.exists())
        if should_render_card:
            try:
                designer = self._get_designer_agent()
                designer.render_magazine_cover_card(
                    base_image_path=bg_cand,
                    output_png_path=card_path,
                    issue_left=f"ISSUE NO. {episode_number:02d} • SPECIAL REPORT: {topic.upper()}",
                    issue_right=issue_right,
                    kicker_ar=kicker_ar,
                    headline_line1_ar=line1_ar,
                    headline_gold_ar=gold_ar,
                    footer_left_en="@7AWADEETBUSINESS",
                    footer_right_en=f"EPISODE {episode_number:02d} • TOMORROW 8 PM ON YOUTUBE",
                )
            except Exception as exc:
                logger.warning("Weekly magazine cover rendering skipped for Ep %d (%s)", episode_number, exc)

        reel_script = (
            f"[00:00 - 00:08] Hook: تخيل شركة كبيرة فجأة الخطة بتاعتها تلبس في الحيط والكاش بيتحرق والعداد بيعد على الفاضي!\n"
            f"[00:08 - 00:28] Crisis (Spoiler-Free): {line1_ar} {fb_teaser.splitlines()[0]}\n"
            f"[00:28 - 00:45] Cliffhanger CTA: الكواليس كاملة بدون تجميل بكره الساعة ٨ مساءً في حلقة {topic} على قناة Business حواديت على يوتيوب."
        )

        md_lines = [
            f"# Business حواديت — Issue No. {episode_number:02d} Weekly Pre-Launch Teaser Kit ({topic})",
            "",
            f"- **Magazine Cover Teaser Card (`1080x1350`)**: `{card_path}`",
            f"- **Headline**: {line1_ar} {gold_ar}",
            "",
            "## 1. Facebook Cliffhanger Teaser (Arabic)",
            fb_teaser,
            "",
            "## 2. Instagram & LinkedIn Teaser Post (Arabic)",
            fb_teaser,
            "",
            "## 3. X / Twitter 3-Post Cliffhanger Thread",
            f"1/3 {kicker_ar}: {line1_ar} 👇",
            f"2/3 في أصعب لحظة قبل ما الترابيزة تتقلب، كل الأرقام كانت ضد {topic}.. فإيه القرار اللي أنقذ الشركة من القفل؟ 👇",
            f"3/3 الحلقة رقم {episode_number} كاملة بكره الساعة ٨ مساءً على قناة Business حواديت على يوتيوب 🔔",
            "",
            "## 4. YouTube Community Tab Binary Poll",
            f"- **Question**: {poll_q}",
            f"- **Option A**: {poll_opt_a}",
            f"- **Option B**: {poll_opt_b}",
            "",
            "## 5. 45-Second Vertical Reels/Shorts Teaser Script (9:16)",
            "```text",
            reel_script,
            "```",
            "",
        ]
        md_path = out_root / "weekly_prelaunch_teaser_kit.md"
        md_path.write_text("\n".join(md_lines), encoding="utf-8")
        return {
            "weekly_teaser_md_path": str(md_path),
            "magazine_teaser_card_path": str(card_path) if card_path.exists() else "",
            "issue_number": episode_number,
        }

    def build_weekly_dual_3min_shorts_plan(
        self,
        episode_topic: str,
        core_framework: str = "Mintzberg's Deliberate vs. Emergent Strategy",
        output_dir: Optional[Path | str] = None,
        main_thumbnail_path: str = "media/season0_launch/ep1_honda/v2/concept_1_forensic_banner.jpg",
        endscreen_mp4_path: str = "media/season0_launch/ep1_honda/shorts/branded_endscreen.mp4",
    ) -> Dict[str, Any]:
        """Coordinate ScriptwriterAgent dual 3-min Egyptian Boardroom Ammiya scripts with 5-platform publishing metadata."""
        from agents.scriptwriter import ScriptwriterAgent

        scriptwriter = ScriptwriterAgent(api_handler=self.api_handler)
        raw_plan = scriptwriter.generate_weekly_dual_3min_shorts(
            episode_topic=episode_topic,
            core_framework=core_framework,
            main_thumbnail_path=main_thumbnail_path,
            endscreen_mp4_path=endscreen_mp4_path,
        )

        topic_clean = raw_plan["episode_topic"]
        enriched_shorts: List[Dict[str, Any]] = []
        endscreen_card_path = str(Path(endscreen_mp4_path).parent / "endscreen_card.png")
        for idx, sh in enumerate(raw_plan.get("shorts") or []):
            enriched = dict(sh)
            hook_title = str(sh.get("title_ar") or sh.get("vertical_hook_9_16") or topic_clean)
            base_cap = f"{sh.get('pillar', '')}: {sh.get('trending_connection', '')}".strip(": ")
            enriched["platform_metadata"] = self._build_5_platform_short_metadata(
                topic_clean=topic_clean,
                hook_ar=hook_title,
                base_caption=base_cap,
                idx=idx,
            )
            enriched["endscreen_spec"] = {
                "duration_sec": 4.0,
                "endscreen_mp4_path": endscreen_mp4_path,
                "endscreen_card_path": endscreen_card_path,
                "thumbnail_path": main_thumbnail_path,
                "brand_lockup": "Business حواديت",
            }
            enriched_shorts.append(enriched)

        plan_out: Dict[str, Any] = {
            "episode_topic": topic_clean,
            "core_framework": raw_plan["core_framework"],
            "voice_style": raw_plan["voice_style"],
            "endscreen_thumbnail_path": main_thumbnail_path,
            "endscreen_mp4_path": endscreen_mp4_path,
            "endscreen_card_path": endscreen_card_path,
            "shorts": enriched_shorts,
        }

        if output_dir:
            out_root = Path(output_dir)
            out_root.mkdir(parents=True, exist_ok=True)
            md_lines = [
                f"# Business حواديت — Weekly Dual 3-Minute Standalone Shorts ({topic_clean})",
                "",
                f"- **Framework / Lens**: `{raw_plan['core_framework']}`",
                f"- **Voice & Dialect Rule**: `{raw_plan['voice_style']}`",
                f"- **Branded 4.0s End-Screen Video**: `{endscreen_mp4_path}`",
                f"- **End-Screen Card & Episode Thumbnail**: `{endscreen_card_path}` (`{main_thumbnail_path}`)",
                "",
            ]
            for sh in enriched_shorts:
                md_lines.extend([
                    f"---",
                    "",
                    f"## Weekly Short #{sh['short_number']} ({sh['release_day']}): {sh['pillar']}",
                    f"- **Title (Arabic)**: {sh['title_ar']}",
                    f"- **9:16 Top Hook**: `{sh['vertical_hook_9_16']}`",
                    f"- **Trending / Framework Bridge**: {sh['trending_connection']}",
                    f"- **Telemetry**: `{sh['word_count']} words` | `~{sh['estimated_duration_sec']}s` spoken + `{sh['endscreen_duration_sec']:.1f}s` end-screen = `{sh['total_duration_with_endscreen_sec']}s` total",
                    "",
                    "### Teleprompter Sections",
                ])
                for sec in sh.get("sections") or []:
                    md_lines.extend([
                        f"#### [{sec['timestamp']}] {sec['label']}",
                        sec["text"],
                        "",
                    ])
                md_lines.append("### 5-Platform Publishing Copy & Hashtags")
                plat_meta = sh.get("platform_metadata") or {}
                for p_name in ("youtube_shorts", "facebook_reels", "tiktok", "instagram_reels", "linkedin_vertical_video"):
                    pm = plat_meta.get(p_name) or {}
                    tags_str = " ".join(pm.get("hashtags") or [])
                    md_lines.append(f"- `{p_name}`: {pm.get('hook_caption', '')} {tags_str}".strip())
                md_lines.append("")

            scripts_md_path = out_root / "weekly_dual_3min_shorts_scripts.md"
            scripts_md_path.write_text("\n".join(md_lines), encoding="utf-8")
            plan_out["scripts_md_path"] = str(scripts_md_path)

        return plan_out



