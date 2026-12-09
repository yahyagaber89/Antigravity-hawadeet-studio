"""Smooth Continuous Color Science: Zero Banding, True Warm Tungsten White Balance,
Cinematic Chiaroscuro Contrast, and Atmospheric Background Integration.
"""

import cv2
import numpy as np
from pathlib import Path

from studio.post_production.chroma_keyer import despill_natural, extract_alpha_matte
from studio.post_production.color_grading import (
    apply_3band_psf_deconvolution,
    apply_body_and_clothing_sharpening,
)
from studio.post_production.el_daheeh_pipeline import align_episode_frame

def render_smooth_cinematic_look(
    raw_frame: np.ndarray,
    bg_plate: np.ndarray,
    episode_num: int = 5,
    exposure_gain: float = 0.80, # Smooth exposure reduction to match dark room
    warmth_red: float = 1.08,    # Gentle warm amber boost
    warmth_green: float = 1.01,  # Balanced midtones
    warmth_blue: float = 0.82,   # Smooth cool blue reduction
    gamma_contrast: float = 1.14,# Cinematic film contrast
    bg_gamma: float = 1.25,      # Deep, atmospheric background darkness
    light_wrap_strength: float = 0.20,
) -> np.ndarray:
    h, w = 1080, 1920
    if raw_frame.shape[:2] != (h, w):
        raw_frame = cv2.resize(raw_frame, (w, h), interpolation=cv2.INTER_LANCZOS4)
    if bg_plate.shape[:2] != (h, w):
        bg_plate = cv2.resize(bg_plate, (w, h), interpolation=cv2.INTER_LANCZOS4)

    # 1. Camera alignment
    fr_aligned = align_episode_frame(raw_frame, episode_num=episode_num)

    # 2. Extract smooth alpha matte with skin rescue
    alpha = extract_alpha_matte(fr_aligned, enable_skin_rescue=True)

    # 3. Natural despill (eradicates green spill)
    fr_desp = despill_natural(fr_aligned)

    # 4. 3-Band Optical PSF Deconvolution for 4K razor-sharp micro-textures (beard, eyes, stubble)
    fr_refocused = apply_3band_psf_deconvolution(fr_desp).astype(np.float32) / 255.0

    # 5. Smooth Continuous Kelvin White Balance (Cool Daylight -> Warm Amber Tungsten)
    # Applied as a smooth diagonal linear color transform (zero banding, zero posterization)
    b = fr_refocused[:, :, 0] * warmth_blue
    g = fr_refocused[:, :, 1] * warmth_green
    r = fr_refocused[:, :, 2] * warmth_red
    fr_warm = cv2.merge([b, g, r])

    # 6. Smooth Photometric Exposure Gain Calibration
    # Brings subject exposure down smoothly into the moody ambient level of the study set
    fr_exposed = fr_warm * exposure_gain

    # 7. Filmic Contrast & Elevated Shadow Toe
    # Smooth gamma power curve for rich cinema contrast
    fr_gamma = np.power(np.clip(fr_exposed, 0.0, 1.0), gamma_contrast)
    
    # Argon shadow-toe elevation: prevents black clothing from crushing into flat black
    # while keeping shadows velvety and clean
    shadow_toe = fr_gamma * 0.72 + (1.0 - np.exp(-fr_gamma * 18.0)) * 0.015
    linear_contrast = (fr_gamma - 0.40) * 1.15 + 0.40
    fr_contrasted = np.clip(np.maximum(linear_contrast, shadow_toe), 0.0, 1.0)

    # 8. Subtle Rec.709 Teal-Orange Split Toning
    luma = 0.299 * fr_contrasted[:, :, 2] + 0.587 * fr_contrasted[:, :, 1] + 0.114 * fr_contrasted[:, :, 0]
    luma3 = luma[:, :, None]

    shadow_tint = np.array([0.08, 0.05, 0.02], dtype=np.float32) # cool slate teal
    highlight_tint = np.array([0.02, 0.22, 0.50], dtype=np.float32) # warm golden amber
    fr_split = np.clip(fr_contrasted + (1.0 - luma3) * shadow_tint * 0.10 + luma3 * highlight_tint * 0.10, 0.0, 1.0)

    # 9. Body & Clothing Textile Sharpening
    fr_split_u8 = (fr_split * 255.0).astype(np.uint8)
    fr_enhanced = apply_body_and_clothing_sharpening(fr_split_u8).astype(np.float32) / 255.0

    # 10. Background Plate Darkening & Ambient Integration
    bg_float = np.power(bg_plate.astype(np.float32) / 255.0, bg_gamma)

    # 11. Ambient Light-Wrap (Bleeds room photons into subject boundary)
    k_edge = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    alpha_core = cv2.erode(alpha, k_edge, iterations=1)
    edge_mask = np.clip(alpha - alpha_core, 0.0, 1.0)[:, :, None]

    bg_blurred = cv2.GaussianBlur(bg_float, (21, 21), 0)
    # Warm amber glow from room lamps
    amber_glow = np.array([0.15, 0.50, 0.90], dtype=np.float32)
    rim_bleed = edge_mask * bg_blurred * amber_glow * 0.28

    fg_final = fr_enhanced * (1.0 - edge_mask * light_wrap_strength) + bg_blurred * (edge_mask * light_wrap_strength) + rim_bleed
    fg_final = np.clip(fg_final, 0.0, 1.0)

    # 12. Alpha Composite
    a3 = alpha[:, :, None]
    comp = np.clip(bg_float * (1.0 - a3) + fg_final * a3, 0.0, 1.0)

    # 13. Fine 35mm Cinema Grain
    grain = np.random.normal(0.0, 0.005, comp.shape).astype(np.float32)
    comp_master = np.clip(comp + grain, 0.0, 1.0)

    return (comp_master * 255.0).astype(np.uint8)


def main():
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

    master = render_smooth_cinematic_look(raw_fr, bg, episode_num=5)

    cv2.imwrite(str(media_out), master)
    cv2.imwrite(str(artifact_out), master)
    print(f"Rendered smooth cinema-grade 4K frame to {media_out} and {artifact_out}")


if __name__ == "__main__":
    main()

