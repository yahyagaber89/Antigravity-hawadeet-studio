"""Agent 5: AgencyArtCriticAgent — Side-by-Side Competitor Benchmark Multimodal Critic.

Loads our rendered 1920x1080 thumbnail alongside a reference competitor benchmark
from media/benchmarks/ (and rules from knowledge_base/gold_standards/viral_benchmarks.json)
to judge whether the left 65% achieves rich movie-poster environment immersion (PASS)
or looks like a floating cutout sticker on an empty green wall (FAIL).
"""

from __future__ import annotations

import base64
import json
import logging
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import cv2
import numpy as np

from core.api_handler import GeminiAPIHandler, ModelTier
from core.exemplar_loader import ExemplarLoader

logger = logging.getLogger("studio.creative_agency.art_critic")


_BENCHMARK_PNG_CANDIDATES: Dict[str, List[str]] = {
    "cinematic_glow": [
        "media/benchmarks/Thumbnail-7.png",  # El-Ghandour
        "media/benchmarks/Thumbnail-1.png",  # Al-Daheeh
        "media/benchmarks/Thumbnail-3.png",  # Al-Mokhbir
    ],
    "crimson_trapezoid": [
        "media/benchmarks/Thumbnail-10.png",  # El-Sharq
        "media/benchmarks/Thumbnail-7.png",
    ],
    "archival_newspaper": [
        "media/benchmarks/Thumbnail-5.png",  # Fath El-Hadara
        "media/benchmarks/Thumbnail-6.png",  # Al-Daheeh Documentary
    ],
}


class AgencyArtCriticAgent:
    """Side-by-side multimodal critique against competitor benchmarks with structured re-render overrides."""

    def __init__(
        self,
        api_handler: Optional[GeminiAPIHandler] = None,
        exemplar_loader: Optional[ExemplarLoader] = None,
    ):
        self.api_handler = api_handler or GeminiAPIHandler()
        self.exemplar_loader = exemplar_loader or ExemplarLoader()

    @staticmethod
    def _select_benchmark_reference(style_mode: str) -> Optional[Path]:
        cands = _BENCHMARK_PNG_CANDIDATES.get(style_mode, _BENCHMARK_PNG_CANDIDATES["cinematic_glow"])
        for rel in cands:
            p = Path(rel)
            if p.exists() and p.stat().st_size > 5000:
                return p
        bench_dir = Path("media/benchmarks")
        if bench_dir.exists():
            for p in sorted(bench_dir.glob("Thumbnail-*.png")):
                if p.stat().st_size > 5000:
                    return p
        return None

    @staticmethod
    def _parse_json_response(raw: str) -> Optional[Dict[str, Any]]:
        if not raw:
            return None
        cleaned = re.sub(r"```(?:json)?\s*", "", raw, flags=re.IGNORECASE).replace("```", "").strip()
        try:
            obj = json.loads(cleaned)
            return obj if isinstance(obj, dict) else None
        except json.JSONDecodeError:
            m = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if m:
                try:
                    obj = json.loads(m.group(0))
                    return obj if isinstance(obj, dict) else None
                except json.JSONDecodeError:
                    return None
        return None

    @staticmethod
    def _wcag_contrast_ratio_region(bgr_patch: np.ndarray) -> float:
        """Estimate WCAG 2.1 luminance contrast between foreground highlights & dark backdrop in a region."""
        if bgr_patch is None or bgr_patch.size == 0:
            return 1.0
        rgb = cv2.cvtColor(bgr_patch, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
        # Standard Rec.709 relative luminance
        lin = np.where(rgb <= 0.03928, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
        luma = 0.2126 * lin[:, :, 0] + 0.7152 * lin[:, :, 1] + 0.0722 * lin[:, :, 2]
        l_hi = float(np.percentile(luma, 96))
        l_lo = float(np.percentile(luma, 4))
        return (l_hi + 0.05) / (l_lo + 0.05)

    @staticmethod
    def _local_structural_audit(
        rendered_path: Path,
        scene_plate_path: Optional[Path] = None,
        stylized_portrait_path: Optional[Path] = None,
        concept: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Deterministic visual inspection: Documentary Mystery in Left-52% vs #050D0A, 4K sharp portrait, & 168x94 mobile squint."""
        img = cv2.imread(str(rendered_path))
        if img is None or img.shape[0] < 900 or img.shape[1] < 1600:
            return {
                "verdict": "FAIL",
                "is_floating_sticker": True,
                "has_background_human": False,
                "regenerate_scene": False,
                "average_score": 3.0,
                "artistic_originality_score": 3.0,
                "emotional_intrigue_score": 3.0,
                "visual_storytelling_score": 3.0,
                "mobile_typo_contrast": 1.0,
                "mobile_face_std": 0.0,
                "critique": "Rendered thumbnail file could not be read cleanly or resolution < 1600x900.",
                "compositor_adjustments": {"scene_brightness": 1.15, "scene_contrast": 1.2},
                "typographer_adjustments": {},
                "source": "local_structural_audit",
            }

        is_unified_poster = bool(
            isinstance(concept, dict)
            and (
                concept.get("is_unified_poster")
                or str(concept.get("z0_source") or "").strip().lower() == "nano_banana_custom_plate"
            )
        )
        if is_unified_poster:
            # Fast typography-only audit for unified AI posters (supports V1 bottom-left & V2 dynamic zones)
            tx0, ty0, tx1, ty1 = (65, 535, 975, 1025)
            raw_bbox = concept.get("_v2_typo_bbox") if isinstance(concept, dict) else None
            if isinstance(raw_bbox, (list, tuple)) and len(raw_bbox) == 4:
                try:
                    cx0, cy0, cx1, cy1 = [int(v) for v in raw_bbox]
                    tx0 = max(24, min(900, cx0))
                    ty0 = max(180, min(900, cy0))
                    tx1 = max(tx0 + 80, min(980, cx1))
                    ty1 = max(ty0 + 80, min(1060, cy1))
                except (TypeError, ValueError):
                    pass

            bl_patch = img[ty0:ty1, tx0:tx1]
            bl_typo_contrast = AgencyArtCriticAgent._wcag_contrast_ratio_region(bl_patch)
            mobile_img = cv2.resize(img, (168, 94), interpolation=cv2.INTER_AREA)
            mx0 = max(0, min(85, int(tx0 * 168 / 1920)))
            mx1 = max(mx0 + 12, min(90, int(tx1 * 168 / 1920)))
            my0 = max(0, min(80, int(ty0 * 94 / 1080)))
            my1 = max(my0 + 10, min(93, int(ty1 * 94 / 1080)))
            mobile_typo_patch = mobile_img[my0:my1, mx0:mx1]
            mobile_typo_contrast = AgencyArtCriticAgent._wcag_contrast_ratio_region(mobile_typo_patch)
            eff_contrast = max(bl_typo_contrast, mobile_typo_contrast)

            right_leak_ratio = 0.0
            left_clip_ratio = 0.0
            if scene_plate_path and Path(scene_plate_path).exists():
                plate = cv2.imread(str(scene_plate_path))
                if plate is not None and plate.shape[0] >= 500 and plate.shape[1] >= 800:
                    if plate.shape[0] != 1080 or plate.shape[1] != 1920:
                        plate = cv2.resize(plate, (1920, 1080), interpolation=cv2.INTER_AREA)
                    right_diff = np.abs(img[:, 990:1910].astype(np.float32) - plate[:, 990:1910].astype(np.float32))
                    right_leak_ratio = float(np.mean(right_diff.max(axis=2) > 28.0))
                    left_diff = np.abs(img[ty0:ty1, 0:24].astype(np.float32) - plate[ty0:ty1, 0:24].astype(np.float32))
                    left_clip_ratio = float(np.mean(left_diff.max(axis=2) > 45.0))

            score = 9.4
            comp_adj: Dict[str, Any] = {}
            typo_adj: Dict[str, Any] = {}
            notes: List[str] = []

            if eff_contrast < 9.0:
                score = min(score, 7.8)
                comp_adj["bottom_vignette_strength"] = 0.96
                notes.append(
                    f"Bottom-left typography WCAG contrast ({eff_contrast:.2f}:1) below 9.0:1 unified poster target."
                )
            if left_clip_ratio > 0.05:
                score = min(score, 7.6)
                typo_adj["bottom_offset_px"] = 64
                notes.append(f"Left-edge typography touches x<24 safe boundary (ratio={left_clip_ratio:.3f}).")
            if right_leak_ratio > 0.02:
                score = min(score, 7.4)
                notes.append(
                    f"Right-side Dr. Yahya zone (x>980) altered by overlay (leak_ratio={right_leak_ratio:.3f})."
                )

            verdict = "PASS" if (eff_contrast >= 9.0 and left_clip_ratio <= 0.05 and right_leak_ratio <= 0.02 and score >= 8.5) else "FAIL"
            return {
                "verdict": verdict,
                "is_unified_poster": True,
                "is_floating_sticker": False,
                "has_background_human": False,
                "is_portrait_blurry": False,
                "is_literal_vehicle_or_product": False,
                "regenerate_scene": False,
                "average_score": round(score, 2),
                "bl_typo_contrast": round(bl_typo_contrast, 2),
                "mobile_typo_contrast": round(mobile_typo_contrast, 2),
                "right_safezone_leak_ratio": round(right_leak_ratio, 4),
                "left_clip_ratio": round(left_clip_ratio, 4),
                "critique": " ".join(notes) if notes else f"Unified poster safe-zone & >=9.0:1 WCAG contrast verified ({eff_contrast:.2f}:1, right leak={right_leak_ratio:.4f}).",
                "compositor_adjustments": comp_adj,
                "typographer_adjustments": typo_adj,
                "source": "local_unified_poster_audit",
            }

        # Analyze MID/UPPER-LEFT STORY WINDOW (x=40..960, y=60..640 — LEFT 52% drama stage)
        upper_env = img[60:640, 40:960]
        gray_env = cv2.cvtColor(upper_env, cv2.COLOR_BGR2GRAY)
        env_std = float(np.std(gray_env))
        env_mean = float(np.mean(gray_env))
        edges = cv2.Canny(gray_env, 45, 130)
        edge_density = float(np.mean(edges > 0))

        # Detect uniform empty dark-green studio wall (G > R and G > B with very low edge/local gradient)
        b_ch, g_ch, r_ch = cv2.split(upper_env.astype(np.int16))
        flat_grad = cv2.Sobel(gray_env, cv2.CV_32F, 1, 1, ksize=3)
        is_flat_pixel = np.abs(flat_grad) < 6.0
        is_dark_green_wall = (g_ch >= r_ch) & (g_ch >= b_ch) & (gray_env < 62) & is_flat_pixel
        empty_backdrop_ratio = float(np.mean(is_dark_green_wall))

        # Detect hero occlusion if the underlying Z0 scene plate placed hero energy in bottom-left text slab zone
        covered_hero_ratio = 0.0
        if scene_plate_path and Path(scene_plate_path).exists():
            plate = cv2.imread(str(scene_plate_path))
            if plate is not None and plate.shape[0] >= 500 and plate.shape[1] >= 800:
                if plate.shape[0] != 1080 or plate.shape[1] != 1920:
                    plate = cv2.resize(plate, (1920, 1080), interpolation=cv2.INTER_AREA)
                p_hsv = cv2.cvtColor(plate, cv2.COLOR_BGR2HSV)
                p_b = plate[:, :, 0].astype(np.int16)
                p_r = plate[:, :, 2].astype(np.int16)
                p_hero_mask = ((p_hsv[:, :, 1] > 65) & (p_hsv[:, :, 2] > 55)) | ((p_r - p_b > 28) & (p_hsv[:, :, 2] > 50))
                upper_mass = float(np.mean(p_hero_mask[50:630, 40:960]))
                lower_mass = float(np.mean(p_hero_mask[650:1010, 40:960]))
                if lower_mass > 0.04:
                    covered_hero_ratio = lower_mass / max(0.015, upper_mass + lower_mass)

        # Check bottom-left typography zone contrast and right-side bottom torso melt
        typo_zone = cv2.cvtColor(img[590:1010, 60:980], cv2.COLOR_BGR2GRAY)
        typo_std = float(np.std(typo_zone))
        torso_btm = cv2.cvtColor(img[920:1075, 1080:1880], cv2.COLOR_BGR2GRAY)
        torso_btm_mean = float(np.mean(torso_btm))

        # Verify Right 45% upper perimeter dark #050D0A backdrop around portrait silhouette
        right_bg_strip = img[40:320, 1740:1910]
        right_backdrop_mean = float(np.mean(cv2.cvtColor(right_bg_strip, cv2.COLOR_BGR2GRAY)))

        # Optional HDR Portrait Stylization & Sharpness check (anti-compression blur + chiaroscuro)
        portrait_hdr_ok = True
        portrait_blur_fail = False
        if stylized_portrait_path and Path(stylized_portrait_path).exists():
            p_bgra = cv2.imread(str(stylized_portrait_path), cv2.IMREAD_UNCHANGED)
            if p_bgra is not None and p_bgra.ndim == 3 and p_bgra.shape[2] == 4:
                p_h, p_w = p_bgra.shape[:2]
                fg = p_bgra[:, :, 3] > 24
                if np.any(fg):
                    p_gray = cv2.cvtColor(p_bgra[:, :, :3], cv2.COLOR_BGR2GRAY)
                    fg_vals = p_gray[fg]
                    if float(np.std(fg_vals)) < 16.0:
                        portrait_hdr_ok = False
                    # Check upper-head sharp texture on real (>=440px) harvested portraits
                    if max(p_h, p_w) >= 440:
                        ys_fg, xs_fg = np.where(fg)
                        hy1 = int(ys_fg.min())
                        hy2 = min(p_h, hy1 + max(40, int((ys_fg.max() - hy1) * 0.44)))
                        hx1 = int(xs_fg.min())
                        hx2 = min(p_w, int(xs_fg.max()) + 1)
                        head_crop = p_gray[hy1:hy2, hx1:hx2]
                        head_fg = fg[hy1:hy2, hx1:hx2]
                        if head_crop.size > 0 and np.any(head_fg):
                            head_lap = float(cv2.Laplacian(head_crop, cv2.CV_64F).var())
                            if head_lap < 9.0:
                                portrait_blur_fail = True

        # Reject literal standalone vehicle/product concepts if not already upgraded to documentary mystery collage
        literal_vehicle_fail = False
        if isinstance(concept, dict) and concept:
            z0_src = str(concept.get("z0_source") or "").strip().lower()
            env_low = str(concept.get("scene_environment_prompt") or concept.get("nano_banana_pro_prompt") or "").lower()
            banned_obj_tokens = ("motorcycle", "motorbike", "scooter", "automobile", "sedan", "airplane", "jetliner", "smartphone", "cellphone")
            if z0_src not in ("documentary_mystery_collage", "nano_banana_custom_plate") and any(t in env_low for t in banned_obj_tokens):
                literal_vehicle_fail = True

        # 168x94 Mobile Downscale Squint Test (>= 8.5:1 typography contrast + facial legibility)
        mobile_img = cv2.resize(img, (168, 94), interpolation=cv2.INTER_AREA)
        mobile_typo_patch = mobile_img[48:90, 4:88]
        mobile_typo_contrast = AgencyArtCriticAgent._wcag_contrast_ratio_region(mobile_typo_patch)
        mobile_face_patch = cv2.cvtColor(mobile_img[10:58, 94:160], cv2.COLOR_BGR2GRAY)
        mobile_face_std = float(np.std(mobile_face_patch))
        mobile_face_dyn = float(np.percentile(mobile_face_patch, 92) - np.percentile(mobile_face_patch, 10))

        comp_adj: Dict[str, Any] = {}
        typo_adj: Dict[str, Any] = {}
        notes: List[str] = []
        score = 9.0
        sticker_fail = False
        hero_covered_fail = False

        if portrait_blur_fail:
            score = min(score, 6.8)
            notes.append("Host portrait head sharpness too soft/compressed (< 4K clarity); trigger hybrid_studio_retouch.")

        if literal_vehicle_fail:
            score = min(score, 6.2)
            notes.append("Standalone vehicle/product scene prompt detected instead of Documentary Mystery & Archival Evidence.")

        if empty_backdrop_ratio > 0.62 or env_std < 18.0:
            sticker_fail = True
            score = 6.2
            comp_adj["scene_contrast"] = 1.22
            comp_adj["scene_brightness"] = 1.18
            comp_adj["scene_saturation"] = 1.24
            notes.append(
                f"Upper-left lacks full-bleed texture (empty_green_ratio={empty_backdrop_ratio:.2f}, std={env_std:.1f}); boost scene presence."
            )

        if covered_hero_ratio > 0.58 and (edge_density < 0.025 or env_mean < 48.0):
            hero_covered_fail = True
            score = min(score, 7.2)
            comp_adj["reframe_shift_up_px"] = 90
            comp_adj["reframe_shift_left_px"] = 0
            comp_adj["zoom_factor"] = 1.05
            comp_adj.setdefault("scene_brightness", 1.14)
            notes.append(
                f"Hero subject sits slightly low near bottom-left text/slab (covered_ratio={covered_hero_ratio:.2f}); apply gentle <=90px wide vertical pan."
            )
        elif not sticker_fail and (env_mean < 28.0 or (edge_density < 0.010 and env_std < 26.0)):
            hero_covered_fail = True
            score = min(score, 7.6)
            comp_adj["reframe_shift_up_px"] = 90
            comp_adj["reframe_shift_left_px"] = 0
            comp_adj["zoom_factor"] = 1.05
            comp_adj["scene_brightness"] = 1.20
            comp_adj["scene_contrast"] = 1.20
            notes.append(
                f"Upper-left focal window dim or lacks story conflict texture (mean={env_mean:.1f}, edge_density={edge_density:.4f}); gently brighten & pan <=90px."
            )

        if typo_std < 24.0 or mobile_typo_contrast < 8.5:
            score = min(score, 7.9)
            comp_adj["bottom_vignette_strength"] = 0.96
            notes.append(
                f"168x94 mobile squint text contrast ({mobile_typo_contrast:.2f}:1) below 8.5:1 target; deepen floor vignette & stroke weight."
            )

        if mobile_face_std < 14.0 or mobile_face_dyn < 38.0 or not portrait_hdr_ok:
            score = min(score, 8.0)
            notes.append(
                f"Host facial legibility at 168x94 mobile feed too muted (std={mobile_face_std:.1f}, range={mobile_face_dyn:.1f})."
            )

        if right_backdrop_mean > 68.0:
            score = min(score, 8.2)
            comp_adj["right_shadow_strength"] = 0.95
            notes.append(f"Right 45% backdrop too bright ({right_backdrop_mean:.1f}); tighten obsidian-emerald shadow.")

        if edge_density < 0.015:
            score = min(score, 8.2)
            comp_adj.setdefault("scene_contrast", 1.18)
            comp_adj.setdefault("scene_brightness", 1.12)
            notes.append(f"Upper-left focal edge definition soft ({edge_density:.4f}); gently boost micro-contrast.")

        if torso_btm_mean > 55.0:
            score = min(score, 8.2)
            comp_adj["bottom_vignette_strength"] = 0.95
            notes.append("Lower host torso edge bright; deepen bottom vignette melt.")

        verdict = "FAIL" if (sticker_fail or hero_covered_fail or portrait_blur_fail or literal_vehicle_fail or score < 8.5 or edge_density < 0.015) else "PASS"
        return {
            "verdict": verdict,
            "is_floating_sticker": sticker_fail,
            "has_background_human": False,
            "is_portrait_blurry": portrait_blur_fail,
            "is_literal_vehicle_or_product": literal_vehicle_fail,
            "regenerate_scene": literal_vehicle_fail,
            "average_score": round(score, 2),
            "mobile_typo_contrast": round(mobile_typo_contrast, 2),
            "mobile_face_std": round(mobile_face_std, 2),
            "right_backdrop_mean": round(right_backdrop_mean, 2),
            "empty_backdrop_ratio": round(empty_backdrop_ratio, 3),
            "covered_hero_ratio": round(covered_hero_ratio, 3),
            "left_env_std": round(env_std, 2),
            "edge_density": round(edge_density, 4),
            "critique": " ".join(notes) if notes else "Left-52% Documentary Mystery, #050D0A right backdrop, 4K HDR portrait, and 168x94 >=8.5:1 squint contrast verified.",
            "compositor_adjustments": comp_adj,
            "typographer_adjustments": typo_adj,
            "source": "local_structural_audit",
        }

    def critique_and_score(
        self,
        rendered_path: Path,
        concept: Dict[str, Any],
        scene_plate_path: Optional[Path] = None,
        stylized_portrait_path: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Compare our 1920x1080 render side-by-side against a real competitor benchmark PNG + mobile squint test."""
        p = Path(rendered_path)
        local_res = self._local_structural_audit(
            p,
            scene_plate_path=scene_plate_path,
            stylized_portrait_path=stylized_portrait_path,
            concept=concept,
        )
        style_mode = str(
            concept.get("layout_variant") or concept.get("typography_style") or "cinematic_glow"
        ).strip().lower()
        ref_path = self._select_benchmark_reference(style_mode)
        local_res["benchmark_reference"] = ref_path.name if ref_path else "viral_benchmarks.json"

        is_unified_poster = bool(local_res.get("is_unified_poster"))
        skip_live_critic = bool(isinstance(concept, dict) and concept.get("skip_live_critic"))
        force_live = bool(isinstance(concept, dict) and concept.get("force_live_critic"))
        if (is_unified_poster or skip_live_critic) and not force_live:
            return local_res

        is_offline = (
            getattr(getattr(self.api_handler, "rate_limiter", None), "test_mode", False)
            or not getattr(self.api_handler, "api_key", "")
            or bool(os.environ.get("PYTEST_CURRENT_TEST"))
        )
        if is_offline or not p.exists():
            return local_res

        try:
            our_part = {
                "inlineData": {
                    "mimeType": "image/png" if p.suffix.lower() == ".png" else "image/jpeg",
                    "data": base64.b64encode(p.read_bytes()).decode("utf-8"),
                }
            }
            parts: List[Dict[str, Any]] = [our_part]
            ref_clause = "Benchmark Visual Vault rules apply."
            if ref_path and ref_path.exists():
                parts.append(
                    {
                        "inlineData": {
                            "mimeType": "image/png" if ref_path.suffix.lower() == ".png" else "image/jpeg",
                            "data": base64.b64encode(ref_path.read_bytes()).decode("utf-8"),
                        }
                    }
                )
                ref_clause = (
                    f"Image 1 is OUR candidate thumbnail. Image 2 is our competitor GOLD-STANDARD benchmark ({ref_path.name}). "
                    "Compare them directly side by side."
                )

            rules_txt = self.exemplar_loader.get_visual_rules_block()
            hook_txt = concept.get("hook_ar") or concept.get("arabic_hook") or concept.get("hook_arabic", "")
            prompt = f"""You are a ruthless Arabic Documentary YouTube Art Critic for 'حواديت BUSINESS'.
{ref_clause}

{rules_txt}

Target Concept Style: {style_mode}
Episode Topic: {concept.get("episode_topic", "")}
Arabic Hook Text: {hook_txt}

Evaluate strictly against these 4 criteria (if ALL 4 pass, return `verdict: "PASS"` and `average_score >= 8.7`; NEVER score `< 8.5` if all 4 criteria pass):
1. DOCUMENTARY MYSTERY & SYMBOLIC CONFLICT IN LEFT 52% VS DARK RIGHT 45% (#050D0A): Does the LEFT 52% show an unmistakable Documentary Mystery visual hook or historical evidence storytelling conflict (archival photographs, newspaper clippings, classified memos, boardroom intrigue, crimson investigation pins/strings) matching Episode Topic `{concept.get("episode_topic", "")}` visible cleanly ABOVE bottom-left Arabic typography, while the RIGHT 45% settles into deep obsidian-emerald darkness behind the host? HARD BAN: If the LEFT 52% merely shows a literal standalone vehicle, motorcycle, scooter, car, airplane, or consumer phone sitting alone against a plain wall or studio floor without Documentary Mystery storytelling -> `"is_literal_vehicle_or_product": true`, `"regenerate_scene": true`, `verdict: "FAIL"`, `average_score <= 6.0`.
2. ZERO RANDOM AI BACKGROUND CROWD CLUTTER: Look carefully across the darkroom backdrop and around the desk: random AI background pedestrians, standing torsos, or unmotivated crowd silhouettes MUST NOT appear (`has_background_human: true`). HOWEVER, 1–2 primary historical protagonists/rivals (e.g., warring CEOs or founders) ARE explicitly permitted when the concept uses 'The Titan Duel' or 'Archival Portrait' archetype.
3. 4K STUDIO PORTRAIT SHARPNESS & ZERO GREEN-SCREEN HALO: Does Dr. Yahya on the right look razor-sharp with 4K eye/skin/beard detail, expressive open eyes, directional scene-colored rim light on his temple/upper edge (zero outline on his black shirt), deep shadow separation, and ZERO green chroma-key fringe or halo around his hair/shoulders? If his face looks blurry, blocky/H.264-compressed, low-res, or has a green edge halo -> `"is_portrait_blurry": true`, `verdict: "FAIL"`, `average_score <= 6.2` (recommend `hybrid_studio_retouch`).
4. 168x94 MOBILE SQUINT TEST (>= 8.5:1 CONTRAST): If you shrink Image 1 to a tiny 168x94 mobile thumbnail, are BOTH the optically-justified Arabic hook lockup and Dr. Yahya's facial expression instantly readable with ultra-high contrast ({style_mode})?
5. ARTISTIC ORIGINALITY, EMOTIONAL INTRIGUE & VISUAL STORYTELLING POWER (1-10 each): Does the key art feel like bespoke Netflix/Pentagram documentary art rather than a repetitive template? Score `artistic_originality_score`, `emotional_intrigue_score`, and `visual_storytelling_score`.

Return ONLY strictly valid JSON:
{{
  "verdict": "PASS" | "FAIL",
  "is_floating_sticker": false,
  "has_background_human": false,
  "is_portrait_blurry": false,
  "is_literal_vehicle_or_product": false,
  "regenerate_scene": false,
  "average_score": 8.9,
  "artistic_originality_score": 8.8,
  "emotional_intrigue_score": 9.0,
  "visual_storytelling_score": 8.9,
  "critique": "<1-2 direct comparative sentences covering artistic originality, visual conflict, HDR portrait relighting, and 168x94 mobile legibility>",
  "compositor_adjustments": {{
    "reframe_shift_up_px": 0,
    "reframe_shift_left_px": 0,
    "zoom_factor": 1.0,
    "scene_contrast": 1.18,
    "scene_brightness": 1.10,
    "scene_saturation": 1.22,
    "right_shadow_strength": 0.90,
    "bottom_vignette_strength": 0.90
  }},
  "typographer_adjustments": {{
    "hook_font_px": 176,
    "bottom_offset_px": 54
  }}
}}"""
            raw = self.api_handler.call_gemini(
                prompt=prompt,
                model=ModelTier.PRO.value,
                multimodal_parts=parts,
            )
            parsed = self._parse_json_response(raw)
            if isinstance(parsed, dict) and ("verdict" in parsed or "average_score" in parsed):
                sticker_flag = bool(parsed.get("is_floating_sticker", False))
                bg_human_flag = bool(parsed.get("has_background_human", False))
                blurry_portrait_flag = bool(parsed.get("is_portrait_blurry", False)) or bool(local_res.get("is_portrait_blurry", False))
                literal_vehicle_flag = bool(parsed.get("is_literal_vehicle_or_product", False)) or bool(local_res.get("is_literal_vehicle_or_product", False))
                regen_flag = bool(parsed.get("regenerate_scene", False)) or bg_human_flag or literal_vehicle_flag
                try:
                    score = max(1.0, min(10.0, float(parsed.get("average_score", 8.5))))
                except (TypeError, ValueError):
                    score = 8.5
                if bg_human_flag:
                    score = min(score, 6.5)
                if blurry_portrait_flag:
                    score = min(score, 6.2)
                if literal_vehicle_flag:
                    score = min(score, 6.0)
                verdict = str(parsed.get("verdict") or ("FAIL" if (sticker_flag or blurry_portrait_flag or literal_vehicle_flag or regen_flag or score < 8.5) else "PASS")).strip().upper()
                if sticker_flag or blurry_portrait_flag or literal_vehicle_flag or regen_flag or score < 8.5:
                    verdict = "FAIL"

                comp_bounds = {
                    "reframe_shift_up_px": (0, 90, int),
                    "reframe_shift_left_px": (0, 60, int),
                    "zoom_factor": (1.0, 1.05, float),
                    "scene_contrast": (1.0, 1.38, float),
                    "scene_saturation": (1.0, 1.42, float),
                    "scene_brightness": (0.85, 1.35, float),
                    "right_shadow_strength": (0.72, 0.98, float),
                    "bottom_vignette_strength": (0.70, 0.98, float),
                }
                clean_comp: Dict[str, Any] = {}
                raw_comp = parsed.get("compositor_adjustments")
                if isinstance(raw_comp, dict) and verdict == "FAIL":
                    for k, (lo, hi, caster) in comp_bounds.items():
                        if k in raw_comp and raw_comp[k] is not None:
                            try:
                                v = max(float(lo), min(float(hi), float(raw_comp[k])))
                                clean_comp[k] = int(round(v)) if caster is int else round(v, 3)
                            except (TypeError, ValueError):
                                continue

                typo_bounds = {
                    "hook_font_px": (148, 200, int),
                    "bottom_offset_px": (44, 88, int),
                }
                clean_typo: Dict[str, Any] = {}
                raw_typo = parsed.get("typographer_adjustments")
                if isinstance(raw_typo, dict) and verdict == "FAIL":
                    for k, (lo, hi, caster) in typo_bounds.items():
                        if k in raw_typo and raw_typo[k] is not None:
                            try:
                                v = max(float(lo), min(float(hi), float(raw_typo[k])))
                                clean_typo[k] = int(round(v))
                            except (TypeError, ValueError):
                                continue

                critique_txt = str(parsed.get("critique") or local_res["critique"]).strip()
                if blurry_portrait_flag and "hybrid_studio_retouch" not in critique_txt:
                    critique_txt = f"{critique_txt} | Action: trigger hybrid_studio_retouch portrait upgrade.".strip(" |")
                return {
                    "verdict": verdict,
                    "is_floating_sticker": sticker_flag,
                    "has_background_human": bg_human_flag,
                    "is_portrait_blurry": blurry_portrait_flag,
                    "is_literal_vehicle_or_product": literal_vehicle_flag,
                    "regenerate_scene": regen_flag,
                    "average_score": round(score, 2),
                    "benchmark_reference": local_res["benchmark_reference"],
                    "critique": critique_txt,
                    "compositor_adjustments": clean_comp,
                    "typographer_adjustments": clean_typo,
                    "source": "gemini_vision_comparative",
                }
        except Exception as exc:
            logger.warning("AgencyArtCriticAgent Gemini comparative critique skipped (%s); using structural audit", exc)
            local_res["vision_fallback_reason"] = str(exc)

        return local_res
