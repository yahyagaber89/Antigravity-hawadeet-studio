"""Agent 3: OpticalCompositorAgent — Cinema-Grade OpenCV/NumPy Optical Compositing.

Composites a FULL-BLEED 1920x1080 cinematic environment plate with Dr. Yahya's
portrait cutout:
- Left 68% vivid, sharp, high-contrast film look (contrast ~ 1.15, saturate ~ 1.18)
- Smooth right 35% (x=1180..1920) Imperial Emerald / Obsidian (#06150F) gradient mask
- Bottom 22% (y=840..1080) dark vignette for typography contrast & torso grounding
- Ambient scene warmth white-balance matching on portrait + optical rim light strictly
  on face & glasses temple ONLY (zero yellow outline on black t-shirt), composited cleanly
  at x=1060..1900.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageOps

logger = logging.getLogger("studio.creative_agency.optical_compositor")


class OpticalCompositorAgent:
    """OpenCV/NumPy cinema compositor unifying full-bleed environments with Dr. Yahya."""

    CANVAS_W = 1920
    CANVAS_H = 1080
    HOST_MIN_X = 1060
    HOST_MAX_X = 1900

    @staticmethod
    def _smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
        t = np.clip((x - edge0) / max(1e-5, edge1 - edge0), 0.0, 1.0)
        return t * t * (3.0 - 2.0 * t)

    @staticmethod
    def _clean_portrait_cutout(portrait_path: Path, target_h: int) -> Optional[np.ndarray]:
        """Load portrait RGBA, trim tiny floating edge islands, defringe boundary, and roll off bright highlights."""
        if not portrait_path or not Path(portrait_path).exists():
            return None
        with Image.open(portrait_path) as im:
            rgba = ImageOps.exif_transpose(im).convert("RGBA")
            aspect = rgba.width / max(1, rgba.height)
            target_w = max(1, int(round(target_h * aspect)))
            # Keep portrait inside host column width bounds cleanly (<= 840px across 1060..1900)
            if target_w > 840:
                target_w = 840
                target_h = max(1, int(round(target_w / max(0.01, aspect))))
            rgba = rgba.resize((target_w, target_h), Image.Resampling.LANCZOS)

        arr = np.array(rgba)
        bgr = cv2.cvtColor(arr[:, :, :3], cv2.COLOR_RGB2BGR)
        alpha = arr[:, :, 3]
        h_p, w_p = alpha.shape

        # Remove detached micro-islands < 1% area
        num_cc, labels_cc, stats_cc, _ = cv2.connectedComponentsWithStats((alpha > 12).astype(np.uint8), connectivity=8)
        if num_cc > 2:
            min_keep = max(500, int(0.01 * h_p * w_p))
            largest_lbl = 1 + int(np.argmax(stats_cc[1:, cv2.CC_STAT_AREA]))
            keep_fg = labels_cc == largest_lbl
            for lbl in range(1, num_cc):
                if stats_cc[lbl, cv2.CC_STAT_AREA] >= min_keep:
                    keep_fg |= (labels_cc == lbl)
            alpha = np.where(keep_fg, alpha, 0).astype(np.uint8)

        # Remove warm stray studio wrist/arm edge fragments on lower-left silhouette boundary
        r_u8 = arr[:, :, 0].astype(np.int16)
        b_u8 = arr[:, :, 2].astype(np.int16)
        y_min_arm, x_max_arm = int(h_p * 0.75), int(w_p * 0.08)
        warm_arm_zone = (
            (np.arange(h_p)[:, None] > y_min_arm)
            & (np.arange(w_p)[None, :] < x_max_arm)
            & (alpha > 0)
            & ((r_u8 - b_u8) > 35)
        )
        if np.any(warm_arm_zone):
            x_far_edge, x_cloth_scan = int(w_p * 0.03), int(w_p * 0.22)
            for row_idx in np.where(np.any(warm_arm_zone, axis=1))[0]:
                for col_idx in np.where(warm_arm_zone[row_idx])[0]:
                    has_cloth = bool(
                        np.any(
                            (r_u8[row_idx, col_idx + 1 : x_cloth_scan] < 55)
                            & (alpha[row_idx, col_idx + 1 : x_cloth_scan] > 80)
                        )
                    )
                    if col_idx < x_far_edge or has_cloth:
                        alpha[row_idx, col_idx] = 0

        # Smooth 1px outer studio-spill shave + 6px outer feather green despill + edge defringe
        alpha_clean = np.where(alpha < 18, 0, alpha).astype(np.uint8)
        alpha_shaved = cv2.erode(alpha_clean, np.ones((3, 3), np.uint8), iterations=1)
        alpha = cv2.GaussianBlur(alpha_shaved, (3, 3), 0.50)
        solid_mask = (alpha >= 200).astype(np.float32)
        if np.any(solid_mask > 0.5):
            dil_w = cv2.GaussianBlur(solid_mask, (9, 9), 2.5)
            dil_bgr = cv2.GaussianBlur(bgr.astype(np.float32) * solid_mask[:, :, None], (9, 9), 2.5)
            clean_bgr = dil_bgr / np.maximum(dil_w, 1e-4)[:, :, None]
            bmask = ((alpha > 0) & (alpha < 200) & (dil_w > 0.02))[:, :, None]
            bgr = np.clip(np.where(bmask, clean_bgr, bgr.astype(np.float32)), 0, 255).astype(np.uint8)
        # Clamp green channel across outer 6px alpha perimeter: g_edge = min(g, max(r, b))
        fg_bin = (alpha > 16).astype(np.uint8)
        if np.any(fg_bin):
            dist_in = cv2.distanceTransform(fg_bin, cv2.DIST_L2, 3)
            outer_6px = ((alpha > 0) & (dist_in <= 6.2)) | ((alpha > 0) & (alpha < 220))
            b_e, g_e, r_e = bgr[:, :, 0], bgr[:, :, 1], bgr[:, :, 2]
            bgr[:, :, 1] = np.where(outer_6px, np.minimum(g_e, np.maximum(r_e, b_e)), g_e)

        # Gentle specular forehead roll-off + local facial crispness
        lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
        l_u8, a_u8, b_u8 = cv2.split(lab)
        l_f = l_u8.astype(np.float32)
        l_f = np.where(l_f > 205.0, 205.0 + (l_f - 205.0) * 0.30, l_f)
        bgr_cal = cv2.cvtColor(
            np.clip(np.dstack([l_f, a_u8.astype(np.float32), b_u8.astype(np.float32)]), 0, 255).astype(np.uint8),
            cv2.COLOR_LAB2BGR,
        )
        return np.dstack([bgr_cal, alpha])

    @staticmethod
    def _grade_and_relight_host(bgra_host: np.ndarray, scene_bgr: np.ndarray) -> np.ndarray:
        """Color-match portrait to scene warmth and apply optical inner rim light ONLY on face & glasses temple."""
        bgr = bgra_host[:, :, :3].astype(np.float32)
        alpha = bgra_host[:, :, 3].astype(np.float32)
        h_p, w_p = alpha.shape

        # 1) Measure ambient chromatic warmth/cool cast from left-center cinematic environment (0..1150)
        story_roi = scene_bgr[90:660, 100:1150].astype(np.float32)
        mean_bgr = np.mean(story_roi, axis=(0, 1))  # [B, G, R]
        avg_intensity = max(1.0, float(np.mean(mean_bgr)))
        # Subtle white-balance nudge (max +-12% channel shift, strictly preserved skin naturalness)
        gain = np.clip(mean_bgr / avg_intensity, 0.88, 1.14)
        warm_mix = 0.22
        matched_bgr = bgr * ((1.0 - warm_mix) + warm_mix * gain[None, None, :])

        # 2) Subtle optical inner rim light ONLY on face, forehead, and glasses temple (y <= 0.34 * h_p)
        #    Leaves Dr. Yahya's black t-shirt (y > 0.36 * h_p) completely free of any yellow outline!
        alpha_u8 = alpha.astype(np.uint8)
        edge_k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        eroded = cv2.erode(alpha_u8, edge_k, iterations=1).astype(np.float32)
        inner_rim = np.clip((alpha - eroded) / 255.0, 0.0, 1.0)
        inner_rim = cv2.GaussianBlur(inner_rim, (13, 13), 4.0)

        # Restrict strictly to head/glasses region (fade cleanly to 0 before collar at 0.34*h)
        y_norm = np.arange(h_p, dtype=np.float32)[:, None] / max(1.0, float(h_p))
        head_only_mask = np.clip((0.34 - y_norm) / 0.06, 0.0, 1.0)
        # Weight strictly toward facing edge (left side of head receiving scene light; zero bright edge on dark back ear)
        x_norm = np.arange(w_p, dtype=np.float32)[None, :] / max(1.0, float(w_p))
        facing_weight = np.clip((0.52 - x_norm) / 0.14, 0.0, 1.0)
        optical_rim = inner_rim * head_only_mask * facing_weight * 0.24

        # Derive rim warmth from scene glow skewed toward warm cinema key light (BGR order)
        warm_rim_bgr = np.array(
            [
                float(np.clip(mean_bgr[0] * 0.70 + 35.0, 90.0, 190.0)),
                float(np.clip(mean_bgr[1] * 0.85 + 75.0, 160.0, 235.0)),
                float(np.clip(mean_bgr[2] * 0.95 + 95.0, 210.0, 255.0)),
            ],
            dtype=np.float32,
        )
        final_bgr = np.clip(matched_bgr + optical_rim[:, :, None] * warm_rim_bgr[None, None, :], 0, 255).astype(np.uint8)
        return np.dstack([final_bgr, alpha_u8])

    def composite_scene_and_host(
        self,
        scene_path: Path,
        host_cutout_path: Optional[Path],
        output_path: Path,
        scene_grade_params: Optional[Dict[str, Any]] = None,
        is_pre_stylized: bool = False,
        is_unified_poster: bool = False,
    ) -> Dict[str, Any]:
        """
        Optically composite final Z0-Z2 plate.
        - Standard mode: grade left 52% drama, sweep right 45% into #050D0A shadow, bridge bloom, and blend stylized host.
        - Unified Poster mode (`is_unified_poster=True`): resize/center-crop cleanly to 1920x1080, skip all portrait
          pasting & right-side darkening, and apply ONLY a subtle legibility vignette strictly inside bottom-left
          typography zone (x=0..980, y=540..1080).
        """
        bw, bh = self.CANVAS_W, self.CANVAS_H
        if is_unified_poster:
            with Image.open(scene_path) as im:
                rgb = ImageOps.exif_transpose(im).convert("RGB")
                if rgb.size != (bw, bh):
                    rgb = ImageOps.fit(
                        rgb,
                        (bw, bh),
                        method=Image.Resampling.LANCZOS,
                        centering=(0.5, 0.5),
                    )
                comp = cv2.cvtColor(np.array(rgb), cv2.COLOR_RGB2BGR).astype(np.float32)

            xx = np.arange(bw, dtype=np.float32)[None, :]
            yy = np.arange(bh, dtype=np.float32)[:, None]
            # Adapt scrim strength inside bottom-left typography footprint so dark posters keep texture while bright posters hit >=9:1 WCAG
            roi_bl = comp[580:1040, 56:960]
            roi_luma = float((roi_bl[:, :, 2] * 0.299 + roi_bl[:, :, 1] * 0.587 + roi_bl[:, :, 0] * 0.114).mean())
            scrim_strength = float(np.clip(0.24 + max(0.0, roi_luma - 38.0) / 140.0 * 0.42, 0.24, 0.66))

            y_ramp = self._smoothstep(540.0, 920.0, yy)
            x_ramp = 1.0 - self._smoothstep(760.0, 980.0, xx)
            bl_mask = (y_ramp * x_ramp * scrim_strength)[:, :, None]
            obsidian_floor = np.array([10.0, 13.0, 5.0], dtype=np.float32)[None, None, :]
            comp = comp * (1.0 - bl_mask) + obsidian_floor * bl_mask

            out_p = Path(output_path)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_rgb = cv2.cvtColor(np.clip(comp, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)
            Image.fromarray(out_rgb, mode="RGB").save(out_p, format="PNG")
            logger.info(
                "OpticalCompositorAgent prepared unified poster -> %s (bottom-left scrim=%.2f, right side untouched)",
                out_p.name,
                scrim_strength,
            )
            return {
                "output_path": str(out_p),
                "host_bbox": (0, 0, 0, 0),
                "is_unified_poster": True,
                "bottom_left_scrim_strength": round(scrim_strength, 3),
                "scene_contrast": 1.0,
                "scene_saturation": 1.0,
                "scene_brightness": 1.0,
            }

        params = dict(scene_grade_params or {})
        contrast_val = max(1.0, min(1.38, float(params.get("scene_contrast", 1.15))))
        saturate_val = max(1.0, min(1.42, float(params.get("scene_saturation", 1.18))))
        bright_val = max(0.85, min(1.35, float(params.get("scene_brightness", 1.05))))
        right_shadow = max(0.76, min(0.99, float(params.get("right_shadow_strength", 0.93))))
        bottom_vig = max(0.70, min(0.98, float(params.get("bottom_vignette_strength", 0.88))))

        shift_up_px = int(max(0, min(90, float(params.get("reframe_shift_up_px", 0) or 0))))
        shift_left_px = int(max(0, min(60, float(params.get("reframe_shift_left_px", 0) or 0))))
        zoom_factor = float(max(1.0, min(1.05, float(params.get("zoom_factor", 1.0) or 1.0))))

        bw, bh = self.CANVAS_W, self.CANVAS_H
        with Image.open(scene_path) as im:
            rgb = ImageOps.exif_transpose(im).convert("RGB")
            if rgb.size != (bw, bh):
                rgb = ImageOps.fit(rgb, (bw, bh), method=Image.Resampling.LANCZOS)
            if shift_up_px > 0 or shift_left_px > 0 or zoom_factor > 1.01:
                from studio.creative_agency.scene_painter import ScenePainterAgent

                rgb, _ = ScenePainterAgent._reframe_hero_to_upper_left(
                    rgb,
                    shift_up_px=shift_up_px,
                    shift_left_px=shift_left_px,
                    zoom_factor=zoom_factor,
                )
            scene_bgr = cv2.cvtColor(np.array(rgb), cv2.COLOR_RGB2BGR).astype(np.float32)

        # 1) Subtle film sharpness + vivid contrast & saturation focused strictly on LEFT 52% drama stage
        blurred = cv2.GaussianBlur(scene_bgr, (0, 0), 1.4)
        sharp_bgr = np.clip(scene_bgr * 1.24 - blurred * 0.24, 0, 255)
        hsv = cv2.cvtColor(sharp_bgr.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] * saturate_val, 0, 255)
        vivid_bgr = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
        vivid_bgr = np.clip((vivid_bgr - 118.0) * contrast_val + 118.0 * bright_val, 0, 255)

        xx = np.arange(bw, dtype=np.float32)[None, :]
        yy = np.arange(bh, dtype=np.float32)[:, None]
        left_stage_weight = (1.0 - self._smoothstep(960.0, 1240.0, xx))[:, :, None]
        graded = vivid_bgr * left_stage_weight + scene_bgr * (1.0 - left_stage_weight)

        # 2) Right 45% obsidian-emerald gradient mask (x=1040..1860 -> #050D0A BGR: 10, 13, 5)
        right_mask = (self._smoothstep(1040.0, 1820.0, xx) * right_shadow)[:, :, None]
        emerald_obsidian_bgr = np.array([10.0, 13.0, 5.0], dtype=np.float32)[None, None, :]
        comp = graded * (1.0 - right_mask) + emerald_obsidian_bgr * right_mask

        # Atmospheric light-bloom haze gently bridging LEFT 52% drama into host seam (x=880..1360)
        left_edge_strip = graded[120:640, 740:990]
        bridge_tint_bgr = np.clip(left_edge_strip.mean(axis=(0, 1)) * 1.15, 22.0, 210.0)
        bloom_d = np.hypot((xx - 1090.0) / 250.0, (yy - 390.0) / 360.0)
        bridge_bloom = np.exp(-(bloom_d ** 2) * 1.45)[:, :, None] * 0.22
        comp = np.clip(comp + bridge_tint_bgr[None, None, :] * bridge_bloom, 0, 255)

        # Subtle deep emerald separation rim glow directly behind host silhouette
        glow_d = np.hypot((xx - 1500.0) / 360.0, (yy - 400.0) / 420.0)
        host_ambient = np.exp(-(glow_d ** 2) * 1.6)[:, :, None] * 0.14
        comp = np.clip(comp + np.array([28.0, 74.0, 56.0], dtype=np.float32)[None, None, :] * host_ambient, 0, 255)

        # 3) Bottom 22% dark obsidian vignette (y=840..1080) + restrained bottom-left floor shadow for typography readability
        #    Leaves upper-left y=0..570 completely bright and vivid!
        btm_mask = self._smoothstep(790.0, 1060.0, yy) * bottom_vig
        bl_text_zone = (
            self._smoothstep(575.0, 820.0, yy)
            * (1.0 - self._smoothstep(720.0, 1080.0, xx))
            * 0.46
        )
        floor_mask = np.maximum(btm_mask, bl_text_zone)[:, :, None]
        obsidian_floor = np.array([10.0, 13.0, 5.0], dtype=np.float32)[None, None, :]
        comp = comp * (1.0 - floor_mask) + obsidian_floor * floor_mask

        # 4) Composite Dr. Yahya Portrait cleanly at x=1060..1900
        host_bbox = (0, 0, 0, 0)
        if host_cutout_path and Path(host_cutout_path).exists():
            cleaned_bgra = self._clean_portrait_cutout(Path(host_cutout_path), target_h=int(bh * 0.94))
            if cleaned_bgra is not None:
                lit_bgra = (
                    cleaned_bgra
                    if is_pre_stylized
                    else self._grade_and_relight_host(cleaned_bgra, comp)
                )
                h_c, w_c = lit_bgra.shape[:2]
                # Position cleanly within x=1060..1900 leaving generous left stage & typography room
                px = max(self.HOST_MIN_X, min(self.HOST_MAX_X - w_c, int(bw - w_c * 0.96)))
                if px + w_c > self.HOST_MAX_X:
                    px = max(self.HOST_MIN_X, self.HOST_MAX_X - w_c)
                py = bh - h_c
                host_bbox = (int(px), int(py), int(px + w_c), int(bh))

                # Soft optical drop shadow cast left/down onto right emerald shadow wall
                shad_alpha = lit_bgra[:, :, 3].astype(np.float32) / 255.0
                shad_canvas = np.zeros((bh, bw), dtype=np.float32)
                sx0 = max(0, px - 26)
                sy0 = max(0, py + 12)
                sx1 = min(bw, sx0 + w_c)
                sy1 = min(bh, sy0 + h_c)
                shad_canvas[sy0:sy1, sx0:sx1] = shad_alpha[: sy1 - sy0, : sx1 - sx0] * 0.62
                shad_canvas = cv2.GaussianBlur(shad_canvas, (45, 45), 14.0)[:, :, None]
                comp = comp * (1.0 - shad_canvas)

                # Alpha blend graded portrait cleanly
                fg_bgr = lit_bgra[:, :, :3].astype(np.float32)
                fg_a = (lit_bgra[:, :, 3].astype(np.float32) / 255.0)[:, :, None]
                roi = comp[py:bh, px : px + w_c]
                comp[py:bh, px : px + w_c] = roi * (1.0 - fg_a) + fg_bgr * fg_a

                # Subtle lower torso melt into dark floor (y=935..1080)
                torso_melt = (self._smoothstep(935.0, 1078.0, yy) * 0.56)[:, :, None]
                comp = comp * (1.0 - torso_melt) + obsidian_floor * torso_melt

        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_rgb = cv2.cvtColor(np.clip(comp, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)
        Image.fromarray(out_rgb, mode="RGB").save(out_p, format="PNG")
        logger.info(
            "OpticalCompositorAgent composited 1920x1080 master -> %s (host_bbox=%s)",
            out_p.name,
            host_bbox,
        )
        return {
            "output_path": str(out_p),
            "host_bbox": host_bbox,
            "scene_contrast": contrast_val,
            "scene_saturation": saturate_val,
            "scene_brightness": bright_val,
        }
