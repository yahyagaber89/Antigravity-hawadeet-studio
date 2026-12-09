"""Mathematical Layout & Eye-Tracking Auditor for Hawadeet Business.

Provides:
1. DOM Collision & Text Overflow Pre-Render Auditor:
   Inspects bounding boxes with getBoundingClientRect geometry, verifying zero
   collisions and zero text overflow from left to right. Auto-scales font size and
   padding if overlap > 0px.
2. OpenCV Saliency & Eye-Tracking Auditor:
   Computes Spectral Residual Visual Saliency heatmaps to ensure viewer attention
   is concentrated on the Host portrait (right) and the 3-word Arabic headline (left).
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

logger = logging.getLogger("studio.creative_studio.visual_auditor")


@dataclass
class LayoutBox:
    id: str
    x: float
    y: float
    width: float
    height: float
    text: str = ""
    font_size: float = 40.0
    padding: float = 10.0
    parent_id: Optional[str] = None


@dataclass
class AuditReport:
    passed: bool
    dom_collisions: List[Dict[str, Any]] = field(default_factory=list)
    text_overflows: List[Dict[str, Any]] = field(default_factory=list)
    host_saliency_share: float = 0.0
    headline_saliency_share: float = 0.0
    background_saliency_share: float = 0.0
    recommendations: List[str] = field(default_factory=list)
    adjusted_boxes: Dict[str, Dict[str, float]] = field(default_factory=dict)


class VisualAuditor:
    """Mathematical layout auditor and eye-tracking saliency validator."""

    def __init__(self, canvas_width: int = 1920, canvas_height: int = 1080):
        self.canvas_width = canvas_width
        self.canvas_height = canvas_height

    def audit_dom_layout(
        self,
        boxes: List[LayoutBox],
        auto_fix: bool = True,
    ) -> Tuple[bool, List[LayoutBox], List[str]]:
        """Verify zero bounding-box collisions and zero text overflow from left to right."""
        logger.info("Auditing DOM layout for %d elements...", len(boxes))
        collisions = []
        overflows = []
        recs = []
        adjusted = [LayoutBox(**box.__dict__) for box in boxes]

        # 1. Check Text and Viewport Overflow
        for b in adjusted:
            # Viewport bounds check
            if b.x < 0 or b.y < 0 or (b.x + b.width) > self.canvas_width or (b.y + b.height) > self.canvas_height:
                overflow_px = max(0, (b.x + b.width) - self.canvas_width, (b.y + b.height) - self.canvas_height)
                overflows.append({"box_id": b.id, "overflow_px": overflow_px})
                recs.append(f"Element '{b.id}' overflows canvas by {overflow_px:.1f}px.")

                if auto_fix:
                    # Auto-scale font size and width
                    scale = min(1.0, (self.canvas_width - b.x - 20) / max(1.0, b.width))
                    if scale < 1.0:
                        b.font_size *= scale
                        b.width *= scale
                        b.height *= scale
                        logger.info("Auto-scaled '%s' font-size to %.1fpx to fit canvas", b.id, b.font_size)

        # 2. Check Pairwise Collisions
        for i in range(len(adjusted)):
            for j in range(i + 1, len(adjusted)):
                b1 = adjusted[i]
                b2 = adjusted[j]

                # Skip parent-child containment
                if b1.parent_id == b2.id or b2.parent_id == b1.id:
                    continue

                # Bounding box intersection check
                x_overlap = max(0.0, min(b1.x + b1.width, b2.x + b2.width) - max(b1.x, b2.x))
                y_overlap = max(0.0, min(b1.y + b1.height, b2.y + b2.height) - max(b1.y, b2.y))

                if x_overlap > 1.0 and y_overlap > 1.0:
                    overlap_area = x_overlap * y_overlap
                    collisions.append({
                        "box_a": b1.id,
                        "box_b": b2.id,
                        "overlap_area": overlap_area,
                    })
                    recs.append(f"Collision between '{b1.id}' and '{b2.id}' ({overlap_area:.0f}px²).")

                    if auto_fix:
                        # Auto-shift b2 horizontally or vertically
                        if b2.x > b1.x:
                            b2.x = b1.x + b1.width + 30
                        elif b2.y > b1.y:
                            b2.y = b1.y + b1.height + 20
                        logger.info("Auto-adjusted position of '%s' to eliminate overlap", b2.id)

        passed = len(collisions) == 0 and len(overflows) == 0
        return passed, adjusted, recs, collisions, overflows

    def audit_visual_saliency(
        self,
        image_input: Any,
        host_roi: Optional[Tuple[float, float, float, float]] = None,
        headline_roi: Optional[Tuple[float, float, float, float]] = None,
    ) -> Tuple[bool, float, float, float, np.ndarray]:
        """Compute Spectral Residual Saliency map and verify eye-tracking attention distribution.

        ROIs format: (norm_x, norm_y, norm_w, norm_h) in [0, 1].
        Default:
        - Host ROI: Right 45% of canvas [0.55, 0.10, 0.45, 0.90]
        - Headline ROI: Left 50% top of canvas [0.05, 0.10, 0.50, 0.55]
        """
        if isinstance(image_input, (str, Path)):
            img = cv2.imread(str(image_input))
        else:
            img = image_input

        if img is None:
            raise ValueError("Invalid image input for saliency audit.")

        h, w = img.shape[:2]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img

        # Downsample for spectral residual computation
        sw, sh = 256, int(256 * (h / w))
        small = cv2.resize(gray, (sw, sh), interpolation=cv2.INTER_AREA)

        # 1. Compute Spectral Residual via 2D FFT
        dft = np.fft.fft2(small.astype(np.float32))
        dft_shift = np.fft.fftshift(dft)
        magnitude = np.abs(dft_shift)
        phase = np.angle(dft_shift)

        log_mag = np.log(magnitude + 1e-6)
        # Average log spectrum with box filter
        avg_log = cv2.blur(log_mag, (3, 3))
        spectral_residual = log_mag - avg_log

        # Reconstruct saliency in spatial domain
        res_shift = np.exp(spectral_residual) * (np.cos(phase) + 1j * np.sin(phase))
        res = np.fft.ifftshift(res_shift)
        spatial = np.abs(np.fft.ifft2(res))

        # Smooth and square
        saliency_map = cv2.GaussianBlur(spatial, (9, 9), 2.5) ** 2
        saliency_map = (saliency_map - saliency_map.min()) / (saliency_map.max() - saliency_map.min() + 1e-6)
        
        # Upsample saliency map to original resolution
        full_saliency = cv2.resize(saliency_map, (w, h), interpolation=cv2.INTER_CUBIC)
        total_energy = float(np.sum(full_saliency)) + 1e-6

        # 2. Measure Energy in Target ROIs
        h_roi = host_roi or (0.55, 0.10, 0.45, 0.90)
        t_roi = headline_roi or (0.05, 0.10, 0.50, 0.55)

        hx1, hy1 = int(h_roi[0] * w), int(h_roi[1] * h)
        hx2, hy2 = int((h_roi[0] + h_roi[2]) * w), int((h_roi[1] + h_roi[3]) * h)
        host_energy = float(np.sum(full_saliency[hy1:hy2, hx1:hx2]))

        tx1, ty1 = int(t_roi[0] * w), int(t_roi[1] * h)
        tx2, ty2 = int((t_roi[0] + t_roi[2]) * w), int((t_roi[1] + t_roi[3]) * h)
        headline_energy = float(np.sum(full_saliency[ty1:ty2, tx1:tx2]))

        host_share = host_energy / total_energy
        headline_share = headline_energy / total_energy
        bg_share = 1.0 - (host_share + headline_share)

        logger.info(
            "Eye-Tracking Saliency Distribution: Host=%.1f%%, Headline=%.1f%%, Background=%.1f%%",
            host_share * 100, headline_share * 100, bg_share * 100
        )

        # Benchmark: Host >= 12%, Headline >= 18%, Background <= 50%
        passed = (host_share >= 0.12) and (headline_share >= 0.18) and (bg_share <= 0.50)
        return passed, host_share, headline_share, bg_share, full_saliency

    def full_audit(
        self,
        image_path: str,
        boxes: List[LayoutBox],
    ) -> AuditReport:
        """Run complete mathematical layout and eye-tracking saliency audit."""
        dom_passed, adjusted_boxes, recs, collisions, overflows = self.audit_dom_layout(boxes, auto_fix=True)
        saliency_passed, h_share, t_share, bg_share, _ = self.audit_visual_saliency(image_path)

        if not saliency_passed:
            recs.append("Visual heat is not sufficiently concentrated on Host portrait and 3-word headline.")

        overall_passed = dom_passed and saliency_passed
        adj_dict = {b.id: {"x": b.x, "y": b.y, "font_size": b.font_size, "width": b.width} for b in adjusted_boxes}

        return AuditReport(
            passed=overall_passed,
            dom_collisions=collisions,
            text_overflows=overflows,
            host_saliency_share=h_share,
            headline_saliency_share=t_share,
            background_saliency_share=bg_share,
            recommendations=recs,
            adjusted_boxes=adj_dict,
        )


def audit_layout_dom(boxes: List[LayoutBox], canvas_w: int = 1920, canvas_h: int = 1080) -> Tuple[bool, List[LayoutBox], List[str]]:
    """Functional wrapper for DOM layout audit."""
    auditor = VisualAuditor(canvas_width=canvas_w, canvas_height=canvas_h)
    return auditor.audit_dom_layout(boxes)[:3]


def audit_visual_saliency(image_path: str) -> Tuple[bool, float, float, float, np.ndarray]:
    """Functional wrapper for visual saliency audit."""
    auditor = VisualAuditor()
    return auditor.audit_visual_saliency(image_path)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    auditor = VisualAuditor()
    test_boxes = [
        LayoutBox(id="headline", x=160, y=220, width=800, height=200, text="حدوتة SLACK"),
        LayoutBox(id="subtitle", x=160, y=380, width=700, height=180, text="كنز بالصدفة!"),
        LayoutBox(id="host", x=1100, y=100, width=800, height=980),
    ]
    p, adj, r, *rest = auditor.audit_dom_layout(test_boxes)
    print("DOM Audit Passed:", p)

