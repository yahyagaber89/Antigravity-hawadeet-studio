"""Autonomous Art Director Brain & Universal Design Canon for Hawadeet Business.

Encodes universal broadcast graphic design standards (Golden Ratio, Visual Semiotics,
Optical Weight Law, 4-Plane Z-Depth Architecture, and Brand Contrast Harmony) and uses
Gemini PRO to translate narrative paradoxes into lateral visual metaphors instead of
filling static boxy templates.
"""

from __future__ import annotations

import json
import logging
import re
from typing import Any, Dict, List, Optional

from core.api_handler import GeminiAPIHandler, ModelTier
from core.exemplar_loader import ExemplarLoader

logger = logging.getLogger("studio.creative_studio.art_director_brain")

DESIGN_CANON_CONSTITUTION = """YOU ARE THE EXECUTIVE ART DIRECTOR FOR HAWADEET BUSINESS (حواديت BUSINESS).
Every YouTube thumbnail (1920x1080) MUST obey these five immutable Graphic Design Laws:

1. VISUAL SEMIOTICS & METAPHOR CREATION:
   - NEVER repeat the video title inside the thumbnail.
   - Translate the core business paradox into ONE unified photorealistic cinematic scene on the left 65% of the frame (never scatter colliding sticker cutouts + floating numbers).

2. RULE OF 2 VISUAL MASSES & GOLDEN RATIO (1:1.618):
   - Anchor Dr. Yahya on the right 38% Phi column and ONE unified atmospheric AI/archival scene on the left, with the illuminated Hero Subject positioned strictly in the UPPER-LEFT quadrant (top 55% of canvas, y=50..600) at eye level.
   - Leave the bottom-left 40% (y=620..1080) as dark, low-detail negative floor/shadow space strictly reserved for the Arabic headline so text NEVER covers the hero subject.
   - NEVER collide a floating subject cutout with giant Z1 numbers ('1959' / '50CC' / '$250K') in the sky above a background scene. Leave pure clean atmospheric headroom when a cinematic scene is on the left.

3. SCALE & OPTICAL WEIGHT LAW:
   - ZERO small UI dashboard boxes, sparkline widgets, or cramped mini pills.
   - ZERO text smaller than 48px for callouts, stamps, or hooks (only the wide-tracking bottom
     cinematic subtitle in Treatment A may sit at 30px with 10px letter-spacing).

4. CLEAN 3-LAYER Z-DEPTH ARCHITECTURE:
   - Z0 (Full-Bleed Cinematic Scene, z-index 1): 16:9 photorealistic AI/archival scene focused on the
     left 65% fading smoothly into dark Imperial Emerald (#0D3B2A) & Obsidian (#07120E) negative space on the right 35%.
   - Z1 (Midground Number, hidden by default unless pure number-behind-head with NO competing scene): set `pure_number_behind_head: false` whenever a Z0 scene is used.
   - Z2 (Integrated Host Cutout, z-index 4): Dr. Yahya portrait framed naturally with a deep dark ambient drop-shadow (ZERO fake yellow CSS sticker outline around his black t-shirt) and a bottom vignette melting his torso seamlessly into the dark floor.
   - Z3 (Authentic Benchmark Arabic Hook Lockups at Bottom-Left, z-index 6):
     * Treatment A (El-Ghandour / Al-Daheeh): Frameless 188px Cairo-Black Arabic hook + 24px black stroke + wide-tracked English metadata subtitle.
     * Treatment B (El-Sharq): Borderless skewed crimson parallelogram (#D9381E, skewX(-11deg)) behind white Line 1 tightly stacked over giant gold 205px Line 2.
     * Treatment C (Fath El-Hadara): Tilted (-2.4deg) 4-edge jagged torn vintage newspaper slab (#F3EAD8) with distressed charcoal/crimson ink + red CLASSIFIED stamp.

5. BRAND ANCHOR + DYNAMIC ACCENT HARMONY:
   - Anchor every visual in Hawadeet Business identity:
     Imperial Emerald (#0D3B2A), Obsidian (#060E0B), Bullion Gold (#D4AF37), Stark White (#FFFFFF).
   - Pair high-impact episode accents: Forensic Crimson (#DC2626 / #D9381E) & Electric Gold (#FACC15).
   - Maintain >= 7:1 luminance contrast ratio on every readable element."""


class ArtDirectorBrain:
    """Lateral Visual Metaphor Ideator, Nano Banana Prompt Architect & Design Canon Enforcer."""

    def __init__(self, api_handler: Optional[GeminiAPIHandler] = None):
        self.api_handler = api_handler or GeminiAPIHandler()
        self.exemplar_loader = ExemplarLoader()

    @staticmethod
    def _build_nano_banana_pro_prompt(topic: str, treatment: str, scene_desc: str) -> str:
        """Build a copy-paste 16:9 Google AI Pro Gemini / Free Flux scene prompt with subject-first upper-left framing."""
        style_tone = {
            "treatment_a": "dramatic warm bullion-gold and tungsten key lighting",
            "treatment_b": "high-contrast crimson and amber rim lighting",
            "treatment_c": "vintage 35mm noir documentary film grain, warm overhead tungsten spotlight",
        }.get(treatment, "cinematic studio spotlighting")
        return (
            f"{scene_desc.rstrip('. ')}. "
            f"Place the illuminated Hero Subject clearly in the upper-left quadrant (top 55% of frame) under {style_tone}, "
            f"against a deep pitch-black dark Imperial Emerald (#0D3B2A) and Obsidian (#07120E) studio background "
            f"with dark empty shadow along the bottom-left floor for headline text and dark shadow on the right 38% for host cutout. "
            f"Wide documentary object still, 8k photorealistic, strictly no people, no human faces, zero text, zero watermarks."
        )

    @staticmethod
    def _parse_json_payload(raw_text: str) -> Optional[Dict[str, Any]]:
        """Extract JSON object from raw LLM response text."""
        if not raw_text:
            return None
        cleaned = re.sub(r"```(?:json)?\s*", "", raw_text, flags=re.IGNORECASE).replace("```", "").strip()
        try:
            data = json.loads(cleaned)
            return data if isinstance(data, dict) else None
        except json.JSONDecodeError:
            m = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if m:
                try:
                    data = json.loads(m.group(0))
                    return data if isinstance(data, dict) else None
                except json.JSONDecodeError:
                    return None
        return None

    def ideate_visual_concepts(
        self,
        topic: str,
        script_summary: str,
        benchmark_notes: str = "",
    ) -> List[Dict[str, Any]]:
        """Ideate 3 divergent 4-plane visual metaphor concepts for the episode topic."""
        clean_topic = (topic or "Honda").strip()
        curated = self._build_curated_concepts(clean_topic, script_summary)

        test_mode = bool(getattr(getattr(self.api_handler, "rate_limiter", None), "test_mode", False))
        if test_mode or not getattr(self.api_handler, "api_key", ""):
            return curated

        visual_rules = self.exemplar_loader.get_visual_rules_block()

        prompt = f"""EPISODE TOPIC: "{clean_topic}"
SCRIPT / TRANSCRIPT SUMMARY:
{(script_summary or "")[:3500]}

BENCHMARK REFERENCE NOTES:
{benchmark_notes or "Match the visual restraint, unified left-side cinematic photography, and dramatic typography of Al-Daheeh, El-Ghandour, Al-Mokhbir, Atheer, El-Sharq, and Fath El-Hadara."}

{visual_rules}

TASK:
1. Extract the single sharpest NARRATIVE PARADOX in this business story (why conventional wisdom failed vs what actually happened).
2. Invent EXACTLY 3 completely distinct visual concepts mapped to Treatments A, B, and C:
   - Concept 0 (`typography_treatment`: "treatment_a", `layout_geometry`: "forensic_metric_banner")
   - Concept 1 (`typography_treatment`: "treatment_b", `layout_geometry`: "split_comparison_arena")
   - Concept 2 (`typography_treatment`: "treatment_c", `layout_geometry`: "crisis_turnaround_banner")

For EACH concept return strict JSON under root key "concepts":
{{
  "narrative_paradox": "<1-sentence core irony>",
  "concepts": [
    {{
      "typography_treatment": "treatment_a" | "treatment_b" | "treatment_c",
      "layout_geometry": "forensic_metric_banner" | "split_comparison_arena" | "crisis_turnaround_banner",
      "visual_metaphor": "<Unified Cinematic Scene | Trojan Horse | Torn Secret Document | High-Stakes Clash>",
      "wikimedia_photo_queries": ["<exact Wikimedia Commons English photo query 1>", "<query 2>"],
      "nano_banana_pro_prompt": "<Detailed 16:9 Google AI Pro Gemini / Free Flux image prompt: start IMMEDIATELY with the exact concrete physical object/product/scene subject in the first 15 words (e.g. '1959 red Honda Super Cub 50cc motorcycle...'), placed in the upper-left quadrant (top 55%) against a deep dark Obsidian-Emerald studio backdrop with dark empty bottom-left shadow floor and dark right 38% shadow; no human faces unless famous founder requested, strictly zero text or watermarks>",
      "pure_number_behind_head": false,
      "z_plane_layout": {{
        "z0": "<real-world photographic subject description on left 65%>",
        "z1_midground_text": "<optional 1-token figure/year only if pure_number_behind_head is true>",
        "z2_pose": "pointing" | "direct",
        "z3_treatment": "<tactile surface description>"
      }},
      "arabic_hook_2_to_3_words": "<2-3 bold high-curiosity PURE ARABIC words — zero English, never repeat video title>",
      "focal_word": "<exact single Arabic word inside arabic_hook_2_to_3_words to highlight>",
      "tracking_subtitle": "<crisp uppercase English tracking line e.g. HONDA 1959 // THE ACCIDENTAL EMPIRE>",
      "badge_text": "<concise >=48px uppercase stamp e.g. CLASSIFIED // 1959>",
      "custom_css_directives": {{
        "photo_scale_boost": 1.04,
        "photo_brightness": 1.05,
        "midground_offset_x": 640,
        "midground_offset_y": 38,
        "hook_font_px": 188,
        "vignette_strength": 0.85,
        "accent_hex": "#FACC15"
      }}
    }}
  ]
}}"""

        try:
            raw = self.api_handler.call_gemini(
                prompt=prompt,
                model=ModelTier.PRO.value,
                system_instruction=DESIGN_CANON_CONSTITUTION,
            )
            parsed = self._parse_json_payload(raw)
            if parsed and isinstance(parsed.get("concepts"), list) and len(parsed["concepts"]) >= 3:
                paradox = str(parsed.get("narrative_paradox") or "").strip()
                merged: List[Dict[str, Any]] = []
                for idx in range(3):
                    base = dict(curated[idx])
                    cand = parsed["concepts"][idx]
                    if not isinstance(cand, dict):
                        merged.append(base)
                        continue
                    hook_raw = str(cand.get("arabic_hook_2_to_3_words") or cand.get("hook_arabic") or base["arabic_hook_2_to_3_words"]).strip()
                    hook_words = [w for w in hook_raw.split() if any(0x0600 <= ord(ch) <= 0x06FF for ch in w)][:4]
                    if len(hook_words) >= 2:
                        clean_hook = " ".join(hook_words)
                        base["arabic_hook_2_to_3_words"] = clean_hook
                        base["hook_arabic"] = clean_hook
                    focal = str(cand.get("focal_word") or "").strip()
                    if focal and focal in base["arabic_hook_2_to_3_words"]:
                        base["focal_word"] = focal
                        base["highlight_word"] = focal
                    if cand.get("visual_metaphor"):
                        base["visual_metaphor"] = str(cand["visual_metaphor"]).strip()
                    if isinstance(cand.get("wikimedia_photo_queries"), list) and cand["wikimedia_photo_queries"]:
                        base["wikimedia_photo_queries"] = [str(q).strip() for q in cand["wikimedia_photo_queries"][:4] if str(q).strip()]
                    if isinstance(cand.get("z_plane_layout"), dict):
                        z_merged = dict(base["z_plane_layout"])
                        for zk, zv in cand["z_plane_layout"].items():
                            if zv:
                                z_merged[zk] = zv
                        base["z_plane_layout"] = z_merged
                    if cand.get("nano_banana_pro_prompt") and len(str(cand["nano_banana_pro_prompt"]).strip()) > 30:
                        nb_prompt = " ".join(str(cand["nano_banana_pro_prompt"]).split())
                        if "upper-left" not in nb_prompt.lower() and "top 55%" not in nb_prompt.lower():
                            nb_prompt = (
                                f"{nb_prompt.rstrip('. ')}. Placed cleanly in the upper-left quadrant against a deep dark "
                                "Imperial Emerald and Obsidian shadow backdrop with empty dark floor below and dark right side."
                            )
                        if "zero text" not in nb_prompt.lower() and "no text" not in nb_prompt.lower():
                            nb_prompt = f"{nb_prompt} Strictly zero text, zero numbers, or watermarks."
                        base["nano_banana_pro_prompt"] = nb_prompt
                    elif isinstance(cand.get("z_plane_layout"), dict) and cand["z_plane_layout"].get("z0"):
                        base["nano_banana_pro_prompt"] = self._build_nano_banana_pro_prompt(
                            clean_topic,
                            base["typography_treatment"],
                            str(cand["z_plane_layout"]["z0"]),
                        )
                    base["pure_number_behind_head"] = bool(cand.get("pure_number_behind_head", False))
                    if cand.get("tracking_subtitle"):
                        base["tracking_subtitle"] = str(cand["tracking_subtitle"]).strip().upper()[:48]
                    if cand.get("badge_text"):
                        base["badge_text"] = str(cand["badge_text"]).strip().upper()[:30]
                    if isinstance(cand.get("custom_css_directives"), dict):
                        css_merged = dict(base["custom_css_directives"])
                        css_merged.update(cand["custom_css_directives"])
                        base["custom_css_directives"] = css_merged
                    if paradox:
                        base["narrative_paradox"] = paradox
                    merged.append(base)
                return merged
        except Exception as exc:
            logger.warning("Gemini ArtDirectorBrain ideation fallback for '%s' (%s); using curated concepts.", clean_topic, exc)

        return curated

    def _build_curated_concepts(self, topic: str, script_summary: str) -> List[Dict[str, Any]]:
        """Return topic-tailored 4-plane concepts enforcing all Design Canon & Clean Benchmark rules."""
        t_low = f"{topic} {script_summary}".lower()

        if "nokia" in t_low:
            queries_a = ["Nokia 3310", "Nokia N95"]
            queries_b = ["Nokia N95", "Nokia mobile phone"]
            queries_c = ["Nokia headquarters Espoo", "Nokia 3310"]
            scenes = [
                "classic brick Nokia mobile phone cracking slowly under dramatic golden key light beside modern glass reflection on dark obsidian surface",
                "two smartphones facing off in stormy crimson spotlight in an executive Helsinki glass boardroom at night",
                "vintage Helsinki R&D blueprint desk with circuit boards and brushed metal Nokia handset under dramatic tungsten spotlight",
            ]
            subtitle = "NOKIA 2007 // THE SYMBIAN TRAP"
            z1_a, z1_b, z1_c = "50%", "N95", "2007"
            badge_b, badge_c = "EPISODE 02 // SYMBIAN VS IOS", "CLASSIFIED // 2007"
            hooks = [
                ("غرور قتل العملاق!", "قتل"),
                ("فخ القمة الذهبية", "القمة"),
                ("سقوط إمبراطورية نوكيا!", "سقوط"),
            ]
        elif "southwest" in t_low:
            queries_a = ["Southwest Airlines Boeing 737", "Boeing 737 parked"]
            queries_b = ["Southwest Airlines Boeing 737", "commercial airport runway"]
            queries_c = ["Southwest Airlines Boeing 737", "vintage airliner"]
            scenes = [
                "classic silver and canyon-red Boeing 737 jetliner emerging from golden morning tarmac mist on a Texas runway",
                "dramatic airport gate tarmac at twilight with aircraft marshallers signaling under warm crimson and amber beacons",
                "1971 Dallas Love Field aviation hanger interior with vintage aircraft nose cone under dramatic moody key light",
            ]
            subtitle = "SOUTHWEST 1971 // THE 10-MINUTE TURN"
            z1_a, z1_b, z1_c = "10m", "737", "1971"
            badge_b, badge_c = "EPISODE 03 // 3 PLANES ONLY", "CLASSIFIED // 1971"
            hooks = [
                ("طائرتان هزمتا العمالقة!", "هزمتا"),
                ("سر العشر دقائق", "دقائق"),
                ("شركة بلا تذاكر!", "تذاكر!"),
            ]
        elif "slack" in t_low:
            queries_a = ["Stewart Butterfield", "Salesforce Tower"]
            queries_b = ["Salesforce Tower", "Stewart Butterfield"]
            queries_c = ["Stewart Butterfield", "office workstation monitor"]
            scenes = [
                "abandoned dark indie game development studio desk at 2 AM with glowing server racks and warm amber coffee cup lighting",
                "dramatic silhouette of sleek San Francisco glass financial towers against deep crimson storm clouds",
                "late-night Silicon Valley engineering room with vintage monitors glowing emerald and amber under tungsten spotlight",
            ]
            subtitle = "SLACK 2013 // THE FAILED GAME"
            z1_a, z1_b, z1_c = "$27.7B", "0%", "2013"
            badge_b, badge_c = "EPISODE 04 // GAME TO $27.7B", "CLASSIFIED // 2013"
            hooks = [
                ("لعبة فاشلة بـ27 مليار!", "فاشلة"),
                ("أنقذهم من الإفلاس", "الإفلاس"),
                ("أغلى غلطة في وادي السيليكون!", "غلطة"),
            ]
        else:
            # Honda 1959 Episode 1 (and default executive case study)
            is_honda = "honda" in t_low or "هوندا" in t_low or "1959" in t_low
            queries_a = ["Honda Super Cub C100", "Honda Dream motorcycle"] if is_honda else [f"{topic} archival photo", topic]
            queries_b = ["Honda CB77 Super Hawk", "Honda Super Cub C100"] if is_honda else [topic, "corporate headquarters"]
            queries_c = ["Honda Super Cub C100", "1960 motorcycle"] if is_honda else ["vintage newspaper office", topic]
            scenes = (
                [
                    "Full side-profile studio photograph of a gleaming 1959 red-and-cream Honda Super Cub 50cc moped motorcycle, centered in the upper-left frame on a dark studio plinth",
                    "Full side-profile wide studio photograph of a rugged black vintage cruiser motorcycle parked beside a bright red 1959 Honda 50cc scooter in the upper-left frame under dramatic crimson and warm amber spotlight",
                    "Opened wooden vintage 1959 shipping crate on a dark harbor pier revealing a pristine red 1959 Honda Super Cub 50cc scooter under a warm overhead spotlight",
                ]
                if is_honda
                else [
                    f"dramatic photorealistic corporate documentary scene representing {topic} illuminated by warm bullion gold chiaroscuro rim light",
                    f"high-tension corporate crisis scene capturing strategic rivalry around {topic} under crimson and amber dramatic spotlight",
                    f"vintage archival corporate boardroom desk and historical industrial artifacts related to {topic} in filmic noir lighting",
                ]
            )
            subtitle = "LOS ANGELES 1959 // THE ACCIDENTAL EMPIRE" if is_honda else f"{topic.upper()} // THE HIDDEN PIVOT"
            z1_a = "1959" if is_honda else "$250K"
            z1_b = "50CC" if is_honda else "VS"
            z1_c = "$250K" if is_honda else "1959"
            badge_b = "EPISODE 01 // 305CC VS 50CC" if is_honda else f"DEEP DIVE // {topic.upper()}"
            badge_c = "CLASSIFIED // 1959"
            hooks = [
                ("لعبة أنقذت المليارات!", "لعبة") if is_honda else ("صدفة غيرت السوق!", "غيرت"),
                ("الخطة انقلبت كارثة!", "كارثة!"),
                ("ممنوع دخول أمريكا!", "ممنوع"),
            ]

        nano_prompts = [
            self._build_nano_banana_pro_prompt(topic, "treatment_a", scenes[0]),
            self._build_nano_banana_pro_prompt(topic, "treatment_b", scenes[1]),
            self._build_nano_banana_pro_prompt(topic, "treatment_c", scenes[2]),
        ]

        return [
            {
                "typography_treatment": "treatment_a",
                "layout_geometry": "forensic_metric_banner",
                "visual_metaphor": "Unified Cinematic Story Scene (Rule of 2 Visual Masses)",
                "narrative_paradox": f"How a tiny accidental wedge toppled entrenched giants in {topic}.",
                "wikimedia_photo_queries": queries_a,
                "nano_banana_pro_prompt": nano_prompts[0],
                "pure_number_behind_head": False,
                "z_plane_layout": {
                    "z0": f"Full-bleed 16:9 photorealistic scene on the left 65%: {scenes[0]}.",
                    "z1_midground_text": z1_a,
                    "z2_pose": "pointing",
                    "z3_treatment": "Cinematic Story Poster + wide tracking subtitle",
                },
                "arabic_hook_2_to_3_words": hooks[0][0],
                "hook_arabic": hooks[0][0],
                "focal_word": hooks[0][1],
                "highlight_word": hooks[0][1],
                "tracking_subtitle": subtitle,
                "badge_text": z1_a,
                "archetype_id": 8,
                "midground_element": {
                    "type": "z_depth_poster",
                    "hero_text": z1_a,
                    "sublabel": subtitle,
                    "entities": [topic.upper(), "50% MARKET"],
                },
                "custom_css_directives": {
                    "photo_scale_boost": 1.04,
                    "photo_brightness": 1.05,
                    "midground_offset_x": 620,
                    "midground_offset_y": 38,
                    "hook_font_px": 188,
                    "vignette_strength": 0.85,
                    "accent_hex": "#FACC15",
                },
            },
            {
                "typography_treatment": "treatment_b",
                "layout_geometry": "split_comparison_arena",
                "visual_metaphor": "Trojan Horse & High-Stakes Clash",
                "narrative_paradox": f"The deliberate boardroom thesis crashed while an unplanned wedge exploded.",
                "wikimedia_photo_queries": queries_b,
                "nano_banana_pro_prompt": nano_prompts[1],
                "pure_number_behind_head": False,
                "z_plane_layout": {
                    "z0": f"Dramatic photographic clash scene on the left 65%: {scenes[1]}.",
                    "z1_midground_text": z1_b,
                    "z2_pose": "direct",
                    "z3_treatment": "Borderless Skewed Crimson Trapezoid Ribbon + 205px Gold Impact Line",
                },
                "arabic_hook_2_to_3_words": hooks[1][0],
                "hook_arabic": hooks[1][0],
                "focal_word": hooks[1][1],
                "highlight_word": hooks[1][1],
                "tracking_subtitle": subtitle,
                "badge_text": badge_b,
                "archetype_id": 7,
                "midground_element": {
                    "type": "skewed_ribbon_clash",
                    "hero_text": z1_b,
                    "sublabel": badge_b,
                    "entities": ["305cc PLAN", "50cc PIVOT"],
                },
                "custom_css_directives": {
                    "photo_scale_boost": 1.05,
                    "photo_brightness": 1.05,
                    "midground_offset_x": 650,
                    "midground_offset_y": 38,
                    "hook_font_px": 188,
                    "vignette_strength": 0.88,
                    "accent_hex": "#DC2626",
                },
            },
            {
                "typography_treatment": "treatment_c",
                "layout_geometry": "crisis_turnaround_banner",
                "visual_metaphor": "Torn Secret Document & Historical Inversion",
                "narrative_paradox": f"Official textbooks sanitized the real chaos of {topic}.",
                "wikimedia_photo_queries": queries_c,
                "nano_banana_pro_prompt": nano_prompts[2],
                "pure_number_behind_head": False,
                "z_plane_layout": {
                    "z0": f"Archival documentary scene on the left 65%: {scenes[2]}.",
                    "z1_midground_text": z1_c,
                    "z2_pose": "pointing",
                    "z3_treatment": "Tilted (-2.4deg) Jagged Torn Archival Parchment Slab with paper-roughness texture & red CLASSIFIED stamp",
                },
                "arabic_hook_2_to_3_words": hooks[2][0],
                "hook_arabic": hooks[2][0],
                "focal_word": hooks[2][1],
                "highlight_word": hooks[2][1],
                "tracking_subtitle": subtitle,
                "badge_text": badge_c,
                "archetype_id": 9,
                "midground_element": {
                    "type": "torn_archival_dossier",
                    "hero_text": z1_c,
                    "sublabel": badge_c,
                    "entities": ["NEAR CRASH", "GLOBAL #1"],
                },
                "custom_css_directives": {
                    "photo_scale_boost": 1.04,
                    "photo_brightness": 1.05,
                    "midground_offset_x": 630,
                    "midground_offset_y": 38,
                    "hook_font_px": 176,
                    "vignette_strength": 0.85,
                    "accent_hex": "#DC2626",
                },
            },
        ]
