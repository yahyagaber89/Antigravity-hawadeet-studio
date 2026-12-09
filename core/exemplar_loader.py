"""Gold-Standard Few-Shot Competitor Vault Loader for Hawadeet Business.

Loads `knowledge_base/gold_standards/viral_benchmarks.json` and formats concrete
GOOD vs BANNED title, visual composition, and narrative causality exemplars
for injection into CMOAgent, ArtDirectorBrain, CSOAgent, and ScriptwriterAgent.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger("studio.core.exemplar_loader")

DEFAULT_BENCHMARKS_PATH = (
    Path(__file__).resolve().parent.parent
    / "knowledge_base"
    / "gold_standards"
    / "viral_benchmarks.json"
)

_DEFAULT_FALLBACK_VAULT: Dict[str, Any] = {
    "competitor_benchmarks": [],
    "good_viral_arabic_title_patterns": [
        "من شقة بـ 80 دولار وأكل سردين على الأرض.. كيف ابتلعت 'لعبة أطفال' 50% من سوق أمريكا؟ | حواديت بيزنس",
        "خطة هوندا المثالية كانت هتعلن إفلاسها في أمريكا.. إزاي غلطة غير مقصودة أنقذت الشركة؟ | حدوتة Honda",
    ],
    "banned_textbook_cliches": [
        "سقوط الخطة المثالية",
        "تشريح إداري ومالي لشركة",
        "المفهوم الأكاديمي وراء نجاح",
    ],
    "clean_benchmark_visual_rules": [
        "RULE 1: NEVER put both a cutout object AND a giant floating number ('1959' / '50CC' / '$250K') colliding in the sky at the same time (Rule of 2 Visual Masses).",
        "RULE 2: NEVER draw a fake yellow CSS sticker outline around Dr. Yahya's black t-shirt.",
        "RULE 3: Use authentic benchmark typography lockups: (a) El-Ghandour/Al-Daheeh frameless hook + bottom tracked subtitle, (b) El-Sharq borderless skewed crimson parallelogram, or (c) Fath El-Hadara torn vintage newspaper slab.",
    ],
    "narrative_hook_benchmarks": [
        "Open with a shocking financial/human paradox within the first 25 seconds.",
        "Chain beats strictly with 'وبالتالي' (therefore) and 'لكن' (but) — never chronological stacking.",
    ],
}


def load_viral_benchmarks(vault_path: Optional[Path] = None) -> Dict[str, Any]:
    """Load and validate the JSON competitor benchmark vault."""
    path = Path(vault_path) if vault_path else DEFAULT_BENCHMARKS_PATH
    try:
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
    except Exception as exc:
        logger.warning("Failed to load viral benchmarks vault at %s: %s", path, exc)
    return dict(_DEFAULT_FALLBACK_VAULT)


class ExemplarLoader:
    """Provides formatted Few-Shot competitor examples for titles, visuals, and storytelling."""

    def __init__(self, vault_path: Optional[Path] = None):
        self.vault_path = Path(vault_path) if vault_path else DEFAULT_BENCHMARKS_PATH
        self.data = load_viral_benchmarks(self.vault_path)

    def get_title_few_shot_block(self, limit: int = 10) -> str:
        """Return concrete GOOD viral Arabic title patterns vs BANNED textbook clichés."""
        good: List[str] = list(self.data.get("good_viral_arabic_title_patterns") or [])[:limit]
        banned: List[str] = list(self.data.get("banned_textbook_cliches") or [])[:limit]
        lines = [
            "=== COMPETITOR GOLD-STANDARD TITLE BENCHMARKS (Al-Daheeh, Al-Mokhbir, El-Ghandour, Atheer, El-Sharq, Fath El-Hadara) ===",
            "GOOD VIRAL PATTERNS (Paradox + Specific Numbers + Human Stakes):",
        ]
        lines.extend(f"  + GOOD: {item}" for item in good)
        lines.append("BANNED TEXTBOOK CLICHÉS (NEVER generate anything resembling these):")
        lines.extend(f"  - BANNED: {item}" for item in banned)
        return "\n".join(lines)

    def get_visual_rules_block(self) -> str:
        """Return the 3 Clean Benchmark Visual Rules plus competitor visual references."""
        rules: List[str] = list(self.data.get("clean_benchmark_visual_rules") or [])
        comps: List[Dict[str, Any]] = list(self.data.get("competitor_benchmarks") or [])
        lines = ["=== CLEAN BENCHMARK VISUAL RULES ==="]
        lines.extend(f"- {r}" for r in rules)
        if comps:
            lines.append("COMPETITOR VISUAL BENCHMARKS:")
            for c in comps:
                lines.append(f"  * {c.get('name', 'Benchmark')}: {c.get('visual_signature', '')}")
        return "\n".join(lines)

    def get_narrative_few_shot_block(self) -> str:
        """Return storytelling & strategy exemplars calibrated to the 7 benchmark channels."""
        hooks: List[str] = list(self.data.get("narrative_hook_benchmarks") or [])
        good: List[str] = list(self.data.get("good_viral_arabic_title_patterns") or [])[:5]
        banned: List[str] = list(self.data.get("banned_textbook_cliches") or [])[:5]
        lines = ["=== NARRATIVE & STRATEGY BENCHMARKS (7 Elite Documentary Channels) ==="]
        lines.extend(f"- {h}" for h in hooks)
        lines.append("BENCHMARK HOOK FRAMING EXAMPLES:")
        lines.extend(f"  + {g}" for g in good)
        lines.append("BANNED ACADEMIC PHRASING TO AVOID:")
        lines.extend(f"  - {b}" for b in banned)
        return "\n".join(lines)


def get_exemplar_loader() -> ExemplarLoader:
    """Factory helper returning a loaded ExemplarLoader instance."""
    return ExemplarLoader()
