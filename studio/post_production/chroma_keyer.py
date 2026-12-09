"""High-Fidelity Chroma Keyer and Multi-Band Despill Engine.

Faithfully implements the Season 0 Argon proven green screen extraction pipeline:
- Dynamic surplus green spill suppression (`despill_natural`) routing +30% to red and +10% to blue.
- Skin-tone rescue mask (`skin_rescue`) preventing arm/hand dropout during wide animated gestures.
- Connected component filtering (>= 800 px) eliminating floating studio noise without cutting fingers.
- Morphological elliptical band dilation and erosion combining Chroma key with silhouette matting.
- Tight contrast clamping and sub-pixel Gaussian boundary feathering.
- Garbage matte clamping to eliminate edge stands and studio rigging.
"""

from __future__ import annotations

from typing import Optional, Tuple, Any
import cv2
import numpy as np

K3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
K5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
K7 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))


def despill_natural(frame: np.ndarray) -> np.ndarray:
    """Exact Season 0 Argon despill algorithm: restores warm skin tones and eliminates green fringing.
    
    Formula:
        g_ceiling = where(r > b + 12, 0.44 * r + 0.56 * b, max(r, b))
        spill = max(0, g - g_ceiling)
        g_clean = g - spill
        r_clean = r + spill * 0.30
        b_clean = b + spill * 0.10
    """
    if frame is None or frame.size == 0:
        return frame

    b = frame[:, :, 0].astype(np.float32)
    g = frame[:, :, 1].astype(np.float32)
    r = frame[:, :, 2].astype(np.float32)

    g_ceiling = np.where(r > b + 12.0, 0.44 * r + 0.56 * b, np.maximum(r, b))
    spill = np.maximum(0.0, g - g_ceiling)

    g_clean = g - spill
    r_clean = np.clip(r + spill * 0.30, 0.0, 255.0)
    b_clean = np.clip(b + spill * 0.10, 0.0, 255.0)

    return cv2.merge([b_clean, g_clean, r_clean]).astype(np.uint8)


def extract_alpha_matte(
    frame: np.ndarray,
    garbage_bounds: Optional[Tuple[float, float]] = (0.03, 0.97),
    enable_skin_rescue: bool = True,
) -> np.ndarray:
    """Extract smooth, clean float32 [0.0, 1.0] alpha matte with skin-tone rescue.
    
    Args:
        frame: BGR input image (np.uint8).
        garbage_bounds: Normalized horizontal range (min_x_ratio, max_x_ratio) containing the subject.
        enable_skin_rescue: If True, uses Argon's skin-tone rescue to prevent arm/hand dropouts.
    """
    if frame is None or frame.size == 0:
        return np.empty((0, 0), dtype=np.float32)

    h, w = frame.shape[:2]
    b = frame[:, :, 0].astype(np.float32)
    g = frame[:, :, 1].astype(np.float32)
    r = frame[:, :, 2].astype(np.float32)

    g_excess = g - np.maximum(r, b)
    a_chroma = np.clip(1.0 - (g_excess - 6.0) / 24.0, 0.0, 1.0)

    # Garbage boundary clamp to remove studio rigging outside presenter area
    min_x = int(w * garbage_bounds[0]) if garbage_bounds else 0
    max_x = int(w * garbage_bounds[1]) if garbage_bounds else w
    
    mask_guided = np.zeros((h, w), dtype=np.float32)
    mask_guided[:, min_x:max_x] = a_chroma[:, min_x:max_x]

    # Argon Skin-Tone Rescue: prevents outstretched hands/arms from clipping against dark clothes or edges
    if enable_skin_rescue:
        skin_rescue = ((r > g + 10.0) & (g > b - 10.0) & (r > 65.0) & (a_chroma > 0.85)).astype(np.float32)
        skin_rescue[:, :min_x] = 0.0
        skin_rescue[:, max_x:] = 0.0
        mask_guided = np.maximum(mask_guided, skin_rescue)

    # Connected component analysis to remove isolated background noise (< 800 px)
    fg_bin = (mask_guided > 0.15).astype(np.uint8)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(fg_bin, connectivity=8)
    if num_labels > 1:
        keep = np.zeros(num_labels, dtype=np.float32)
        for lbl in range(1, num_labels):
            if stats[lbl, cv2.CC_STAT_AREA] >= 800:
                keep[lbl] = 1.0
        mask_guided = mask_guided * keep[labels]

    # Morphological boundary band refinement
    u2_dil = cv2.dilate(mask_guided, K7, iterations=1)
    u2_ero = cv2.erode(mask_guided, K7, iterations=1)
    in_band = (u2_dil > 0.05) & (u2_ero < 0.95)

    a_fused = np.minimum(np.where(in_band, a_chroma * np.clip(mask_guided * 1.35, 0.0, 1.0), mask_guided), a_chroma)
    a_tight = np.clip((a_fused - 0.48) * 2.4 + 0.50, 0.0, 1.0)
    alpha = cv2.GaussianBlur(a_tight, (0, 0), 0.6)
    return alpha


def extract_crisp_1080p_alpha_advanced(
    frame: np.ndarray,
    rembg_session: Optional[Any] = None,
    roi_x0: int = 60,
    roi_x1: int = 1860,
) -> np.ndarray:
    """Argon master alpha extraction combining U2Net ONNX inference and Skin Rescue."""
    h, w = frame.shape[:2]
    b = frame[:, :, 0].astype(np.float32)
    g = frame[:, :, 1].astype(np.float32)
    r = frame[:, :, 2].astype(np.float32)
    g_excess = g - np.maximum(r, b)
    a_chroma = np.clip(1.0 - (g_excess - 6.0) / 24.0, 0.0, 1.0)

    if rembg_session is not None:
        try:
            roi_bgr = frame[:, roi_x0:roi_x1]
            rgb_320 = cv2.resize(roi_bgr[:, :, ::-1], (320, 320), interpolation=cv2.INTER_LINEAR).astype(np.float32)
            max_val = float(np.max(rgb_320))
            if max_val > 0:
                rgb_320 /= max_val
            norm = (rgb_320 - np.array([0.485, 0.456, 0.406], dtype=np.float32)) / np.array([0.229, 0.224, 0.225], dtype=np.float32)
            inp_u2 = np.transpose(norm, (2, 0, 1))[None, ...]
            pred = rembg_session.run(None, {rembg_session.get_inputs()[0].name: inp_u2})[0][0, 0]
            p_min, p_max = float(pred.min()), float(pred.max())
            pred = (pred - p_min) / (p_max - p_min + 1e-8)
            a_roi = cv2.resize(pred, (roi_x1 - roi_x0, h), interpolation=cv2.INTER_LINEAR)
            a_u2 = np.zeros((h, w), dtype=np.float32)
            a_u2[:, roi_x0:roi_x1] = a_roi
        except Exception:
            a_u2 = a_chroma.copy()
    else:
        a_u2 = a_chroma.copy()

    skin_rescue = ((r > g + 10.0) & (g > b - 10.0) & (r > 65.0) & (a_chroma > 0.85)).astype(np.float32)
    skin_rescue[:, :roi_x0] = 0.0
    skin_rescue[:, roi_x1:] = 0.0
    a_u2 = np.maximum(a_u2, skin_rescue)

    fg_bin = (a_u2 > 0.15).astype(np.uint8)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(fg_bin, connectivity=8)
    if num_labels > 1:
        keep = np.zeros(num_labels, dtype=np.float32)
        for lbl in range(1, num_labels):
            if stats[lbl, cv2.CC_STAT_AREA] >= 800:
                keep[lbl] = 1.0
        a_u2 = a_u2 * keep[labels]

    u2_dil = cv2.dilate(a_u2, K7, iterations=1)
    u2_ero = cv2.erode(a_u2, K7, iterations=1)
    in_band = (u2_dil > 0.05) & (u2_ero < 0.95)

    a_guided = np.minimum(np.where(in_band, a_chroma * np.clip(a_u2 * 1.35, 0.0, 1.0), a_u2), a_chroma)
    a_tight = np.clip((a_guided - 0.48) * 2.4 + 0.50, 0.0, 1.0)
    a_clean = cv2.GaussianBlur(a_tight, (0, 0), 0.6)
    return a_clean


def export_transparent_alpha_frame(frame: np.ndarray) -> np.ndarray:
    """Return 4-channel BGRA frame with despilled colors and alpha in channel 3."""
    despilled = despill_natural(frame)
    alpha = extract_alpha_matte(frame)
    alpha_u8 = (np.clip(alpha, 0.0, 1.0) * 255.0).astype(np.uint8)
    return cv2.merge([despilled[:, :, 0], despilled[:, :, 1], despilled[:, :, 2], alpha_u8])


def render_keyed_frame(
    frame: np.ndarray,
    bg_frame: np.ndarray,
    light_wrap_strength: float = 0.18,
) -> np.ndarray:
    """Composite the green screen host cleanly over a background plate with light wrap."""
    h, w = frame.shape[:2]
    if bg_frame.shape[:2] != (h, w):
        bg_frame = cv2.resize(bg_frame, (w, h))

    despilled = despill_natural(frame)
    alpha = extract_alpha_matte(frame)

    # Light wrap edge bleeding: diffuse background photons into the boundary pixels
    core_alpha = cv2.erode(alpha, K3, iterations=1)
    edge_mask = np.clip(alpha - core_alpha, 0.0, 1.0)

    fg_float = despilled.astype(np.float32) / 255.0
    bg_float = bg_frame.astype(np.float32) / 255.0

    fg_wrapped = fg_float * (1.0 - edge_mask[..., None] * light_wrap_strength)
    a3 = alpha[..., None]
    comp = np.clip(bg_float * (1.0 - a3) + fg_wrapped * a3, 0.0, 1.0)

    return (comp * 255.0).astype(np.uint8)


