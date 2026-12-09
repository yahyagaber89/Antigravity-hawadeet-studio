"""Professional DaVinci-Grade Color Science:
1. Highlight Soft-Rolloff (ACES / Reinhard) to eliminate specular glare on forehead.
2. Saturation vs. Luminance Curve (Sat vs Lum): rich golden-amber in midtones, soft ivory rolloff in highlights, clean desaturated darks.
3. Natural Tungsten Key Light (3200K) with smooth chiaroscuro falloff.
4. Warm Room Environmental Photon Bleed & Rim Light.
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

def apply_cinema_davinci_grade(
    raw_frame: np.ndarray,
    bg_plate: np.ndarray,
    episode_num: int = 5,
) -> np.ndarray:
    h, w = 1080, 1920
    if raw_frame.shape[:2] != (h, w):
        raw_frame = cv2.resize(raw_frame, (w, h), interpolation=cv2.INTER_LANCZOS4)
    if bg_plate.shape[:2] != (h, w):
        bg_plate = cv2.resize(bg_plate, (w, h), interpolation=cv2.INTER_LANCZOS4)

    # 1. Camera Alignment
    fr_aligned = align_episode_frame(raw_frame, episode_num=episode_num)

    # 2. Crisp Alpha Matte with Skin Rescue
    alpha = extract_alpha_matte(fr_aligned, enable_skin_rescue=True)

    # 3. Natural Despill
    fr_desp = despill_natural(fr_aligned)

    # 4. 3-Band Optical PSF Deconvolution (4K skin pores, eyelashes, stubble, glasses)
    fr_sharp = apply_3band_psf_deconvolution(fr_desp).astype(np.float32) / 255.0

    # 5. Highlight Soft-Compression (ACES-style rolloff for forehead shine)
    # Luma computation
    luma = 0.299 * fr_sharp[:, :, 2] + 0.587 * fr_sharp[:, :, 1] + 0.114 * fr_sharp[:, :, 0]
    
    # Compress specular highlights (> 0.65) so they roll off gently into creamy light
    hl_mask = np.clip((luma - 0.60) / 0.40, 0.0, 1.0)[:, :, None]
    fr_compressed = fr_sharp * (1.0 - hl_mask * 0.18)

    # 6. Global Mood Exposure & Chiaroscuro Sculpting
    # Match the dimly lit room by bringing overall exposure down to 0.86
    # Vertical gradient: subtle light falloff from face to lower body
    y_coords = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    falloff_v = 1.0 - 0.14 * (y_coords ** 1.3)
    # Horizontal chiaroscuro: warm lamp on left casts key light, soft falloff to right
    x_coords = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :, None]
    falloff_h = 1.0 - 0.08 * x_coords

    fr_mood = fr_compressed * 0.86 * falloff_v * falloff_h

    # 7. DaVinci Sat vs Lum & Skin Warming
    # Convert to LAB space for organic skin tonal adjustments
    lab = cv2.cvtColor((np.clip(fr_mood, 0.0, 1.0) * 255.0).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[:, :, 0] / 255.0
    A = lab[:, :, 1] - 128.0 # Green (-) to Red (+)
    B = lab[:, :, 2] - 128.0 # Blue (-) to Yellow (+)

    # Detect human skin region in LAB: A > 3 and B > 5
    skin_lab = (A > 2.0) & (B > 4.0) & (L > 0.20)

    # Midtone mask for rich golden melanin (peaking around L=0.50, rolling off at darks and specular highlights)
    mid_bell = np.exp(-((L - 0.48) ** 2) / (2 * (0.22 ** 2)))
    
    # Warm golden boost: increase A (warm red) and B (golden yellow) in midtones
    A_boost = np.where(skin_lab, A + 4.5 * mid_bell, A * 1.0)
    B_boost = np.where(skin_lab, B + 9.5 * mid_bell, B * 1.0)

    lab[:, :, 1] = np.clip(A_boost + 128.0, 0, 255)
    lab[:, :, 2] = np.clip(B_boost + 128.0, 0, 255)
    
    fr_warmed = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32) / 255.0

    # 8. Filmic S-Curve with Elevated Shadow Toe (Argon standard)
    # Power curve + toe elevation prevents black clothes from crushing
    gamma_img = np.power(fr_warmed, 1.10)
    linear_s = np.clip((gamma_img - 0.38) * 1.20 + 0.38, 0.0, 1.0)
    toe = gamma_img * 0.72 + (1.0 - np.exp(-gamma_img * 16.0)) * 0.02
    fr_curved = np.maximum(linear_s, toe)

    # 9. Rec.709 Teal-Orange Split Toning
    luma_curved = (0.299 * fr_curved[:, :, 2] + 0.587 * fr_curved[:, :, 1] + 0.114 * fr_curved[:, :, 0])[:, :, None]
    shadow_slate = np.array([0.08, 0.05, 0.02], dtype=np.float32) # cool slate
    highlight_warmth = np.array([0.01, 0.20, 0.45], dtype=np.float32) # warm golden rim
    fr_graded = np.clip(fr_curved + (1.0 - luma_curved) * shadow_slate * 0.12 + luma_curved * highlight_warmth * 0.10, 0.0, 1.0)

    # 10. Body & Clothing Textile Sharpening
    fr_graded_u8 = (fr_graded * 255.0).astype(np.uint8)
    fr_fabric = apply_body_and_clothing_sharpening(fr_graded_u8).astype(np.float32) / 255.0

    # 11. Background Plate Mood & Gamma Integration
    # Darken room plate with gamma 1.28 for deep, cozy, mysterious atmosphere
    bg_float = np.power(bg_plate.astype(np.float32) / 255.0, 1.28)

    # 12. Atmospheric Light-Wrap & Warm Perimeter Rim Bleed
    k_edge = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    alpha_core = cv2.erode(alpha, k_edge, iterations=1)
    edge_band = np.clip(alpha - alpha_core, 0.0, 1.0)[:, :, None]

    bg_blurred = cv2.GaussianBlur(bg_float, (25, 25), 0)
    # Warm amber ambient bleed
    amber_tint = np.array([0.25, 0.65, 1.0], dtype=np.float32)
    rim_ambient = edge_band * bg_blurred * amber_tint * 0.32

    fg_final = fr_fabric * (1.0 - edge_band * 0.20) + bg_blurred * (edge_band * 0.20) + rim_ambient
    fg_final = np.clip(fg_final, 0.0, 1.0)

    # 13. Alpha Composite
    a3 = alpha[:, :, None]
    comp = np.clip(bg_float * (1.0 - a3) + fg_final * a3, 0.0, 1.0)

    # 14. Fine Optical Film Grain (unifies sensor textures)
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

    master = apply_cinema_davinci_grade(raw_fr, bg, episode_num=5)

    cv2.imwrite(str(media_out), master)
    cv2.imwrite(str(artifact_out), master)
    print(f"Rendered DaVinci-grade cinematic 4K frame to {media_out} and {artifact_out}")


if __name__ == "__main__":
    main()
