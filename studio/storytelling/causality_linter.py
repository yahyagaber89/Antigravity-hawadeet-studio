"""Algorithmic Causality Linter ("Therefore / But" Storytelling Rule).

Inspired by Trey Parker & Matt Stone's storytelling principle:
- Eliminates linear chronological dumping ("and then" / "وبعدين" / "ثم").
- Enforces narrative momentum via "THEREFORE" (Consequence) and "BUT" (Conflict/Twist).
- Scores script tension and provides high-stakes replacement recommendations.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class CausalityReport:
    """Diagnostic report assessing causal momentum, dramatic escalation, and engagement rhythm."""
    total_blocks_analyzed: int
    causality_score: float  # 0.0 to 1.0 (Target >= 0.80)
    causal_count: int       # "Therefore" connectors
    conflict_count: int     # "But" connectors
    weak_count: int         # "And Then" connectors
    flagged_issues: List[Dict[str, Any]] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    narrative_momentum_score: float = 0.85
    monotonous_exposition_blocks: List[Dict[str, Any]] = field(default_factory=list)
    advisory_flow_notes: List[str] = field(default_factory=list)

    @property
    def is_passed(self) -> bool:
        return self.causality_score >= 0.75 and self.weak_count <= 2


class CausalityLinter:
    """Validates that transitions between narrative beats follow cause-and-effect logic."""

    WEAK_PATTERNS = [
        (r"\b(و\s*بعدين)\b", "وبعدين (And Then)"),
        (r"\b(و\s*بعد\s*كدة)\b", "وبعد كدة (And Then)"),
        (r"\b(و\s*بعد\s*ذلك)\b", "وبعد ذلك (And Then)"),
        (r"\b(ثم\s*بعد\s*ذلك)\b", "ثم بعد ذلك (And Then)"),
        (r"\b(و\s*أيضاً)\b", "وأيضاً (Passive Addition)"),
        (r"\b(بالإضافة\s*إلى\s*ذلك)\b", "بالإضافة إلى ذلك (Passive List)"),
    ]

    CAUSAL_PATTERNS = [
        r"\b(وبالتالي)\b",
        r"\b(لذلك)\b",
        r"\b(نتيجة\s*لذلك)\b",
        r"\b(فكانت\s*النتيجة)\b",
        r"\b(وهنا\s*اضطر)\b",
        r"\b(مما\s*أدى\s*إلى)\b",
        r"\b(وده\s*اللي\s*خلى)\b",
        r"\b(بسبب\s*القرار\s*ده)\b",
        r"\b(النتيجة\s*كانت)\b",
    ]

    CONFLICT_PATTERNS = [
        r"\b(لكن)\b",
        r"\b(غير\s*أن)\b",
        r"\b(إلا\s*أن)\b",
        r"\b(المفاجأة\s*كانت)\b",
        r"\b(الصدمة\s*إن)\b",
        r"\b(في\s*المقابل)\b",
        r"\b(على\s*العكس\s*تماماً)\b",
        r"\b(لكن\s*الكارثة)\b",
        r"\b(لكن\s*الحقيقة)\b",
        r"\b(بس\s*المشكلة)\b",
        r"\b(بس\s*الحقيقة)\b",
        r"\b(على\s*العكس)\b",
    ]

    def _detect_monotonous_walls(self, segments: List[Tuple[Any, str]]) -> List[Dict[str, Any]]:
        """Flag monotonous walls of exposition (> 110 words) lacking visual interrupts or rhetorical turns."""
        walls: List[Dict[str, Any]] = []
        for seg_id, seg_text in segments:
            words = seg_text.split()
            if len(words) > 110:
                has_turn = "?" in seg_text or "؟" in seg_text or any(
                    re.search(p, seg_text) for p in self.CONFLICT_PATTERNS
                )
                if not has_turn:
                    walls.append({
                        "segment_id": seg_id,
                        "word_count": len(words),
                        "note": f"Exposition wall ({len(words)} words > 110) without dramatic contrast or visual interrupt.",
                    })
        return walls

    def lint_text(self, text: str) -> CausalityReport:
        """Analyze narrative momentum, causal escalation, and engagement rhythm without forcing keyword stuffing."""
        weak_found = []
        for pattern, label in self.WEAK_PATTERNS:
            matches = list(re.finditer(pattern, text))
            for m in matches:
                weak_found.append({
                    "phrase": m.group(0),
                    "label": label,
                    "position": m.start(),
                    "suggested_alternatives": ["وبالتالي", "لكن الصدمة كانت", "وده اللي دفعهم لـ"],
                })

        causal_count = sum(len(re.findall(p, text)) for p in self.CAUSAL_PATTERNS)
        conflict_count = sum(len(re.findall(p, text)) for p in self.CONFLICT_PATTERNS)
        weak_count = len(weak_found)

        total_connectors = causal_count + conflict_count + weak_count
        if total_connectors == 0:
            score = 0.80  # Advisory neutral when writer uses implicit artistic pacing/pauses
        else:
            # Penalize weak connectors twice as heavily
            score = max(0.0, (causal_count + conflict_count) / (causal_count + conflict_count + weak_count * 2.0))

        paragraphs = [(idx + 1, p.strip()) for idx, p in enumerate(re.split(r"\n\s*\n", text or "")) if p.strip()]
        walls = self._detect_monotonous_walls(paragraphs or [(1, text or "")])

        advisory_notes: List[str] = []
        recommendations = []
        if weak_count > 0:
            msg = f"تم رصد {weak_count} روابط سردية ضعيفة تعتمد على 'وبعدين'؛ استبدلها بـ 'وبالتالي' للنتائج أو 'لكن' للصدمات الدرامية."
            recommendations.append(msg)
            advisory_notes.append(msg)
        if conflict_count < causal_count // 3:
            msg = "الحبكة تفتقر للتعقيد والتوتر؛ أضف عقبات ومفاجآت غير متوقعة (But / لكن) تعطل مسار البطل."
            recommendations.append(msg)
            advisory_notes.append(msg)
        if walls:
            advisory_notes.append(
                f"تم رصد {len(walls)} فقرة سردية طويلة (>110 كلمة) بدون فاصل بصري أو تحول درامي؛ يُنصح بكسرها بـ pattern interrupt."
            )

        momentum = max(0.0, min(1.0, round(score - (0.08 * len(walls)), 3)))

        return CausalityReport(
            total_blocks_analyzed=1,
            causality_score=round(score, 3),
            causal_count=causal_count,
            conflict_count=conflict_count,
            weak_count=weak_count,
            flagged_issues=weak_found,
            recommendations=recommendations,
            narrative_momentum_score=momentum,
            monotonous_exposition_blocks=walls,
            advisory_flow_notes=advisory_notes,
        )

    def lint_blocks(self, blocks: List[Dict[str, Any]]) -> CausalityReport:
        """Lint a list of production script blocks for causal flow and pacing rhythm."""
        combined_text = " ".join(b.get("teleprompter_text_arabic", "") or b.get("text", "") for b in blocks)
        report = self.lint_text(combined_text)
        block_segments = [
            (b.get("block_id", idx + 1), b.get("teleprompter_text_arabic", "") or b.get("text", ""))
            for idx, b in enumerate(blocks)
        ]
        walls = self._detect_monotonous_walls(block_segments)
        report.monotonous_exposition_blocks = walls
        if walls:
            report.advisory_flow_notes.append(
                f"{len(walls)} script block(s) exceed 110 words without a visual interrupt or dramatic turn."
            )
            report.narrative_momentum_score = max(0.0, min(1.0, round(report.causality_score - 0.08 * len(walls), 3)))
        report.total_blocks_analyzed = len(blocks)
        return report

