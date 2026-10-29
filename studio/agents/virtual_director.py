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
from pathlib import Path
from typing import Any, Dict, Optional

logger = logging.getLogger("studio.agents.virtual_director")


class VirtualDirectorAgent:
    """Virtual Director calculating physical hardware parameters for Yahya's shoot."""

    def __init__(self):
        pass

    def calculate_lighting_schematic(self, mood: str = "analytical") -> str:
        """Calculate placement and power settings for COOPIC speedlite flash umbrellas."""
        if mood == "dramatic":
            return (
                "Key Light: COOPIC Speedlite flash with 85cm silver reflective bounce umbrella placed at 45° camera-left, "
                "elevated 2.2m pointing down at 30° toward host. Fill Light: 60cm white shoot-through umbrella at camera-right "
                "powered at 1/16th for a high-contrast 4:1 shadow ratio emphasizing boardroom tension."
            )
        # Default analytical masterclass lighting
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

    def generate_call_sheet(self, pitch_id: str, company: str, theme: str) -> Dict[str, Any]:
        """Generate comprehensive Virtual Director setup call sheet."""
        lighting = self.calculate_lighting_schematic()
        audio = self.calculate_audio_placement()
        camera = self.calculate_camera_framing()
        wardrobe = self.suggest_wardrobe(theme)

        return {
            "pitch_id": pitch_id,
            "company": company,
            "theme": theme,
            "lighting_schematic": lighting,
            "audio_engineering": audio,
            "camera_framing": camera,
            "wardrobe_suggestion": wardrobe,
            "global_pacing_notes": (
                "Authoritative, measured documentary cadence (120-130 words per minute in Egyptian Arabic). "
                "Deliberate 2-second analytical pauses before delivering quantitative metrics. "
                "Engage directly with the camera lens as an executive peer."
            ),
        }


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
