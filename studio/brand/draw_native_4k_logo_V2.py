"""Chromatic Ink-Isolation & Bevel-Free Logo Engine for Hawadeet Business."""

from __future__ import annotations
import logging
from pathlib import Path
from typing import Dict, Tuple
import cv2
import numpy as np

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("studio.brand.logo_engine")


class NonDestructiveLogoEngine:
    """Separates colored metallic/emerald ink from debossed paper bevels with zero white/grey halos."""

    def __init__(
        self,
        seed_path: str = "assets/brand/Final Logo.png",
        output_dir: str = "assets/brand/variations",
        output_4k_dir: str = "assets/brand/identity/4k",
    ):
        self.seed_path = Path(seed_path)
        self.output_dir = Path(output_dir)
        self.output_4k_dir = Path(output_4k_dir)
        self.masters_4k = self.output_4k_dir / "masters"
        self.layers_4k = self.output_4k_dir / "layers"

        for d in [self.output_dir, self.masters_4k, self.layers_4k]:
            d.mkdir(parents=True, exist_ok=True)

        self.canvas_w = 3840
        self.canvas_h = 2800

    def extract_and_unmix_logo(self) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        img_bgr = cv2.imread(str(self.seed_path), cv2.IMREAD_COLOR)
        if img_bgr is None:
            raise FileNotFoundError(f"Master visual seed not found at: {self.seed_path}")

        # 1. Convert to CIE LAB & HSV to separate colored ink from neutral paper shadows/highlights
        lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
        hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV).astype(np.float32)

        L, A, B = lab[:, :, 0], lab[:, :, 1] - 128.0, lab[:, :, 2] - 128.0
        H, S, V = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

        # Chromatic distance in LAB (paper & grey deboss shadows have chroma ~ 0..8; gold & green ink > 14)
        chroma = np.sqrt(A * A + B * B)

        # Gold ink signature: warm yellow/amber (B > 12 and S > 38)
        gold_score = np.clip((B - 10.0) / 14.0, 0.0, 1.0) * np.clip((S - 32.0) / 30.0, 0.0, 1.0)

        # Emerald ink signature: green hue (H in [38..92], A < -6, and darker than paper L < 185)
        emerald_hue_mask = ((H >= 35.0) & (H <= 95.0)).astype(np.float32)
        emerald_score = (
            emerald_hue_mask
            * np.clip((-A - 5.0) / 12.0, 0.0, 1.0)
            * np.clip((195.0 - L) / 40.0, 0.0, 1.0)
        )

        # Combined pure ink matte (completely ignores neutral white/grey paper bevel walls)
        raw_ink_alpha = np.clip(np.maximum(gold_score, emerald_score), 0.0, 1.0)

        # Tight bounding box crop
        ys, xs = (raw_ink_alpha > 0.15).nonzero()
        pad = 24
        y1, y2 = max(0, ys.min() - pad), min(img_bgr.shape[0], ys.max() + pad)
        x1, x2 = max(0, xs.min() - pad), min(img_bgr.shape[1], xs.max() + pad)

        crop_bgr = img_bgr[y1:y2, x1:x2].astype(np.float32)
        alpha = raw_ink_alpha[y1:y2, x1:x2]
        gold_crop = gold_score[y1:y2, x1:x2]
        emerald_crop = emerald_score[y1:y2, x1:x2]

        # 2. Shave 1.5px off the outer boundary to eliminate any residual paper trench shadow
        kernel_3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        alpha_eroded = cv2.erode(alpha, kernel_3, iterations=1)
        alpha_clean = cv2.GaussianBlur(alpha_eroded, (3, 3), 0.7)
        alpha_clean = np.clip((alpha_clean - 0.12) / 0.88, 0.0, 1.0)

        # 3. Edge Color Decontamination: push pure interior ink RGB outward into the feathered edge
        # so anti-aliased edge pixels NEVER sample the bright cream/grey paper border
        interior_mask = (alpha_clean > 0.75).astype(np.uint8)
        pure_interior_bgr = crop_bgr * interior_mask[:, :, None]
        kernel_5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        dilated_bgr = cv2.dilate(pure_interior_bgr, kernel_5, iterations=2)
        fg_clean_bgr = np.where(interior_mask[:, :, None] > 0, crop_bgr, dilated_bgr)

        alpha_u8 = (alpha_clean * 255.0).astype(np.uint8)
        rgba_light = np.dstack([fg_clean_bgr.astype(np.uint8), alpha_u8])

        # 4. Dark Mode: Shift ONLY the Emerald pixels to crisp Financial Parchment (#F5F2EB)
        # while keeping the Gold Calligraphy & Gold Rising Arrow 100% untouched
        is_emerald_ink = (emerald_crop > gold_crop) & (emerald_crop > 0.15)
        em_soft = cv2.GaussianBlur(is_emerald_ink.astype(np.float32), (3, 3), 0.6)[:, :, None]

        parchment_bgr = np.array([235.0, 242.0, 245.0], dtype=np.float32)
        dark_bgr = fg_clean_bgr * (1.0 - em_soft) + parchment_bgr[None, None, :] * em_soft
        rgba_dark = np.dstack([np.clip(dark_bgr, 0, 255).astype(np.uint8), alpha_u8])

        # Separate Gold Layer (Calligraphy + Arrow) and Wordmark Layer cleanly by chromaticity (NOT a 45% line cut!)
        gold_alpha_u8 = (np.clip(gold_crop, 0.0, 1.0) * alpha_clean * 255.0).astype(np.uint8)
        em_alpha_u8 = (np.clip(emerald_crop, 0.0, 1.0) * alpha_clean * 255.0).astype(np.uint8)
        gold_layer = np.dstack([fg_clean_bgr.astype(np.uint8), gold_alpha_u8])
        biz_layer = np.dstack([fg_clean_bgr.astype(np.uint8), em_alpha_u8])

        return rgba_light, rgba_dark, gold_layer, biz_layer

    def export_all_assets(self) -> Dict[str, Path]:
        rgba_light, rgba_dark, gold_layer, biz_layer = self.extract_and_unmix_logo()

        p_light = self.output_dir / "logo_master_light.png"
        p_dark = self.output_dir / "logo_master_dark.png"
        p_crest = self.output_dir / "logo_crest_badge.png"
        p_bug = self.output_dir / "logo_monogram_bug.png"

        cv2.imwrite(str(p_light), rgba_light)
        cv2.imwrite(str(p_dark), rgba_dark)
        cv2.imwrite(str(p_crest), rgba_dark)  # Clean frameless dark-mode master (no ugly green box)
        cv2.imwrite(str(p_bug), gold_layer)

        cv2.imwrite(str(self.layers_4k / "calligraphy_and_arrow_4k.png"), gold_layer)
        cv2.imwrite(str(self.layers_4k / "wordmark_business_4k.png"), biz_layer)

        return {
            "logo_master_light": p_light,
            "logo_master_dark": p_dark,
            "logo_crest_badge": p_crest,
            "logo_monogram_bug": p_bug,
        }


if __name__ == "__main__":
    NonDestructiveLogoEngine().export_all_assets()