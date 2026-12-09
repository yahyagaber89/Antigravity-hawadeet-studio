"""Agent 2: ScenePainterAgent — Full-Bleed 1920x1080 Environment Painter & Quality Gate.

Generates, validates, and preserves FULL-BLEED 1920x1080 movie-poster scenes.
NEVER calls rembg or extracts cutout stickers from background/subject plates!
"""

from __future__ import annotations

import hashlib
import logging
import math
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from core.api_handler import GeminiAPIHandler, ModelTier
from tools.creative_studio.asset_hunter import AssetHunter

logger = logging.getLogger("studio.creative_agency.scene_painter")


class ScenePainterAgent:
    """Produces and quality-gates full-bleed 1920x1080 dramatic environment plates."""

    def __init__(
        self,
        api_handler: Optional[GeminiAPIHandler] = None,
        asset_hunter: Optional[AssetHunter] = None,
    ):
        self.api_handler = api_handler or GeminiAPIHandler()
        self.asset_hunter = asset_hunter or AssetHunter()

    @staticmethod
    def inspect_plate_quality(image_path: Path) -> Dict[str, Any]:
        """Quality Gate: check sharpness (Laplacian variance) and reject plain grey/white studio walls."""
        p = Path(image_path)
        if not p.exists():
            return {
                "passed": False,
                "laplacian_var": 0.0,
                "left_luma_std": 0.0,
                "mean_saturation": 0.0,
                "white_wash_ratio": 1.0,
                "reason": "Scene file missing on disk.",
            }

        bgr = cv2.imread(str(p))
        if bgr is None or bgr.shape[0] < 400 or bgr.shape[1] < 700:
            return {
                "passed": False,
                "laplacian_var": 0.0,
                "left_luma_std": 0.0,
                "mean_saturation": 0.0,
                "white_wash_ratio": 1.0,
                "reason": "Scene failed to decode cleanly or dimensions below minimum.",
            }

        # Normalize sample resolution cleanly for fast consistent thresholds
        sample = cv2.resize(bgr, (960, 540), interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(sample, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(sample, cv2.COLOR_BGR2HSV)

        lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        left_gray = gray[:, :640]
        left_sat = hsv[:, :640, 1]
        left_val = hsv[:, :640, 2]

        left_luma_std = float(np.std(left_gray))
        mean_sat = float(np.mean(left_sat))

        # Check perimeter/sky bands to catch plain grey/white studio seamless walls
        top_band_g = gray[:175, :620]
        top_band_s = hsv[:175, :620, 1]
        left_edge_g = gray[40:440, :150]
        left_edge_s = hsv[40:440, :150, 1]

        top_std = float(np.std(top_band_g))
        edge_std = float(np.std(left_edge_g))
        top_sat = float(np.mean(top_band_s))
        edge_sat = float(np.mean(left_edge_s))
        top_lap = float(cv2.Laplacian(top_band_g, cv2.CV_64F).var())

        white_wash_ratio = float(np.mean((left_val > 218) & (left_sat < 26)))
        is_plain_grey_wall = (
            top_std < 14.0
            and edge_std < 14.0
            and top_sat < 26.0
            and edge_sat < 26.0
            and top_lap < 20.0
        )

        # Mid-left / upper-left story focal window (x=80..960, y=90..640 -> on 960x540 sample: x=40..480, y=45..320)
        ul_gray = gray[45:320, 40:480]
        ul_brightness = float(np.mean(ul_gray))
        ul_std = float(np.std(ul_gray))
        ul_edges = cv2.Canny(ul_gray, 45, 130)
        ul_edge_density = float(np.mean(ul_edges > 0))
        hero_cx, hero_cy = ScenePainterAgent._locate_hero_centroid(bgr)

        reasons: List[str] = []
        if lap_var < 9.5:
            reasons.append(f"Blurry scene (laplacian_var={lap_var:.1f} < 9.5)")
        if white_wash_ratio >= 0.34:
            reasons.append(f"Plain white/overexposed background ({white_wash_ratio:.0%})")
        if is_plain_grey_wall:
            reasons.append(
                f"Plain uniform grey studio wall detected (top_std={top_std:.1f}, top_sat={top_sat:.1f}, top_lap={top_lap:.1f})"
            )
        if left_luma_std < 16.0:
            reasons.append(f"Flat low-contrast scene ({left_luma_std:.1f} < 16.0)")
        if mean_sat < 28.0:
            reasons.append(f"Desaturated/monochrome B&W scene (mean_sat={mean_sat:.1f} < 28.0)")
        if ul_brightness < 28.0:
            reasons.append(f"Upper-left focal window too dark/empty (ul_brightness={ul_brightness:.1f} < 28.0)")
        if ul_edge_density < 0.010:
            reasons.append(f"Upper-left focal window lacks close-up object detail (ul_edge_density={ul_edge_density:.4f} < 0.010)")
        if ul_std < 18.0:
            reasons.append(f"Upper-left focal window lacks tonal depth (ul_std={ul_std:.1f} < 18.0)")

        return {
            "passed": len(reasons) == 0,
            "laplacian_var": round(lap_var, 2),
            "left_luma_std": round(left_luma_std, 2),
            "mean_saturation": round(mean_sat, 2),
            "white_wash_ratio": round(white_wash_ratio, 3),
            "ul_brightness": round(ul_brightness, 2),
            "ul_edge_density": round(ul_edge_density, 4),
            "hero_centroid": (round(hero_cx, 1), round(hero_cy, 1)),
            "reason": "; ".join(reasons) if reasons else "Full-bleed cinematic detail and upper-left hero framing verified.",
        }

    @staticmethod
    def _locate_hero_centroid(bgr: np.ndarray) -> Tuple[float, float]:
        """Locate the weighted centroid (cx, cy) in 1920x1080 space of the prominent hero object."""
        if bgr is None or bgr.size == 0:
            return (540.0, 320.0)
        small = cv2.resize(bgr, (960, 540), interpolation=cv2.INTER_AREA)
        # Focus on left + center narrative stage (x < 1520 in 1920px space)
        stage = small[:, :760]
        hsv = cv2.cvtColor(stage, cv2.COLOR_BGR2HSV).astype(np.float32)
        gray = cv2.cvtColor(stage, cv2.COLOR_BGR2GRAY).astype(np.float32)
        b_ch = stage[:, :, 0].astype(np.float32)
        r_ch = stage[:, :, 2].astype(np.float32)

        sat_w = np.clip((hsv[:, :, 1] - 55.0) / 110.0, 0.0, 1.0) * (hsv[:, :, 2] > 48.0)
        warm_w = np.clip((r_ch - b_ch - 24.0) / 85.0, 0.0, 1.0) * (hsv[:, :, 2] > 45.0)
        gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
        edge_mag = np.hypot(gx, gy)
        detail_w = np.clip((edge_mag - 28.0) / 90.0, 0.0, 1.0) * (hsv[:, :, 2] > 46.0)

        hero_w = (0.45 * sat_w + 0.45 * warm_w + 0.35 * detail_w).astype(np.float32)
        hero_w[:18, :] = 0.0
        hero_w[-18:, :] = 0.0
        hero_w[:, :18] = 0.0
        total = float(np.sum(hero_w))
        if total < 25.0:
            return (540.0, 320.0)

        yy, xx = np.mgrid[0:hero_w.shape[0], 0:hero_w.shape[1]].astype(np.float32)
        cx_s = float(np.sum(xx * hero_w) / total)
        cy_s = float(np.sum(yy * hero_w) / total)
        return (cx_s * 2.0, cy_s * 2.0)

    @staticmethod
    def _reframe_hero_to_upper_left(
        pil_rgb: Image.Image,
        shift_up_px: Optional[int] = None,
        shift_left_px: Optional[int] = None,
        zoom_factor: float = 1.0,
    ) -> Tuple[Image.Image, Dict[str, Any]]:
        """Preserve full-wide cinematic scene (zoom <= 1.05) with gentle <=90px upward pan if hero sits below y=640."""
        bw, bh = 1920, 1080
        base = pil_rgb if pil_rgb.size == (bw, bh) else ImageOps.fit(pil_rgb, (bw, bh), method=Image.Resampling.LANCZOS)
        rgb_arr = np.array(base)
        bgr = cv2.cvtColor(rgb_arr, cv2.COLOR_RGB2BGR)
        cx, cy = ScenePainterAgent._locate_hero_centroid(bgr)

        explicit = (shift_up_px is not None) or (shift_left_px is not None) or (zoom_factor > 1.005)
        if not explicit:
            if cy <= 640.0:
                return base, {
                    "reframed": False,
                    "cx": round(cx, 1),
                    "cy": round(cy, 1),
                    "shift_up": 0,
                    "shift_left": 0,
                    "zoom": 1.0,
                }
            eff_up = int(np.clip(round(cy - 580.0), 30, 90))
            eff_left = 0
            eff_zoom = 1.05
        else:
            eff_up = int(max(0, min(90, int(shift_up_px or 0))))
            eff_left = int(max(0, min(60, int(shift_left_px or 0))))
            eff_zoom = float(max(1.0, min(1.05, float(zoom_factor or 1.0))))
            if eff_up == 0 and eff_left == 0 and eff_zoom <= 1.005:
                return base, {
                    "reframed": False,
                    "cx": round(cx, 1),
                    "cy": round(cy, 1),
                    "shift_up": 0,
                    "shift_left": 0,
                    "zoom": 1.0,
                }

        # Gentle center-locked transform keeping full wide scene & wheels uncropped (zoom <= 1.05, up <= 90px)
        tx = (bw / 2.0) * (1.0 - eff_zoom) - float(eff_left)
        ty = cy * (1.0 - eff_zoom) - float(eff_up)
        mat = np.array([[eff_zoom, 0.0, tx], [0.0, eff_zoom, ty]], dtype=np.float32)
        warped = cv2.warpAffine(
            rgb_arr,
            mat,
            (bw, bh),
            flags=cv2.INTER_LANCZOS4,
            borderMode=cv2.BORDER_REPLICATE,
        ).astype(np.float32)

        # Feather any exposed bottom/right boundary gradually into #06150F (RGB: 6, 21, 15)
        dx_right = float(bw) * eff_zoom + tx
        dy_bottom = float(bh) * eff_zoom + ty
        xx = np.arange(bw, dtype=np.float32)[None, :]
        yy = np.arange(bh, dtype=np.float32)[:, None]

        alpha_x = np.ones((1, bw), dtype=np.float32)
        if dx_right < bw - 1.0:
            alpha_x = np.clip((dx_right - 8.0 - xx) / 220.0, 0.0, 1.0)
        alpha_y = np.ones((bh, 1), dtype=np.float32)
        if dy_bottom < bh - 1.0:
            alpha_y = np.clip((dy_bottom - 8.0 - yy) / 220.0, 0.0, 1.0)

        mask = (alpha_x * alpha_y)[:, :, None]
        bg_emerald = np.array([6.0, 21.0, 15.0], dtype=np.float32)[None, None, :]
        out_rgb = np.clip(warped * mask + bg_emerald * (1.0 - mask), 0, 255).astype(np.uint8)
        logger.info(
            "Gentle Wide Cinematic Pan applied (cx=%.0f, cy=%.0f -> shift_up=%d, shift_left=%d, zoom=%.2f)",
            cx,
            cy,
            eff_up,
            eff_left,
            eff_zoom,
        )
        return Image.fromarray(out_rgb, mode="RGB"), {
            "reframed": True,
            "cx": round(cx, 1),
            "cy": round(cy, 1),
            "shift_up": eff_up,
            "shift_left": eff_left,
            "zoom": round(eff_zoom, 3),
        }

    @staticmethod
    def find_custom_plate(output_dir: Union[str, Path], concept_index: int) -> Optional[Path]:
        """Locate a user-dropped unified AI base poster in `custom_plates/plate_{i}.*` or directly in `<episode_dir>/plate_{i}.*`."""
        base_dir = Path(output_dir)
        for search_dir in (base_dir / "custom_plates", base_dir):
            if not search_dir.exists():
                continue
            for ext in ("png", "jpg", "jpeg", "webp"):
                cand = search_dir / f"plate_{concept_index}.{ext}"
                if cand.exists() and cand.stat().st_size > 1024:
                    return cand
        return None

    @staticmethod
    def find_v3_finished_plate(output_dir: Union[str, Path], concept_index: int) -> Optional[Path]:
        """Locate a pre-rendered V3 finished master plate (`plate_{i}_V3.*`) inside custom_plates/ or episode dir."""
        base_dir = Path(output_dir)
        for search_dir in (base_dir / "custom_plates", base_dir):
            if not search_dir.exists():
                continue
            for suffix in ("_V3", "_v3"):
                for ext in ("png", "jpg", "jpeg", "webp"):
                    cand = search_dir / f"plate_{concept_index}{suffix}.{ext}"
                    if cand.exists() and cand.stat().st_size > 1024:
                        return cand
        return None

    @staticmethod
    def _fit_plate_1920x1080(
        src_path: Path,
        dst_path: Path,
        reframe_upper_left: bool = True,
        trim_letterbox: bool = True,
    ) -> Path:
        """Trim letterbox black borders when appropriate, fit 1920x1080, and optionally shift hero upper-left."""
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(src_path) as im:
            rgb = ImageOps.exif_transpose(im).convert("RGB")
            if trim_letterbox:
                arr = np.asarray(rgb)
                row_means = arr.mean(axis=(1, 2))
                h_img = len(row_means)
                top_trim = 0
                while top_trim < min(90, h_img // 5) and row_means[top_trim] < 14.0:
                    top_trim += 1
                bot_trim = h_img
                while bot_trim > max(h_img - 90, (4 * h_img) // 5) and row_means[bot_trim - 1] < 14.0:
                    bot_trim -= 1
                if top_trim > 0 or bot_trim < h_img:
                    rgb = rgb.crop((0, top_trim, rgb.width, max(top_trim + 100, bot_trim)))
            if rgb.size != (1920, 1080):
                rgb = ImageOps.fit(
                    rgb,
                    (1920, 1080),
                    method=Image.Resampling.LANCZOS,
                    centering=(0.5, 0.5),
                )
            if reframe_upper_left:
                rgb, _ = ScenePainterAgent._reframe_hero_to_upper_left(rgb)
            rgb.save(dst_path, format="JPEG", quality=94)
        return dst_path

    @staticmethod
    def _synthesize_offline_cinematic_environment(output_path: Path, concept_index: int, topic: str) -> Path:
        """Deterministic full-bleed 1920x1080 moody architectural scene for offline pytest runs."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        w, h = 1920, 1080
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

        # Palette mood per concept (gold boulevard / crimson dusk / noir amber pier)
        if concept_index == 2:
            glow_rgb = np.array([218.0, 56.0, 32.0], dtype=np.float32)
            base_rgb = np.array([12.0, 26.0, 20.0], dtype=np.float32)
        elif concept_index == 3:
            glow_rgb = np.array([212.0, 158.0, 64.0], dtype=np.float32)
            base_rgb = np.array([10.0, 24.0, 18.0], dtype=np.float32)
        else:
            glow_rgb = np.array([245.0, 188.0, 52.0], dtype=np.float32)
            base_rgb = np.array([9.0, 36.0, 26.0], dtype=np.float32)

        # Volumetric spotlight cone focused strictly in LEFT 52% fading cleanly into RIGHT 45% #050D0A obsidian-emerald
        dist = np.hypot((xx - 460.0) / 480.0, (yy - 310.0) / 360.0)
        spot = np.exp(-(dist ** 2) * 1.55)[:, :, None]
        horizon = (
            np.exp(-((yy - 540.0) / 160.0) ** 2)[:, :, None]
            * np.clip(1.0 - np.maximum(0.0, xx - 420.0) / 720.0, 0.0, 1.0)[:, :, None]
        )
        right_shadow = np.clip((xx - 998.0) / 260.0, 0.0, 1.0)[:, :, None]
        img = base_rgb[None, None, :] + glow_rgb[None, None, :] * (0.44 * spot + 0.16 * horizon)
        obsidian_emerald = np.array([5.0, 13.0, 10.0], dtype=np.float32)[None, None, :]
        img = img * (1.0 - right_shadow * 0.92) + obsidian_emerald * (right_shadow * 0.92)
        img = np.clip(img, 0, 255).astype(np.uint8)

        pil = Image.fromarray(img, mode="RGB")
        draw = ImageDraw.Draw(pil)
        # Architectural perspective lines & city silhouettes strictly inside left 52%
        for bx in range(40, 940, 110):
            bh = 190 + ((bx * 37 + concept_index * 83) % 240)
            draw.rectangle([bx, 540 - bh, bx + 78, 540], fill=(16, 44, 34), outline=(58, 92, 72), width=2)
            for wy in range(540 - bh + 18, 520, 28):
                draw.rectangle([bx + 14, wy, bx + 30, wy + 12], fill=(224, 178, 68))
                draw.rectangle([bx + 44, wy, bx + 60, wy + 12], fill=(180, 130, 46))
        # Perspective wet street reflections confined to left 52%
        for rx in range(-180, 960, 135):
            draw.line([(480, 540), (rx, 1080)], fill=(120, 96, 42), width=3)
        draw.line([(0, 540), (1020, 540)], fill=(212, 175, 55), width=2)

        arr = np.array(pil, dtype=np.int16)
        rng = np.random.default_rng(100 + concept_index)
        arr += rng.normal(0.0, 4.5, size=arr.shape).astype(np.int16)
        final = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
        final.save(output_path, format="JPEG", quality=92)
        return output_path

    @staticmethod
    def _ensure_environmental_prompt(raw_prompt: str) -> str:
        """Guarantee Left-52% Documentary Mystery stage, Right-45% #050D0A darkness, & unmanned framing."""
        p = " ".join((raw_prompt or "").split()).strip()
        if not p:
            p = "Medium-wide 35mm cinematic movie poster documentary mystery desk with classified red-stamped dossiers and warm tungsten lamp haze"
        low = p.lower()
        if "left 52%" not in low and "left half" not in low:
            p = f"{p.rstrip('. ')}, primary documentary mystery evidence composed strictly inside the LEFT 52% of the frame"
        if "right 45%" not in low and "#050d0a" not in low:
            p = f"{p.rstrip('. ')}, RIGHT 45% in deep obsidian-emerald shadow (#050D0A) for clean host compositing"
        if "unmanned" not in low or "no people" not in low:
            p = f"{p.rstrip('. ')}, completely unmanned still life, no people, no hands"
        if "no text" not in low and "zero text" not in low:
            p = f"{p.rstrip('. ')}, photorealistic, 8k, no text, no watermarks"
        return p

    @staticmethod
    def _rank_documentary_inserts(paths: Sequence[Union[str, Path]]) -> List[Path]:
        """Rank real documentary images by mystery/storytelling curiosity value (founders/memos/news first, standalone cars/phones last)."""
        seen: set[str] = set()
        valid: List[Path] = []
        img_exts = {".jpg", ".jpeg", ".png", ".webp"}
        for raw in paths:
            if not raw:
                continue
            p = Path(raw)
            try:
                if not p.exists() or not p.is_file() or p.suffix.lower() not in img_exts:
                    continue
                if p.stat().st_size < 4_000:
                    continue
                key = str(p.resolve()).lower()
                if key not in seen:
                    seen.add(key)
                    valid.append(p)
            except (PermissionError, OSError):
                continue

        def _score(p: Path) -> Tuple[int, int, str]:
            name_l = p.name.lower()
            is_tier1 = any(
                k in name_l
                for k in (
                    "founding", "team", "platform", "acquisition", "wait", "launching",
                    "symbian", "defeat", "tops", "news", "archive", "downtown", "los_angeles",
                    "zaikai", "kawashima", "elop", "jobs", "ollila", "advert", "memo", "report",
                )
            )
            is_standalone = any(
                k in name_l
                for k in ("civic", "dream 305", "super cub 1959", "1011", "5110", "toyopet", "check_", "animation")
            )
            tier = 0 if is_tier1 else (2 if is_standalone else 1)
            return (tier, 0 if p.suffix.lower() in {".jpg", ".jpeg"} else 1, name_l)

        valid.sort(key=_score)
        return valid

    @staticmethod
    def _collect_inserts_images(
        episode_inserts_dir: Optional[Union[str, Path, Sequence[Union[str, Path]]]] = None,
        archival_files: Optional[Sequence[Union[str, Path]]] = None,
        episode_topic: str = "",
    ) -> List[Path]:
        """Collect documentary insert images safely from directory path, explicit file list, or sibling folders."""
        raw_candidates: List[Union[str, Path]] = list(archival_files or [])
        if isinstance(episode_inserts_dir, (list, tuple)):
            raw_candidates.extend(episode_inserts_dir)
        elif episode_inserts_dir:
            d_path = Path(episode_inserts_dir)
            try:
                if d_path.is_file():
                    raw_candidates.append(d_path)
                elif d_path.exists() and d_path.is_dir():
                    for item in sorted(d_path.rglob("*")):
                        if item.is_file():
                            raw_candidates.append(item)
            except (PermissionError, OSError):
                pass

        ranked = ScenePainterAgent._rank_documentary_inserts(raw_candidates)
        if ranked:
            return ranked

        # Optional auto-probe in workspace Channel Videos sibling inserts folder if topic matches
        try:
            cv_root = Path(r"C:\Users\YahyaGaberTAQAHoldin\OneDrive - TAQA Arabia\AG Projects\Channel Videos")
            if episode_topic and cv_root.exists():
                tok = next((w.lower() for w in episode_topic.split() if len(w) >= 4 and w.isascii()), "")
                if tok:
                    ep_num_dir: Optional[Path] = None
                    for sub in sorted(cv_root.iterdir()):
                        if sub.is_dir() and tok in sub.name.lower():
                            ep_num_dir = sub
                            break
                    if ep_num_dir is not None:
                        import re as _re
                        m = _re.match(r"^e(?:p)?0*(\d+)\b", ep_num_dir.name, _re.IGNORECASE)
                        if m:
                            pat = _re.compile(rf"^e(?:p)?0*{m.group(1)}\b.*insert", _re.IGNORECASE)
                            for sub in sorted(cv_root.iterdir()):
                                if sub.is_dir() and pat.match(sub.name):
                                    found = [p for p in sorted(sub.rglob("*")) if p.is_file()]
                                    ranked = ScenePainterAgent._rank_documentary_inserts(found)
                                    if ranked:
                                        return ranked
        except (PermissionError, OSError):
            pass
        return []

    @staticmethod
    def _silver_gelatin_darkroom_grade(img_rgb: Image.Image, target_w: int, max_h: int) -> Image.Image:
        """
        Retouch an archival photograph with high-contrast darkroom silver-gelatin blacks,
        warm sepia-gold highlight sheen, micro-film grain, and subtle edge burn vignette.
        """
        aspect = img_rgb.width / max(1, img_rgb.height)
        fit_w = max(140, target_w)
        fit_h = int(round(fit_w / max(0.45, min(2.1, aspect))))
        if fit_h > max_h:
            fit_h = max_h
            fit_w = max(140, int(round(fit_h * aspect)))
        # Center crop bias slightly upper-weighted so historical portraits preserve heads cleanly
        fitted = ImageOps.fit(img_rgb, (fit_w, fit_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.34))
        arr = np.asarray(fitted, dtype=np.float32)

        # Darkroom silver-gelatin luminance + warm sepia-gold highlight & deep teal-charcoal shadow
        gray = arr[:, :, 0] * 0.299 + arr[:, :, 1] * 0.587 + arr[:, :, 2] * 0.114
        norm = gray / 255.0
        # Dramatic darkroom contrast S-curve (Grade 3.5 photographic paper contrast)
        s_luma = np.clip(norm + 0.12 * (-np.sin(2.0 * np.pi * norm)), 0.0, 1.0) * 255.0
        # Blend 45% silver-gelatin tone with 55% original rich desaturated editorial color
        desat = arr * 0.52 + gray[:, :, None] * 0.48
        luma_gain = (s_luma + 6.0) / np.maximum(gray + 6.0, 12.0)
        toned = desat * np.clip(luma_gain[:, :, None], 0.65, 1.48)

        # Warm sepia/gold highlights + cool charcoal shadows
        hi_w = np.clip((s_luma - 120.0) / 135.0, 0.0, 1.0)[:, :, None]
        lo_w = np.clip((125.0 - s_luma) / 125.0, 0.0, 1.0)[:, :, None]
        toned *= 1.0 + hi_w * np.array([0.08, 0.02, -0.10], dtype=np.float32)[None, None, :]
        toned *= 1.0 + lo_w * np.array([-0.06, 0.01, 0.04], dtype=np.float32)[None, None, :]

        # Subtle darkroom edge burn & 35mm silver halide film grain
        yy, xx = np.mgrid[0:fit_h, 0:fit_w].astype(np.float32)
        radial = np.hypot((xx - fit_w * 0.5) / max(1.0, fit_w * 0.56), (yy - fit_h * 0.5) / max(1.0, fit_h * 0.56))
        edge_burn = 1.0 - 0.30 * np.clip((radial - 0.55) / 0.65, 0.0, 1.0)
        rng = np.random.default_rng(int(fit_w * 31 + fit_h * 17))
        grain = rng.normal(0.0, 3.6, size=(fit_h, fit_w, 1)).astype(np.float32)
        out = np.clip(toned * edge_burn[:, :, None] + grain, 0.0, 255.0).astype(np.uint8)
        return Image.fromarray(out, mode="RGB")

    @staticmethod
    def _mount_deckled_archival_card(photo_rgb: Image.Image, border_px: int = 14, seed: int = 1) -> Image.Image:
        """Frame a darkroom photo on warm aged cream archival paper with organically torn deckled perimeter."""
        pw, ph = photo_rgb.size
        cw, ch = pw + border_px * 2, ph + border_px * 2
        card = Image.new("RGBA", (cw, ch), (228, 220, 198, 255))
        card.paste(photo_rgb.convert("RGBA"), (border_px, border_px))

        # Slight paper grain across aged border + fine photographic print hairline frame
        arr = np.array(card, dtype=np.float32)
        rng = np.random.default_rng(seed + 77)
        noise = rng.normal(0.0, 4.5, size=(ch, cw, 1)).astype(np.float32)
        arr[:, :, :3] = np.clip(arr[:, :, :3] + noise, 0.0, 255.0)
        card = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
        draw = ImageDraw.Draw(card)
        draw.rectangle([border_px - 1, border_px - 1, border_px + pw, border_px + ph], outline=(58, 52, 42, 220), width=2)

        # Build deckled torn-edge polygon alpha mask so print never looks like a rigid digital rectangle
        mask = Image.new("L", (cw, ch), 0)
        pts: List[Tuple[float, float]] = []
        steps_x = max(14, cw // 22)
        steps_y = max(10, ch // 22)
        m_pad = 3.0
        for i in range(steps_x + 1):
            t = i / float(steps_x)
            jitter = 2.2 * math.sin(t * 23.0 + seed) + float(rng.uniform(-1.6, 1.6))
            pts.append((t * (cw - 2 * m_pad) + m_pad, max(0.5, m_pad + jitter)))
        for i in range(1, steps_y + 1):
            t = i / float(steps_y)
            jitter = 2.2 * math.cos(t * 19.0 + seed * 2) + float(rng.uniform(-1.6, 1.6))
            pts.append((min(cw - 0.5, cw - m_pad + jitter), t * (ch - 2 * m_pad) + m_pad))
        for i in range(steps_x - 1, -1, -1):
            t = i / float(steps_x)
            jitter = 2.2 * math.sin(t * 21.0 + seed * 3) + float(rng.uniform(-1.6, 1.6))
            pts.append((t * (cw - 2 * m_pad) + m_pad, min(ch - 0.5, ch - m_pad + jitter)))
        for i in range(steps_y - 1, 0, -1):
            t = i / float(steps_y)
            jitter = 2.2 * math.cos(t * 17.0 + seed * 4) + float(rng.uniform(-1.6, 1.6))
            pts.append((max(0.5, m_pad + jitter), t * (ch - 2 * m_pad) + m_pad))
        ImageDraw.Draw(mask).polygon(pts, fill=255)
        card.putalpha(mask.filter(ImageFilter.GaussianBlur(0.5)))
        return card

    @staticmethod
    def _composite_shadowed_card(
        canvas_rgba: Image.Image,
        card_rgba: Image.Image,
        center_xy: Tuple[int, int],
        angle_deg: float,
    ) -> Tuple[Tuple[int, int], Tuple[int, int]]:
        """Composite a tilted archival photo card with realistic ambient shadow & return pin anchor coords."""
        rotated = card_rgba.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
        rw, rh = rotated.size
        px = int(center_xy[0] - rw // 2)
        py = int(center_xy[1] - rh // 2)

        alpha = rotated.getchannel("A")
        shadow = Image.new("RGBA", (rw, rh), (3, 8, 6, 205))
        shadow.putalpha(alpha.point(lambda a: int(a * 0.78)))
        shadow = shadow.filter(ImageFilter.GaussianBlur(16))
        canvas_rgba.alpha_composite(shadow, (px + 12, py + 16))
        canvas_rgba.alpha_composite(rotated, (px, py))

        # Top-center pin coordinate & inner focal center for forensic yarn/circle overlays
        rad = math.radians(-angle_deg)
        pin_dx = int(round(math.sin(rad) * (rh * 0.36)))
        pin_dy = int(round(-math.cos(rad) * (rh * 0.36)))
        pin_xy = (center_xy[0] + pin_dx, center_xy[1] + pin_dy)
        return pin_xy, center_xy

    @staticmethod
    def _draw_forensic_overlays(
        canvas_rgba: Image.Image,
        anchors: List[Tuple[Tuple[int, int], Tuple[int, int]]],
        concept_index: int,
        stamp_text: str = "CONFIDENTIAL",
    ) -> None:
        """Render taut crimson forensic thread, pushpins, yellow highlighter / red circle & stamp."""
        w, h = canvas_rgba.size
        overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        # 1) Forensic red yarn connecting two archival cards with subtle natural catenary sag
        if len(anchors) >= 2:
            (p1x, p1y), _c1 = anchors[0]
            (p2x, p2y), _c2 = anchors[1]
            # Draw quadratic bezier string + drop shadow beneath yarn
            sag = 26.0
            mid_x = (p1x + p2x) * 0.5
            mid_y = (p1y + p2y) * 0.5 + sag
            pts_thread: List[Tuple[float, float]] = []
            for i in range(36):
                t = i / 35.0
                xt = (1 - t) ** 2 * p1x + 2 * (1 - t) * t * mid_x + t ** 2 * p2x
                yt = (1 - t) ** 2 * p1y + 2 * (1 - t) * t * mid_y + t ** 2 * p2y
                pts_thread.append((xt, yt))
            sh_pts = [(x + 4, y + 7) for x, y in pts_thread]
            draw.line(sh_pts, fill=(4, 6, 5, 165), width=6)
            draw.line(pts_thread, fill=(216, 28, 32, 240), width=4)
            draw.line([(x, y - 1) for x, y in pts_thread], fill=(255, 130, 125, 130), width=1)

        # 2) Concept-specific forensic investigative accents (STRICTLY upper/mid Left 52%, y <= 600)
        if concept_index == 1 and len(anchors) >= 1:
            # Translucent glowing yellow forensic highlighter sweep near lower edge of Primary Photo A
            _p1, (c1x, c1y) = anchors[0]
            hl_pts = [
                (max(45, c1x - 165), min(565, c1y + 62)),
                (min(960, c1x + 150), min(555, c1y + 52)),
                (min(960, c1x + 144), min(595, c1y + 84)),
                (max(45, c1x - 170), min(605, c1y + 92)),
            ]
            draw.polygon(hl_pts, fill=(250, 204, 21, 92))
        elif concept_index == 2 and len(anchors) >= 1:
            # Hand-drawn crimson wax-pencil circle around focal evidence + angled CONFIDENTIAL rubber stamp
            _p1, (c1x, c1y) = anchors[0]
            rx, ry = 138, 108
            for offset, width_px, alpha_v in ((0, 6, 225), (4, 3, 145)):
                draw.arc(
                    [c1x - rx + offset, c1y - ry - offset, c1x + rx - offset, c1y + ry + offset],
                    start=12,
                    end=352,
                    fill=(232, 34, 34, alpha_v),
                    width=width_px,
                )
            # Angled worn-ink crimson rubber stamp near overlap bridge
            stamp_layer = Image.new("RGBA", (360, 110), (0, 0, 0, 0))
            s_draw = ImageDraw.Draw(stamp_layer)
            s_draw.rounded_rectangle([8, 8, 352, 102], radius=10, outline=(220, 32, 32, 215), width=6)
            s_draw.rounded_rectangle([16, 16, 344, 94], radius=6, outline=(220, 32, 32, 165), width=2)
            font_obj: Any = None
            for fp in (r"C:\Windows\Fonts\impact.ttf", r"C:\Windows\Fonts\arialbd.ttf"):
                if Path(fp).exists():
                    try:
                        font_obj = ImageFont.truetype(fp, 40)
                        break
                    except OSError:
                        pass
            if font_obj is None:
                font_obj = ImageFont.load_default()
            clean_stamp = (stamp_text or "CONFIDENTIAL").strip()[:16].upper()
            bbox = s_draw.textbbox((0, 0), clean_stamp, font=font_obj)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            s_draw.text(((360 - tw) // 2, (110 - th) // 2 - 4), clean_stamp, fill=(224, 34, 34, 220), font=font_obj)
            # Slight rubber-ink distress speckle
            s_arr = np.array(stamp_layer)
            rng_s = np.random.default_rng(59)
            speck = rng_s.random(size=s_arr.shape[:2]) < 0.14
            s_arr[:, :, 3] = np.where(speck, (s_arr[:, :, 3] * 0.38).astype(np.uint8), s_arr[:, :, 3])
            stamp_rot = Image.fromarray(s_arr, mode="RGBA").rotate(14, resample=Image.Resampling.BICUBIC, expand=True)
            sx = min(580, max(120, c1x + 55))
            sy = min(460, max(75, c1y + 40))
            overlay.alpha_composite(stamp_rot, (sx, sy))

        # 3) Metallic crimson/brass 3D pushpin heads on each card top
        for (px, py), _center in anchors:
            draw.ellipse([px - 12, py - 10, px + 14, py + 16], fill=(4, 8, 6, 180))
            draw.ellipse([px - 10, py - 10, px + 10, py + 10], fill=(188, 24, 28, 255), outline=(250, 204, 21, 245), width=3)
            draw.ellipse([px - 4, py - 5, px + 1, py], fill=(255, 228, 175, 235))

        canvas_rgba.alpha_composite(overlay)

    def build_documentary_mystery_scene(
        self,
        concept: Dict[str, Any],
        episode_inserts_dir: Optional[Union[str, Path, Sequence[Union[str, Path]]]] = None,
        out_path: Union[str, Path] = "mystery_scene.jpg",
        base_backdrop_path: Optional[Path] = None,
        concept_index: int = 1,
        episode_topic: str = "",
        archival_files: Optional[Sequence[Union[str, Path]]] = None,
    ) -> Dict[str, Any]:
        """
        Synthesize a Netflix 'Dirty Money' / Al-Daheeh Documentary Mystery tableau by darkroom-retouching
        real episode Inserts (or historical Wikimedia archives) onto an obsidian-emerald investigation board
        with deckled archival borders, taut crimson forensic yarn, rubber stamps, and spotlights.
        """
        dst = Path(out_path)
        dst.parent.mkdir(parents=True, exist_ok=True)
        eff_topic = str(episode_topic or concept.get("episode_topic") or "Business Investigation").strip()
        is_offline = bool(
            getattr(getattr(self.api_handler, "rate_limiter", None), "test_mode", False)
            or os.environ.get("PYTEST_CURRENT_TEST")
        )

        # 1) Discover real documentary stills from episode_inserts_dir / archival_files (or Wikimedia online)
        inserts = self._collect_inserts_images(
            episode_inserts_dir=episode_inserts_dir,
            archival_files=archival_files,
            episode_topic=eff_topic,
        )
        if not inserts and not is_offline:
            focus_hint = str(concept.get("archival_photo_focus") or "").strip()
            queries = [
                q for q in (
                    f"{focus_hint} historical photograph" if focus_hint else "",
                    f"{eff_topic} founder historical portrait archive",
                    f"{eff_topic} newspaper headquarters archive",
                ) if q
            ]
            try:
                wiki_photos = self.asset_hunter.fetch_high_res_subject_photos(
                    queries=queries, topic=eff_topic, min_width=900, max_photos=4
                )
                inserts = self._rank_documentary_inserts(wiki_photos)
            except Exception as exc:
                logger.debug("Documentary Wikimedia insert lookup skipped: %s", exc)

        # 2) Prepare 1920x1080 moody investigation backdrop (use AI mystery room plate if passed, else procedural)
        if base_backdrop_path and Path(base_backdrop_path).exists():
            with Image.open(base_backdrop_path) as bim:
                base_rgb = ImageOps.fit(ImageOps.exif_transpose(bim).convert("RGB"), (1920, 1080), method=Image.Resampling.LANCZOS)
        else:
            tmp_bg = dst.parent / f".tmp_mystery_bg_{concept_index}.jpg"
            self._synthesize_offline_cinematic_environment(tmp_bg, concept_index, eff_topic)
            with Image.open(tmp_bg) as bim:
                base_rgb = bim.convert("RGB")
            try:
                tmp_bg.unlink(missing_ok=True)
            except OSError:
                pass

        # Apply subtle shallow-DOF darkroom bokeh + vignette so pinned archival cards pop in 3D relief
        # and any incidental room contours recede naturally into atmospheric bokeh.
        base_rgb = base_rgb.filter(ImageFilter.GaussianBlur(radius=6.0))
        b_arr = np.asarray(base_rgb, dtype=np.float32)
        yy_g, xx_g = np.mgrid[0:1080, 0:1920].astype(np.float32)
        board_spot = np.exp(-(((xx_g - 480.0) / 520.0) ** 2 + ((yy_g - 310.0) / 360.0) ** 2))[:, :, None]
        b_arr = np.clip(b_arr * (0.44 + 0.46 * board_spot), 0.0, 255.0).astype(np.uint8)
        canvas = Image.fromarray(b_arr, mode="RGB").convert("RGBA")

        # 3) Deduplicate near-identical archival variants (_crop / numbered copies) and pick 2 distinct inserts per Concept
        import re as _re_dup

        def _norm_insert_key(pth: Path) -> str:
            s = _re_dup.sub(r"(_crop|-crop|\bcrop\b|_edit|-edit|_\d+|-\d+|\s+\d+$)", "", pth.stem.lower())
            return _re_dup.sub(r"[^a-z0-9\u0600-\u06FF]+", "", s)

        dedup_inserts: List[Path] = []
        seen_keys: List[str] = []
        for ins_cand in inserts:
            k_cand = _norm_insert_key(ins_cand)
            if k_cand and any(k_cand == sk or k_cand in sk or sk in k_cand for sk in seen_keys):
                continue
            seen_keys.append(k_cand)
            dedup_inserts.append(ins_cand)
        if not dedup_inserts:
            dedup_inserts = list(inserts)

        used_names: List[str] = []
        anchors: List[Tuple[Tuple[int, int], Tuple[int, int]]] = []
        if dedup_inserts:
            total = len(dedup_inserts)
            idx_a = ((concept_index - 1) * 2) % total
            idx_b = ((concept_index - 1) * 2 + 1) % total
            selected = [dedup_inserts[idx_a]] if total == 1 else [dedup_inserts[idx_a], dedup_inserts[idx_b]]

            # Layout strictly in LEFT 54% upper-mid evidence window (y=55..590) ABOVE bottom typography slab
            layout_slots = {
                1: [((330, 295), 500, 370, -4.5), ((735, 345), 410, 320, 5.2)],
                2: [((345, 305), 510, 375, 4.0), ((755, 290), 395, 310, -5.8)],
                3: [((340, 290), 495, 365, -3.2), ((745, 330), 420, 330, 4.4)],
            }[concept_index if concept_index in (1, 2, 3) else 1]

            for s_idx, ins_path in enumerate(selected):
                center_xy, tgt_w, max_h, angle = layout_slots[s_idx]
                try:
                    with Image.open(ins_path) as pim:
                        p_rgb = ImageOps.exif_transpose(pim).convert("RGB")
                    graded = self._silver_gelatin_darkroom_grade(p_rgb, target_w=tgt_w, max_h=max_h)
                    card = self._mount_deckled_archival_card(graded, border_px=13, seed=concept_index * 19 + s_idx)
                    anchor = self._composite_shadowed_card(canvas, card, center_xy=center_xy, angle_deg=angle)
                    anchors.append(anchor)
                    used_names.append(ins_path.name)
                except Exception as exc:
                    logger.warning("Skipping unreadable insert photo %s: %s", ins_path.name, exc)

        # 4) Forensic investigation overlays (crimson yarn, pushpins, highlighter/circle/stamp)
        stamp_label = str(concept.get("forensic_stamp_text") or "CONFIDENTIAL")
        self._draw_forensic_overlays(canvas, anchors, concept_index=concept_index, stamp_text=stamp_label)

        # 5) Optical spotlight haze + Right-45% #050D0A darkroom fade + Bottom-Left typography floor vignette
        c_arr = np.asarray(canvas.convert("RGB"), dtype=np.float32)
        top_spot = np.exp(-(((xx_g - 460.0) / 560.0) ** 2 + ((yy_g - 240.0) / 380.0) ** 2))[:, :, None]
        if concept_index == 2:
            ray_tint = np.array([255.0, 120.0, 96.0], dtype=np.float32)[None, None, :]
        else:
            ray_tint = np.array([255.0, 204.0, 128.0], dtype=np.float32)[None, None, :]
        c_arr = np.clip(c_arr + ray_tint * (0.09 * top_spot), 0.0, 255.0)

        right_mask = np.clip((xx_g - 1020.0) / 320.0, 0.0, 1.0)[:, :, None]
        obsidian = np.array([5.0, 13.0, 10.0], dtype=np.float32)[None, None, :]
        c_arr = c_arr * (1.0 - right_mask * 0.90) + obsidian * (right_mask * 0.90)

        # Subtle bottom-left floor vignette from y=640 downwards for sharp mobile Arabic legibility
        bot_mask = (np.clip((yy_g - 620.0) / 320.0, 0.0, 1.0) * np.clip((1180.0 - xx_g) / 350.0, 0.0, 1.0))[:, :, None]
        c_arr = c_arr * (1.0 - bot_mask * 0.42)

        final_rgb = Image.fromarray(np.clip(c_arr, 0.0, 255.0).astype(np.uint8), mode="RGB")
        final_rgb.save(dst, format="JPEG", quality=94)
        qc = self.inspect_plate_quality(dst)
        return {
            "scene_path": str(dst),
            "z0_source": "documentary_mystery_collage" if used_names else "documentary_mystery_backdrop",
            "used_inserts": used_names,
            "quality_gate": qc,
        }

    def paint_scene_plate(
        self,
        concept: Dict[str, Any],
        concept_index: int,
        output_dir: Path,
        episode_topic: str = "",
        force_regenerate: bool = False,
        override_prompt: Optional[str] = None,
        episode_inserts_dir: Optional[Union[str, Path]] = None,
        archival_files: Optional[Sequence[Union[str, Path]]] = None,
    ) -> Dict[str, Any]:
        """Generate/acquire & build a FULL-BLEED 1920x1080 Documentary Mystery scene plate (ZERO rembg cutout stickers)."""
        out_root = Path(output_dir)
        out_root.mkdir(parents=True, exist_ok=True)
        plate_target = out_root / f"flux_scene_{concept_index}.jpg"

        if not force_regenerate:
            # 1) Check user HITL custom Nano Banana Pro unified poster drop first
            cand = self.find_custom_plate(out_root, concept_index)
            if cand is not None:
                self._fit_plate_1920x1080(
                    cand,
                    plate_target,
                    reframe_upper_left=False,
                    trim_letterbox=False,
                )
                qc = self.inspect_plate_quality(plate_target)
                logger.info(
                    "Loaded HITL custom unified poster %s (QC passed=%s): %s",
                    cand.name,
                    qc["passed"],
                    qc["reason"],
                )
                return {
                    "scene_path": str(plate_target),
                    "z0_source": "nano_banana_custom_plate",
                    "is_unified_poster": True,
                    "custom_plate_source": str(cand),
                    "quality_gate": qc,
                }

            # 2) Respect pre-supplied valid plate on disk if not a legacy rembg cutout
            existing = str(concept.get("subject_photo_path") or "").strip()
            if existing and Path(existing).exists() and "_cutout" not in existing.lower():
                self._fit_plate_1920x1080(Path(existing), plate_target)
                qc = self.inspect_plate_quality(plate_target)
                if qc["passed"]:
                    return {
                        "scene_path": str(plate_target),
                        "z0_source": str(concept.get("z0_source") or "existing_plate"),
                        "quality_gate": qc,
                    }

        is_offline = bool(
            getattr(getattr(self.api_handler, "rate_limiter", None), "test_mode", False)
            or os.environ.get("PYTEST_CURRENT_TEST")
        )
        base_raw = override_prompt or str(concept.get("scene_environment_prompt") or concept.get("nano_banana_pro_prompt") or "")
        env_prompt = self._ensure_environmental_prompt(base_raw)
        still_life_guard = "unmanned documentary scene, zero people, zero faces, zero text"
        if "no people" not in env_prompt.lower():
            env_prompt = f"{env_prompt.rstrip('. ')}, {still_life_guard}."

        has_gemini_key = bool(os.getenv("GEMINI_API_KEY") or getattr(self.api_handler, "api_key", ""))
        if not has_gemini_key and not is_offline:
            logger.warning(
                "GEMINI_API_KEY is missing; live Gemini/Nano-Banana image generation may fall back to free/local plate."
            )

        ai_backdrop_path: Optional[Path] = None
        # 3) Live 1920x1080 atmospheric action/paradox base generation (Gemini Nano Banana -> Free Flux Engine)
        if not is_offline and hasattr(self.api_handler, "generate_image_call"):
            seed_salt = ":regen" if force_regenerate else ""
            base_seed = (
                int(hashlib.md5(f"{episode_topic}:{concept_index}{seed_salt}:{env_prompt}".encode("utf-8")).hexdigest()[:6], 16)
                % 85000
                + 10000
                + concept_index * 193
            )
            best_qc: Optional[Dict[str, Any]] = None
            best_score = -1.0
            best_bytes: Optional[bytes] = None
            attempt_prompts = [
                (base_seed, env_prompt),
                (
                    base_seed + 317,
                    f"Wide-angle 28mm cinematic movie poster documentary mystery desk staging visual story conflict strictly inside the LEFT 52% of the frame, "
                    f"{env_prompt.rstrip('. ')}, sweeping RIGHT 45% into deep obsidian-emerald darkness (#050D0A), completely unmanned still life, no people, no text, no watermarks",
                ),
            ]
            for att_idx, (seed_val, att_prompt) in enumerate(attempt_prompts, 1):
                img_bytes = self.api_handler.generate_image_call(
                    prompt=att_prompt,
                    model=ModelTier.NANO_BANANA_PRO.value,
                    aspect_ratio="16:9",
                    seed=seed_val,
                )
                if not img_bytes or len(img_bytes) <= 15_000:
                    continue
                cand_path = out_root / f"_cand_scene_{concept_index}_{att_idx}.jpg"
                cand_path.write_bytes(img_bytes)
                self._fit_plate_1920x1080(cand_path, plate_target)
                try:
                    cand_path.unlink(missing_ok=True)
                except OSError:
                    pass
                qc = self.inspect_plate_quality(plate_target)
                cand_score = (
                    float(qc.get("ul_brightness", 0.0)) * 0.45
                    + float(qc.get("ul_edge_density", 0.0)) * 1200.0
                    + min(100.0, float(qc.get("laplacian_var", 0.0))) * 0.25
                )
                if best_qc is None or cand_score > best_score:
                    best_qc = qc
                    best_score = cand_score
                    best_bytes = plate_target.read_bytes()
                logger.info(
                    "ScenePainterAgent Concept %d attempt %d/2 (seed=%d): passed=%s (lap=%.1f, ul_b=%.1f, ul_e=%.3f, sat=%.1f) — %s",
                    concept_index,
                    att_idx,
                    seed_val,
                    qc["passed"],
                    qc["laplacian_var"],
                    qc.get("ul_brightness", 0.0),
                    qc.get("ul_edge_density", 0.0),
                    qc["mean_saturation"],
                    qc["reason"],
                )
                if qc["passed"]:
                    ai_backdrop_path = plate_target
                    break

            if ai_backdrop_path is None and best_bytes is not None:
                plate_target.write_bytes(best_bytes)
                ai_backdrop_path = plate_target

        # 4) Composite real Episode Documentary Inserts / Archival Conspiracy Collage onto Mystery Scene
        eff_inserts_dir = episode_inserts_dir or concept.get("episode_inserts_dir")
        eff_archival = archival_files or concept.get("episode_archival_inserts")
        found_inserts = self._collect_inserts_images(
            episode_inserts_dir=eff_inserts_dir,
            archival_files=eff_archival,
            episode_topic=episode_topic,
        )
        if found_inserts or (not is_offline and ai_backdrop_path is None):
            mystery_res = self.build_documentary_mystery_scene(
                concept=concept,
                episode_inserts_dir=eff_inserts_dir,
                out_path=plate_target,
                base_backdrop_path=ai_backdrop_path,
                concept_index=concept_index,
                episode_topic=episode_topic,
                archival_files=found_inserts,
            )
            if mystery_res.get("used_inserts"):
                logger.info(
                    "ScenePainterAgent built Documentary Mystery Scene for Concept %d using real Inserts: %s",
                    concept_index,
                    ", ".join(mystery_res["used_inserts"]),
                )
                return mystery_res

        if ai_backdrop_path is not None and ai_backdrop_path.exists():
            qc = self.inspect_plate_quality(plate_target)
            return {
                "scene_path": str(plate_target),
                "z0_source": "free_flux_engine" if qc.get("passed") else "free_flux_engine_soft_qc",
                "quality_gate": qc,
            }

        # 5) Offline / Pytest full-bleed atmospheric environment synthesis
        self._synthesize_offline_cinematic_environment(plate_target, concept_index, episode_topic)
        qc = self.inspect_plate_quality(plate_target)
        return {
            "scene_path": str(plate_target),
            "z0_source": "offline_cinematic_plate",
            "quality_gate": qc,
        }
