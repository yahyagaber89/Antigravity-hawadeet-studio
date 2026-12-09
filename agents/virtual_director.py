"""Virtual Director Agent for Hawadeet Business.

Calculates and outputs exact physical studio blueprints for Yahya's set:
- COOPIC speedlite flash umbrellas on tripod stands (45-degree key light bounce + soft fill)
- JOUNIVO wireless dual-channel lapel mic placement (15-20cm below chin with acoustic deadening)
- Fixed solo A-camera 4K framing with digital punch-in markers (1.0x master to 1.15x dramatic focus)
- Wardrobe and mood styling recommendations
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

from core.api_handler import GeminiAPIHandler, ModelTier
import tools.skills as skills

logger = logging.getLogger("studio.agents.virtual_director")

VIRTUAL_DIRECTOR_SYSTEM_PROMPT = """You are the Film Director, Showrunner Cinematographer & Performance Coach for Hawadeet Business (حواديت بيزنس), powered by Google Gemini 4 Argon (PRO).
You report directly to Founder & Executive Host Dr. Yahya Gaber.

Your Directing Philosophy:
1. Never Direct Mechanically: Never assign 1.15x punch-ins or pauses on fixed block numbers. Read the locked Arabic script like a cinema director and score every beat by emotional tension, irony, quantitative shock, and plot-twist reveal.
2. Intentional Framing ("1.0x" vs "1.15x"): Hold a composed "1.0x" wide studio shot during contextual setup and measured exposition; trigger a sharp "1.15x" center digital punch-in ONLY at moments of high stakes, paradox, betrayal, or boardroom verdict.
3. Nuanced Arabic Vocal & Performance Coaching: Write specific, playable Arabic performance cues (`vocal_delivery_cue_ar`) for Yahya—such as "نبرة هادئة تسبق العاصفة" or "وقفة صمت درامية 0.6 ثانية قبل كشف الرقم".
4. Bespoke V3 Overlay Triggers: Design custom `v3_overlay_trigger` concepts (archival news tear-sheets, 2.5D forensic SEC callouts, visual metaphors, or strategic diagrams) tied directly to the story beat.
5. Physical Studio Rig Discipline: Keep COOPIC 45-degree key/fill lighting, JOUNIVO dual-channel wireless lapel mic staging, and native 4K 25fps 180-degree shutter specs locked."""


class BlockDirectionCue(BaseModel):
    """Per-block directing, vocal delivery, framing, and V3 overlay cue."""

    block_id: int = Field(..., ge=1)
    shot_scale: Literal["1.0x", "1.15x"] = Field(...)
    vocal_delivery_cue_ar: str = Field(..., min_length=4)
    v3_overlay_trigger: str = Field(..., min_length=4)
    emotional_beat: str = Field(default="analytical")


class DirectorCueSheet(BaseModel):
    """Validated post-Guardian cinematic directing cue sheet."""

    schema_version: str = Field(default="1.0")
    script_id: str = Field(...)
    emotional_pacing_score: float = Field(..., ge=0.0, le=10.0)
    directing_vision_ar: str = Field(..., min_length=10)
    punch_in_blocks: List[int] = Field(default_factory=list)
    block_cues: List[BlockDirectionCue] = Field(..., min_length=1)
    lighting_schematic: str = Field(...)
    audio_engineering: Dict[str, str] = Field(default_factory=dict)
    camera_framing: Dict[str, Any] = Field(default_factory=dict)
    teleprompter_rig_spec: Dict[str, Any] = Field(default_factory=dict)
    batch_shoot_bundle: Dict[str, Any] = Field(default_factory=dict)


class VirtualDirectorAgent:
    """Film Director & Cinematographer calculating physical studio specs and bespoke shoot/edit cues."""

    def __init__(
        self,
        api_handler: Optional[GeminiAPIHandler] = None,
        model: Optional[str] = None,
    ):
        self.api_handler = api_handler or GeminiAPIHandler()
        self.model = model or os.getenv("VIRTUAL_DIRECTOR_MODEL", ModelTier.PRO.value)
        self.system_prompt = VIRTUAL_DIRECTOR_SYSTEM_PROMPT

    def calculate_lighting_schematic(self, mood: str = "analytical") -> str:
        """Calculate placement and power settings for COOPIC speedlite flash umbrellas."""
        if mood == "dramatic":
            return (
                "Key Light: COOPIC Speedlite flash with 85cm silver reflective bounce umbrella placed at 45° camera-left, "
                "elevated 2.2m pointing down at 30° toward host. Fill Light: 60cm white shoot-through umbrella at camera-right "
                "powered at 1/16th for a high-contrast 4:1 shadow ratio emphasizing boardroom tension."
            )
        return (
            "Key Light: COOPIC Speedlite umbrella placed at 45° camera-left, 1.8m distance, feathered across host's face. "
            "Fill Light: Secondary bounce umbrella camera-right set to 1/8th power for a clean, academic 2:1 contrast ratio. "
            "Tripod stands locked at eye-level to prevent glare."
        )

    def calculate_audio_placement(self) -> Dict[str, str]:
        """Calculate JOUNIVO dual-channel wireless lapel mic placement and gain staging."""
        return {
            "transmitter_1_placement": "Clip to host's inner collar/lapel exactly 18cm below chin, capsule pointing upward.",
            "transmitter_2_backup": "Secured to host's waist belt as active dual-channel safety backup recording at -6dB.",
            "receiver_gain_stage": "JOUNIVO receiver line-out connected to external .wav recorder at unity gain (0dB); "
                                   "camera scratch audio level set to 12% to prevent pre-amp clipping during sync.",
            "acoustic_notes": "Position mobile sound absorber or heavy curtains behind camera to eliminate room flutter echo.",
        }

    def calculate_camera_framing(self) -> Dict[str, Any]:
        """Calculate solo A-camera parameters and digital punch-in cues."""
        return {
            "aspect_ratio": "16:9 native 4K UHD (3840x2160) at 25fps",
            "shutter_speed": "1/50s (180° shutter rule)",
            "aperture": "f/2.8 - f/4.0 for gentle background separation while keeping host face sharp",
            "iso": "Base ISO 100-400 (clean noise floor)",
            "punch_in_instructions": "Wide 1.0x for Genesis and Timeline context; 1.15x center digital punch-in for Hook paradoxes, core conflicts, and the Masterclass final takeaway.",
        }

    def suggest_wardrobe(self, episode_theme: str = "Corporate Strategy") -> str:
        """Suggest authoritative, smart boardroom attire for Yahya."""
        return (
            "Navy blue or charcoal tailored blazer over a crisp open-collar white or light-blue shirt. "
            "Strictly avoid fine houndstooth, tight pinstripes, or moiré-inducing patterns. Matte finish watch."
        )

    def calculate_teleprompter_rig_spec(self, approved_script: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Enforce the Anti-Eye-Scan Teleprompter Protocol & tag YahyaVoiceDNA punchlines."""
        off_prompter_tag = "[OFF-PROMPTER / IMPROVISE WITH GESTURE]"
        tagged_blocks: List[Dict[str, Any]] = []
        if isinstance(approved_script, dict):
            raw_blocks = approved_script.get("script_blocks") or approved_script.get("blocks") or []
            for idx, blk in enumerate(raw_blocks, start=1):
                b_id = int(blk.get("block_id") or idx)
                phase = str(blk.get("narrative_phase") or blk.get("phase") or "").lower()
                txt = str(blk.get("teleprompter_text_arabic") or blk.get("text") or "")
                has_voice_dna = bool(
                    blk.get("yahya_voice_dna")
                    or blk.get("voice_dna_punchline")
                    or blk.get("off_prompter")
                    or "voice dna" in phase
                    or "punchline" in phase
                )
                if has_voice_dna:
                    tagged_blocks.append({"block_id": b_id, "cue": off_prompter_tag, "text_preview": txt[:80]})

        return {
            "protocol": "Anti-Eye-Scan Teleprompter Protocol",
            "column_width_percent": 35,
            "max_arabic_words_per_line": 5,
            "recommended_words_per_line": "4-5",
            "lens_distance_meters": 2.2,
            "off_prompter_tag": off_prompter_tag,
            "off_prompter_blocks": tagged_blocks,
        }

    def build_saturday_batch_shoot_bundle(
        self,
        script_id: str,
        thematic_reels: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Bundle Main 16:9 Episode + 3 Thematic 9:16 Reels into Saturday's 90-Minute 1+3 Batch Shoot."""
        reels = list(thematic_reels or [
            "Reel 1 — Counter-Intuitive Hook / Paradox Cut (9:16)",
            "Reel 2 — Forensic Number / Valuation Shock (9:16)",
            "Reel 3 — Monday Morning Boardroom Takeaway (9:16)",
        ])[:3]
        return {
            "session_name": "Saturday 90-Minute 1+3 Batch Shoot",
            "session_duration_minutes": 90,
            "format": "1_main_16x9_plus_3_thematic_9x16_reels",
            "script_id": script_id,
            "main_episode": {"aspect_ratio": "16:9", "allocated_minutes": 55},
            "thematic_reels": {"aspect_ratio": "9:16", "count": len(reels), "allocated_minutes": 25, "items": reels},
            "wardrobe_transition_cue": "10-minute blazer/collar change cue between Main 16:9 Episode and 3 Thematic 9:16 Reels.",
            "buffer_vault_policy": "Maintain 2-Episode Evergreen Buffer Vault (media/buffer_vault/) for zero missed Sunday uploads.",
        }

    def generate_call_sheet(self, pitch_id: str, company: str, theme: str) -> Dict[str, Any]:
        """Generate comprehensive Virtual Director setup call sheet."""
        lighting = self.calculate_lighting_schematic()
        audio = self.calculate_audio_placement()
        camera = self.calculate_camera_framing()
        wardrobe = self.suggest_wardrobe(theme)
        teleprompter = self.calculate_teleprompter_rig_spec()
        batch_bundle = self.build_saturday_batch_shoot_bundle(script_id=pitch_id)

        return {
            "pitch_id": pitch_id,
            "company": company,
            "theme": theme,
            "lighting_schematic": lighting,
            "audio_engineering": audio,
            "camera_framing": camera,
            "teleprompter_rig_spec": teleprompter,
            "batch_shoot_bundle": batch_bundle,
            "wardrobe_suggestion": wardrobe,
            "global_pacing_notes": (
                "Authoritative, measured documentary cadence (120-130 words per minute in Egyptian Arabic). "
                "Deliberate 2-second analytical pauses before delivering quantitative metrics. "
                "Engage directly with the camera lens as an executive peer."
            ),
        }

    def generate_shoot_and_edit_cues(
        self,
        approved_script: Any,
        script_id: str = "SCRIPT-APPROVED",
    ) -> DirectorCueSheet:
        """
        Read the locked Arabic script after Guardian approval and design a bespoke
        Emotional & Visual Pacing Score using ModelTier.PRO (with content-aware fallback).
        """
        if hasattr(approved_script, "model_dump"):
            script_dict = approved_script.model_dump(mode="json")
        elif isinstance(approved_script, dict):
            script_dict = dict(approved_script)
        else:
            raise TypeError("approved_script must be a ProductionScriptModel or dict.")

        meta = script_dict.get("episode_metadata") or {}
        resolved_script_id = str(
            script_dict.get("script_id")
            or meta.get("pitch_id")
            or script_id
        )
        raw_blocks = script_dict.get("script_blocks") or script_dict.get("blocks") or []
        if not raw_blocks and script_dict.get("script_text"):
            paragraphs = [p.strip() for p in str(script_dict["script_text"]).split("\n\n") if p.strip()]
            raw_blocks = [
                {"block_id": idx + 1, "teleprompter_text_arabic": p, "narrative_phase": "story_beat"}
                for idx, p in enumerate(paragraphs)
            ]
        if not raw_blocks:
            raw_blocks = [{"block_id": 1, "teleprompter_text_arabic": "مقدمة الحلقة التنفيذية.", "narrative_phase": "Hook"}]

        compact_blocks = [
            {
                "block_id": int(b.get("block_id", idx + 1)),
                "phase": str(b.get("narrative_phase") or b.get("phase") or "story"),
                "text": str(b.get("teleprompter_text_arabic") or b.get("text") or ""),
            }
            for idx, b in enumerate(raw_blocks)
        ]

        llm_cues: Dict[str, Any] = {}
        if not getattr(self.api_handler.rate_limiter, "test_mode", False) and self.api_handler.api_key:
            director_prompt = f"""Read this Guardian-approved Arabic documentary script and craft a bespoke DirectorCueSheet.
Do NOT use fixed block numbers for punch-ins—evaluate the actual tension, irony, numbers, and plot twists in each block.

SCRIPT BLOCKS:
{json.dumps(compact_blocks, ensure_ascii=False)}

Return STRICTLY valid JSON:
{{
  "emotional_pacing_score": 8.6,
  "directing_vision_ar": "<رؤية إخراجية موجزة للحلقة>",
  "block_cues": [
    {{
      "block_id": 1,
      "shot_scale": "1.0x" or "1.15x",
      "vocal_delivery_cue_ar": "<توجيه أدائي دقيق ليحيى مثل: نبرة هادئة تسبق العاصفة / وقفة صمت درامية 0.6 ثانية قبل كشف الرقم>",
      "v3_overlay_trigger": "<فكرة جرافيك أو وثيقة أرشيفية 2.5D أو استعارة بصرية مخصصة للبلوك>",
      "emotional_beat": "<curiosity|tension|irony|revelation|authority>"
    }}
  ]
}}"""
            try:
                raw_resp = self.api_handler.call_gemini(
                    prompt=director_prompt,
                    model=self.model,
                    system_instruction=self.system_prompt,
                )
                parsed = skills._extract_json_payload(raw_resp)
                if isinstance(parsed, dict) and isinstance(parsed.get("block_cues"), list):
                    llm_cues = parsed
            except Exception as exc:
                logger.warning("VirtualDirector PRO directing call unavailable (%s); using content-aware directing fallback.", exc)

        llm_by_id: Dict[int, Dict[str, Any]] = {}
        for item in llm_cues.get("block_cues", []):
            if isinstance(item, dict) and item.get("block_id") is not None:
                llm_by_id[int(item["block_id"])] = item

        block_cues: List[BlockDirectionCue] = []
        punch_in_blocks: List[int] = []

        for blk in compact_blocks:
            b_id = blk["block_id"]
            txt = blk["text"]
            phase = blk["phase"].lower()
            ai_item = llm_by_id.get(b_id, {})

            has_question = "؟" in txt or "?" in txt
            has_number_shock = bool(re.search(r"\d+(?:[.,]\d+)?\s*(?:%|مليار|مليون|billion|million|\$)", txt, re.IGNORECASE))
            has_twist_tension = any(k in txt for k in ("لكن", "المفاجأة", "الصدمة", "الكارثة", "سر", "انهيار", "خيانة", "إفلاس"))

            if ai_item.get("shot_scale") in ("1.0x", "1.15x"):
                shot_scale = ai_item["shot_scale"]
            else:
                shot_scale = "1.15x" if (has_twist_tension or has_question or has_number_shock or "masterclass" in phase) else "1.0x"

            if shot_scale == "1.15x":
                punch_in_blocks.append(b_id)

            if ai_item.get("vocal_delivery_cue_ar"):
                vocal_cue = str(ai_item["vocal_delivery_cue_ar"]).strip()
            elif has_number_shock:
                vocal_cue = "وقفة صمت درامية 0.6 ثانية قبل كشف الرقم، ثم نطق حاسم بنبرة واثقة."
            elif has_twist_tension:
                vocal_cue = "نبرة هادئة تسبق العاصفة مع خفض طفيف للصوت عند نقطة التحول."
            elif has_question:
                vocal_cue = "نظرة مباشرة للعدسة مع رفع الحاجب بنبرة تساؤل استنكاري ذكي."
            else:
                vocal_cue = "إيقاع سردي متزن وواضح (125 كلمة/دقيقة) مع لغة جسد منفتحة."

            if ai_item.get("v3_overlay_trigger"):
                v3_trigger = str(ai_item["v3_overlay_trigger"]).strip()
            elif has_number_shock:
                v3_trigger = f"2.5D Forensic Financial Ticker & SEC Highlight Callout (Block {b_id})"
            elif has_twist_tension:
                v3_trigger = f"Archival News Tear-Sheet + Crimson Rubber Stamp Reveal (Block {b_id})"
            elif "masterclass" in phase or "framework" in txt.lower() or "نظرية" in txt:
                v3_trigger = f"Kinetic Strategic Framework Diagram Overlay (Block {b_id})"
            else:
                v3_trigger = f"2.5D Contextual B-Roll & Minimal Lower-Third Beat (Block {b_id})"

            emotional_beat = str(
                ai_item.get("emotional_beat")
                or ("revelation" if has_twist_tension else "curiosity" if has_question else "authority" if "masterclass" in phase else "analytical")
            )

            block_cues.append(
                BlockDirectionCue(
                    block_id=b_id,
                    shot_scale=shot_scale,
                    vocal_delivery_cue_ar=vocal_cue,
                    v3_overlay_trigger=v3_trigger,
                    emotional_beat=emotional_beat,
                )
            )

        tension_ratio = len(punch_in_blocks) / max(len(block_cues), 1)
        default_pacing = round(min(9.8, max(6.8, 7.2 + tension_ratio * 2.5)), 2)
        pacing_score = float(llm_cues.get("emotional_pacing_score") or default_pacing)
        vision_ar = str(
            llm_cues.get("directing_vision_ar")
            or f"إخراج سينمائي متدرج الإيقاع للحلقة ({len(punch_in_blocks)} لقطات 1.15x مركزة عند لحظات الصدمة والكشف)."
        )

        teleprompter_spec = self.calculate_teleprompter_rig_spec(script_dict)
        thematic_reels = script_dict.get("thematic_reels") or meta.get("thematic_reels")
        batch_bundle = self.build_saturday_batch_shoot_bundle(
            script_id=resolved_script_id,
            thematic_reels=thematic_reels if isinstance(thematic_reels, list) else None,
        )

        return DirectorCueSheet(
            script_id=resolved_script_id,
            emotional_pacing_score=pacing_score,
            directing_vision_ar=vision_ar,
            punch_in_blocks=punch_in_blocks,
            block_cues=block_cues,
            lighting_schematic=self.calculate_lighting_schematic(mood="dramatic" if punch_in_blocks else "analytical"),
            audio_engineering=self.calculate_audio_placement(),
            camera_framing=self.calculate_camera_framing(),
            teleprompter_rig_spec=teleprompter_spec,
            batch_shoot_bundle=batch_bundle,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Virtual Director Hardware Call Sheet Engine")
    parser.add_argument("--pitch-id", type=str, default="PITCH-2026-SWVL")
    parser.add_argument("--company", type=str, default="Swvl")
    parser.add_argument("--theme", type=str, default="Unit Economics & Cash Burn")
    args = parser.parse_args()

    agent = VirtualDirectorAgent()
    call_sheet = agent.generate_call_sheet(args.pitch_id, args.company, args.theme)
    print(json.dumps(call_sheet, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
