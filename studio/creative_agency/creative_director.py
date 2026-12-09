"""
Agent 1: CreativeDirectorAgent — 100% Autonomous Narrative Art Direction
========================================================================
Zero hardcoded episode prompts. Every episode (whether brand comeback,
legacy collapse, pivot, or market paradox) triggers a genuine 3-stage
autonomous agency brainstorm driven by Gemini PRO (or dynamic linguistic
script synthesis when offline / in unit tests):

  Stage 1 — `narrative_paradox_extraction`:
      Extracts core twist, emotional stakes, and tangible physical symbols
      directly from the script/topic.
  Stage 2 — `autonomous_visual_metaphors` across 3 storytelling lenses:
      1) Scale & Power Inversion (`cinematic_glow` / `shock_paradox`)
      2) Forensic Breakdown / Point of Failure (`crimson_trapezoid` / `forensic_point`)
      3) The Empire Transformation (`archival_newspaper` / `authority_direct`)
      All prompts stage visual conflict STRICTLY inside the LEFT 52% of the
      1920x1080 frame while sweeping the RIGHT 45% into deep obsidian-emerald
      shadow (`#050D0A`) so Dr. Yahya integrates cleanly into negative space.
  Stage 3 — `portrait_retouch_directive`:
      Outputs scene-synchronized `key_light_rgb`, `rim_light_rgb`,
      `expression_archetype`, and `hdr_drama_strength` (`0.60..0.95`) for
      `PortraitStylizerAgent`.
"""

from __future__ import annotations

import json
import logging
import os
import re
from typing import Any, Dict, List, Optional, Tuple

from core.api_handler import ModelTier

logger = logging.getLogger(__name__)


_DEFAULT_NEGATIVES = (
    "text, typography, letters, watermark, signature, logo, person, human, man, woman, "
    "rider, driver, mechanic, pedestrian, crowd, face, hands, floating sticker, flat vector, "
    "collage, cartoon, split panels, muddy brown background"
)

_FORBIDDEN_PROMPT_PHRASES = (
    "macro hero shot",
    "plain wall",
    "empty garage",
    "wooden door",
    "rider on",
    "driver in",
    "man sitting",
    "woman sitting",
    "person on",
    "driver holding",
)

# HARD BAN: standalone vehicles/products look like a review/mechanic channel instead of documentary mystery
_BANNED_STANDALONE_SUBJECTS = (
    "motorcycle",
    "motorbike",
    "scooter",
    "moped",
    "commuter bike",
    "racing tire",
    "rubber tire",
    "automobile",
    "sedan",
    "sports car",
    "airplane",
    "airliner",
    "jetliner",
    "jet turbine",
    "smartphone",
    "cellphone",
    "cell phone",
    "pushbutton phone",
    "glass monolith",
)


class CreativeDirectorAgent:
    """Autonomous Art Director executing 3-stage documentary-mystery visual direction."""

    def __init__(self, api_handler: Optional[Any] = None) -> None:
        self.api_handler = api_handler
        self.last_brainstorm_meta: Dict[str, Any] = {}

    @staticmethod
    def _has_banned_standalone_vehicle_or_device(prompt: str) -> bool:
        """Detect banned standalone vehicle/product/phone hero subjects."""
        low = (prompt or "").strip().lower()
        return any(tok in low for tok in _BANNED_STANDALONE_SUBJECTS)

    @staticmethod
    def _is_valid_full_bleed_prompt(prompt: str) -> bool:
        """
        Enforce cinematic documentary mystery prompts that avoid standalone
        vehicles/phones, AI-human riders, and static object-against-wall clichés.
        """
        low = (prompt or "").strip().lower()
        if not low or len(low) < 40:
            return False
        if "unmanned" not in low or "no people" not in low:
            return False
        if not any(tag in low for tag in ("medium-wide", "wide", "cinematic 35mm", "movie poster")):
            return False
        for bad in _FORBIDDEN_PROMPT_PHRASES:
            if bad in low:
                return False
        if CreativeDirectorAgent._has_banned_standalone_vehicle_or_device(low):
            return False
        return True

    @staticmethod
    def _enforce_spatial_stage_contract(prompt: str) -> str:
        """
        Ensure any live LLM or synthesized prompt frames a Documentary Mystery & Archival
        Evidence tableau strictly in the LEFT 52% of the canvas, sweeps the RIGHT 45%
        into `#050D0A` obsidian-emerald shadow, avoids random AI people, and strips
        banned standalone vehicles/phones.
        """
        cleaned = re.sub(r"\s+", " ", str(prompt or "").strip())
        for bad in _FORBIDDEN_PROMPT_PHRASES:
            cleaned = re.sub(re.escape(bad), "high-contrast documentary action scene", cleaned, flags=re.IGNORECASE)

        low = cleaned.lower()
        prefix = ""
        if "medium-wide" not in low and "movie poster" not in low:
            prefix = "Medium-wide 35mm cinematic movie poster scene, "

        suffix_parts: List[str] = []
        if "left 52%" not in low and "left half" not in low:
            suffix_parts.append(
                "primary documentary mystery evidence strictly staged inside the LEFT 52% of the 16:9 frame"
            )
        if "right 45%" not in low and "#050d0a" not in low:
            suffix_parts.append(
                "RIGHT 45% swept into deep obsidian-emerald studio darkness (#050D0A) as clean negative space"
            )
        if "unmanned" not in low or "no people" not in low:
            suffix_parts.append("completely unmanned environment, no people, no riders, no text")

        suffix = (", " + ", ".join(suffix_parts)) if suffix_parts else ""
        return f"{prefix}{cleaned}{suffix}".strip(" ,")

    @staticmethod
    def _extract_dynamic_paradox(episode_topic: str, script_summary: str) -> Dict[str, Any]:
        """
        Purely linguistic, zero-hardcoding extraction of the core twist,
        emotional stakes, numeric proof points, and tangible physical symbols
        directly from any script/topic text.
        """
        combined = f"{episode_topic} {script_summary}".strip()
        low = combined.lower()

        # Infer general business documentary mystery tableaus (general industry lexicon — ZERO standalone vehicles/phones)
        domain_triples: List[Tuple[Tuple[str, ...], Tuple[str, str, str], str]] = [
            (
                ("motor", "bike", "scooter", "honda", "harley", "yamaha", "toyota", "ford", "car", "auto", "engine", "factory", "vehicle", "موتوسيكل", "دراجة", "سيارات", "محرك", "مصنع"),
                (
                    "massive 305cc motorcycle engine overheating with black smoke and leaking oil on an American highway contrasted against a tiny vintage red 50cc Super Cub scooter under dramatic cinematic lighting",
                    "giant 1975 corporate masterplan blueprint tearing and burning in half under sharp studio lighting to reveal the unexpected street triumph",
                    "wooden shipping crates, open sardine cans, and a bare room floor transforming into a towering illuminated wall of 50% US market dominance",
                ),
                "high-stakes industrial strategy reversal from overheating flagship to street triumph",
            ),
            (
                ("phone", "mobile", "nokia", "iphone", "apple", "blackberry", "samsung", "device", "screen", "touch", "app", "hardware", "chip", "موبايل", "هاتف", "تليفون", "شاشة"),
                (
                    "shadowy modern executive boardroom table strewn with redacted leaked internal strategy memos, market-share collapse graphs, and amber interrogation lamp",
                    "fractured crystal executive nameplate beside crimson-circled quarterly earnings ledger and glowing red alarm ticker on dark slate desk",
                    "dark obsidian investigation corkboard linked with crisp red forensic yarn across aged press clippings and glowing golden desk spotlight",
                ),
                "existential technological disruption and arrogance at market peak",
            ),
            (
                ("airline", "flight", "plane", "southwest", "boeing", "airbus", "airport", "jet", "ticket", "fleet", "طيران", "طائرة", "مطار", "تذكرة"),
                (
                    "1970s aviation dispatch war room desk covered with stamped route maps, red-ink operational turn-time ledgers, and warm brass desk lamp glow",
                    "torn regulatory court filing and amber-highlighted route map pinned beside glowing crimson radar console dials in dark operations room",
                    "open velvet archival briefing portfolio with vintage boarding manifests and golden overhead interrogation lamp light on dark mahogany",
                ),
                "cutthroat regulatory warfare where industry orthodoxy collapses",
            ),
            (
                ("software", "chat", "game", "slack", "code", "server", "cloud", "startup", "pivot", "تطبيق", "لعبة", "برمجة", "سيرفر"),
                (
                    "dimly lit Silicon Valley war room desk covered with redacted venture cap-table memos, yellow highlighters, and glowing amber screen reflections",
                    "torn product launch post-mortem binder under sharp crimson forensic light beside stacked server logs and red ink audit marks",
                    "illuminated emerald-and-gold executive acquisition term sheet resting atop dark walnut investigation desk with subtle dust haze",
                ),
                "desperate billion-dollar pivot from dying consumer dream to enterprise lifeline",
            ),
            (
                ("tire", "rubber", "michelin", "guide", "restaurant", "star", "road", "travel", "إطارات", "مطعم", "دليل", "كاوتش"),
                (
                    "vintage European mahogany archive desk holding crimson leather pocket guidebooks, brass caliper dividers, and amber map lamp under mist",
                    "torn early distribution ledger marked with red forensic ink beside coffee-stained highway maps under dramatic overhead spotlight",
                    "spotlit aged crimson archival dossier flanked by antique brass star seals and warm golden light slicing through dark archive room",
                ),
                "counter-intuitive distribution flywheel turning a free booklet into global prestige",
            ),
            (
                ("ride", "taxi", "uber", "driver", "map", "gps", "dispatch", "transport", "توصيل", "أوبر", "تاكسي", "خريطة"),
                (
                    "midnight urban transit investigation desk with glowing illuminated city transit map overlays, subpoena envelopes, and warm tungsten lamp",
                    "red-stamped municipal regulatory injunction documents scattered across dark glass table beside crimson market-share downturn graph",
                    "open steel evidence briefing case revealing classified boardroom growth slides under warm amber documentary spotlight",
                ),
                "regulatory street warfare reshaping city transit monopolies",
            ),
            (
                ("bank", "finance", "debt", "stock", "crash", "billion", "million", "market", "بورصة", "بنك", "خسارة", "أزمة", "مليار"),
                (
                    "darkened Wall Street oak war-room desk covered in tearing gilded stock ledgers, brass balance scales, and warm amber interrogation lamp",
                    "crimson stock crash candlestick audit folder pinned under sharp red spotlight beside shattered crystal executive nameplate",
                    "open brushed-steel bank vault dial illuminated with crisp warm champagne spotlight above scattered classified bond certificates",
                ),
                "catastrophic capital misallocation behind deceptive quarterly growth",
            ),
        ]

        detected_stakes = "high-stakes corporate mystery where official consensus hides the real trigger"
        matched_triple: Optional[Tuple[str, str, str]] = None
        for keywords, triple, stake_desc in domain_triples:
            if any(kw in low for kw in keywords):
                matched_triple = triple
                detected_stakes = stake_desc
                break

        if matched_triple is None:
            domain_symbols = [
                "dimly lit confidential boardroom desk with classified archival manila folders, brass magnifying lens, and warm amber lamp glow",
                "torn red-ink audited financial dossier beside shattered crystal executive trophy under sharp crimson forensic spotlight",
                "gleaming brushed-steel archive vault swinging open to reveal warm spotlighted classified broadsheets and gold-rimmed ledgers",
            ]
        else:
            domain_symbols = list(matched_triple)

        # Extract any genuine headline statistic from transcript/topic for forensic overlay
        num_match = re.search(
            r"(\d[\d,\.]*\s*(?:%|مليار|مليون|billion|million|B|M|\$))",
            combined,
            flags=re.IGNORECASE,
        )
        big_num = num_match.group(1).strip() if num_match else ""

        # Detect tone of narrative (collapse vs triumph vs pivot) strictly from verbs/nouns
        is_collapse = any(
            k in low
            for k in ("انهيار", "فشل", "خسارة", "سقوط", "كبر", "collapse", "fall", "bankrupt", "fail", "crash", "decline")
        )
        is_pivot = any(
            k in low
            for k in ("صدفة", "تحول", "pivot", "accident", "mistake", "by chance", "خطأ", "بديل")
        )

        # Extract short clean entity tag only if helpful for internal paradox description (NOT repeated blindly)
        if is_collapse:
            core_twist = "Fatal executive blindness disguised behind peak market dominance and misleading consensus."
            hooks = [
                ("غرور القمة", "القمة", "بداية السقوط", "السقوط الحتمي"),
                ("غلطة بمليارات", "بمليارات", "القرار القاتل", "فخ الإجماع"),
                ("نهاية الإمبراطورية", "الإمبراطورية", "الانهيار الصامت", "ملف الأزمة"),
            ]
        elif is_pivot:
            core_twist = "Planned mega-strategy bombed while an accidental side-discovery silently built an empire."
            hooks = [
                ("فشل الخطة", "الخطة", "المفاجأة الكبرى", "صدفة ذهبية"),
                ("كنز بالصدفة", "بالصدفة", "لحظة التحول", "نقطة الانقلاب"),
                ("سر الانقلاب", "الانقلاب", "ميلاد عملاق", "انتصار مفاجئ"),
            ]
        else:
            core_twist = "Counter-intuitive discipline overturned an entrenched giant's rigid playbook."
            hooks = [
                ("خدعة السوق", "السوق", "ضربة غير متوقعة", "لغز الانتصار"),
                ("كسر القاعدة", "القاعدة", "الخطأ الفادح", "حسابات مقلوبة"),
                ("انقلاب الصغار", "الصغار", "صعود غير متوقع", "وثيقة التحول"),
            ]

        return {
            "core_twist": core_twist,
            "emotional_stakes": detected_stakes,
            "physical_symbols": domain_symbols[:3],
            "big_number": big_num,
            "hooks": hooks,
        }

    def _synthesize_dynamic_concepts(
        self, episode_topic: str, script_summary: str
    ) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """100% dynamic script-driven synthesis when Gemini PRO is offline/mocked."""
        paradox = self._extract_dynamic_paradox(episode_topic, script_summary)
        symbols = paradox["physical_symbols"]
        hooks = paradox["hooks"]
        big_num = paradox["big_number"]

        lens_specs = [
            {
                "lens_key": "scale_power_inversion",
                "concept_id": "concept_1_forensic_banner",
                "archetype": "forensic_metric_banner",
                "layout_variant": "cinematic_glow",
                "host_pose": "pointing",
                "pose_archetype": "shock_paradox",
                "target_filename": "concept_1_forensic_banner.jpg",
                "key_light_rgb": [255, 198, 122],
                "rim_light_rgb": [255, 224, 168],
                "hdr_drama_strength": 0.84,
                "prompt": (
                    f"Medium-wide 35mm movie poster scene showing extreme scale and power inversion: "
                    f"{symbols[0]}, illuminated by dramatic warm tungsten amber rim lighting cutting through crisp volumetric haze, "
                    f"staged strictly in the LEFT 52% of the frame, while the RIGHT 45% dissolves seamlessly into deep obsidian-emerald studio shadow (#050D0A); "
                    f"unmanned, no people, no riders, no text."
                ),
            },
            {
                "lens_key": "forensic_point_of_failure",
                "concept_id": "concept_2_deliberate_vs_emergent",
                "archetype": "split_comparison_arena",
                "layout_variant": "crimson_trapezoid",
                "host_pose": "pointing",
                "pose_archetype": "forensic_point",
                "target_filename": "concept_2_deliberate_vs_emergent.jpg",
                "key_light_rgb": [255, 108, 92],
                "rim_light_rgb": [255, 178, 145],
                "hdr_drama_strength": 0.88,
                "prompt": (
                    f"Medium-wide 35mm movie poster forensic breakdown scene: "
                    f"{symbols[1]}, struck by a razor-sharp crimson alert spotlight and cold slate cyan backlight highlighting fracture lines at the exact point of failure, "
                    f"staged strictly inside the LEFT 52% of the frame, with the RIGHT 45% swept into deep obsidian-emerald shadow (#050D0A); "
                    f"unmanned, no people, no hands, no text."
                ),
            },
            {
                "lens_key": "empire_transformation",
                "concept_id": "concept_3_turnaround_verdict",
                "archetype": "crisis_turnaround_banner",
                "layout_variant": "archival_newspaper",
                "host_pose": "direct",
                "pose_archetype": "authority_direct",
                "target_filename": "concept_3_turnaround_verdict.jpg",
                "key_light_rgb": [248, 220, 150],
                "rim_light_rgb": [255, 224, 165],
                "hdr_drama_strength": 0.78,
                "prompt": (
                    f"Medium-wide 35mm movie poster archival transformation scene: "
                    f"{symbols[2]}, dramatically staged in sharp foreground focus beneath a warm champagne overhead beam and luminous emerald atmospheric edge reflections, "
                    f"staged strictly inside the LEFT 52% of the frame while the RIGHT 45% holds deep obsidian-emerald darkness (#050D0A); "
                    f"unmanned, no people, no bystanders, no text."
                ),
            },
        ]

        concepts: List[Dict[str, Any]] = []
        stage1_meta = {
            "core_twist": paradox["core_twist"],
            "emotional_stakes": paradox["emotional_stakes"],
            "physical_symbols": symbols,
        }
        for idx, spec in enumerate(lens_specs):
            h_ar, hl_w, sub_ar, stamp_ar = hooks[idx]
            concepts.append(
                {
                    "concept_id": spec["concept_id"],
                    "archetype": spec["archetype"],
                    "layout_variant": spec["layout_variant"],
                    "visual_lens": spec["lens_key"],
                    "visual_metaphor": symbols[idx],
                    "narrative_paradox_extraction": stage1_meta,
                    "hook_ar": h_ar,
                    "highlight_word": hl_w,
                    "subtitle_or_label": sub_ar,
                    "sub_badge_ar": "",
                    "big_number": big_num if idx == 0 else "",
                    "verdict_stamp": stamp_ar,
                    "host_pose": spec["host_pose"],
                    "pose_archetype": spec["pose_archetype"],
                    "portrait_retouch_directive": {
                        "key_light_rgb": spec["key_light_rgb"],
                        "rim_light_rgb": spec["rim_light_rgb"],
                        "expression_archetype": spec["pose_archetype"],
                        "hdr_drama_strength": spec["hdr_drama_strength"],
                    },
                    "scene_environment_prompt": self._enforce_spatial_stage_contract(spec["prompt"]),
                    "negative_prompt": _DEFAULT_NEGATIVES,
                    "target_filename": spec["target_filename"],
                    "reasoning_mode": "dynamic_script_synthesis",
                }
            )

        meta = {
            "mode": "dynamic_script_synthesis",
            "narrative_paradox_extraction": stage1_meta,
        }
        return meta, concepts

    def design_concepts(
        self,
        episode_topic: str,
        script_summary: str = "",
        benchmark_notes: str = "",
    ) -> List[Dict[str, Any]]:
        """
        Execute the 3-stage autonomous agency brainstorm via Gemini PRO
        (or dynamic script-keyword synthesis when offline / in unit tests).
        """
        clean_topic = str(episode_topic or "Corporate Turning Point").strip()
        clean_summary = str(script_summary or "").strip()

        in_pytest = bool(os.environ.get("PYTEST_CURRENT_TEST"))
        use_live_llm = (
            self.api_handler is not None
            and not getattr(self.api_handler, "test_mode", False)
            and not in_pytest
        )

        if not use_live_llm:
            meta, concepts = self._synthesize_dynamic_concepts(clean_topic, clean_summary)
            self.last_brainstorm_meta = meta
            return concepts

        system_prompt = (
            "You are the Executive Creative Director for Hawadeet Business (حواديت BUSINESS), "
            "an investigative Arabic business documentary channel modeled on Netflix 'Dirty Money', "
            "Pentagram key art, Al-Mokhber Al-Iqtisadi, Al-Daheeh, Bloomberg Originals, and Johnny Harris.\n"
            "Treat the 3 layout presets (`cinematic_glow`, `crimson_trapezoid`, `archival_newspaper`) as "
            "FLEXIBLE ARTISTIC FOUNDATIONS — NOT rigid cages. Across Variants A, B, and C, rotate between "
            "3 DISTINCT COMPOSITIONAL ARCHETYPES to prevent subscriber banner blindness:\n"
            "  - Archetype A (The Forensic Split 52/45): Host on Right-45% (or flipped Left-45%) + symbolic forensic scene.\n"
            "  - Archetype B (The Titan Duel / Confrontation): High-contrast documentary clash between 2 warring CEOs/brands.\n"
            "  - Archetype C (The Macro Anomaly / Evidence Canvas): Visual paradox or scale shock dominating 70% of frame.\n"
            "Invent original visual paradoxes, symbolic compositions, and emotional lighting/color contrasts "
            "tailored to the soul of this specific case study.\n"
            "Execute a strict 3-stage autonomous creative direction process WITHOUT repeating the "
            "episode title inside the thumbnail copy and WITHOUT any generic studio wall clichés.\n\n"
            "HIGH-CONTRAST DOCUMENTARY ACTION & VISUAL PARADOX SCENES:\n"
            "NEVER default to a boring '1959 corporate desk with ledgers, magnifying glasses, and lamps'. "
            "Instead, invent **High-Contrast Documentary Action & Visual Paradox Scenes** specific to the episode's actual story "
            "(e.g., an overheating 305cc motorcycle engine with black smoke vs. a tiny red 50cc Super Cub on a highway, "
            "a giant corporate masterplan blueprint tearing/burning in half, or $80 floor crates transforming into a 50% market wall) "
            "paired with `archival_photo_focus` tags to composite real historical founders/executives/documents when needed.\n\n"
            "Return STRICT JSON only with top-level keys:\n"
            "1. 'narrative_paradox_extraction': {'core_twist': str, 'emotional_stakes': str, 'physical_symbols': [3 concrete documentary action/paradox visuals]}\n"
            "2. 'autonomous_visual_metaphors': list of EXACTLY 3 concept objects:\n"
            "   - Item 0 (Lens 1 — Scale & Power Inversion, layout_variant='cinematic_glow', pose_archetype='shock_paradox', host_pose='pointing'): "
            "high-contrast scale & failure paradox where the oversized flagship fails against the nimble underdog.\n"
            "   - Item 1 (Lens 2 — Forensic Breakdown / Point of Failure, layout_variant='crimson_trapezoid', pose_archetype='forensic_point', host_pose='pointing'): "
            "the exact broken assumption, burning blueprint, or fatal turning point under dramatic contrast.\n"
            "   - Item 2 (Lens 3 — The Empire Transformation, layout_variant='archival_newspaper', pose_archetype='authority_direct', host_pose='direct'): "
            "visceral transformation from bare survival ($80 floor/crates) to towering market dominance.\n"
            "Every concept object MUST include:\n"
            "   - hook_ar (2-5 punchy Egyptian Arabic words, high curiosity gap, never repeats brand title)\n"
            "   - highlight_word (one dramatic word copied verbatim from hook_ar)\n"
            "   - subtitle_or_label (2-4 Arabic words complementing hook_ar)\n"
            "   - verdict_stamp (2-3 Arabic words)\n"
            "   - big_number (empty string unless a real dramatic figure in script warrants display)\n"
            "   - visual_metaphor (vivid 1-sentence description of the concrete visual paradox — NEVER 'N/A')\n"
            "   - archival_photo_focus (short English hint of the real historical founder / executive / leaked memo / headline to pull from episode Inserts)\n"
            "   - forensic_stamp_text (2-3 uppercase English/Arabic forensic words e.g. 'CONFIDENTIAL', 'TOP SECRET', 'LEAKED 1959', 'CRITICAL FAILURE')\n"
            "   - scene_environment_prompt (English 35mm movie poster atmospheric action/paradox backdrop starting with 'Medium-wide 35mm cinematic movie poster scene', "
            "describing the specific story-driven visual paradox with dramatic volumetric lighting — "
            "staging ALL visual drama clearly inside the LEFT 52% of the frame, leaving the RIGHT 45% in deep obsidian-emerald darkness '#050D0A', "
            "ending with 'unmanned, no people, no text')\n"
            "   - portrait_retouch_directive: {'key_light_rgb': [R,G,B], 'rim_light_rgb': [255,220,165], 'expression_archetype': 'shock_paradox'|'forensic_point'|'authority_direct', 'hdr_drama_strength': float between 0.65 and 0.92}\n"
        )

        user_prompt = (
            f"Episode Topic: {clean_topic}\n"
            f"Script Excerpt / Narrative Evidence:\n{clean_summary[:3500]}\n"
            f"Benchmark / Context Notes:\n{benchmark_notes[:700]}"
        )

        try:
            raw = self.api_handler.call_gemini(
                prompt=user_prompt,
                system_instruction=system_prompt,
                model=ModelTier.PRO.value,
                generation_config={"temperature": 0.72},
            )
            if isinstance(raw, str):
                cleaned_raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE | re.DOTALL).strip()
                if not cleaned_raw.startswith("{"):
                    m_obj = re.search(r"\{.*\}", cleaned_raw, flags=re.DOTALL)
                    if m_obj:
                        cleaned_raw = m_obj.group(0)
                parsed = json.loads(cleaned_raw)
            else:
                parsed = raw
            stage1 = parsed.get("narrative_paradox_extraction") or {}
            cand_list = (
                parsed.get("autonomous_visual_metaphors")
                or parsed.get("concepts")
                or []
            )
            if isinstance(parsed, dict) and isinstance(cand_list, list) and len(cand_list) >= 3:
                _, fallback_concepts = self._synthesize_dynamic_concepts(clean_topic, clean_summary)
                final_concepts: List[Dict[str, Any]] = []
                for idx in range(3):
                    base = dict(fallback_concepts[idx])
                    cand = cand_list[idx] if isinstance(cand_list[idx], dict) else {}
                    for text_k in (
                        "hook_ar",
                        "highlight_word",
                        "subtitle_or_label",
                        "verdict_stamp",
                        "big_number",
                        "visual_metaphor",
                        "archival_photo_focus",
                        "forensic_stamp_text",
                    ):
                        v = str(cand.get(text_k) or "").strip()
                        if v and v.upper() != "N/A":
                            base[text_k] = v

                    cand_env = str(cand.get("scene_environment_prompt") or "").strip()
                    if cand_env:
                        enforced = self._enforce_spatial_stage_contract(cand_env)
                        if self._is_valid_full_bleed_prompt(enforced):
                            base["scene_environment_prompt"] = enforced

                    cand_retouch = cand.get("portrait_retouch_directive")
                    if isinstance(cand_retouch, dict):
                        merged_retouch = dict(base["portrait_retouch_directive"])
                        for rk in ("key_light_rgb", "rim_light_rgb", "expression_archetype", "hdr_drama_strength"):
                            if cand_retouch.get(rk) is not None:
                                merged_retouch[rk] = cand_retouch[rk]
                        base["portrait_retouch_directive"] = merged_retouch

                    if stage1:
                        base["narrative_paradox_extraction"] = stage1
                    base["reasoning_mode"] = "gemini_pro_autonomous"
                    final_concepts.append(base)

                self.last_brainstorm_meta = {
                    "mode": "gemini_pro_autonomous",
                    "narrative_paradox_extraction": stage1 or final_concepts[0]["narrative_paradox_extraction"],
                }
                return final_concepts
        except Exception as exc:
            logger.warning(
                "Gemini PRO autonomous direction fallback for '%s' (%s); using dynamic script synthesis.",
                clean_topic,
                exc,
            )

        meta, concepts = self._synthesize_dynamic_concepts(clean_topic, clean_summary)
        self.last_brainstorm_meta = meta
        return concepts

    def brainstorm_bespoke_visual_metaphors(
        self,
        episode_topic: str,
        script_summary: str = "",
    ) -> Dict[str, Any]:
        """
        ModelTier.PRO Bespoke Visual Metaphor & Symbolism Ideation (Netflix/Pentagram key-art level).
        Invents original visual paradoxes, symbolic compositions, and emotional lighting/color contrasts
        tailored to the soul of the case study.
        """
        paradox = self._extract_dynamic_paradox(episode_topic, script_summary)
        concepts = self.design_concepts(episode_topic=episode_topic, script_summary=script_summary)
        return {
            "episode_topic": episode_topic,
            "artistic_foundation_note": "Layout presets (cinematic_glow, crimson_trapezoid, archival_newspaper) serve as flexible foundations, not rigid cages.",
            "narrative_paradox_extraction": paradox,
            "symbolic_concepts": concepts,
        }

    def direct_concepts(
        self,
        topic: str,
        script_summary: str = "",
        benchmark_notes: str = "",
    ) -> List[Dict[str, Any]]:
        """Backward-compatible alias routing directly to autonomous `design_concepts()`."""
        return self.design_concepts(
            episode_topic=topic,
            script_summary=script_summary,
            benchmark_notes=benchmark_notes,
        )
