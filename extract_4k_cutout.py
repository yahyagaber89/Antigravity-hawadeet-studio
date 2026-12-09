"""Extract 4K Calibrated Transparent Host Cutout."""

import cv2
import numpy as np
from pathlib import Path

from studio.post_production.chroma_keyer import despill_natural, extract_alpha_matte
from studio.post_production.color_grading import (
    apply_3band_psf_deconvolution,
    apply_body_and_clothing_sharpening,
)
from studio.post_production.el_daheeh_pipeline import align_episode_frame

def extract_4k_cutout():
    raw_path = Path("media/raw_footage/E5 - Uber - Power.MOV")
    out_cutout = Path("media/filmora_exports/dr_yahya_4k_calibrated_cutout.png")

    cap = cv2.VideoCapture(str(raw_path))
    cap.set(cv2.CAP_PROP_POS_MSEC, 30000.0)
    ret, raw_fr = cap.read()
    cap.release()

    if not ret or raw_fr is None:
        raise RuntimeError("Failed to read raw frame.")

    h, w = 1080, 1920
    fr_aligned = align_episode_frame(raw_fr, 5)

    # 1. Clean Alpha Matte with skin rescue
    alpha = extract_alpha_matte(fr_aligned, enable_skin_rescue=True)

    # 2. Despill
    fr_desp = despill_natural(fr_aligned)

    # 3. 3-Band Optical PSF Deconvolution for 4K razor sharpness
    fr_sharp = apply_3band_psf_deconvolution(fr_desp).astype(np.float32) / 255.0

    # 4. Smooth continuous color warming & exposure calibration
    # Warm amber key light (R: 1.08, G: 1.01, B: 0.82)
    b = fr_sharp[:, :, 0] * 0.82
    g = fr_sharp[:, :, 1] * 1.01
    r = fr_sharp[:, :, 2] * 1.08
    fr_warm = cv2.merge([b, g, r]) * 0.82 # Exposure gain

    # 5. Filmic contrast with toe
    fr_gamma = np.power(np.clip(fr_warm, 0.0, 1.0), 1.14)
    shadow_toe = fr_gamma * 0.72 + (1.0 - np.exp(-fr_gamma * 18.0)) * 0.015
    linear_contrast = (fr_gamma - 0.40) * 1.15 + 0.40
    fr_curved = np.clip(np.maximum(linear_contrast, shadow_toe), 0.0, 1.0)

    # 6. Subtle Teal-Orange split toning
    luma = 0.299 * fr_curved[:, :, 2] + 0.587 * fr_curved[:, :, 1] + 0.114 * fr_curved[:, :, 0]
    luma3 = luma[:, :, None]
    shadow_tint = np.array([0.08, 0.05, 0.02], dtype=np.float32)
    highlight_tint = np.array([0.02, 0.22, 0.50], dtype=np.float32)
    fr_graded = np.clip(fr_curved + (1.0 - luma3) * shadow_tint * 0.10 + luma3 * highlight_tint * 0.10, 0.0, 1.0)

    # 7. Body & fabric sharpening
    fr_graded_u8 = (fr_graded * 255.0).astype(np.uint8)
    fr_enhanced = apply_body_and_clothing_sharpening(fr_graded_u8)

    # 8. Merge with Alpha channel
    alpha_u8 = (np.clip(alpha, 0.0, 1.0) * 255.0).astype(np.uint8)
    bgra = cv2.merge([fr_enhanced[:, :, 0], fr_enhanced[:, :, 1], fr_enhanced[:, :, 2], alpha_u8])

    # Crop to active bounding box
    ys, xs = np.where(alpha > 0.05)
    y0, y1 = max(0, ys.min() - 10), min(h, ys.max() + 10)
    x0, x1 = max(0, xs.min() - 10), min(w, xs.max() + 10)
    bgra_cropped = bgra[y0:y1, x0:x1]

    cv2.imwrite(str(out_cutout), bgra_cropped)
    print(f"Successfully saved 4K calibrated cutout: {out_cutout} ({bgra_cropped.shape[1]}x{bgra_cropped.shape[0]})")

if __name__ == "__main__":
    extract_4k_cutout()

