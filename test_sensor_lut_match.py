"""Test exact Season 0 calibration LUT applied to Season 1 raw footage."""

import cv2
import numpy as np
from pathlib import Path

from studio.post_production.chroma_keyer import despill_natural, extract_alpha_matte
from studio.post_production.color_grading import (
    apply_3band_psf_deconvolution,
    apply_body_and_clothing_sharpening,
    CURVE_LUT_F32,
)
from studio.post_production.el_daheeh_pipeline import align_episode_frame

def build_season1_to_season0_lut():
    # Season 1 Raw Despilled Face & Shirt Percentiles
    # [black, shirt, p20, p50, p85, white]
    xp_b = [0.0, 32.0, 129.0, 157.0, 203.0, 255.0]
    xp_g = [0.0, 30.0, 154.0, 180.0, 214.0, 255.0]
    xp_r = [0.0, 28.0, 190.0, 215.0, 234.0, 255.0]

    # Season 0 Episode 5 / Episode 7 Gold Benchmark
    fp_b = [0.0, 16.0, 48.0, 96.0, 138.0, 255.0]
    fp_g = [0.0, 13.0, 68.0, 132.0, 168.0, 255.0]
    fp_r = [0.0, 12.0, 98.0, 186.0, 224.0, 255.0]

    lut = np.zeros((256, 1, 3), dtype=np.uint8)
    lut[:, 0, 0] = np.clip(np.interp(np.arange(256), xp_b, fp_b), 0, 255).astype(np.uint8)
    lut[:, 0, 1] = np.clip(np.interp(np.arange(256), xp_g, fp_g), 0, 255).astype(np.uint8)
    lut[:, 0, 2] = np.clip(np.interp(np.arange(256), xp_r, fp_r), 0, 255).astype(np.uint8)
    return lut

def render_calibrated_frame():
    raw_path = Path("media/raw_footage/E5 - Uber - Power.MOV")
    bg_path = Path("media/backgrounds/room_corner_3_zoom10.jpg")
    artifact_dir = Path(r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a")
    artifact_out = artifact_dir / "el_daheeh_mysterious_cinematic_4k.jpg"
    media_out = Path("media/filmora_exports/el_daheeh_mysterious_cinematic_4k.jpg")

    cap = cv2.VideoCapture(str(raw_path))
    cap.set(cv2.CAP_PROP_POS_MSEC, 30000.0)
    ret, raw_fr = cap.read()
    cap.release()

    if not ret or raw_fr is None:
        raise RuntimeError("Failed to read raw frame.")

    bg = cv2.imread(str(bg_path))
    if bg is None:
        raise RuntimeError("Failed to read background plate.")

    h, w = 1080, 1920
    bg_resized = cv2.resize(bg, (w, h), interpolation=cv2.INTER_LANCZOS4)

    # 1. Camera alignment
    fr_aligned = align_episode_frame(raw_fr, 5)

    # 2. Extract alpha matte with skin rescue
    alpha = extract_alpha_matte(fr_aligned, enable_skin_rescue=True)

    # 3. Natural despill (removes green spill)
    fr_desp = despill_natural(fr_aligned)

    # 4. Calibrated Sensor LUT (maps overexposed, cool daylight Season 1 camera to Season 0 Gold Standard!)
    sensor_lut = build_season1_to_season0_lut()
    fr_norm = cv2.LUT(fr_desp, sensor_lut)

    # 5. 3-Band Optical PSF Deconvolution (4K razor-sharp stubble, pores, eyelashes, glasses)
    fr_refocused = apply_3band_psf_deconvolution(fr_norm)

    # 6. Filmic Toe-Elevated S-Curve (Argon standard)
    img_curve = cv2.LUT(fr_refocused, CURVE_LUT_F32)

    # 7. Rec.709 Teal-Orange Split Toning & Saturation Balancing
    luma = cv2.cvtColor((img_curve * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255.0
    shadow_tint = np.array([0.10, 0.07, 0.04], dtype=np.float32)
    highlight_tint = np.array([0.06, 0.32, 0.65], dtype=np.float32)
    strength = 0.11
    graded = np.clip(img_curve + (1.0 - luma) * shadow_tint * strength + luma * highlight_tint * strength, 0, 1)
    
    hsv = cv2.cvtColor((graded * 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 1] *= 0.90 # Natural, authoritative Egyptian skin saturation
    graded_bgr = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32) / 255.0

    # 8. Dual-scale Body Mask Clothing Sharpening
    graded_u8 = (graded_bgr * 255.0).astype(np.uint8)
    fr_4k = apply_body_and_clothing_sharpening(graded_u8).astype(np.float32) / 255.0

    # 9. Ambient Light-Wrap and Gamma 1.25 Background Integration
    bg_float = np.power(bg_resized.astype(np.float32) / 255.0, 1.25)
    
    k_edge = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    core_alpha = cv2.erode(alpha, k_edge, iterations=1)
    edge_mask = np.clip(alpha - core_alpha, 0, 1)
    
    # Wrap background photons into edge
    fg_final = fr_4k * (1.0 - edge_mask[..., None] * 0.18)
    a3 = alpha[..., None]
    
    comp = np.clip(bg_float * (1.0 - a3) + fg_final * a3, 0.0, 1.0)
    
    # 10. Subtle cinema 35mm grain to optically marry subject and background plate
    grain = np.random.normal(0.0, 0.005, comp.shape).astype(np.float32)
    comp_final = (np.clip(comp + grain, 0.0, 1.0) * 255.0).astype(np.uint8)

    cv2.imwrite(str(media_out), comp_final)
    cv2.imwrite(str(artifact_out), comp_final)
    print(f"Successfully generated calibrated El-Daheeh master frame at {media_out} and {artifact_out}")

if __name__ == "__main__":
    render_calibrated_frame()

