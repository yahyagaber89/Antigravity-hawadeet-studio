"""Ideation Agent (Fast Executor - Gemini 1.5 Flash).

Responsibilities:
- Ingest real-time economic data and search velocity.
- Binds skill fetch_google_trends(region="EG").
- Binds skill read_rss_feeds().
- Generates high-impact documentary pitches passing the Societal Value Test.
"""

from __future__ import annotations

import argparse
import datetime
import json
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from core.api_handler import GeminiAPIHandler, ModelTier
from core.exemplar_loader import ExemplarLoader
from studio.contracts.pitch import (
    EpisodePitchManifest,
    HostExpression,
    NarrativeArcSummary,
    OutcomeType,
    PitchCandidate,
    ResearchDataAvailability,
    ThumbnailConcept,
    WeeklyReelSeed,
)
from studio.contracts.validator import SchemaValidator
import tools.skills as skills

logger = logging.getLogger("studio.agents.ideation")

IDEATION_SYSTEM_PROMPT = """You are the Chief Ideation & Global Business Storyteller for Hawadeet Business (حواديت بيزنس), powered by Google Gemini 4 Argon (PRO).
You report directly to Founder, Executive Host & Lead Strategist Dr. Yahya Gaber.

Your Core Mandate:
1. 100% Non-Arab Global Business Case Studies (Pillar 4): Source exclusively international global business cases across Strategy, Marketing Wars, Operations/Supply Chain, Leadership, Product Pivots, Turnarounds, and Corporate Rivalries. Never pitch regional Arab/MENA companies for investigative critique.
2. Human Decisions, Plot Twists & Executive Lessons First: Do NOT limit pitches to bankruptcies or financial scandals. Every story—whether a triumph, pivot, rivalry, or collapse—must center on human/strategic decisions, dramatic plot twists, and executive MBA/DBA lessons learned, using financial filings and market data as supporting proof.
3. 2-Tier Content-Depth Router:
   - Tier A (Weekly Main Episode Pitch): Deep multi-era historical arc, rich academic/HBR/historical/news references, and dramatic twists suitable for a 20–25 minute masterclass.
   - Tier B (`linked_weekly_reel_seeds`): Short trending global business news/articles lacking 20-minute depth are routed into 3 short/reel seeds per Main Episode that share the EXACT same strategic theme and executive lesson."""

BANNED_TEXTBOOK_HOOK_PHRASES = (
    "تحليل إداري",
    "تشريح إداري",
    "المفهوم الأكاديمي",
    "دراسة حالة",
    "ملخص كتاب",
    "أسباب نجاح",
    "أسباب تفوق",
    "رحلة نجاح",
    "قصة نجاح",
    "مقارنة بين التخطيط",
    "دروس مستفادة",
    "استراتيجية الأعمال",
    "وهم الخطة",
)


CURATED_OFFLINE_CATALYSTS = [
    {
        "headline": "Netflix vs. Blockbuster: The $50M Rejection & Subscription Disruption",
        "company": "Netflix vs. Blockbuster",
        "theme": "Strategy",
        "outcome": "Epic Success",
        "theory": "Christensen's Disruptive Innovation & Asymmetry",
        "hook": "لماذا رفضت بلوكباستر شراء نتفليكس بـ 50 مليون دولار لتنهار بعد 10 سنوات وتصل نتفليكس إلى 300 مليار؟",
        "lesson": "الشركات المهيمنة تخسر أمام الابتكار التخريبي لأنها تحمي هوامش أرباحها الحالية (غرامات التأخير) بدلاً من إعادة ابتكار نموذج القيمة.",
        "genesis": "بدأت نتفليكس كخدمة تأجير أقراص DVD بالبريد بدون غرامات تأخير في مواجهة إمبراطورية بلوكباستر ذات الـ 9,000 فرع.",
        "conflict": "سخرت إدارة بلوكباستر من عرض الشراء عام 2000 واعتبرت البث الرقمي تهديداً هامشياً لنموذج الفروع التقليدي.",
        "resolution": "أعلنت بلوكباستر إفلاسها عام 2010 بينما تحولت نتفليكس إلى عملاق البث العالمي.",
        "thumb_bg": "Shattered blue and yellow video rental store sign next to glowing crimson streaming play button",
        "thumb_expr": "Shocked",
        "thumb_text": "رفضوا 50 مليون!",
        "trend_score": 94,
        "availability": "High",
        "portfolio_tier": "HERO",
    },
    {
        "headline": "Sony vs. Nintendo: The PlayStation Betrayal That Created a Gaming Giant",
        "company": "Sony vs. Nintendo",
        "theme": "Marketing Wars",
        "outcome": "Strategic Pivot",
        "theory": "Platform Ecosystem Strategy & Co-opetition",
        "hook": "كيف تحولت خيانة علنية على مسرح معرض CES إلى أكبر انتقام استراتيجي في تاريخ صناعة الألعاب؟",
        "lesson": "احتكار الموردين أو إهانة الشركاء الاستراتيجيين قد يدفعهم لبناء منصة منافسة تلتهم حصتك السوقية بالكامل.",
        "genesis": "اتفق كين كوتاراجي في سوني مع نينتندو على تطوير مشغل أقراص مدمجة لجهاز SNES تحت شراكة سرية.",
        "conflict": "في صباح إعلان الشراكة عام 1991، فاجأت نينتندو الجميع بإلغاء الاتفاق والتحالف مع فيليبس على المسرح.",
        "resolution": "قررت سوني إطلاق جهاز PlayStation منفردة لتكسر هيمنة نينتندو وتسيطر على جيل كامل من الألعاب.",
        "thumb_bg": "Dramatic split stage spotlight showing retro 90s game controller colliding with silver CD-ROM disc",
        "thumb_expr": "Smirking",
        "thumb_text": "انتقام سوني التاريخي",
        "trend_score": 90,
        "availability": "High",
        "portfolio_tier": "HERO",
    },
    {
        "headline": "LEGO Group: From $800M Debt & Near-Bankruptcy to the World's Most Profitable Toymaker",
        "company": "LEGO Group",
        "theme": "Turnarounds",
        "outcome": "Epic Success",
        "theory": "Core Competency Discipline & SKU Rationalization",
        "hook": "كيف أنقذت ليجو نفسها من ديون بـ 800 مليون دولار بقرار واحد صادم: تقليص 50% من قطعها ومنتجاتها؟",
        "lesson": "التنويع العشوائي خارج الكفاءة الجوهرية يدمر هوامش التشغيل؛ والعودة الصارمة للمنتج الأساسي تصنع التعافي.",
        "genesis": "توسعت ليجو في أواخر التسعينيات في حدائق الملاهي وألعاب الفيديو والملابس بعيداً عن المكعبات الكلاسيكية.",
        "conflict": "ارتفع عدد القطع الفريدة إلى 14,000 قطعة مما فجر تكاليف التصنيع وسلاسل الإمداد ووضع الشركة على حافة الإفلاس عام 2003.",
        "resolution": "قاد يورجن فيج كنودستورب خطة إنقاذ باعت الحدائق وأعادت التركيز على المكعب الكلاسيكي وشراكات الأفلام.",
        "thumb_bg": "Stack of colorful interlocking plastic bricks balancing over a red corporate debt ledger",
        "thumb_expr": "Analytical",
        "thumb_text": "إنقاذ إمبراطورية ليجو",
        "trend_score": 91,
        "availability": "High",
        "portfolio_tier": "HUB",
    },
    {
        "headline": "Zara (Inditex): How a 15-Day Supply Chain Outmaneuvered Global Fashion Giants",
        "company": "Zara",
        "theme": "Supply Chain",
        "outcome": "Epic Success",
        "theory": "Agile Pull-Based Supply Chain & Inventory Velocity",
        "hook": "لماذا ترفض زارا الإعلانات التقليدية وتحتفظ بمصانعها في أوروبا رغم ارتفاع التكلفة؟",
        "lesson": "سرعة دورة الإمداد والاستجابة الفورية لبيانات المتاجر تهزم رخص العمالة البعيدة وتقضي على خصومات المخزون الراكد.",
        "genesis": "أسس أمانسيو أورتيغا نموذج أزياء سريع يحول التصميم إلى منتج على الرف خلال أسبوعين فقط.",
        "conflict": "بينما نقل المنافسون الإنتاج إلى آسيا بدورات 6 أشهر، راهنت زارا على الإنتاج القريب والدفعات الصغيرة.",
        "resolution": "حققت Inditex أعلى هوامش ربح في القطاع وخلقت ثقافة ندرة تدفع العملاء لزيارة المتاجر أسبوعياً.",
        "thumb_bg": "High-speed automated garment conveyor belt with RFID tags and world logistics map",
        "thumb_expr": "Pointing",
        "thumb_text": "سر 15 يوم!",
        "trend_score": 87,
        "availability": "High",
        "portfolio_tier": "EVERGREEN_HELP",
    },
    {
        "headline": "Toyota Production System: How GM's Worst Factory Became Its Best Overnight",
        "company": "Toyota",
        "theme": "Leadership",
        "outcome": "Epic Success",
        "theory": "Kaizen, Just-In-Time & Psychological Safety (Andon Cord)",
        "hook": "كيف حولت تويوتا أسوأ مصنع سيارات في أمريكا إلى الأكثر كفاءة بنفس العمال ونفس المبنى؟",
        "lesson": "ثقافة تمكين العامل على خط الإنتاج (حبل الأندون) وإصلاح العيوب فورياً تتفوق على مليارات الأتمتة العمياء.",
        "genesis": "دخلت تويوتا في مشروع NUMMI المشترك مع جنرال موتورز عام 1984 في مصنع فريمونت سيء السمعة.",
        "conflict": "كان المصنع يعاني من غياب 20% من العمال وإضرابات مستمرة وجودة كارثية تحت إدارة جنرال موتورز.",
        "resolution": "طبقت تويوتا نظام Kaizen ومنحت كل عامل حق إيقاف خط الإنتاج، فانخفضت العيوب بنسبة 90% خلال عام.",
        "thumb_bg": "Classic automotive assembly line with glowing red emergency stop cord and Japanese Kanban board",
        "thumb_expr": "Analytical",
        "thumb_text": "لغز مصنع تويوتا",
        "trend_score": 86,
        "availability": "High",
        "portfolio_tier": "EVERGREEN_HELP",
    },
    {
        "headline": "Apple's 1997 Near-Death Pivot & Microsoft's $150M Lifeline",
        "company": "Apple",
        "theme": "Turnarounds",
        "outcome": "Strategic Pivot",
        "theory": "Strategic Focus & Product Matrix Simplification",
        "hook": "لماذا وقف ستيف جوبز على المسرح ليأخذ 150 مليون دولار من ألد أعدائه بيل جيتس وهو على بُعد 90 يوماً من الإفلاس؟",
        "lesson": "البراغماتية الاستراتيجية والتركيز الجراحي على 4 منتجات فقط ينقذان الشركات الكبرى من التشتت والموت البطيء.",
        "genesis": "عادت قيادة ستيف جوبز إلى أبل عام 1997 بينما كانت الشركة تنزف مليار دولار سنوياً وتبيع عشرات الأجهزة المتشابهة.",
        "conflict": "واجه جوبز تمرداً داخلياً وحرب براءات اختراع مع مايكروسوفت قبل 3 أشهر فقط من نفاد السيولة.",
        "resolution": "أغلق جوبز 70% من خطوط الإنتاج، وأنهى النزاع مع مايكروسوفت، وأطلق iMac ليبدأ أعظم تحول في التاريخ.",
        "thumb_bg": "1997 CRT computer monitor next to a $150M lifeline check and stark black keynote stage",
        "thumb_expr": "Serious",
        "thumb_text": "أبل قبل الإفلاس",
        "trend_score": 95,
        "availability": "High",
        "portfolio_tier": "HUB",
    },
    {
        "headline": "Nokia's 2007 Blindspot: How Internal Fear Killed a 40% Global Monopoly",
        "company": "Nokia",
        "theme": "Leadership",
        "outcome": "Catastrophic Failure",
        "theory": "Organizational Silos & Middle-Management Fear",
        "hook": "لماذا باعت نوكيا قطاع الهواتف لمايكروسوفت بـ 7.2 مليار دولار.. ثلث ثمن تطبيق واتساب؟",
        "lesson": "الخوف التنظيمي داخل قاعات الإدارة الوسطى يمنع الحقائق الصادمة من الوصول للقيادة العليا حتى فوات الأوان.",
        "genesis": "سيطرت نوكيا على 40% من سوق الهواتف العالمي عام 2007 بعلامة تجارية لا تُقهر.",
        "conflict": "تجاهلت القيادة تعقيد نظام Symbian ومخاوف المهندسين من ثورة الآيفون والأندرويد خوفاً من خسارة المبيعات الفصلية.",
        "resolution": "انهارت القيمة السوقية بنسبة 90% وتم بيع قطاع الأجهزة لمايكروسوفت عام 2013.",
        "thumb_bg": "Classic indestructible keypad phone cracking under a glowing touchscreen smartphone shadow",
        "thumb_expr": "Shocked",
        "thumb_text": "سقوط نوكيا الصامت",
        "trend_score": 93,
        "availability": "High",
        "portfolio_tier": "HUB",
    },
    {
        "headline": "WeWork's $47B Mirage: How an S-1 Filing Exposed the Unicorn Illusion",
        "company": "WeWork",
        "theme": "Corporate Drama",
        "outcome": "Catastrophic Failure",
        "theory": "Unit Economics & Corporate Governance Controls",
        "hook": "كيف تبخرت 47 مليار دولار من تقييم WeWork في 6 أسابيع فقط بمجرد نشر ملف الـ S-1؟",
        "lesson": "السرد القصصي المبالغ فيه لا يستطيع إخفاء اقتصاديات الوحدة السلبية وغياب حوكمة مجلس الإدارة للأبد.",
        "genesis": "أقنع آدم نيومان مستثمري سوفت بنك بأن تأجير المكاتب شركة تكنولوجيا ثورية تستحق تقييمات وادي السيليكون.",
        "conflict": "عند التقدم للاكتتاب العام عام 2019، كشف ملف SEC عن خسائر بـ 1.9 مليار دولار وتضارب مصالح صارخ.",
        "resolution": "أُلغي الطرح، وعُزل المؤسس، وانتهت الشركة إلى الفصل الحادي عشر من الإفلاس عام 2023.",
        "thumb_bg": "Glass skyscraper neon sign flickering over shredded SEC S-1 filing pages",
        "thumb_expr": "Skeptical",
        "thumb_text": "وهم 47 مليار!",
        "trend_score": 92,
        "availability": "High",
        "portfolio_tier": "HUB",
    },
]


def classify_portfolio_tier(theme: str, company: str = "") -> str:
    """Classify a global pitch into the 60/20/20 Long-Form Portfolio Mix (HUB | HERO | EVERGREEN_HELP)."""
    low_t = (theme or "").lower()
    low_c = (company or "").lower()
    if "vs" in low_c or "marketing" in low_t or "rivalry" in low_t:
        return "HERO"
    if any(k in low_t for k in ("supply chain", "operations", "pricing", "succession")):
        return "EVERGREEN_HELP"
    return "HUB"


class IdeationAgent:
    """Documentary Ideation & Trend Discovery Agent."""

    def __init__(
        self,
        api_handler: Optional[GeminiAPIHandler] = None,
        schemas_dir: Optional[Path] = None,
        output_path: Optional[Path] = None,
    ):
        self.api_handler = api_handler or GeminiAPIHandler(test_mode=False)
        self.validator = SchemaValidator(schemas_dir)
        self.system_prompt = IDEATION_SYSTEM_PROMPT
        self.model = ModelTier.PRO.value
        self.last_pitch_manifest: Optional[EpisodePitchManifest] = None
        repo_root = Path(__file__).resolve().parent.parent
        self.default_output_path = output_path or (repo_root / ".specify" / "episode_pitch.json")

    def fetch_google_trends(self, region: str = "US") -> List[Dict[str, Any]]:
        """Skill binding: fetch global Google Trends."""
        return skills.fetch_google_trends(region=region)

    def read_rss_feeds(self, feed_urls: Optional[List[str]] = None) -> List[Dict[str, str]]:
        """Skill binding: read economic RSS feeds."""
        return skills.read_rss_feeds(feed_urls=feed_urls)

    def _pair_reel_seeds_for_theme(
        self,
        theme: str,
        company: str,
        lesson: str,
        routed_reels: List[Dict[str, Any]],
    ) -> List[WeeklyReelSeed]:
        """Select or synthesize 3 Tier B Weekly Reel seeds sharing the exact strategic theme."""
        theme_low = (theme or "Strategy").strip().lower()
        matched: List[WeeklyReelSeed] = []
        for r in routed_reels:
            r_theme = str(r.get("theme_tag", "")).strip()
            if r_theme.lower() == theme_low or theme_low in r_theme.lower() or r_theme.lower() in theme_low:
                matched.append(
                    WeeklyReelSeed(
                        title=str(r.get("title") or f"{company} {theme} Signal")[:140],
                        theme_tag=theme,
                        summary=str(r.get("summary") or lesson)[:280],
                        link=str(r.get("link") or ""),
                    )
                )
            if len(matched) >= 3:
                break

        fallback_angles = [
            f"Reel 1 ({theme}): The single executive decision that changed {company}'s trajectory.",
            f"Reel 2 ({theme}): Why competitors misread {company}'s move — and the hidden strategic lesson.",
            f"Reel 3 ({theme}): How modern founders apply {company}'s {theme} rule today.",
        ]
        idx = 0
        while len(matched) < 3 and idx < len(fallback_angles):
            matched.append(
                WeeklyReelSeed(
                    title=fallback_angles[idx],
                    theme_tag=theme,
                    summary=lesson[:240],
                    link="",
                )
            )
            idx += 1
        return matched[:3]

    def discover_candidate_topics(self) -> List[Dict[str, Any]]:
        """2-Stage Generator -> Executive Critic ideation pipeline yielding top 5 ranked global documentary pitches."""
        routed = skills.scan_and_route_global_business_trends()
        routed_main = routed.get("main_episode_candidates", [])
        routed_reels = routed.get("thematic_reel_seeds", [])
        news = skills.read_rss_feeds()
        trends = self.fetch_google_trends("US")

        rss_block = "\n".join(
            f"- {item['title']} | {item.get('link', '')} | {item.get('summary', '')[:160]}"
            for item in news[:10]
        ) or "No live RSS articles retrieved."
        trends_block = "\n".join(
            f"- {item['topic']} ({item.get('trend_velocity', 'Live')})"
            for item in trends[:8]
        ) or "No live Google Trends entries retrieved."

        can_call_llm = not getattr(self.api_handler.rate_limiter, "test_mode", False) and bool(self.api_handler.api_key)

        raw_candidates: List[Dict[str, Any]] = []
        if can_call_llm:
            gen_prompt = f"""{self.system_prompt}

Examine these live global economic news RSS headlines, routed global cases, and market trends:

ROUTED GLOBAL CASES:
{json.dumps(routed_main[:6], ensure_ascii=False)}

LIVE RSS HEADLINES:
{rss_block}

GLOBAL TRENDS:
{trends_block}

STAGE 1 (RAW CANDIDATE GENERATOR):
Brainstorm 8 distinct raw candidate 100% Non-Arab global business documentary pitches across Strategy, Marketing Wars, Supply Chain, Leadership, Product Pivots, Turnarounds, and Corporate Rivalries.
Center every story on human/strategic decisions, dramatic plot twists, and executive lessons learned, with financial data as supporting evidence.

Return STRICTLY valid JSON as an array of 8 objects, each with:
- "topic": concise episode title (Arabic + company/catalyst keyword)
- "strategic_theme": one of Strategy | Marketing Wars | Supply Chain | Leadership | Innovation | M&A | Turnarounds | Corporate Drama
- "source": reference link or catalyst signal
- "velocity": signal strength rationale
- "academic_framework": specific MBA/DBA framework illuminated
- "societal_value": concrete educational takeaway for founders and executives
- "paradox_angle": 1-sentence counter-intuitive paradox hook (in Arabic/English)"""
            try:
                raw_gen = self.api_handler.call_gemini(
                    gen_prompt,
                    model=self.model,
                    system_instruction=self.system_prompt,
                )
                parsed_gen = skills._extract_json_payload(raw_gen)
                gen_items = parsed_gen.get("topics", parsed_gen.get("candidates", parsed_gen)) if isinstance(parsed_gen, dict) else parsed_gen
                if isinstance(gen_items, list):
                    raw_candidates = [dict(item) for item in gen_items[:8] if isinstance(item, dict)]
            except Exception as exc:
                logger.warning("Ideation Stage 1 Generator failed (%s); falling back to routed global candidates.", exc)

        # Build deterministic global non-Arab candidates up to 8 if LLM offline or returned < 8
        if len(raw_candidates) < 8:
            seen_topics = {str(c.get("topic", "")).strip() for c in raw_candidates}
            for c in routed_main:
                if len(raw_candidates) >= 8:
                    break
                topic_name = str(c.get("topic", "")).strip()
                if not topic_name or topic_name in seen_topics:
                    continue
                seen_topics.add(topic_name)
                raw_candidates.append({
                    "topic": topic_name,
                    "strategic_theme": c.get("theme_tag", "Strategy"),
                    "source": c.get("region", "Global Case Archive"),
                    "velocity": "Tier A Multi-Era Arc",
                    "academic_framework": c.get("executive_lesson", "Strategic Management"),
                    "societal_value": c.get("dramatic_hook", topic_name),
                    "paradox_angle": c.get("dramatic_hook", topic_name),
                })
            for cat in CURATED_OFFLINE_CATALYSTS:
                if len(raw_candidates) >= 8:
                    break
                topic_name = cat["headline"]
                if topic_name in seen_topics:
                    continue
                seen_topics.add(topic_name)
                raw_candidates.append({
                    "topic": topic_name,
                    "strategic_theme": cat["theme"],
                    "source": "Global Business Case Archive",
                    "velocity": f"Trend Score {cat['trend_score']}",
                    "academic_framework": cat["theory"],
                    "societal_value": cat["lesson"],
                    "paradox_angle": cat["hook"],
                })

        if not raw_candidates:
            return []

        # STAGE 2: EXECUTIVE CRITIC LOOP (Score 0-10 across 3 CTR & Forensic dimensions)
        scored_candidates: List[Dict[str, Any]] = []
        if can_call_llm:
            import json as _json
            critic_prompt = f"""You are the Ruthless Executive Critic & Managing Editor for Hawadeet Business (Al-Mokhber Al-Iqtisadi + Johnny Harris caliber).
Critique and score each of these {len(raw_candidates)} candidate pitches strictly on THREE 0-10 criteria:
1. "paradox_score" (0-10): Counter-Intuitive Paradox strength — does it shatter conventional wisdom?
2. "forensic_data_score" (0-10): Forensic SEC/filing/market data availability — can we verify with primary filings and valuation charts?
3. "thumbnail_contrast_score" (0-10): YouTube Thumbnail Visual Contrast — clear clash, massive dollar shock, or recognizable corporate logos?

CANDIDATES:
{_json.dumps(raw_candidates, ensure_ascii=False)}

Refine each topic's "paradox_angle" to be razor-sharp if needed.
Return STRICTLY valid JSON as an array matching each candidate index (or topic):
[
  {{
    "index": 0,
    "topic": "...",
    "paradox_score": 8.5,
    "forensic_data_score": 9.0,
    "thumbnail_contrast_score": 8.5,
    "paradox_angle": "sharpened paradox hook...",
    "critic_rationale": "concise reason why it scores high/low"
  }}
]"""
            try:
                raw_critic = self.api_handler.call_gemini(critic_prompt, model=ModelTier.PRO.value)
                parsed_critic = skills._extract_json_payload(raw_critic)
                critic_items = (
                    parsed_critic.get("scores", parsed_critic.get("critiques", parsed_critic))
                    if isinstance(parsed_critic, dict)
                    else parsed_critic
                )
                if isinstance(critic_items, list) and critic_items:
                    crit_by_idx: Dict[int, Dict[str, Any]] = {}
                    for pos, ci in enumerate(critic_items):
                        if isinstance(ci, dict):
                            idx_val = int(ci.get("index", pos)) if str(ci.get("index", pos)).isdigit() else pos
                            crit_by_idx[idx_val] = ci

                    for idx, cand in enumerate(raw_candidates):
                        crit = crit_by_idx.get(idx) or {}
                        p_sc = float(crit.get("paradox_score", 6.5))
                        f_sc = float(crit.get("forensic_data_score", 6.5))
                        t_sc = float(crit.get("thumbnail_contrast_score", 6.5))
                        total = round(p_sc + f_sc + t_sc, 2)
                        enriched = dict(cand)
                        if crit.get("paradox_angle"):
                            enriched["paradox_angle"] = str(crit["paradox_angle"])
                        enriched["critic_rubric"] = {
                            "counter_intuitive_paradox": p_sc,
                            "forensic_data_availability": f_sc,
                            "thumbnail_visual_contrast": t_sc,
                        }
                        enriched["critic_score"] = total
                        if crit.get("critic_rationale"):
                            enriched["critic_rationale"] = str(crit["critic_rationale"])
                        scored_candidates.append(enriched)
            except Exception as exc:
                logger.warning("Ideation Stage 2 Critic failed (%s); applying deterministic heuristic rubric.", exc)

        # Deterministic rubric fallback if LLM critic skipped/failed
        if not scored_candidates:
            for idx, cand in enumerate(raw_candidates):
                text_blob = f"{cand.get('topic', '')} {cand.get('societal_value', '')}".lower()
                paradox_hits = sum(1 for kw in ("ضد", "vs", "collapse", "انهيار", "مفارقة", "billion", "مليار", "secret", "سر", "trap", "فخ") if kw in text_blob)
                data_hits = sum(1 for kw in ("sec", "ipo", "stock", "earnings", "fed", "inflation", "valuation", "revenue", "$", "%", "أسهم") if kw in text_blob)
                p_sc = min(10.0, 6.0 + paradox_hits * 1.2)
                f_sc = min(10.0, 6.0 + data_hits * 1.1)
                t_sc = min(10.0, 6.2 + (1.0 if len(str(cand.get("topic", ""))) < 65 else 0.3) + (0.8 if paradox_hits else 0.0))
                enriched = dict(cand)
                enriched.setdefault("paradox_angle", f"المفارقة الخفية وراء ملف {cand.get('topic', '')[:60]}")
                enriched["critic_rubric"] = {
                    "counter_intuitive_paradox": round(p_sc, 2),
                    "forensic_data_availability": round(f_sc, 2),
                    "thumbnail_visual_contrast": round(t_sc, 2),
                }
                enriched["critic_score"] = round(p_sc + f_sc + t_sc, 2)
                scored_candidates.append(enriched)

        ranked = sorted(scored_candidates, key=lambda x: float(x.get("critic_score", 0.0)), reverse=True)[:5]
        for item in ranked:
            theme = str(item.get("strategic_theme") or "Strategy")
            topic_label = str(item.get("topic") or "Global Case")
            item["portfolio_tier"] = item.get("portfolio_tier") or classify_portfolio_tier(theme, topic_label)
            item["linked_weekly_reel_seeds"] = [
                seed.model_dump()
                for seed in self._pair_reel_seeds_for_theme(
                    theme=theme,
                    company=topic_label[:40],
                    lesson=str(item.get("societal_value") or topic_label),
                    routed_reels=routed_reels,
                )
            ]

        # Validate against EpisodePitchManifest schema
        try:
            self.last_pitch_manifest = self.synthesize_pitches()
        except Exception as exc:
            logger.warning("EpisodePitchManifest validation in discover_candidate_topics skipped (%s)", exc)

        return ranked

    @staticmethod
    def is_banned_textbook_hook(hook_text: str) -> bool:
        """Detect dry textbook clichés banned under Gold-Standard viral benchmarks."""
        clean = " ".join(str(hook_text or "").split()).strip()
        if not clean:
            return True
        for bad in BANNED_TEXTBOOK_HOOK_PHRASES:
            if bad in clean:
                return True
        if len(clean.split()) > 6:
            return True
        return False

    @staticmethod
    def sanitize_thumbnail_hook(hook_ar: str, focal_word: str = "") -> Tuple[str, str]:
        """
        Enforce strictly 2-to-6 word Arabic hook, strip orphaned 'الـ ' before digits,
        and guarantee `focal_word` matches actual token(s) inside the returned hook.
        """
        cleaned = re.sub(r'["\'«»“”*]', "", str(hook_ar or ""))
        cleaned = re.sub(r"(?:^|\s)الـ\s+(?=[0-9])", " ", cleaned)
        words = [w for w in " ".join(cleaned.split()).split() if w][:6]
        if len(words) < 2:
            return "", ""

        def _norm(tok: str) -> str:
            return re.sub(r"[!؟?.,،:؛]+", "", tok).strip()

        hook_out = " ".join(words)
        fw_clean = " ".join(str(focal_word or "").split()).strip()
        fw_tokens = [_norm(t) for t in fw_clean.split() if _norm(t)]
        fw_norm = _norm(fw_clean)
        words_norm = [_norm(w) for w in words]
        chosen_fw = ""
        if len(fw_tokens) >= 2:
            matched_tokens = [w for w, wn in zip(words, words_norm) if wn in fw_tokens]
            if len(matched_tokens) == len(fw_tokens):
                chosen_fw = " ".join(matched_tokens)
        if not chosen_fw and fw_clean and any(wn == fw_norm and fw_norm for wn in words_norm):
            chosen_fw = next(w for w, wn in zip(words, words_norm) if wn == fw_norm)
        elif not chosen_fw and fw_clean and len(fw_norm) >= 3:
            for w, wn in zip(words, words_norm):
                if fw_norm in wn:
                    chosen_fw = w
                    break

        if not chosen_fw:
            connectors = {"الـ", "في", "من", "عن", "على", "مع", "ضد", "بين", "إلى", "الى", "و"}
            candidates = [w for w in words if _norm(w) not in connectors]
            chosen_fw = candidates[-1] if candidates else words[-1]

        return hook_out, chosen_fw

    def generate_thumbnail_hooks(
        self,
        episode_topic: str,
        transcript_or_script: str = "",
        allow_live_llm: bool = False,
    ) -> List[Dict[str, str]]:
        """
        Generate 3 high-curiosity, 2-to-4 word Arabic thumbnail hooks paired with a focal_word
        and optional English tracking kicker, trained on Gold-Standard viral benchmarks.
        """
        topic_clean = (episode_topic or "Corporate Strategy").strip()
        combined = f"{topic_clean} {(transcript_or_script or '')[:4000]}".lower()

        can_call_llm = (
            allow_live_llm
            and self.api_handler is not None
            and not getattr(self.api_handler.rate_limiter, "test_mode", False)
            and bool(getattr(self.api_handler, "api_key", ""))
        )
        exemplars = ExemplarLoader().get_title_few_shot_block(limit=6)

        is_honda = any(k in combined for k in ("honda", "هوندا", "super cub", "kawashima", "305cc"))
        is_nokia = any(k in combined for k in ("nokia", "نوكيا", "symbian", "elop", "ollila"))
        is_southwest = any(k in combined for k in ("southwest", "ساوث ويست", "kelleher", "737", "napkin"))
        is_slack = any(k in combined for k in ("slack", "سلاك", "glitch", "butterfield", "27.7"))

        if is_honda:
            defaults: List[Dict[str, str]] = [
                {
                    "layout_variant": "cinematic_glow",
                    "hook_arabic": "المواتير انفجرت والخزنة فضيت!",
                    "line_1": "المواتير انفجرت",
                    "line_2": "والخزنة فضيت!",
                    "focal_word": "والخزنة فضيت!",
                    "tracking_subtitle": "LOS ANGELES 1959 // FROM $0 TO 50% MARKET SHARE",
                    "verdict_stamp": "CLASSIFIED",
                },
                {
                    "layout_variant": "crimson_trapezoid",
                    "hook_arabic": "الخطة المثالية طلعت كذبة!",
                    "line_1": "الخطة المثالية",
                    "line_2": "طلعت كذبة!",
                    "focal_word": "طلعت كذبة!",
                    "tracking_subtitle": "",
                    "verdict_stamp": "CLASSIFIED",
                },
                {
                    "layout_variant": "archival_newspaper",
                    "hook_arabic": "دخلوا السوق غلط فاكتسحوا أمريكا!",
                    "line_1": "دخلوا السوق غلط",
                    "line_2": "فاكتسحوا أمريكا!",
                    "focal_word": "فاكتسحوا أمريكا!",
                    "tracking_subtitle": "",
                    "verdict_stamp": "HARVARD & BCG // 1975",
                },
            ]
        elif is_nokia:
            defaults = [
                {
                    "layout_variant": "cinematic_glow",
                    "hook_arabic": "ليه اتباعت نوكيا بتلت تمن واتساب؟!",
                    "line_1": "ليه اتباعت نوكيا",
                    "line_2": "بتلت تمن واتساب؟!",
                    "focal_word": "بتلت تمن واتساب؟!",
                    "tracking_subtitle": "40% GLOBAL SHARE TO $7.2B COLLAPSE",
                    "verdict_stamp": "CLASSIFIED",
                },
                {
                    "layout_variant": "crimson_trapezoid",
                    "hook_arabic": "الرسالة السرية دمرت نوكيا!",
                    "line_1": "الرسالة السرية",
                    "line_2": "دمرت نوكيا!",
                    "focal_word": "دمرت نوكيا!",
                    "tracking_subtitle": "",
                    "verdict_stamp": "CLASSIFIED",
                },
                {
                    "layout_variant": "archival_newspaper",
                    "hook_arabic": "ضحكوا على الآيفون فاختفوا للأبد!",
                    "line_1": "ضحكوا على الآيفون",
                    "line_2": "فاختفوا للأبد!",
                    "focal_word": "فاختفوا للأبد!",
                    "tracking_subtitle": "",
                    "verdict_stamp": "HELSINKI // 2007",
                },
            ]
        elif is_southwest:
            defaults = [
                {
                    "layout_variant": "cinematic_glow",
                    "hook_arabic": "رسمة على منديل هزمت العمالقة!",
                    "line_1": "رسمة على منديل",
                    "line_2": "هزمت العمالقة!",
                    "focal_word": "هزمت العمالقة!",
                    "tracking_subtitle": "SAN ANTONIO 1966 // THE TEXAS TRIANGLE",
                    "verdict_stamp": "CLASSIFIED",
                },
                {
                    "layout_variant": "crimson_trapezoid",
                    "hook_arabic": "ميكروباص السماء سر الـ ١٠ دقايق!",
                    "line_1": "ميكروباص السماء",
                    "line_2": "سر الـ ١٠ دقايق!",
                    "focal_word": "سر الـ ١٠ دقايق!",
                    "tracking_subtitle": "",
                    "verdict_stamp": "CLASSIFIED",
                },
                {
                    "layout_variant": "archival_newspaper",
                    "hook_arabic": 'قالوا "لأ" للرفاهية فغزوا السماء!',
                    "line_1": 'قالوا "لأ" للرفاهية',
                    "line_2": "فغزوا السماء!",
                    "focal_word": "فغزوا السماء!",
                    "tracking_subtitle": "",
                    "verdict_stamp": "HARVARD CASE // 1996",
                },
            ]
        elif is_slack:
            defaults = [
                {
                    "layout_variant": "cinematic_glow",
                    "hook_arabic": "مكنوش يعرفوا ان الكنز الحقيقي بين ايديهم",
                    "line_1": "مكنوش يعرفوا",
                    "line_2": "ان الكنز الحقيقي بين ايديهم",
                    "focal_word": "ان الكنز الحقيقي بين ايديهم",
                    "tracking_subtitle": "THE LEARNING SCHOOL // HOW SLACK WAS BORN",
                    "verdict_stamp": "CLASSIFIED",
                },
                {
                    "layout_variant": "crimson_trapezoid",
                    "hook_arabic": "أداة شات داخلية صنعت إمبراطورية!",
                    "line_1": "أداة شات داخلية",
                    "line_2": "صنعت إمبراطورية!",
                    "focal_word": "صنعت إمبراطورية!",
                    "tracking_subtitle": "",
                    "verdict_stamp": "CLASSIFIED",
                },
                {
                    "layout_variant": "archival_newspaper",
                    "hook_arabic": "رموا خطتهم الأصلية فنجحت الشركة!",
                    "line_1": "رموا خطتهم الأصلية",
                    "line_2": "فنجحت الشركة!",
                    "focal_word": "فنجحت الشركة!",
                    "tracking_subtitle": "",
                    "verdict_stamp": "MINTZBERG // LEARNING SCHOOL",
                },
            ]
        else:
            is_collapse = any(k in combined for k in ("collapse", "انهيار", "bankrupt", "إفلاس", "loss", "خسارة", "fail", "فشل"))
            if is_collapse:
                defaults = [
                    {
                        "layout_variant": "cinematic_glow",
                        "hook_arabic": "غلطة بمليارات الدولارات",
                        "focal_word": "بمليارات",
                        "tracking_subtitle": "BOARDROOM FILE // THE CRASH",
                        "verdict_stamp": "CLASSIFIED",
                    },
                    {
                        "layout_variant": "crimson_trapezoid",
                        "hook_arabic": "غرور دمر الإمبراطورية",
                        "focal_word": "الإمبراطورية",
                        "tracking_subtitle": "",
                        "verdict_stamp": "CLASSIFIED",
                    },
                    {
                        "layout_variant": "archival_newspaper",
                        "hook_arabic": "وثيقة السقوط الصامت",
                        "focal_word": "السقوط",
                        "tracking_subtitle": "",
                        "verdict_stamp": "CLASSIFIED",
                    },
                ]
            else:
                defaults = [
                    {
                        "layout_variant": "cinematic_glow",
                        "hook_arabic": "صدفة قلبت السوق!",
                        "focal_word": "قلبت",
                        "tracking_subtitle": "CONFIDENTIAL CASE // THE PIVOT",
                        "verdict_stamp": "CLASSIFIED",
                    },
                    {
                        "layout_variant": "crimson_trapezoid",
                        "hook_arabic": "خطة على الحافة",
                        "focal_word": "الحافة",
                        "tracking_subtitle": "",
                        "verdict_stamp": "CLASSIFIED",
                    },
                    {
                        "layout_variant": "archival_newspaper",
                        "hook_arabic": "سر القرار المفاجئ",
                        "focal_word": "المفاجئ",
                        "tracking_subtitle": "",
                        "verdict_stamp": "CLASSIFIED",
                    },
                ]

        llm_hooks: List[Dict[str, Any]] = []
        if can_call_llm:
            prompt = f"""You are the Lead YouTube Packaging & Hook Strategist for Business حواديت.
Topic: "{topic_clean}"
Transcript/Script Excerpt:
{(transcript_or_script or '')[:3500]}

{exemplars}

Generate EXACTLY 3 ultra-punchy Arabic thumbnail hooks (one for each visual lockup below), strictly 2 lines max:
- Strictly 2 to 5 words in Egyptian boardroom Arabic (zero textbook clichés like "دراسة حالة", "تحليل إداري", "ملخص كتاب", "قصة نجاح").
- Pick 1 exact `focal_word` verbatim from `hook_arabic` to glow in Gold/Crimson.
- For item 0 (`cinematic_glow`), add `tracking_subtitle`: 3-6 uppercase English cinema words (e.g. "FROM BANKRUPTCY TO 50% US MARKET").
- Item 1 is `crimson_trapezoid`; Item 2 is `archival_newspaper` (`verdict_stamp`: "1959 CASE FILE" or "CLASSIFIED").

Return STRICT JSON array of 3 objects:
[
  {{"layout_variant": "cinematic_glow", "hook_arabic": "...", "focal_word": "...", "tracking_subtitle": "..."}},
  {{"layout_variant": "crimson_trapezoid", "hook_arabic": "...", "focal_word": "...", "tracking_subtitle": ""}},
  {{"layout_variant": "archival_newspaper", "hook_arabic": "...", "focal_word": "...", "verdict_stamp": "CLASSIFIED"}}
]"""
            try:
                raw = self.api_handler.call_gemini(prompt, model=ModelTier.FLASH.value)
                parsed = skills._extract_json_payload(raw)
                items = parsed.get("hooks", parsed) if isinstance(parsed, dict) else parsed
                if isinstance(items, list):
                    llm_hooks = [dict(x) for x in items[:3] if isinstance(x, dict)]
            except Exception as exc:
                logger.warning("Ideation thumbnail hook generation fell back to defaults (%s).", exc)

        final_hooks: List[Dict[str, str]] = []
        variants = ("cinematic_glow", "crimson_trapezoid", "archival_newspaper")
        for idx, base in enumerate(defaults):
            merged = dict(base)
            if idx < len(llm_hooks):
                cand = llm_hooks[idx]
                cand_hook = str(cand.get("hook_arabic") or cand.get("hook_ar") or "").strip()
                cand_fw = str(cand.get("focal_word") or cand.get("highlight_word") or "").strip()
                if cand_hook and not self.is_banned_textbook_hook(cand_hook):
                    clean_h, clean_f = self.sanitize_thumbnail_hook(cand_hook, cand_fw)
                    if clean_h:
                        merged["hook_arabic"] = clean_h
                        merged["focal_word"] = clean_f
                        if cand.get("line_1") and cand.get("line_2"):
                            merged["line_1"] = str(cand["line_1"]).strip()
                            merged["line_2"] = str(cand["line_2"]).strip()
                        else:
                            merged.pop("line_1", None)
                            merged.pop("line_2", None)
                if idx == 0 and cand.get("tracking_subtitle"):
                    merged["tracking_subtitle"] = str(cand["tracking_subtitle"]).strip().upper()[:56]
                if idx == 2 and cand.get("verdict_stamp"):
                    merged["verdict_stamp"] = str(cand["verdict_stamp"]).strip().upper()[:24]

            merged["layout_variant"] = variants[idx]
            merged["typography_style"] = variants[idx]
            merged["hook_ar"] = merged["hook_arabic"]
            merged["highlight_word"] = merged["focal_word"]
            final_hooks.append(merged)

        return final_hooks

    def fetch_financial_news(self, limit: int = 5) -> List[Dict[str, str]]:
        """Fetch real-world global business news from international RSS feeds with offline fallback."""
        items = skills.read_rss_feeds()
        return [
            {
                "title": item.get("title", ""),
                "summary": item.get("summary", ""),
                "source": item.get("link", "Global Business RSS"),
            }
            for item in items[:limit]
            if item.get("title")
        ]

    def check_google_trends(self, keyword: str) -> int:
        """Query Google Trends for global search interest (1-100) with fallback score."""
        try:
            from pytrends.request import TrendReq  # type: ignore
            pytrends = TrendReq(hl="en-US", tz=0, timeout=(5, 10))
            pytrends.build_payload([keyword], cat=0, timeframe="today 3-m", geo="US")
            interest_df = pytrends.interest_over_time()
            if not interest_df.empty and keyword in interest_df.columns:
                score = int(interest_df[keyword].mean())
                return max(1, min(100, score))
        except Exception as e:
            logger.debug(f"Google Trends query fallback for '{keyword}': {e}")
        return 75 + (abs(hash(keyword)) % 23)

    def synthesize_pitches(
        self,
        season_theme: str = "Schools of Strategic Management",
        topic_filter: Optional[str] = None,
        delivery_date: Optional[str] = None,
    ) -> EpisodePitchManifest:
        """Synthesize 3-5 structured global pitches paired with 3 thematic weekly reel seeds each."""
        date_str = delivery_date or datetime.date.today().strftime("%Y-%m-%d")
        routed = skills.scan_and_route_global_business_trends()
        routed_reels = routed.get("thematic_reel_seeds", [])

        candidates: List[PitchCandidate] = []
        selected_catalysts = CURATED_OFFLINE_CATALYSTS
        if topic_filter:
            matched = [
                c for c in CURATED_OFFLINE_CATALYSTS
                if topic_filter.lower() in c["company"].lower() or topic_filter.lower() in c["theme"].lower()
            ]
            if matched:
                selected_catalysts = matched
            else:
                selected_catalysts = [
                    {
                        "headline": f"Special analysis: {topic_filter} strategic market dynamics",
                        "company": topic_filter.split()[0],
                        "theme": "Strategy",
                        "outcome": "Strategic Pivot",
                        "theory": "Porter's Five Forces & Competitive Advantage",
                        "hook": f"ما هو السر الخفي وراء التحولات الجذرية في قصة {topic_filter} وما هي الحسابات الاستراتيجية التي غيرت مسار اللعبة؟",
                        "lesson": f"القرارات الإدارية في أوقات التحول تتطلب إعادة تقييم مصفوفة المخاطر التشغيلية والتدفقات النقدية الصافية.",
                        "genesis": f"انطلقت فكرة {topic_filter} كاستجابة مباشرة لتغيرات متسارعة في سلوك المستهلك واحتياجات السوق.",
                        "conflict": f"اصطدمت خطط التوسع بعقبات تمويلية وتشغيلية فرضت إعادة ترتيب الأولويات بصورة عاجلة.",
                        "resolution": "إعادة هيكلة نموذج الربحية وتثبيت الحصة السوقية بدلاً من الاستنزاف التوسعي غير المحسوب.",
                        "thumb_bg": f"Dramatic cinematic boardroom meeting reviewing {topic_filter} corporate strategy diagrams on dark background",
                        "thumb_expr": "Analytical",
                        "thumb_text": f"أسرار {topic_filter[:15]}",
                        "trend_score": 84,
                        "availability": "High",
                    }
                ] + [c for c in CURATED_OFFLINE_CATALYSTS if c["company"] != topic_filter.split()[0]][:3]

        year_str = datetime.date.today().strftime("%Y")
        all_paired_reels: List[WeeklyReelSeed] = []
        for item in selected_catalysts[:4]:
            slug = re.sub(r"[^A-Z0-9]+", "_", item["company"].upper()).strip("_")
            pitch_id = f"PITCH-{year_str}-{slug}"
            live_trend = self.check_google_trends(item["company"])
            effective_trend = live_trend if live_trend > 0 else item["trend_score"]
            paired_reels = self._pair_reel_seeds_for_theme(
                theme=item["theme"],
                company=item["company"],
                lesson=item["lesson"],
                routed_reels=routed_reels,
            )
            all_paired_reels.extend(paired_reels)
            candidates.append(
                PitchCandidate(
                    pitch_id=pitch_id,
                    company_or_case_study=item["company"],
                    outcome_type=OutcomeType(item["outcome"]),
                    strategic_theme=item["theme"],
                    the_hook_mystery=item["hook"],
                    core_theory_or_framework=item["theory"],
                    core_business_lesson=item["lesson"],
                    narrative_arc_summary=NarrativeArcSummary(
                        genesis=item["genesis"],
                        core_conflict=item["conflict"],
                        resolution=item["resolution"],
                    ),
                    thumbnail_concept=ThumbnailConcept(
                        background_visual_prompt=item["thumb_bg"],
                        host_expression_required=HostExpression(item["thumb_expr"]),
                        arabic_text_hook=item["thumb_text"],
                    ),
                    search_trend_score=effective_trend,
                    research_data_availability=ResearchDataAvailability(item["availability"]),
                    linked_weekly_reel_seeds=paired_reels,
                )
            )

        manifest = EpisodePitchManifest(
            schema_version="1.1",
            channel="Hawadeet Business",
            season_theme=season_theme,
            delivery_date=date_str,
            proposed_pitches=candidates,
            linked_weekly_reel_seeds=all_paired_reels[:6],
        )
        self.last_pitch_manifest = manifest
        return manifest

    def execute_and_save(
        self,
        output_path: Optional[Path] = None,
        season_theme: str = "Schools of Strategic Management",
        topic_filter: Optional[str] = None,
    ) -> Path:
        """Run complete ideation pipeline, validate against JSON schema, and persist to file."""
        target_path = output_path or self.default_output_path
        manifest = self.synthesize_pitches(season_theme=season_theme, topic_filter=topic_filter)
        manifest_dict = manifest.model_dump()
        is_valid, error = self.validator.validate_pitch(manifest_dict)
        if not is_valid:
            raise ValueError(f"Pitch manifest failed schema validation: {error}")
        target_path.parent.mkdir(parents=True, exist_ok=True)
        with open(target_path, "w", encoding="utf-8") as f:
            json.dump(manifest_dict, f, ensure_ascii=False, indent=2)
        logger.info("Successfully generated and validated %d pitches -> %s", len(manifest.proposed_pitches), target_path)
        return target_path


def main() -> None:
    """CLI entrypoint supporting Friday 11:00 AM cron and manual topic execution."""
    parser = argparse.ArgumentParser(description="Hawadeet Business Ideation Agent")
    parser.add_argument("--topic", type=str, default=None, help="Specific company or trending topic to pitch")
    parser.add_argument("--theme", type=str, default="Schools of Strategic Management", help="Season master theme")
    parser.add_argument("--output", type=str, default=None, help="Output JSON path")
    args = parser.parse_args()
    agent = IdeationAgent()
    out_file = agent.execute_and_save(
        output_path=Path(args.output) if args.output else None,
        season_theme=args.theme,
        topic_filter=args.topic,
    )
    print(f"SUCCESS: Pitches generated and verified at {out_file}")


if __name__ == "__main__":
    main()


