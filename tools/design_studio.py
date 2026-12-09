"""Design Studio: 4-Stage Compositing Pipeline (Nano Banana Pro Pipeline).

Powered by:
- Nano Banana Pro ('gemini-3-pro-image'): 4K scene generation & transparent PNG asset isolation.
- Nano Banana 2 ('gemini-3.1-flash-image'): Rapid carousel drafts & ideation.
- Local Reference Compositing: Character-consistent relighting & dual-rim chiaroscuro.
- Arabic Typography Engine: Vector-crisp shaped Arabic (arabic_reshaper + python-bidi).
- Broadcast Finishing Touches: 1px alpha choke, filmic S-curve, Teal/Gold grade, 1.5% Gaussian grain.
"""

from __future__ import annotations

import atexit
import base64
import html
import io
import logging
import math
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import arabic_reshaper
from bidi.algorithm import get_display
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import requests

from core.api_handler import GeminiAPIHandler, ModelTier

logger = logging.getLogger("studio.tools.design_studio")

# Default Brand Color Palette
BRAND_PALETTE: Dict[str, Tuple[int, int, int]] = {
    "command_navy": (10, 17, 40),          # #0A1128 - Deep luxury backdrop
    "slate_card": (15, 23, 42),            # #0F172A - Secondary container & panels
    "corporate_border": (30, 41, 59),      # #1E293B - Card strokes & dividers
    "executive_gold": (245, 158, 11),      # #F59E0B - Key metric highlights & badges
    "amber_glow": (217, 119, 6),           # #D97706 - Frame borders & rim light
    "forensic_crimson": (220, 38, 38),     # #DC2626 - Operating loss redline boxes
    "pure_white": (255, 255, 255),         # #FFFFFF - Primary typography
    "muted_slate": (148, 163, 184),        # #94A3B8 - Subtitles and dockets
    "paper_ivory": (248, 250, 252),        # #F8FAFC - High-contrast document card
    "dark_charcoal": (18, 18, 24),         # #121218 - Studio set wall
}


_RESHAPER = arabic_reshaper.ArabicReshaper(
    configuration={
        "use_unshaped_instead_of_isolated": True,
        "delete_harakat": False,
        "support_ligatures": True,
    }
)
_ARABIC_RESHAPER = _RESHAPER


def safe_arabic_text(text: str) -> str:
    """Reshape and reorder Arabic text without losing isolated letters like 'و' and 'ك'."""
    if not text:
        return ""
    try:
        return get_display(_RESHAPER.reshape(str(text)))
    except Exception:
        return str(text)


def _ensure_broadcast_arabic_fonts() -> Path:
    font_dir = Path("./assets/fonts")
    font_dir.mkdir(parents=True, exist_ok=True)
    font_urls = {
        "Cairo-Black.ttf": "https://github.com/google/fonts/raw/main/ofl/cairo/static/Cairo-Black.ttf",
        "Cairo-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/cairo/static/Cairo-Bold.ttf",
    }
    for fname, url in font_urls.items():
        fpath = font_dir / fname
        if not fpath.exists() or fpath.stat().st_size < 10000:
            try:
                resp = requests.get(url, timeout=15)
                if resp.status_code == 200:
                    fpath.write_bytes(resp.content)
                    logger.info("Downloaded broadcast Arabic font: %s", fpath)
            except Exception as exc:
                logger.warning("Failed downloading font %s: %s", fname, exc)
    return font_dir


def get_system_font(
    font_name: str = "Cairo-Black.ttf",
    size: int = 72,
    fallback_fonts: Optional[List[str]] = None,
) -> ImageFont.FreeTypeFont:
    font_dir = _ensure_broadcast_arabic_fonts()
    name_map = {
        "segoeuib.ttf": "Cairo-Black.ttf",
        "tahomabd.ttf": "Cairo-Bold.ttf",
        "tahoma.ttf": "Cairo-Bold.ttf",
    }
    mapped_primary = name_map.get(font_name.lower(), font_name)
    fallbacks = fallback_fonts or [
        "Cairo-Black.ttf",
        "Cairo-Bold.ttf",
        "segoeuib.ttf",
        "tahomabd.ttf",
        "arialbd.ttf",
    ]
    search_paths = [font_dir, Path("C:/Windows/Fonts")]
    candidates = [mapped_primary] + [f for f in fallbacks if f != mapped_primary]
    for candidate in candidates:
        for base in search_paths:
            fp = base / candidate
            if fp.exists():
                try:
                    return ImageFont.truetype(str(fp), size)
                except Exception:
                    pass
    return ImageFont.load_default()


# ==============================================================================
# STAGE 1: nanobanana_generate()
# ==============================================================================

def _synthesize_documentary_studio_plate(width: int, height: int, prompt: str) -> Image.Image:
    """Synthesize a Bloomberg/Atheer financial documentary studio environment plate."""
    # 1. Deep Imperial Emerald (13, 59, 42) to Obsidian Slate (8, 16, 13) studio base
    cx, cy = int(width * 0.40), int(height * 0.46)
    max_dist = math.hypot(width, height) * 0.62
    base_center = np.array([13.0, 59.0, 42.0], dtype=np.float32)
    base_edge = np.array([8.0, 16.0, 13.0], dtype=np.float32)
    y_coords, x_coords = np.ogrid[:height, :width]
    dist_from_center = np.sqrt((x_coords - cx) ** 2 + (y_coords - cy) ** 2)
    norm_dist = np.clip(dist_from_center / max(1.0, max_dist), 0.0, 1.0)[:, :, np.newaxis]
    studio_arr = base_center * (1.0 - norm_dist) + base_edge * norm_dist

    # Optional subtle studio room depth texture if filmed background plate exists
    prompt_low = prompt.lower()
    prefer_wide = any(
        k in prompt_low for k in ("trading", "twilight", "headquarters", "wide", "crash", "bloomberg", "boardroom")
    )
    studio_candidates = (
        [
            Path("media/backgrounds/el_daheeh_style_executive_wide_4k.jpg"),
            Path("media/backgrounds/el_daheeh_style_study_bokeh_4k.jpg"),
            Path("media/backgrounds/room_corner_3_zoom10.jpg"),
        ]
        if prefer_wide
        else [
            Path("media/backgrounds/el_daheeh_style_study_bokeh_4k.jpg"),
            Path("media/backgrounds/el_daheeh_style_executive_wide_4k.jpg"),
            Path("media/backgrounds/room_corner_3_zoom10.jpg"),
        ]
    )
    chosen_plate = next((p for p in studio_candidates if p.exists()), None)
    if chosen_plate is not None:
        try:
            plate = Image.open(chosen_plate).convert("RGB")
            scale = max(width / max(1, plate.width), height / max(1, plate.height))
            rw, rh = int(plate.width * scale), int(plate.height * scale)
            plate = plate.resize((rw, rh), Image.Resampling.LANCZOS)
            left_c = (rw - width) // 2
            top_c = (rh - height) // 2
            plate = plate.crop((left_c, top_c, left_c + width, top_c + height))
            plate = plate.filter(ImageFilter.GaussianBlur(radius=6.0))
            plate_arr = np.array(plate, dtype=np.float32)
            # Subtle photographic bokeh blended gently into the Imperial Emerald base
            studio_arr = np.clip(studio_arr * 0.78 + plate_arr * 0.22, 0, 255)
        except Exception as exc:
            logger.warning("Studio plate blend skipped (%s)", exc)

    base_rgba = Image.fromarray(np.clip(studio_arr, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

    # 2. Architectural Perspective Grid (1px lines at ~18% opacity -> alpha=46)
    grid_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid_layer)
    grid_col = (140, 210, 180, 46)
    vp_x, vp_y = int(width * 0.56), int(height * 0.45)

    # Radial architectural rays from studio vanishing horizon
    edge_targets = (
        [(int(width * r), 0) for r in (0.0, 0.18, 0.36, 0.56, 0.78, 1.0)]
        + [(int(width * r), height - 1) for r in (0.0, 0.18, 0.36, 0.56, 0.78, 1.0)]
        + [(0, int(height * r)) for r in (0.20, 0.45, 0.72)]
        + [(width - 1, int(height * r)) for r in (0.20, 0.45, 0.72)]
    )
    for tx, ty in edge_targets:
        gd.line([(vp_x, vp_y), (tx, ty)], fill=grid_col, width=1)

    # Vertical architectural mullions and perspective horizontals
    for rx in (0.08, 0.18, 0.30, 0.43, 0.56, 0.70, 0.84, 0.94):
        px = int(width * rx)
        gd.line([(px, 0), (px, height - 1)], fill=(140, 210, 180, 38), width=1)
    for ry in (0.14, 0.29, 0.45, 0.62, 0.79, 0.91):
        py = int(height * ry)
        gd.line([(0, py), (width - 1, py)], fill=(140, 210, 180, 38), width=1)

    base_rgba = Image.alpha_composite(base_rgba, grid_layer)

    # 3. Glowing Rising Financial Candlestick & Trendline Chart (left/center backdrop)
    chart_glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    cd_glow = ImageDraw.Draw(chart_glow)
    chart_sharp = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    cd_sharp = ImageDraw.Draw(chart_sharp)

    gx0, gx1 = int(width * 0.05), int(width * 0.64)
    gy0, gy1 = int(height * 0.24), int(height * 0.84)
    chart_w = max(1, gx1 - gx0)
    chart_h = max(1, gy1 - gy0)

    # Normalized OHLC bars showing volatile takeoff followed by exponential breakout
    ohlc_series = [
        (0.03, 0.78, 0.74, 0.82, 0.70, True),
        (0.08, 0.75, 0.68, 0.79, 0.64, True),
        (0.13, 0.69, 0.73, 0.76, 0.65, False),
        (0.18, 0.72, 0.63, 0.74, 0.59, True),
        (0.24, 0.63, 0.56, 0.66, 0.52, True),
        (0.30, 0.57, 0.61, 0.63, 0.53, False),
        (0.36, 0.59, 0.49, 0.61, 0.44, True),
        (0.42, 0.50, 0.42, 0.53, 0.37, True),
        (0.48, 0.43, 0.36, 0.46, 0.31, True),
        (0.54, 0.37, 0.41, 0.44, 0.34, False),
        (0.60, 0.39, 0.28, 0.41, 0.24, True),
        (0.67, 0.29, 0.20, 0.31, 0.16, True),
        (0.75, 0.21, 0.14, 0.23, 0.10, True),
        (0.84, 0.15, 0.09, 0.18, 0.05, True),
    ]
    candle_w = max(10, int(chart_w * 0.022))
    curve_pts: List[Tuple[int, int]] = []
    for nx, ny_open, ny_close, ny_low, ny_high, bullish in ohlc_series:
        px = int(gx0 + nx * chart_w)
        y_o = int(gy0 + ny_open * chart_h)
        y_c = int(gy0 + ny_close * chart_h)
        y_lo = int(gy0 + ny_low * chart_h)
        y_hi = int(gy0 + ny_high * chart_h)
        curve_pts.append((px, y_c))

        col_rgb = (46, 182, 125) if bullish else (212, 175, 55)
        cd_glow.line([(px, y_hi), (px, y_lo)], fill=col_rgb + (135,), width=4)
        cd_glow.rounded_rectangle(
            [px - candle_w // 2, min(y_o, y_c), px + candle_w // 2, max(y_o, y_c) + 4],
            radius=3,
            fill=col_rgb + (140,),
        )
        cd_sharp.line([(px, y_hi), (px, y_lo)], fill=col_rgb + (95,), width=2)
        cd_sharp.rounded_rectangle(
            [px - candle_w // 2, min(y_o, y_c), px + candle_w // 2, max(y_o, y_c) + 4],
            radius=3,
            fill=col_rgb + (88,),
            outline=col_rgb + (145,),
            width=1,
        )

    # Translucent area wash beneath rising financial curve
    if len(curve_pts) >= 2:
        area_pts = curve_pts + [(curve_pts[-1][0], gy1), (curve_pts[0][0], gy1)]
        cd_sharp.polygon(area_pts, fill=(46, 182, 125, 26))
        # Secondary smoothed emerald curve + primary glowing bullion gold trendline
        em_pts = [(px, min(gy1, py + 28)) for px, py in curve_pts]
        cd_glow.line(em_pts, fill=(46, 182, 125, 170), width=6, joint="curve")
        cd_glow.line(curve_pts, fill=(212, 175, 55, 210), width=8, joint="curve")
        cd_sharp.line(em_pts, fill=(46, 182, 125, 130), width=2, joint="curve")
        cd_sharp.line(curve_pts, fill=(212, 175, 55, 190), width=3, joint="curve")
        for px, py in curve_pts[-4:]:
            cd_glow.ellipse([px - 8, py - 8, px + 8, py + 8], fill=(212, 175, 55, 200))
            cd_sharp.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(245, 215, 110, 210))

    chart_glow = chart_glow.filter(ImageFilter.GaussianBlur(radius=16))
    base_rgba = Image.alpha_composite(base_rgba, chart_glow)
    base_rgba = Image.alpha_composite(base_rgba, chart_sharp)
    return base_rgba.convert("RGB")


def nanobanana_generate(
    prompt: str,
    model: str = "gemini-3-pro-image",
    width: int = 1920,
    height: int = 1080,
    transparent_bg: bool = False,
    output_path: Optional[str] = None,
    api_handler: Optional[GeminiAPIHandler] = None,
) -> str:
    """Stage 1: Generate 4K scene backgrounds or isolated transparent PNG assets.

    Connects to the Gemini API using:
    - model='gemini-3-pro-image' (Nano Banana Pro) for 4K scenes & transparent PNG asset isolation.
    - model='gemini-nano-banana-2.1' / 'gemini-3.1-flash-image' for rapid carousel drafts.
    Gracefully falls back to cinema-grade documentary studio synthesis when HTTP 429/offline.
    """
    out_dir = Path("media/filmora_exports/generated_assets")
    out_dir.mkdir(parents=True, exist_ok=True)
    target_path = Path(output_path) if output_path else (out_dir / f"nanobanana_{model.replace('-', '_')}_{int(width)}x{int(height)}.png")
    target_path.parent.mkdir(parents=True, exist_ok=True)

    handler = api_handler or GeminiAPIHandler()
    aspect_ratio = "16:9" if (width / height) >= 1.5 else ("4:5" if (height / width) >= 1.2 else "1:1")

    # 1. Attempt Gemini live API call (skipped cleanly in offline test_mode)
    raw_bytes = None
    if not getattr(handler.rate_limiter, "test_mode", False):
        raw_bytes = handler.generate_image_call(prompt=prompt, model=model, aspect_ratio=aspect_ratio)
    if raw_bytes:
        try:
            img = Image.open(io.BytesIO(raw_bytes))
            if img.size != (width, height):
                img = img.resize((width, height), Image.Resampling.LANCZOS)
            img.save(target_path)
            logger.info("Successfully generated live Nano Banana image: %s", target_path)
            return str(target_path)
        except Exception as exc:
            logger.warning("Failed decoding API image: %s, continuing with synthesis", exc)

    # 2. Bloomberg/Atheer Documentary Studio Environment Plate fallback (when API returns None / 429)
    logger.info("Synthesizing Documentary Studio Environment Plate (%s, %dx%d) for: %s", model, width, height, prompt[:60])
    if not transparent_bg:
        img = _synthesize_documentary_studio_plate(width, height, prompt)
    else:
        img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        obj_w, obj_h = int(width * 0.8), int(height * 0.8)
        ox = (width - obj_w) // 2
        oy = (height - obj_h) // 2
        draw.rounded_rectangle([ox, oy, ox + obj_w, oy + obj_h], radius=24, fill=(15, 23, 42, 230), outline=(245, 158, 11, 200), width=4)

    img.save(target_path)
    return str(target_path)


# ==============================================================================
# STAGE 2: nanobanana_reference_edit()
# ==============================================================================


def nanobanana_reference_edit(
    base_image: Union[str, Image.Image, np.ndarray],
    reference_portrait_path: Optional[str] = None,
    lighting_prompt: str = "Executive dual-rim lighting with warm amber rim light on dark corporate set",
    output_path: Optional[str] = None,
    host_position: str = "right",
    api_handler: Optional[GeminiAPIHandler] = None,
    target_height_ratio: float = 0.92,
) -> str:
    """Stage 2: Relight and composite founder reference portrait character-consistently.

    Loads the reference portrait from assets/yahya_portraits/, applies CLAHE + bright
    natural facial tone calibration (without darkening shadows), paints a soft Emerald
    & Bullion Gold radial backlight rim behind Dr. Yahya, and composites seamlessly.
    """
    out_dir = Path("media/filmora_exports/composited_scenes")
    out_dir.mkdir(parents=True, exist_ok=True)
    target_path = Path(output_path) if output_path else (out_dir / "nanobanana_reference_composite.png")
    target_path.parent.mkdir(parents=True, exist_ok=True)

    # 1. Resolve base image
    if isinstance(base_image, (str, Path)):
        base_pil = Image.open(str(base_image)).convert("RGBA")
    elif isinstance(base_image, np.ndarray):
        base_pil = Image.fromarray(cv2.cvtColor(base_image, cv2.COLOR_BGR2RGBA) if base_image.shape[2] == 3 else base_image)
    else:
        base_pil = base_image.convert("RGBA")

    bw, bh = base_pil.size

    # 2. Locate reference portrait
    ref_path = Path(reference_portrait_path) if reference_portrait_path else Path("assets/yahya_portraits/dr_yahya_clean_cutout.png")
    if not ref_path.exists():
        candidates = list(Path("assets/yahya_portraits").glob("*.png"))
        if candidates:
            ref_path = candidates[0]
        else:
            ref_path = Path("media/filmora_exports/dr_yahya_162857_master_cutout.png")

    if not ref_path.exists():
        logger.warning("No portrait reference found at %s. Returning base image.", ref_path)
        base_pil.save(target_path)
        return str(target_path)

    portrait_pil = Image.open(ref_path).convert("RGBA")

    # 3. Scale portrait to 92% of canvas height by default for commanding presence
    target_h = int(bh * max(0.55, min(1.08, target_height_ratio)))
    aspect = portrait_pil.width / max(1, portrait_pil.height)
    target_w = int(target_h * aspect)
    portrait_resized = portrait_pil.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # Convert to OpenCV for natural skin preservation & boundary color decontamination
    port_np = np.array(portrait_resized)
    bgr = cv2.cvtColor(port_np[:, :, :3], cv2.COLOR_RGB2BGR)
    alpha = port_np[:, :, 3]

    # Step 2 guard: eliminate stray detached boundary slivers and warm brown furniture
    # on the far viewer-left outer sleeve edge while keeping Dr. Yahya's bare forearm intact.
    h_p, w_p = alpha.shape
    num_cc, labels_cc, stats_cc, _ = cv2.connectedComponentsWithStats((alpha > 12).astype(np.uint8), connectivity=8)
    if num_cc > 2:
        min_keep = max(500, int(0.01 * h_p * w_p))
        largest_lbl = 1 + int(np.argmax(stats_cc[1:, cv2.CC_STAT_AREA]))
        keep_fg = labels_cc == largest_lbl
        for lbl in range(1, num_cc):
            if stats_cc[lbl, cv2.CC_STAT_AREA] >= min_keep:
                keep_fg |= (labels_cc == lbl)
        alpha = np.where(keep_fg, alpha, 0).astype(np.uint8)

    r_u8 = port_np[:, :, 0].astype(np.int16)
    b_u8 = port_np[:, :, 2].astype(np.int16)
    y_min_arm = int(h_p * 0.75)
    x_max_arm = int(w_p * 0.08)
    warm_arm_zone = (
        (np.arange(h_p)[:, None] > y_min_arm)
        & (np.arange(w_p)[None, :] < x_max_arm)
        & (alpha > 0)
        & ((r_u8 - b_u8) > 35)
    )
    if np.any(warm_arm_zone):
        x_far_edge = int(w_p * 0.03)
        x_cloth_scan = int(w_p * 0.22)
        for row_idx in np.where(np.any(warm_arm_zone, axis=1))[0]:
            cols = np.where(warm_arm_zone[row_idx])[0]
            for col_idx in cols:
                # Clear outer warm pixels left of black cloth sleeve (furniture) or on extreme outer rim,
                # preserving continuous bare forearm skin entering from the right.
                right_slice_r = r_u8[row_idx, col_idx + 1 : x_cloth_scan]
                right_slice_a = alpha[row_idx, col_idx + 1 : x_cloth_scan]
                has_cloth_right = bool(np.any((right_slice_r < 55) & (right_slice_a > 80)))
                if col_idx < x_far_edge or has_cloth_right:
                    alpha[row_idx, col_idx] = 0

    # Single 1px soft alpha feather (no multi-iteration erosion that eats fingers/ears)
    alpha_clean = np.where(alpha < 12, 0, alpha).astype(np.uint8)
    alpha = cv2.GaussianBlur(alpha_clean, (3, 3), 0.55)

    # Interior RGB color decontamination on boundary pixels (alpha < 200) to eliminate white/grey halos
    solid_mask = (alpha >= 200).astype(np.float32)
    if np.any(solid_mask > 0.5):
        dil_weight = cv2.GaussianBlur(solid_mask, (9, 9), 2.5)
        dil_bgr = cv2.GaussianBlur(bgr.astype(np.float32) * solid_mask[:, :, None], (9, 9), 2.5)
        clean_edge_bgr = dil_bgr / np.maximum(dil_weight, 1e-4)[:, :, None]
        boundary_mask = ((alpha > 0) & (alpha < 200) & (dil_weight > 0.02))[:, :, None]
        bgr = np.clip(np.where(boundary_mask, clean_edge_bgr, bgr.astype(np.float32)), 0, 255).astype(np.uint8)

    # Preserve natural midtones with soft highlight roll-off in LAB space (highlights > 205 never clip)
    lab_u8 = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    l_u8, a_u8, b_u8 = cv2.split(lab_u8)
    l_chan = l_u8.astype(np.float32)
    l_chan = np.where(l_chan > 205.0, 205.0 + (l_chan - 205.0) * 0.30, l_chan)
    a_chan = a_u8.astype(np.float32)
    b_chan = b_u8.astype(np.float32)
    lab_calibrated = np.clip(np.dstack([l_chan, a_chan, b_chan]), 0, 255).astype(np.uint8)
    bgr_calibrated = cv2.cvtColor(lab_calibrated, cv2.COLOR_LAB2BGR)

    # Subtle dual-rim catchlights attenuated to 0.15 strength so ears/glasses never spike white
    edge_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    alpha_eroded = cv2.erode(alpha, edge_kernel, iterations=1)
    rim_mask = np.clip((alpha.astype(np.float32) - alpha_eroded.astype(np.float32)) / 255.0, 0.0, 1.0)
    rim_mask = cv2.GaussianBlur(rim_mask, (15, 15), 5.0) * 0.15

    h_p, w_p = alpha.shape
    x_indices = np.linspace(1.0, 0.0, w_p, dtype=np.float32)
    amber_factor = (rim_mask * x_indices[:, np.newaxis].T)[:, :, np.newaxis]
    teal_factor = (rim_mask * (1.0 - x_indices)[:, np.newaxis].T)[:, :, np.newaxis]

    amber_color = np.array([55, 175, 235], dtype=np.float32)  # Warm Bullion Amber BGR
    teal_color = np.array([150, 145, 45], dtype=np.float32)   # Cool Emerald BGR

    lit_bgr = bgr_calibrated.astype(np.float32)
    lit_bgr += amber_factor * amber_color
    lit_bgr += teal_factor * teal_color
    lit_bgr = np.clip(lit_bgr, 0, 255).astype(np.uint8)

    relit_portrait = Image.fromarray(cv2.cvtColor(lit_bgr, cv2.COLOR_BGR2RGBA))
    relit_portrait.putalpha(Image.fromarray(alpha))

    # 4. Positioning on base canvas
    if host_position == "right":
        pos_x = int(bw - target_w + (target_w * 0.05))
        pos_y = bh - target_h
    elif host_position == "left":
        pos_x = int(target_w * -0.05)
        pos_y = bh - target_h
    else:  # Center
        pos_x = (bw - target_w) // 2
        pos_y = bh - target_h

    # 5. Radial Backlight Rim Glow behind Dr. Yahya's head and black shirt for crisp separation
    glow_layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow_layer)
    glow_cx = pos_x + target_w // 2
    glow_cy = int(bh * 0.52)
    glow_radius = int(target_w * 0.75)
    glow_draw.ellipse(
        [glow_cx - glow_radius, glow_cy - glow_radius, glow_cx + glow_radius, glow_cy + glow_radius],
        fill=(20, 110, 75, 110),
    )
    inner_r = int(glow_radius * 0.68)
    glow_draw.ellipse(
        [glow_cx - inner_r, glow_cy - inner_r, glow_cx + inner_r, glow_cy + inner_r],
        fill=(212, 175, 55, 95),
    )
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=90))
    base_pil = Image.alpha_composite(base_pil, glow_layer)

    # 6. Soft Contact Shadow behind the host + paste relit portrait
    shadow_layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    shadow_mask = Image.fromarray((alpha.astype(np.float32) * 0.55).astype(np.uint8))
    shadow_layer.paste((0, 0, 0, 120), (pos_x - 28, pos_y + 12), mask=shadow_mask)
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=28))

    composite = Image.alpha_composite(base_pil, shadow_layer)
    composite.paste(relit_portrait, (pos_x, pos_y), relit_portrait)

    composite.save(target_path)
    logger.info("Successfully composited relit founder portrait: %s", target_path)
    return str(target_path)


def composite_relit_portrait(
    base_image: Optional[Union[str, Image.Image, np.ndarray]] = None,
    base_scene: Optional[Union[str, Image.Image, np.ndarray]] = None,
    portrait_cutout: Optional[str] = None,
    reference_portrait_path: Optional[str] = None,
    position: str = "right",
    host_position: str = "right",
    target_height: Optional[int] = None,
    target_height_ratio: Optional[float] = None,
    rim_light_color: Tuple[int, int, int] = (212, 175, 55),
    rim_light_strength: float = 0.60,
    output_path: Optional[str] = None,
    api_handler: Optional[GeminiAPIHandler] = None,
    **kwargs: Any,
) -> str:
    """Flexible wrapper for Stage 2 founder portrait compositing and relighting."""
    resolved_base = base_image if base_image is not None else base_scene
    resolved_ref = portrait_cutout if portrait_cutout is not None else reference_portrait_path
    resolved_pos = position if position else host_position
    ratio = target_height_ratio if target_height_ratio is not None else (0.96 if position == "center" else 0.92)
    return nanobanana_reference_edit(
        base_image=resolved_base,
        reference_portrait_path=resolved_ref,
        host_position=resolved_pos,
        output_path=output_path,
        api_handler=api_handler,
        target_height_ratio=ratio,
    )




# ==============================================================================
# STAGE 3: render_arabic_typography()
# ==============================================================================


def _render_company_emblem_badge(
    company_logo_path: Optional[str] = None,
    size: int = 130,
) -> Image.Image:
    """Create a 130x130 vibrant multi-color company emblem badge for the Hero Deal Card."""
    badge = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    bd = ImageDraw.Draw(badge)
    bd.rounded_rectangle(
        [0, 0, size - 1, size - 1],
        radius=22,
        fill=(248, 250, 252, 248),
        outline=(212, 175, 55, 230),
        width=3,
    )

    # Skip cached raster/SVG emblems for Slack so we never render broken SVG crops.
    is_slack = company_logo_path and ("slack" in str(company_logo_path).lower())
    if company_logo_path and not is_slack and Path(company_logo_path).exists():
        lp = Path(company_logo_path)
        if lp.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            try:
                logo_im = Image.open(lp).convert("RGBA")
                ink_bbox = logo_im.getbbox()
                if ink_bbox:
                    logo_im = logo_im.crop(ink_bbox)
                pad = 24
                avail = size - pad * 2
                scale = min(avail / max(1, logo_im.width), avail / max(1, logo_im.height))
                nw, nh = max(1, int(round(logo_im.width * scale))), max(1, int(round(logo_im.height * scale)))
                logo_im = logo_im.resize((nw, nh), Image.Resampling.LANCZOS)
                badge.alpha_composite(logo_im, ((size - nw) // 2, (size - nh) // 2))
                return badge
            except Exception as exc:
                logger.debug("Company raster emblem fallback (%s): %s", lp, exc)

    # Mathematically symmetric 4-color Slack octothorpe pinwheel centered at (65, 65)
    # on a 130x130 reference grid (strictly inside [26..104], 26px margin on all 4 sides),
    # drawn at 4x supersampling for crisp anti-aliased edges.
    s = 4
    k = (size / 130.0) * s
    ss = size * s
    em = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    ed = ImageDraw.Draw(em)

    def _draw_capsule_and_dot(
        col: Tuple[int, int, int, int],
        cap_box: Tuple[float, float, float, float],
        dot_cx: float,
        dot_cy: float,
        dot_r: float = 6.0,
    ) -> None:
        x1, y1, x2, y2 = [int(round(v * k)) for v in cap_box]
        radius = int(round(min(abs(x2 - x1), abs(y2 - y1)) / 2.0))
        ed.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=col)
        dcx, dcy, dr = dot_cx * k, dot_cy * k, dot_r * k
        ed.ellipse(
            [int(round(dcx - dr)), int(round(dcy - dr)), int(round(dcx + dr)), int(round(dcy + dr))],
            fill=col,
        )

    cyan = (54, 197, 240, 255)    # #36C5F0
    green = (46, 182, 125, 255)   # #2EB67D
    yellow = (236, 178, 46, 255)  # #ECB22E
    red = (224, 30, 90, 255)      # #E01E5A

    _draw_capsule_and_dot(cyan, (26, 48, 60, 60), 54, 36, 6)
    _draw_capsule_and_dot(green, (70, 26, 82, 60), 94, 54, 6)
    _draw_capsule_and_dot(yellow, (70, 70, 104, 82), 76, 94, 6)
    _draw_capsule_and_dot(red, (48, 70, 60, 104), 36, 76, 6)

    em_resized = em.resize((size, size), Image.Resampling.LANCZOS)
    badge.alpha_composite(em_resized, (0, 0))
    return badge


def _render_microsoft_emblem_badge(
    size: int = 135,
    rival_name: str = "MICROSOFT",
) -> Image.Image:
    """Create a 135x135 rounded white badge with crisp 4-square Microsoft / Teams corporate emblem."""
    badge = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    bd = ImageDraw.Draw(badge)
    bd.rounded_rectangle(
        [0, 0, size - 1, size - 1],
        radius=22,
        fill=(248, 250, 252, 248),
        outline=(212, 175, 55, 230),
        width=3,
    )

    s = 4
    ss = size * s
    em = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    ed = ImageDraw.Draw(em)

    r_low = (rival_name or "MICROSOFT").lower()
    if any(k in r_low for k in ("microsoft", "teams", "windows", "office")):
        pad = int(round(ss * 0.21))
        gap = max(8, int(round(ss * 0.055)))
        sq = (ss - 2 * pad - gap) // 2
        x0, y0 = pad, pad
        x1, y1 = pad + sq + gap, pad + sq + gap
        ed.rectangle([x0, y0, x0 + sq, y0 + sq], fill=(242, 80, 34, 255))    # #F25022 Red-Orange
        ed.rectangle([x1, y0, x1 + sq, y0 + sq], fill=(127, 186, 0, 255))    # #7FBA00 Green
        ed.rectangle([x0, y1, x0 + sq, y1 + sq], fill=(0, 164, 239, 255))    # #00A4EF Blue
        ed.rectangle([x1, y1, x1 + sq, y1 + sq], fill=(255, 185, 0, 255))    # #FFB900 Yellow
    else:
        pad = int(round(ss * 0.19))
        cx, cy = ss // 2, ss // 2
        ed.rounded_rectangle([pad, pad, ss - pad, ss - pad], radius=int(18 * s), fill=(210, 38, 48, 255))
        mono = (rival_name.strip()[:2] or "VS").upper()
        mono_font = get_system_font("Cairo-Black.ttf", int(size * 0.40 * s))
        m_bb = ed.textbbox((0, 0), mono, font=mono_font)
        mx = cx - (m_bb[2] + m_bb[0]) // 2
        my = cy - (m_bb[3] + m_bb[1]) // 2
        ed.text((mx, my), mono, fill=(255, 255, 255, 255), font=mono_font)

    em_resized = em.resize((size, size), Image.Resampling.LANCZOS)
    badge.alpha_composite(em_resized, (0, 0))
    return badge


def _draw_vs_confrontation_card(
    typo_layer: Image.Image,
    bw: int,
    bh: int,
    card_x: int = 110,
    card_y: int = 180,
    card_w: int = 760,
    card_h: int = 220,
    primary_name: str = "SLACK",
    rival_name: str = "MICROSOFT",
    company_logo_path: Optional[str] = None,
    font_title: str = "Cairo-Black.ttf",
) -> Image.Image:
    """Render Archetype #7 split-screen glassmorphic VS Confrontation Card with crimson-emerald glow."""
    # Outer split crimson-to-emerald glow
    glow_layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    mid_x = card_x + card_w // 2
    gd.rounded_rectangle(
        [card_x - 6, card_y - 6, mid_x + 12, card_y + card_h + 6],
        radius=28,
        outline=(30, 175, 115, 195),
        width=18,
    )
    gd.rounded_rectangle(
        [mid_x - 12, card_y - 6, card_x + card_w + 6, card_y + card_h + 6],
        radius=28,
        outline=(225, 42, 54, 210),
        width=18,
    )
    gd.rounded_rectangle(
        [card_x - 3, card_y - 3, card_x + card_w + 3, card_y + card_h + 3],
        radius=26,
        outline=(212, 175, 55, 145),
        width=8,
    )
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=18))
    typo_layer = Image.alpha_composite(typo_layer, glow_layer)

    # Rounded split-gradient interior from Imperial Emerald (left) to Market Crimson (right)
    card_patch = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    x_norm = np.linspace(0.0, 1.0, card_w, dtype=np.float32)
    split_mix = np.clip((x_norm - 0.34) / 0.32, 0.0, 1.0)
    left_rgb = np.array([12.0, 48.0, 34.0], dtype=np.float32)
    right_rgb = np.array([68.0, 15.0, 24.0], dtype=np.float32)
    row_rgb = (left_rgb[None, :] * (1.0 - split_mix[:, None]) + right_rgb[None, :] * split_mix[:, None])
    interior_arr = np.zeros((card_h, card_w, 4), dtype=np.uint8)
    interior_arr[:, :, :3] = np.clip(row_rgb[None, :, :], 0, 255).astype(np.uint8)
    interior_arr[:, :, 3] = 242

    mask = Image.new("L", (card_w, card_h), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, card_w - 1, card_h - 1], radius=22, fill=255)
    card_patch = Image.composite(Image.fromarray(interior_arr, mode="RGBA"), card_patch, mask)
    typo_layer.alpha_composite(card_patch, (card_x, card_y))

    draw = ImageDraw.Draw(typo_layer)
    draw.rounded_rectangle(
        [card_x, card_y, card_x + card_w, card_y + card_h],
        radius=22,
        outline=(212, 175, 55, 255),
        width=4,
    )
    draw.line([(card_x + 26, card_y + 7), (card_x + card_w - 26, card_y + 7)], fill=(255, 255, 255, 56), width=2)

    # Vertical lightning / gold divider down center
    lightning_pts = [
        (mid_x + 4, card_y + 10),
        (mid_x - 10, card_y + 58),
        (mid_x + 9, card_y + 92),
        (mid_x - 11, card_y + 132),
        (mid_x + 10, card_y + 168),
        (mid_x - 4, card_y + card_h - 10),
    ]
    draw.line(lightning_pts, fill=(212, 175, 55, 225), width=6, joint="curve")
    draw.line(lightning_pts, fill=(255, 244, 180, 245), width=2, joint="curve")

    # Left & Right 135x135 rounded white emblem badges + labels underneath
    badge_size = 135
    badge_y = card_y + 18
    left_cx = mid_x - 210
    right_cx = mid_x + 210

    left_emblem = _render_company_emblem_badge(company_logo_path=company_logo_path, size=badge_size)
    typo_layer.alpha_composite(left_emblem, (left_cx - badge_size // 2, badge_y))

    right_emblem = _render_microsoft_emblem_badge(size=badge_size, rival_name=rival_name)
    typo_layer.alpha_composite(right_emblem, (right_cx - badge_size // 2, badge_y))

    draw = ImageDraw.Draw(typo_layer)
    lbl_font = get_system_font(font_title, 26)
    lbl_y = badge_y + badge_size + 11
    for center_x, lbl_txt in [(left_cx, primary_name.upper()), (right_cx, rival_name.upper())]:
        l_font = lbl_font
        l_bb = draw.textbbox((0, 0), lbl_txt, font=l_font)
        if (l_bb[2] - l_bb[0]) > 220:
            scale_px = max(18, int(26 * (220 / max(1, l_bb[2] - l_bb[0]))))
            l_font = get_system_font(font_title, scale_px)
            l_bb = draw.textbbox((0, 0), lbl_txt, font=l_font)
        tx = center_x - (l_bb[2] + l_bb[0]) // 2
        ty = lbl_y - l_bb[1]
        draw.text((tx + 2, ty + 3), lbl_txt, fill=(0, 0, 0, 225), font=l_font)
        draw.text((tx, ty), lbl_txt, fill=(255, 255, 255, 255), font=l_font)

    # Center crimson & gold 'VS' battle badge (radius=48)
    vs_cy = card_y + card_h // 2
    vs_r = 48
    vs_shadow = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    vs_sd = ImageDraw.Draw(vs_shadow)
    vs_sd.ellipse(
        [mid_x - vs_r - 2, vs_cy - vs_r + 6, mid_x + vs_r + 2, vs_cy + vs_r + 10],
        fill=(0, 0, 0, 175),
    )
    vs_shadow = vs_shadow.filter(ImageFilter.GaussianBlur(radius=10))
    typo_layer = Image.alpha_composite(typo_layer, vs_shadow)

    draw = ImageDraw.Draw(typo_layer)
    draw.ellipse(
        [mid_x - vs_r, vs_cy - vs_r, mid_x + vs_r, vs_cy + vs_r],
        fill=(210, 38, 48, 255),
        outline=(212, 175, 55, 255),
        width=4,
    )
    vs_font = get_system_font(font_title, 44)
    vs_bb = draw.textbbox((0, 0), "VS", font=vs_font)
    vx = mid_x - (vs_bb[2] + vs_bb[0]) // 2
    vy = vs_cy - (vs_bb[3] + vs_bb[1]) // 2
    draw.text((vx + 3, vy + 4), "VS", fill=(0, 0, 0, 210), font=vs_font)
    draw.text((vx, vy), "VS", fill=(255, 255, 255, 255), font=vs_font)
    return typo_layer


def _draw_forensic_circle_and_arrow(
    typo_layer: Image.Image,
    circle_cx: int = 1047,
    circle_cy: int = 316,
    circle_r: int = 46,
    card_right_x: int = 870,
    card_y: int = 180,
) -> Image.Image:
    """Draw Archetype #10 glowing crimson circle around candlestick spike and curved arrow from Deal Card."""
    bw, bh = typo_layer.size

    # Quadratic Bezier curve arching cleanly from Hero Deal Card right edge into circle perimeter
    p0 = (float(card_right_x + 6), float(card_y + 104))   # (~876, 284) right edge of Deal Card
    p1 = (942.0, float(card_y + 34))                      # (~942, 214) clean upper arc
    p2 = (float(circle_cx - circle_r - 22), float(circle_cy - 20))  # (~979, 296) arrow tip neck

    steps = 48
    curve_pts: List[Tuple[float, float]] = []
    for i in range(steps + 1):
        t = i / float(steps)
        mt = 1.0 - t
        qx = (mt ** 2) * p0[0] + 2.0 * mt * t * p1[0] + (t ** 2) * p2[0]
        qy = (mt ** 2) * p0[1] + 2.0 * mt * t * p1[1] + (t ** 2) * p2[1]
        curve_pts.append((qx, qy))

    dx = p2[0] - curve_pts[-4][0]
    dy = p2[1] - curve_pts[-4][1]
    mag = max(1e-4, math.hypot(dx, dy))
    ux, uy = dx / mag, dy / mag
    nx, ny = -uy, ux

    tip_len = 22.0
    wing_w = 15.0
    tip = (p2[0] + ux * tip_len, p2[1] + uy * tip_len)
    wing1 = (p2[0] - ux * 4.0 + nx * wing_w, p2[1] - uy * 4.0 + ny * wing_w)
    wing2 = (p2[0] - ux * 4.0 - nx * wing_w, p2[1] - uy * 4.0 - ny * wing_w)

    # 1. Soft red outer glow + drop shadow
    glow = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(
        [circle_cx - circle_r, circle_cy - circle_r, circle_cx + circle_r, circle_cy + circle_r],
        outline=(239, 68, 68, 225),
        width=16,
    )
    gd.line([(int(round(x)), int(round(y))) for x, y in curve_pts], fill=(239, 68, 68, 220), width=16, joint="curve")
    gd.polygon([tip, wing1, wing2], fill=(239, 68, 68, 225))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=14))
    typo_layer = Image.alpha_composite(typo_layer, glow)

    # 2. 4x supersampled crisp circle + arrow (zero jagged edges)
    s = 2
    hi = Image.new("RGBA", (bw * s, bh * s), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hi)
    # Dark shadow pass
    hd.ellipse(
        [(circle_cx - circle_r) * s + 4, (circle_cy - circle_r) * s + 6,
         (circle_cx + circle_r) * s + 4, (circle_cy + circle_r) * s + 6],
        outline=(0, 0, 0, 185),
        width=8 * s,
    )
    sh_pts = [(int(round(x * s)) + 4, int(round(y * s)) + 6) for x, y in curve_pts]
    hd.line(sh_pts, fill=(0, 0, 0, 185), width=8 * s, joint="curve")
    hd.polygon([(tip[0] * s + 4, tip[1] * s + 6), (wing1[0] * s + 4, wing1[1] * s + 6), (wing2[0] * s + 4, wing2[1] * s + 6)], fill=(0, 0, 0, 185))

    # Crisp crimson circle (radius=46, outline=(239, 68, 68, 255), width=6) & bold curved arrow
    hd.ellipse(
        [(circle_cx - circle_r) * s, (circle_cy - circle_r) * s,
         (circle_cx + circle_r) * s, (circle_cy + circle_r) * s],
        outline=(239, 68, 68, 255),
        width=6 * s,
    )
    hi_pts = [(int(round(x * s)), int(round(y * s))) for x, y in curve_pts]
    hd.line(hi_pts, fill=(239, 68, 68, 255), width=7 * s, joint="curve")
    hd.polygon([(tip[0] * s, tip[1] * s), (wing1[0] * s, wing1[1] * s), (wing2[0] * s, wing2[1] * s)], fill=(239, 68, 68, 255))

    typo_layer = Image.alpha_composite(typo_layer, hi.resize((bw, bh), Image.Resampling.LANCZOS))
    return typo_layer


def _draw_upward_arrow_badge(size: int = 38) -> Image.Image:
    """Render an emerald green upward-trend arrow badge beside hero_label."""
    pill = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pill)
    pd.rounded_rectangle([0, 0, size - 1, size - 1], radius=9, fill=(46, 182, 125, 255))
    pad = int(size * 0.24)
    p_bot_l = (pad, size - pad)
    p_top_r = (size - pad, pad)
    pd.line([p_bot_l, p_top_r], fill=(255, 255, 255, 255), width=4)
    pd.line([(size - pad - 11, pad), p_top_r, (size - pad, pad + 11)], fill=(255, 255, 255, 255), width=4, joint="curve")
    return pill


def _wrap_headline_lines(
    draw: ImageDraw.ImageDraw,
    title: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
) -> List[str]:
    """Keep explicit newlines or cleanly wrap a long Arabic headline into balanced lines."""
    explicit = [line.strip() for line in title.split("\n") if line.strip()]
    wrapped: List[str] = []
    avail_w = max(120, max_width - 12)  # Reserve space for 4px outer dilated silhouette stroke
    for line in explicit:
        bb = draw.textbbox((0, 0), safe_arabic_text(line), font=font, stroke_width=0)
        if (bb[2] - bb[0]) <= avail_w or len(line.split()) <= 1:
            wrapped.append(line)
            continue
        words = line.split()
        best_split = (words[0], " ".join(words[1:]))
        best_score = float("inf")
        for idx in range(1, len(words)):
            left_part = " ".join(words[:idx])
            right_part = " ".join(words[idx:])
            w1 = draw.textbbox((0, 0), safe_arabic_text(left_part), font=font, stroke_width=0)
            w2 = draw.textbbox((0, 0), safe_arabic_text(right_part), font=font, stroke_width=0)
            lw1, lw2 = w1[2] - w1[0], w2[2] - w2[0]
            score = max(lw1, lw2) * 2 + abs(lw1 - lw2)
            if score < best_score:
                best_score = score
                best_split = (left_part, right_part)
        wrapped.extend(best_split)
    return wrapped


def _composite_seamfree_word_line(
    target_layer: Image.Image,
    reshaped_text: str,
    draw_pos_x: int,
    draw_pos_y: int,
    font: ImageFont.FreeTypeFont,
    fill_rgba: Tuple[int, int, int, int] = (255, 255, 255, 255),
    stroke_kernel_size: int = 9,
) -> Tuple[int, int, int, int]:
    """Render connected Arabic text with zero internal glyph seams via whole-word silhouette dilation."""
    probe = ImageDraw.Draw(target_layer)
    lb = probe.textbbox((0, 0), reshaped_text, font=font, stroke_width=0)
    lw = max(1, lb[2] - lb[0])
    lh = max(1, lb[3] - lb[1])
    pad = 36
    patch_w = lw + pad * 2
    patch_h = lh + pad * 2

    # 1. Draw unstroked pure fill onto temporary transparent RGBA image
    word_img = Image.new("RGBA", (patch_w, patch_h), (0, 0, 0, 0))
    wd = ImageDraw.Draw(word_img)
    wd.text((pad - lb[0], pad - lb[1]), reshaped_text, fill=fill_rgba, font=font, stroke_width=0)

    # 2. Extract word alpha silhouette & horizontally fuse 1px inter-glyph AA seams
    w_alpha = np.array(word_img)[:, :, 3]
    w_alpha_solid = cv2.morphologyEx(w_alpha, cv2.MORPH_CLOSE, np.ones((1, 4), dtype=np.uint8), iterations=1)
    w_alpha_solid = np.clip(w_alpha_solid.astype(np.float32) * 1.35, 0, 255).astype(np.uint8)
    if fill_rgba[3] < 255:
        w_alpha_solid = np.clip(w_alpha_solid.astype(np.float32) * (fill_rgba[3] / 255.0), 0, 255).astype(np.uint8)

    fill_layer_arr = np.zeros((patch_h, patch_w, 4), dtype=np.uint8)
    fill_layer_arr[:, :, 0] = fill_rgba[0]
    fill_layer_arr[:, :, 1] = fill_rgba[1]
    fill_layer_arr[:, :, 2] = fill_rgba[2]
    fill_layer_arr[:, :, 3] = w_alpha_solid
    solid_word_img = Image.fromarray(fill_layer_arr, mode="RGBA")

    # 3. Unified outer black stroke by dilating fused whole-word alpha
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (stroke_kernel_size, stroke_kernel_size))
    stroke_alpha = cv2.dilate(w_alpha_solid, kernel, iterations=1)
    stroke_alpha = cv2.GaussianBlur(stroke_alpha, (3, 3), 0.6)

    # 4. Drop shadow from blurred stroke_alpha offset by (+8, +10)
    shadow_alpha = cv2.GaussianBlur(stroke_alpha, (19, 19), 7.0)
    shadow_rgba = np.zeros((patch_h, patch_w, 4), dtype=np.uint8)
    shadow_rgba[:, :, 3] = np.clip(shadow_alpha.astype(np.float32) * 0.85, 0, 255).astype(np.uint8)

    stroke_rgba = np.zeros((patch_h, patch_w, 4), dtype=np.uint8)
    stroke_rgba[:, :, 3] = stroke_alpha

    # 5. Composite shadow, solid black stroke silhouette, and seam-fused fill layer onto target_layer
    paste_x = draw_pos_x - pad
    paste_y = draw_pos_y - pad
    bw, bh = target_layer.size

    def _safe_composite(patch_pil: Image.Image, px: int, py: int) -> None:
        ix0 = max(0, px)
        iy0 = max(0, py)
        ix1 = min(bw, px + patch_w)
        iy1 = min(bh, py + patch_h)
        if ix1 <= ix0 or iy1 <= iy0:
            return
        crop = patch_pil.crop((ix0 - px, iy0 - py, ix1 - px, iy1 - py))
        target_layer.alpha_composite(crop, (ix0, iy0))

    _safe_composite(Image.fromarray(shadow_rgba, mode="RGBA"), paste_x + 8, paste_y + 10)
    _safe_composite(Image.fromarray(stroke_rgba, mode="RGBA"), paste_x, paste_y)
    _safe_composite(solid_word_img, paste_x, paste_y)

    stroke_pad = stroke_kernel_size // 2
    return (
        draw_pos_x - stroke_pad,
        draw_pos_y - stroke_pad,
        lw + stroke_pad * 2,
        lh + stroke_pad * 2,
    )


def render_arabic_typography(
    title: str,
    subtitle: Optional[str] = None,
    badge_text: Optional[str] = None,
    canvas_size: Tuple[int, int] = (1920, 1080),
    brand_palette: Optional[Dict[str, Tuple[int, int, int]]] = None,
    font_title: str = "Cairo-Black.ttf",
    font_subtitle: str = "Cairo-Bold.ttf",
    layout_align: str = "left",
    font_scale: float = 1.0,
    vignette_strength: float = 0.75,
    hero_metric: str = "$27.7B",
    hero_label: str = "RECORD ACQUISITION",
    company_logo_path: Optional[str] = None,
    output_path: Optional[str] = None,
    archetype_id: int = 2,
    rival_name: str = "MICROSOFT",
    primary_name: Optional[str] = None,
) -> Image.Image:
    """Render left-side scrim (x < 52%), archetype-branched Hero Visual Zone, and 148px Arabic typography."""
    palette = brand_palette or BRAND_PALETTE
    bw, bh = canvas_size

    # 1. Dark contrast scrim restricted strictly to the left 52% of the canvas (never darkens Dr. Yahya)
    limit_x = int(bw * 0.52)
    x_cols = np.arange(limit_x, dtype=np.float32)
    ramp = np.clip(1.0 - (x_cols / float(max(1, limit_x))), 0.0, 1.0)
    col_alpha = np.clip((ramp ** 1.25) * vignette_strength * 215.0, 0, 215).astype(np.uint8)
    vig_rgba = np.zeros((bh, bw, 4), dtype=np.uint8)
    vig_rgba[:, :limit_x, 0] = 8
    vig_rgba[:, :limit_x, 1] = 16
    vig_rgba[:, :limit_x, 2] = 13
    vig_rgba[:, :limit_x, 3] = col_alpha[np.newaxis, :]
    typo_layer = Image.fromarray(vig_rgba, mode="RGBA")

    # 2. Branch upper-left Hero Visual Zone (x=110, y=180, w=760, h=220) by archetype_id / Arabic hook
    card_x, card_y, card_w, card_h = 110, 180, 760, 220
    hook_combined = f"{title or ''} {subtitle or ''}"
    is_vs_mode = (archetype_id == 7) or bool(re.search(r"(?:\bvs\b|ضد|مواجهة)", hook_combined, re.IGNORECASE))

    if primary_name and primary_name.strip():
        primary_entity = primary_name.strip().upper()
    elif "slack" in f"{hook_combined} {hero_label}".lower() or "سلاك" in hook_combined:
        primary_entity = "SLACK"
    else:
        latin_tokens = re.findall(r"[A-Za-z0-9&]+", f"{subtitle or ''} {hero_label or ''}")
        primary_entity = latin_tokens[0].upper() if latin_tokens else "SLACK"

    if is_vs_mode:
        # MODE A: Archetype #7 ('VS' Confrontation)
        typo_layer = _draw_vs_confrontation_card(
            typo_layer=typo_layer,
            bw=bw,
            bh=bh,
            card_x=card_x,
            card_y=card_y,
            card_w=card_w,
            card_h=card_h,
            primary_name=primary_entity,
            rival_name=(rival_name or "MICROSOFT").strip().upper(),
            company_logo_path=company_logo_path,
            font_title=font_title,
        )
        draw = ImageDraw.Draw(typo_layer)
    else:
        # MODE B: Archetype #2 & #10 (Glassmorphic Hero Deal Card + Red Circle & Curved Arrow)
        glow_layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow_layer)
        gd.rounded_rectangle(
            [card_x - 4, card_y - 4, card_x + card_w + 4, card_y + card_h + 4],
            radius=26,
            outline=(212, 175, 55, 190),
            width=16,
        )
        glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=18))
        typo_layer = Image.alpha_composite(typo_layer, glow_layer)

        draw = ImageDraw.Draw(typo_layer)
        draw.rounded_rectangle(
            [card_x, card_y, card_x + card_w, card_y + card_h],
            radius=22,
            fill=(12, 32, 24, 235),
            outline=(212, 175, 55, 255),
            width=4,
        )
        draw.line(
            [(card_x + 26, card_y + 7), (card_x + card_w - 26, card_y + 7)],
            fill=(255, 255, 255, 52),
            width=2,
        )

        # Company emblem badge on left of card (130x130)
        badge_size = 130
        emblem = _render_company_emblem_badge(company_logo_path=company_logo_path, size=badge_size)
        emblem_x = card_x + 28
        emblem_y = card_y + (card_h - badge_size) // 2
        typo_layer.alpha_composite(emblem, (emblem_x, emblem_y))
        draw = ImageDraw.Draw(typo_layer)

        # Metric + label inside right portion of Glassmorphic card
        content_x = emblem_x + badge_size + 26
        content_max_w = (card_x + card_w - 24) - content_x

        metric_px = 86
        metric_font = get_system_font(font_title, metric_px)
        shaped_metric = safe_arabic_text(hero_metric)
        m_bb = draw.textbbox((0, 0), shaped_metric, font=metric_font)
        m_w = m_bb[2] - m_bb[0]
        if m_w > content_max_w and m_w > 0:
            metric_px = max(44, int(metric_px * (content_max_w / m_w) * 0.96))
            metric_font = get_system_font(font_title, metric_px)
            m_bb = draw.textbbox((0, 0), shaped_metric, font=metric_font)

        metric_draw_y = card_y + 36 - m_bb[1]
        draw.text((content_x + 4, metric_draw_y + 5), shaped_metric, fill=(0, 0, 0, 210), font=metric_font)
        draw.text((content_x, metric_draw_y), shaped_metric, fill=(212, 175, 55, 255), font=metric_font)

        # Upward green arrow badge + hero_label (34px Cairo-Bold pure white)
        arrow_badge = _draw_upward_arrow_badge(size=36)
        arrow_y = card_y + 140
        typo_layer.alpha_composite(arrow_badge, (content_x, arrow_y))
        draw = ImageDraw.Draw(typo_layer)

        label_x = content_x + 48
        label_max_w = (card_x + card_w - 24) - label_x
        label_px = 34
        label_font = get_system_font(font_subtitle, label_px)
        shaped_lbl = safe_arabic_text(hero_label)
        l_bb = draw.textbbox((0, 0), shaped_lbl, font=label_font)
        l_w = l_bb[2] - l_bb[0]
        if l_w > label_max_w and l_w > 0:
            label_px = max(20, int(label_px * (label_max_w / l_w) * 0.96))
            label_font = get_system_font(font_subtitle, label_px)
            l_bb = draw.textbbox((0, 0), shaped_lbl, font=label_font)

        lbl_draw_y = arrow_y + (36 - (l_bb[3] - l_bb[1])) // 2 - l_bb[1]
        draw.text((label_x + 2, lbl_draw_y + 3), shaped_lbl, fill=(0, 0, 0, 215), font=label_font)
        draw.text((label_x, lbl_draw_y), shaped_lbl, fill=(255, 255, 255, 255), font=label_font)

        if archetype_id in (2, 10):
            typo_layer = _draw_forensic_circle_and_arrow(
                typo_layer=typo_layer,
                circle_cx=1047,
                circle_cy=316,
                circle_r=46,
                card_right_x=card_x + card_w,
                card_y=card_y,
            )
            draw = ImageDraw.Draw(typo_layer)

    # 3. High-CTR Arabic Subtitle & Massive Headline Below Hero Card (starting at y=445)
    col_left = 70
    col_right = card_x + card_w  # 870px - stays cleanly left of Dr. Yahya on right
    max_text_w = col_right - col_left  # 800px
    cur_y = 445
    measured_boxes: Dict[str, Tuple[int, int, int, int]] = {
        "prop_card": (card_x, card_y, card_w, card_h),
    }

    if subtitle:
        sub_px = max(44, int(64 * font_scale))
        sub_font = get_system_font(font_subtitle, sub_px)
        shaped_sub = safe_arabic_text(subtitle)
        sub_bb = draw.textbbox((0, 0), shaped_sub, font=sub_font, stroke_width=0)
        sub_w = sub_bb[2] - sub_bb[0]
        if sub_w > (max_text_w - 10) and sub_w > 0:
            sub_px = max(36, int(sub_px * ((max_text_w - 10) / sub_w) * 0.96))
            sub_font = get_system_font(font_subtitle, sub_px)
            sub_bb = draw.textbbox((0, 0), shaped_sub, font=sub_font, stroke_width=0)
            sub_w = sub_bb[2] - sub_bb[0]
        sub_h = sub_bb[3] - sub_bb[1]
        sub_vis_x = max(col_left + 4, col_right - sub_w - 4)
        s_x, s_y, s_w, s_h = _composite_seamfree_word_line(
            target_layer=typo_layer,
            reshaped_text=shaped_sub,
            draw_pos_x=sub_vis_x,
            draw_pos_y=cur_y,
            font=sub_font,
            fill_rgba=(245, 158, 11, 255),  # #F59E0B Bullion Gold
            stroke_kernel_size=5,
        )
        measured_boxes["subtitle"] = (s_x, s_y, s_w, s_h)
        cur_y += sub_h + 24

    # Headline (148px Cairo-Black Pure White #FFFFFF + whole-word dilated outer silhouette stroke)
    title_px = max(92, int(148 * font_scale))
    title_font = get_system_font(font_title, title_px)
    lines = _wrap_headline_lines(draw, title, title_font, max_text_w)

    # Ensure no wrapped line overflows max_text_w horizontally or canvas bottom vertically
    widest = max(
        (draw.textbbox((0, 0), safe_arabic_text(ln), font=title_font, stroke_width=0)[2]
         - draw.textbbox((0, 0), safe_arabic_text(ln), font=title_font, stroke_width=0)[0])
        for ln in lines
    ) if lines else 1
    if widest > (max_text_w - 12):
        title_px = max(84, int(title_px * ((max_text_w - 12) / widest) * 0.96))
        title_font = get_system_font(font_title, title_px)

    hl_start_y = cur_y
    min_hl_x = col_right
    max_hl_x = col_left
    line_gap = 20

    for line in lines:
        reshaped_line = safe_arabic_text(line)
        lb = draw.textbbox((0, 0), reshaped_line, font=title_font, stroke_width=0)
        lw, lh = lb[2] - lb[0], lb[3] - lb[1]
        line_vis_x = max(col_left + 4, col_right - lw - 4)
        bx, by, bw_l, bh_l = _composite_seamfree_word_line(
            target_layer=typo_layer,
            reshaped_text=reshaped_line,
            draw_pos_x=line_vis_x,
            draw_pos_y=cur_y,
            font=title_font,
            fill_rgba=(255, 255, 255, 255),
            stroke_kernel_size=9,
        )
        min_hl_x = min(min_hl_x, bx)
        max_hl_x = max(max_hl_x, bx + bw_l)
        cur_y += lh + line_gap

    total_hl_h = max(title_px, cur_y - hl_start_y - line_gap + 4)
    measured_boxes["headline"] = (min_hl_x, max(0, hl_start_y - 4), max(1, max_hl_x - min_hl_x), total_hl_h)
    typo_layer.info["layout_boxes"] = measured_boxes

    if output_path:
        typo_layer.save(output_path)
    return typo_layer


# ==============================================================================
# STAGE 4: apply_finishing_touches()
# ==============================================================================

def apply_finishing_touches(
    base_layer: Union[str, Image.Image, np.ndarray],
    subject_layer: Optional[Union[str, Image.Image, np.ndarray]] = None,
    typography_layer: Optional[Union[str, Image.Image, np.ndarray]] = None,
    alpha_mask: Optional[np.ndarray] = None,
    choke_pixels: int = 1,
    apply_s_curve: bool = False,
    apply_teal_gold: bool = False,
    noise_intensity: float = 0.015,
    output_path: Optional[str] = None,
) -> str:
    """Stage 4: Broadcast-grade compositing and cinematic finishing touches.

    Pipeline operations:
    1. Alpha Mask Choke: Erode alpha mask edges by 1px to eliminate fringes.
    2. Layer Merging: Clean alpha-composite base, choked subject, and vector typography.
    3. Non-Crushing Color Grade: Defaults preserve natural skin tones and dark attire;
       shadow-crushing 2.0*(bgr**2) S-curve is disabled to keep Dr. Yahya vibrant.
    4. Film Grain: Injects 1.5% monochromatic Gaussian noise for photographic realism.
    """
    out_dir = Path("media/filmora_exports/thumbnails")
    out_dir.mkdir(parents=True, exist_ok=True)
    target_path = Path(output_path) if output_path else (out_dir / "master_thumbnail_cinematic.jpg")
    target_path.parent.mkdir(parents=True, exist_ok=True)

    # 1. Convert base layer to PIL RGBA
    if isinstance(base_layer, (str, Path)):
        base_pil = Image.open(str(base_layer)).convert("RGBA")
    elif isinstance(base_layer, np.ndarray):
        base_pil = Image.fromarray(cv2.cvtColor(base_layer, cv2.COLOR_BGR2RGBA) if base_layer.shape[2] == 3 else base_layer)
    else:
        base_pil = base_layer.convert("RGBA")

    bw, bh = base_pil.size

    # 2. Process subject layer with 1px alpha mask choke
    if subject_layer is not None:
        if isinstance(subject_layer, (str, Path)):
            sub_pil = Image.open(str(subject_layer)).convert("RGBA")
        elif isinstance(subject_layer, np.ndarray):
            sub_pil = Image.fromarray(cv2.cvtColor(subject_layer, cv2.COLOR_BGR2RGBA) if subject_layer.shape[2] == 3 else subject_layer)
        else:
            sub_pil = subject_layer.convert("RGBA")

        if sub_pil.size != (bw, bh):
            sub_pil = sub_pil.resize((bw, bh), Image.Resampling.LANCZOS)

        sub_np = np.array(sub_pil)
        sub_alpha = sub_np[:, :, 3]

        if choke_pixels > 0:
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
            choked_alpha = cv2.erode(sub_alpha, kernel, iterations=choke_pixels)
            sub_np[:, :, 3] = choked_alpha
            sub_pil = Image.fromarray(sub_np)

        merged_pil = Image.alpha_composite(base_pil, sub_pil)
    else:
        merged_pil = base_pil

    # 3. Add typography layer
    if typography_layer is not None:
        if isinstance(typography_layer, (str, Path)):
            typo_pil = Image.open(str(typography_layer)).convert("RGBA")
        elif isinstance(typography_layer, np.ndarray):
            typo_pil = Image.fromarray(cv2.cvtColor(typography_layer, cv2.COLOR_BGR2RGBA) if typography_layer.shape[2] == 3 else typography_layer)
        else:
            typo_pil = typography_layer.convert("RGBA")

        if typo_pil.size != (bw, bh):
            typo_pil = typo_pil.resize((bw, bh), Image.Resampling.LANCZOS)

        merged_pil = Image.alpha_composite(merged_pil, typo_pil)

    # 4. Color Grading in OpenCV (non-destructive; never crush darks with 2.0*(bgr**2))
    rgb_img = np.array(merged_pil.convert("RGB"))
    bgr = cv2.cvtColor(rgb_img, cv2.COLOR_RGB2BGR).astype(np.float32) / 255.0

    # A) Optional gentle highlight-only contrast curve (shadows < 0.5 untouched)
    if apply_s_curve:
        high_lift = np.where(bgr > 0.5, 0.5 + (bgr - 0.5) * 1.06, bgr)
        bgr = np.clip(high_lift, 0.0, 1.0)

    # B) Teal / Gold Color Balance
    if apply_teal_gold:
        # Luminance map
        lum = 0.299 * bgr[:, :, 2] + 0.587 * bgr[:, :, 1] + 0.114 * bgr[:, :, 0]
        lum = lum[:, :, np.newaxis]

        # Shadows (< 0.45): Push cool teal (boost blue, slightly boost green, suppress red)
        shadow_weight = np.clip((0.45 - lum) / 0.45, 0.0, 1.0)
        bgr[:, :, 0] += shadow_weight[:, :, 0] * 0.035   # Blue
        bgr[:, :, 1] += shadow_weight[:, :, 0] * 0.015   # Green
        bgr[:, :, 2] -= shadow_weight[:, :, 0] * 0.020   # Red

        # Highlights (> 0.55): Push warm gold (boost red & green, suppress deep blue)
        high_weight = np.clip((lum - 0.55) / 0.45, 0.0, 1.0)
        bgr[:, :, 2] += high_weight[:, :, 0] * 0.030   # Red
        bgr[:, :, 1] += high_weight[:, :, 0] * 0.018   # Green
        bgr[:, :, 0] -= high_weight[:, :, 0] * 0.020   # Blue

    bgr = np.clip(bgr, 0.0, 1.0)

    # C) 1.5% Monochromatic Gaussian Noise Injection
    if noise_intensity > 0.0:
        np.random.seed(1337)
        # Generate 1-channel monochromatic grain
        grain = np.random.normal(0.0, noise_intensity, (bh, bw)).astype(np.float32)
        grain_3ch = np.dstack([grain, grain, grain])
        bgr = np.clip(bgr + grain_3ch, 0.0, 1.0)

    # 5. Final Output Export
    final_uint8 = (bgr * 255.0).astype(np.uint8)
    final_rgb = cv2.cvtColor(final_uint8, cv2.COLOR_BGR2RGB)
    out_img = Image.fromarray(final_rgb)

    if str(target_path).lower().endswith(".png"):
        out_img.save(target_path, "PNG", optimize=True)
    else:
        out_img.save(target_path, "JPEG", quality=96, subsampling=0)

    logger.info("Successfully produced cinematic master image: %s", target_path)
    return str(target_path)


# ==============================================================================
# STAGE 5: render_benchmark_concept_thumbnail() (Multi-Layout Z-Depth Compositor)
# ==============================================================================


def _prepare_clean_relit_cutout(
    portrait_path: Path,
    target_h: int,
    left_rim_rgb: Tuple[int, int, int],
    right_rim_rgb: Tuple[int, int, int],
) -> Image.Image:
    """Prepare halo-free, highlight-safe Dr. Yahya RGBA cutout with dynamic dual-rim lighting."""
    im = Image.open(portrait_path).convert("RGBA")
    aspect = im.width / max(1, im.height)
    target_w = max(1, int(round(target_h * aspect)))
    im = im.resize((target_w, target_h), Image.Resampling.LANCZOS)

    port_np = np.array(im)
    bgr = cv2.cvtColor(port_np[:, :, :3], cv2.COLOR_RGB2BGR)
    alpha = port_np[:, :, 3]

    h_p, w_p = alpha.shape
    num_cc, labels_cc, stats_cc, _ = cv2.connectedComponentsWithStats((alpha > 12).astype(np.uint8), connectivity=8)
    if num_cc > 2:
        min_keep = max(500, int(0.01 * h_p * w_p))
        largest_lbl = 1 + int(np.argmax(stats_cc[1:, cv2.CC_STAT_AREA]))
        keep_fg = labels_cc == largest_lbl
        for lbl in range(1, num_cc):
            if stats_cc[lbl, cv2.CC_STAT_AREA] >= min_keep:
                keep_fg |= (labels_cc == lbl)
        alpha = np.where(keep_fg, alpha, 0).astype(np.uint8)

    r_u8 = port_np[:, :, 0].astype(np.int16)
    b_u8 = port_np[:, :, 2].astype(np.int16)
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
                has_cloth = bool(np.any((r_u8[row_idx, col_idx + 1 : x_cloth_scan] < 55) & (alpha[row_idx, col_idx + 1 : x_cloth_scan] > 80)))
                if col_idx < x_far_edge or has_cloth:
                    alpha[row_idx, col_idx] = 0

    alpha = cv2.GaussianBlur(np.where(alpha < 12, 0, alpha).astype(np.uint8), (3, 3), 0.55)

    solid_mask = (alpha >= 200).astype(np.float32)
    if np.any(solid_mask > 0.5):
        dil_w = cv2.GaussianBlur(solid_mask, (9, 9), 2.5)
        dil_bgr = cv2.GaussianBlur(bgr.astype(np.float32) * solid_mask[:, :, None], (9, 9), 2.5)
        clean_bgr = dil_bgr / np.maximum(dil_w, 1e-4)[:, :, None]
        bmask = ((alpha > 0) & (alpha < 200) & (dil_w > 0.02))[:, :, None]
        bgr = np.clip(np.where(bmask, clean_bgr, bgr.astype(np.float32)), 0, 255).astype(np.uint8)

    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    l_u8, a_u8, b_u8 = cv2.split(lab)
    l_chan = l_u8.astype(np.float32)
    l_chan = np.where(l_chan > 205.0, 205.0 + (l_chan - 205.0) * 0.30, l_chan)
    bgr_cal = cv2.cvtColor(np.clip(np.dstack([l_chan, a_u8.astype(np.float32), b_u8.astype(np.float32)]), 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)

    edge_k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    rim = np.clip((alpha.astype(np.float32) - cv2.erode(alpha, edge_k, iterations=1).astype(np.float32)) / 255.0, 0.0, 1.0)
    rim = cv2.GaussianBlur(rim, (15, 15), 5.0) * 0.22
    # Restrict subtle rim light strictly to head/hairline so black shirt shoulders stay crisp with zero yellow outline
    y_head_mask = np.clip((0.38 * h_p - np.arange(h_p, dtype=np.float32)[:, None]) / max(1.0, 0.08 * h_p), 0.0, 1.0)
    rim = rim * y_head_mask
    x_idx = np.linspace(1.0, 0.0, w_p, dtype=np.float32)[None, :, None]
    rim_l = np.array([left_rim_rgb[2], left_rim_rgb[1], left_rim_rgb[0]], dtype=np.float32)
    rim_r = np.array([right_rim_rgb[2], right_rim_rgb[1], right_rim_rgb[0]], dtype=np.float32)
    lit = bgr_cal.astype(np.float32) + rim[:, :, None] * (x_idx * rim_l + (1.0 - x_idx) * rim_r)
    lit = np.clip(lit, 0, 255).astype(np.uint8)

    out = Image.fromarray(cv2.cvtColor(lit, cv2.COLOR_BGR2RGBA))
    out.putalpha(Image.fromarray(alpha))
    return out


def _draw_fitted_seamfree_phrase(
    layer: Image.Image,
    text: str,
    x_box: int,
    y_top: int,
    max_w: int,
    base_px: int,
    fill_rgba: Tuple[int, int, int, int],
    align: str = "right",
) -> Tuple[int, int, int, int]:
    """Fit Arabic phrase inside max_w and composite with solid seam-free silhouette stroke."""
    clean = " ".join((text or "").strip().split())
    if not clean:
        return (x_box, y_top, 1, 1)
    probe = ImageDraw.Draw(layer)
    font = get_system_font("Cairo-Black.ttf", base_px)
    shaped = safe_arabic_text(clean)
    bb = probe.textbbox((0, 0), shaped, font=font, stroke_width=0)
    tw = max(1, bb[2] - bb[0])
    if tw > max_w:
        scaled = max(48, int(base_px * (max_w / tw) * 0.94))
        font = get_system_font("Cairo-Black.ttf", scaled)
        bb = probe.textbbox((0, 0), shaped, font=font, stroke_width=0)
        tw = max(1, bb[2] - bb[0])
    if align == "center":
        dx = x_box + max(0, (max_w - tw) // 2)
    elif align == "left":
        dx = x_box
    else:
        dx = x_box + max(0, max_w - tw)
    return _composite_seamfree_word_line(
        target_layer=layer,
        reshaped_text=shaped,
        draw_pos_x=dx,
        draw_pos_y=y_top,
        font=font,
        fill_rgba=fill_rgba,
        stroke_kernel_size=11,
    )


def _synthesize_brand_locked_backdrop(width: int = 1920, height: int = 1080) -> Image.Image:
    """Synthesize strict Hawadeet Business studio backdrop:
    Deep Imperial Emerald (#0D3B2A) -> Obsidian Slate (#07120E) + grayscale bokeh + 6% Bullion Gold (#D4AF37) grid.
    """
    # 1. Deep Imperial Emerald (#0D3B2A = 13, 59, 42) focal core -> Obsidian Slate (#07120E = 7, 18, 14) vignette
    cx, cy = int(width * 0.38), int(height * 0.44)
    max_dist = math.hypot(width, height) * 0.64
    base_center = np.array([13.0, 59.0, 42.0], dtype=np.float32)
    base_edge = np.array([7.0, 18.0, 14.0], dtype=np.float32)
    y_coords, x_coords = np.ogrid[:height, :width]
    dist = np.sqrt((x_coords - cx) ** 2 + (y_coords - cy) ** 2)
    norm_dist = np.clip(dist / max(1.0, max_dist), 0.0, 1.0)[:, :, np.newaxis]
    studio_arr = base_center * (1.0 - norm_dist) + base_edge * norm_dist

    # 2. Subtle desaturated architectural bokeh (luminance only -> zero off-brand color cast)
    studio_candidates = [
        Path("media/backgrounds/el_daheeh_style_study_bokeh_4k.jpg"),
        Path("media/backgrounds/el_daheeh_style_executive_wide_4k.jpg"),
        Path("media/backgrounds/room_corner_3_zoom10.jpg"),
    ]
    chosen_plate = next((p for p in studio_candidates if p.exists()), None)
    if chosen_plate is not None:
        try:
            plate = Image.open(chosen_plate).convert("L")
            scale = max(width / max(1, plate.width), height / max(1, plate.height))
            rw, rh = int(plate.width * scale), int(plate.height * scale)
            plate = plate.resize((rw, rh), Image.Resampling.LANCZOS)
            lx, ty = (rw - width) // 2, (rh - height) // 2
            plate = plate.crop((lx, ty, lx + width, ty + height)).filter(ImageFilter.GaussianBlur(radius=9.0))
            lum = (np.array(plate, dtype=np.float32) / 255.0)[:, :, None]
            # Blend subtle emerald-tinted studio luminance without introducing orange/cyan/pink hues
            tinted_bokeh = lum * np.array([18.0, 68.0, 50.0], dtype=np.float32)
            studio_arr = np.clip(studio_arr * 0.84 + tinted_bokeh * 0.20, 0, 255)
        except Exception as exc:
            logger.debug("Brand backdrop bokeh skipped: %s", exc)

    # 3. Soft right-side Bullion Gold (#D4AF37) key glow behind host zone (42% right)
    rx, ry = int(width * 0.78), int(height * 0.50)
    r_dist = np.sqrt(((x_coords - rx) * 0.85) ** 2 + (y_coords - ry) ** 2)
    r_glow = np.exp(-(r_dist ** 2) / (2.0 * (430.0 ** 2)))[:, :, None]
    studio_arr = np.clip(studio_arr + r_glow * np.array([34.0, 28.0, 10.0], dtype=np.float32), 0, 255)

    canvas = Image.fromarray(studio_arr.astype(np.uint8), mode="RGB").convert("RGBA")

    # 4. Subtle 6% Bullion Gold (#D4AF37, alpha=15) architectural grid overlay
    grid_overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid_overlay)
    grid_col = (212, 175, 55, 15)  # ~6% opacity Bullion Gold
    step = 72
    for gx in range(0, width, step):
        gd.line([(gx, 0), (gx, height)], fill=grid_col, width=1)
    for gy in range(0, height, step):
        gd.line([(0, gy), (width, gy)], fill=grid_col, width=1)
    # Minimal hairline architectural intersection crosses every 216px
    cross_col = (212, 175, 55, 28)
    for gx in range(step, width, step * 3):
        for gy in range(step, height, step * 3):
            gd.line([(gx - 6, gy), (gx + 6, gy)], fill=cross_col, width=1)
            gd.line([(gx, gy - 6), (gx, gy + 6)], fill=cross_col, width=1)

    return Image.alpha_composite(canvas, grid_overlay)


def _fit_latin_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    font_file: str,
    start_px: int,
    min_px: int,
    max_w: int,
) -> Tuple[ImageFont.FreeTypeFont, int, int]:
    """Select largest font size in [min_px, start_px] where text width <= max_w."""
    for sz in range(start_px, min_px - 1, -4):
        fnt = get_system_font(font_file, sz)
        bb = draw.textbbox((0, 0), text, font=fnt)
        tw, th = max(1, bb[2] - bb[0]), max(1, bb[3] - bb[1])
        if tw <= max_w:
            return fnt, tw, th
    fnt = get_system_font(font_file, min_px)
    bb = draw.textbbox((0, 0), text, font=fnt)
    return fnt, max(1, bb[2] - bb[0]), max(1, bb[3] - bb[1])


def _wrap_text_two_lines(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_w: int,
) -> List[str]:
    """Wrap short ASCII/Latin entity titles into at most 2 clean balanced lines."""
    words = (text or "").strip().split()
    if not words:
        return [""]
    lines: List[str] = []
    cur: List[str] = []
    for w in words:
        cand = " ".join(cur + [w])
        bb = draw.textbbox((0, 0), cand, font=font)
        if (bb[2] - bb[0]) <= max_w or not cur:
            cur.append(w)
        else:
            lines.append(" ".join(cur))
            cur = [w]
            if len(lines) == 1:
                # Put remaining words into second line
                continue
    if cur:
        lines.append(" ".join(cur))
    return lines[:2]


def _paste_banner_with_shadow(canvas: Image.Image, card: Image.Image, x: int, y: int) -> None:
    """Paste an RGBA hero banner onto canvas with crisp architectural drop shadow."""
    bw, bh = canvas.size
    shad = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    alpha = card.split()[3]
    shad.paste((0, 0, 0, 175), (x + 12, y + 16), mask=alpha)
    shad = shad.filter(ImageFilter.GaussianBlur(radius=18))
    canvas.alpha_composite(shad)
    canvas.paste(card, (x, y), card)


def _draw_sparkline_box(
    draw: ImageDraw.ImageDraw,
    box: Tuple[int, int, int, int],
    status_label: str,
    trend_dir: str,
) -> None:
    """Render clean crimson-to-gold vector trend sparkline & status pill inside Hero Banner."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=(7, 18, 14, 245), outline=(212, 175, 55, 160), width=2)

    # Subtle internal horizontal dashed baseline
    mid_y = y0 + int(h * 0.50)
    for dx in range(x0 + 16, x1 - 16, 14):
        draw.line([(dx, mid_y), (min(dx + 7, x1 - 16), mid_y)], fill=(212, 175, 55, 65), width=1)

    if trend_dir == "crash":
        pts = [
            (x0 + 22, y0 + 42),
            (x0 + int(w * 0.34), y0 + 54),
            (x0 + int(w * 0.56), y0 + 96),
            (x0 + int(w * 0.78), y0 + 118),
            (x1 - 24, y1 - 58),
        ]
        line_col = (220, 38, 38, 255)
        badge_bg = (120, 18, 24, 245)
        badge_border = (220, 38, 38, 255)
        badge_fg = (255, 255, 255, 255)
    elif trend_dir == "rally":
        pts = [
            (x0 + 22, y1 - 62),
            (x0 + int(w * 0.30), y1 - 74),
            (x0 + int(w * 0.55), y0 + 88),
            (x0 + int(w * 0.78), y0 + 58),
            (x1 - 24, y0 + 36),
        ]
        line_col = (250, 204, 21, 255)
        badge_bg = (13, 59, 42, 245)
        badge_border = (212, 175, 55, 255)
        badge_fg = (250, 204, 21, 255)
    else:  # crash_to_rally (forensic drop -> emerald gold breakout)
        crash_pts = [
            (x0 + 20, y0 + 52),
            (x0 + int(w * 0.24), y0 + 76),
            (x0 + int(w * 0.44), y1 - 66),
        ]
        rally_pts = [
            (x0 + int(w * 0.44), y1 - 66),
            (x0 + int(w * 0.68), y0 + 72),
            (x1 - 24, y0 + 36),
        ]
        draw.line(crash_pts, fill=(220, 38, 38, 255), width=6)
        draw.line(rally_pts, fill=(250, 204, 21, 255), width=7)
        # Arrowhead at rally peak
        ax, ay = rally_pts[-1]
        draw.polygon([(ax + 6, ay - 6), (ax - 12, ay - 2), (ax - 2, ay + 12)], fill=(250, 204, 21, 255))
        # Pivot dot
        px_d, py_d = crash_pts[-1]
        draw.ellipse([px_d - 6, py_d - 6, px_d + 6, py_d + 6], fill=(220, 38, 38, 255), outline=(255, 255, 255, 255), width=2)
        pts = None
        line_col = (250, 204, 21, 255)
        badge_bg = (13, 59, 42, 245)
        badge_border = (212, 175, 55, 255)
        badge_fg = (250, 204, 21, 255)

    if pts is not None:
        draw.line(pts, fill=line_col, width=7)
        ex, ey = pts[-1]
        draw.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=line_col)

    # Bottom status pill inside chart box (exact visual-ink vertical/horizontal centering)
    pill_h = 40
    pill_box = (x0 + 14, y1 - pill_h - 12, x1 - 14, y1 - 12)
    draw.rounded_rectangle(list(pill_box), radius=10, fill=badge_bg, outline=badge_border, width=2)
    f_pill, _, _ = _fit_latin_font(draw, status_label.upper(), "Cairo-Black.ttf", 21, 13, w - 42)
    _draw_centered_in_box(draw, pill_box, status_label.upper(), f_pill, badge_fg)


def _draw_centered_in_box(
    draw: ImageDraw.ImageDraw,
    box: Tuple[int, int, int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int, int],
) -> None:
    """Draw single-line text centered using its true Pillow ink bounding box (compensating ascender bearing)."""
    x0, y0, x1, y1 = box
    bb = draw.textbbox((0, 0), text, font=font)
    tw = max(1, bb[2] - bb[0])
    th = max(1, bb[3] - bb[1])
    dx = x0 + ((x1 - x0) - tw) // 2 - bb[0]
    dy = y0 + ((y1 - y0) - th) // 2 - bb[1]
    draw.text((dx, dy), text, font=font, fill=fill)


def _normalize_banner_metadata(text: str) -> str:
    """Keep Hero Banner subtitles pure crisp English if bilingual-mixed, or shape pure Arabic safely."""
    raw = " ".join((text or "").strip().split())
    if not raw:
        return ""
    has_ar = any(0x0600 <= ord(c) <= 0x06FF for c in raw)
    if not has_ar:
        return raw.upper()
    if "//" in raw:
        english_parts = [seg.strip() for seg in raw.split("//") if seg.strip() and not any(0x0600 <= ord(c) <= 0x06FF for c in seg)]
        if english_parts:
            return " // ".join(english_parts).upper()
    return safe_arabic_text(raw)


def _compact_hero_metric(hero_text: str, mode: str) -> str:
    """Compact verbose figures ($250,000 -> $250K, vs -> arrow) for mobile-legible 125-135px display."""
    raw = " ".join((hero_text or "").strip().split())
    if not raw:
        return "1959 → 1975" if mode == "crisis_turnaround_banner" else "$250K"
    up = raw.upper()
    if mode == "crisis_turnaround_banner":
        up = re.sub(r"\s*(?:VS|->|TO)\s*", " → ", up)
        return up
    # Convert $250,000 or $27.7 BILLION to compact notation
    m_k = re.match(r"^\$?(\d+(?:\.\d+)?),000$", up)
    if m_k:
        prefix = "$" if up.startswith("$") else ""
        return f"{prefix}{m_k.group(1)}K"
    m_b = re.match(r"^\$?(\d+(?:\.\d+)?)\s*BILLION$", up)
    if m_b:
        return f"${m_b.group(1)}B"
    m_m = re.match(r"^\$?(\d+(?:\.\d+)?)\s*MILLION$", up)
    if m_m:
        return f"${m_m.group(1)}M"
    return up


def _compact_pill_label(sublabel: str, right_status: str, mode: str) -> str:
    """Return a single punchy uppercase 44px+ pill label (no cramped multi-line copy)."""
    if mode == "crisis_turnaround_banner":
        sub_up = (sublabel or "").upper()
        if "MYTH" in sub_up or "BCG" in sub_up or "DEBUNK" in sub_up:
            return "MYTH DEBUNKED"
        return "MYTH DEBUNKED" if not right_status else right_status.strip().upper()[:18]
    rs = " ".join((right_status or "").strip().split()).upper()
    sb = " ".join((sublabel or "").strip().split()).upper()
    if "50%" in rs or "50%" in sb:
        return "50% US MARKET"
    if "BANKRUPT" in sb:
        return "BANKRUPTCY TO #1"
    if rs and len(rs) <= 18:
        return rs
    words = sb.split()
    return " ".join(words[:3]) if words else "50% MARKET"


def _compact_arena_label(raw_label: str, fallback: str) -> str:
    """Turn 'DELIBERATE PLAN (305cc)' -> '305cc PLAN' and 'EMERGENT PIVOT (50cc)' -> '50cc PIVOT'."""
    txt = " ".join((raw_label or fallback).strip().split())
    up = txt.upper()
    if "305CC" in up:
        return "305cc PLAN"
    if "50CC" in up:
        return "50cc PIVOT"
    if "DELIBERATE" in up and "PLAN" in up:
        return "PLAN A (FAIL)"
    if "EMERGENT" in up and "PIVOT" in up:
        return "50% PIVOT"
    cleaned = re.sub(r"\([^)]*\)", "", up).strip()
    words = cleaned.split()
    if len(words) <= 2 and len(cleaned) <= 14:
        return cleaned
    return (" ".join(words[:2]))[:14] or fallback


def _detect_corporate_brand(concept: Dict[str, Any]) -> str:
    """Identify flagship company/subject from concept metadata for iconic vector emblem rendering."""
    mg = concept.get("midground_element") or {}
    bag = " ".join([
        str(concept.get("episode_topic") or ""),
        str(concept.get("hook_arabic") or ""),
        str(mg.get("sublabel") or ""),
        str(mg.get("hero_text") or ""),
        " ".join(str(e) for e in (mg.get("entities") or [])),
    ]).lower()
    if any(k in bag for k in ("honda", "هوندا", "305cc", "50cc", "1959")):
        return "honda"
    if any(k in bag for k in ("slack", "سلاك", "salesforce")):
        return "slack"
    if any(k in bag for k in ("uber", "أوبر")):
        return "uber"
    if any(k in bag for k in ("nokia", "نوكيا")):
        return "nokia"
    if any(k in bag for k in ("southwest", "airline", "طيران")):
        return "southwest"
    return "generic"


def _encode_file_data_uri(path: Path, mime: str) -> str:
    """Read local binary asset and return base64 data URI for self-contained Playwright rendering."""
    if not path or not path.exists():
        return ""
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def _encode_pil_png_data_uri(im: Image.Image) -> str:
    """Encode an in-memory PIL RGBA image into a lossless PNG base64 data URI."""
    import io

    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return f"data:image/png;base64,{base64.b64encode(buf.getvalue()).decode('ascii')}"


def _build_corporate_emblem_svg(brand: str) -> str:
    """Return high-contrast corporate SVG emblem scaled for a 175x175 white rounded badge."""
    if brand == "honda":
        # Iconic bold Honda Crimson Wing + signature H crest
        return """<svg viewBox="0 0 140 140" width="142" height="142" xmlns="http://www.w3.org/2000/svg">
          <g fill="none" fill-rule="evenodd">
            <path d="M18 42 C52 38, 86 22, 122 14 C105 32, 82 44, 48 48 Z" fill="#DC2626"/>
            <path d="M22 54 C54 51, 84 40, 114 31 C98 46, 76 56, 46 60 Z" fill="#DC2626"/>
            <path d="M26 65 C52 63, 76 56, 102 48 C88 60, 68 68, 44 71 Z" fill="#B91C1C"/>
            <rect x="26" y="76" width="88" height="48" rx="12" fill="#DC2626" stroke="#D4AF37" stroke-width="3"/>
            <path d="M44 84 L55 84 L55 96 L85 96 L85 84 L96 84 L96 116 L85 116 L85 104 L55 104 L55 116 L44 116 Z" fill="#FFFFFF"/>
          </g>
        </svg>"""
    if brand == "slack":
        return """<svg viewBox="0 0 120 120" width="132" height="132" xmlns="http://www.w3.org/2000/svg">
          <rect x="20" y="44" width="34" height="13" rx="6.5" fill="#36C5F0"/>
          <circle cx="47.5" cy="31.5" r="6.5" fill="#36C5F0"/>
          <rect x="63" y="20" width="13" height="34" rx="6.5" fill="#2EB67D"/>
          <circle cx="88.5" cy="47.5" r="6.5" fill="#2EB67D"/>
          <rect x="66" y="63" width="34" height="13" rx="6.5" fill="#ECB22E"/>
          <circle cx="72.5" cy="88.5" r="6.5" fill="#ECB22E"/>
          <rect x="44" y="66" width="13" height="34" rx="6.5" fill="#E01E5A"/>
          <circle cx="31.5" cy="72.5" r="6.5" fill="#E01E5A"/>
        </svg>"""
    # Generic Bullion Gold & Forensic Crimson corporate vault shield
    return """<svg viewBox="0 0 120 120" width="132" height="132" xmlns="http://www.w3.org/2000/svg">
      <path d="M60 12 L104 30 V62 C104 88 84 105 60 112 C36 105 16 88 16 62 V30 Z" fill="#0D3B2A" stroke="#D4AF37" stroke-width="5"/>
      <path d="M36 74 L52 56 L66 66 L86 40" fill="none" stroke="#FACC15" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M74 40 L86 40 L86 52" fill="none" stroke="#DC2626" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""


def _build_arena_side_svg(side: str) -> str:
    """Return high-contrast crimson (plan fail) or emerald-gold (emergent breakout) icon for VS arena."""
    if side == "left":
        # Heavy 305cc cruiser plan blocked by bold Forensic Crimson crash cross
        return """<svg viewBox="0 0 130 130" width="130" height="130" xmlns="http://www.w3.org/2000/svg">
          <rect x="14" y="18" width="102" height="94" rx="14" fill="#FEE2E2" stroke="#DC2626" stroke-width="4"/>
          <path d="M30 56 H86 M30 76 H66 M30 38 H96" stroke="#991B1B" stroke-width="7" stroke-linecap="round"/>
          <circle cx="88" cy="84" r="24" fill="#DC2626" stroke="#FFFFFF" stroke-width="4"/>
          <path d="M78 74 L98 94 M98 74 L78 94" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round"/>
        </svg>"""
    # Emergent 50cc agile surge chevron in Imperial Emerald & Bullion Gold
    return """<svg viewBox="0 0 130 130" width="130" height="130" xmlns="http://www.w3.org/2000/svg">
      <circle cx="65" cy="65" r="50" fill="#0D3B2A" stroke="#D4AF37" stroke-width="5"/>
      <path d="M34 84 L56 62 L72 72 L96 40" fill="none" stroke="#FACC15" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
      <polygon points="98,28 104,54 80,42" fill="#FACC15"/>
    </svg>"""


def _split_arabic_rows(hook_ar: str, max_line_px: int = 1005) -> Tuple[List[List[str]], int]:
    """Split 2-5 Arabic words into 1-2 balanced rows and pick optimal 165-185px Cairo-Black font size."""
    cleaned_hook = re.sub(r"(?:^|\s)الـ\s+(?=\d)", " ", hook_ar or "صدفة أنقذت هوندا!").strip()
    words = " ".join(cleaned_hook.split()).split()[:6]
    if not words:
        words = ["صدفة", "أنقذت", "هوندا!"]

    connectors = {"الـ", "في", "من", "عن", "على", "مع", "ضد", "بين", "إلى", "الى", "و"}
    if len(words) == 1:
        rows = [words]
    elif len(words) == 2:
        rows = [[words[0]], [words[1]]]
    elif len(words) == 3:
        probe = ImageDraw.Draw(Image.new("RGBA", (10, 10), (0, 0, 0, 0)))
        f_probe = get_system_font("Cairo-Black.ttf", 172)
        w21 = probe.textbbox((0, 0), safe_arabic_text(f"{words[0]} {words[1]}"), font=f_probe)[2]
        w12 = probe.textbbox((0, 0), safe_arabic_text(f"{words[1]} {words[2]}"), font=f_probe)[2]
        if words[1] in connectors:
            rows = [[words[0]], words[1:]]
        else:
            rows = [words[:2], words[2:]] if w21 <= w12 + 130 else [[words[0]], words[1:]]
    else:
        if words[1] in connectors:
            rows = [[words[0]], words[1:]]
        else:
            rows = [words[:2], words[2:]]

    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10), (0, 0, 0, 0)))
    chosen_px = 166
    for cand in range(185, 164, -2):
        f_test = get_system_font("Cairo-Black.ttf", cand)
        fits = True
        for rw_list in rows:
            line_w = probe.textbbox((0, 0), safe_arabic_text(" ".join(rw_list)), font=f_test)[2]
            if line_w > max_line_px:
                fits = False
                break
        if fits:
            chosen_px = cand
            break

    return rows, chosen_px


def _render_seamfree_arabic_row_pair(
    rw_list: List[str],
    hl_clean: str,
    transform_css: str = "",
    ink_only: bool = False,
    font_px_override: Optional[int] = None,
    no_black_stroke: bool = False,
) -> str:
    """Render one HTML Arabic row using 2-layer stroke/fill stacking so glyphs never show black seams."""
    spans_fg: List[str] = []
    spans_bg: List[str] = []
    punct_strip = "!؟?.,،:؛\"'«»()[]"
    hl_norm = hl_clean.strip(punct_strip).strip()
    hl_tokens = [t.strip(punct_strip).strip() for t in hl_norm.split() if t.strip(punct_strip).strip()]
    exact_token_hit = bool(
        hl_norm
        and len(hl_tokens) <= 1
        and any(w.strip(punct_strip).strip() == hl_norm for w in rw_list)
    )
    for w in rw_list:
        esc_w = html.escape(w)
        w_norm = w.strip(punct_strip).strip()
        if len(hl_tokens) >= 2:
            is_hl = bool(w_norm and w_norm in hl_tokens)
        elif exact_token_hit:
            is_hl = bool(hl_norm and w_norm == hl_norm)
        else:
            is_hl = bool(
                hl_norm
                and (
                    w_norm == hl_norm
                    or (len(hl_norm) >= 3 and hl_norm in w_norm)
                )
            )
        cls = "ar-word ink hl" if (ink_only and is_hl) else ("ar-word ink" if ink_only else ("ar-word hl" if is_hl else "ar-word"))
        spans_fg.append(f'<span class="{cls}">{esc_w}</span>')
        if not ink_only and not no_black_stroke:
            spans_bg.append(f'<span class="ar-word-bg">{esc_w}</span>')

    wrap_attr = f' style="{transform_css}"' if transform_css else ""
    row_font_attr = f' style="font-size:{int(font_px_override)}px;"' if font_px_override else ""

    if ink_only:
        ink_style_parts = [p for p in (transform_css, f"font-size:{int(font_px_override)}px;" if font_px_override else "") if p]
        ink_attr = f' style="{" ".join(ink_style_parts)}"' if ink_style_parts else ""
        return f'<div class="ar-row ar-row-ink"{ink_attr}>{" ".join(spans_fg)}</div>'

    if no_black_stroke:
        return (
            f'<div class="ar-row-wrap"{wrap_attr}>'
            f'<div class="ar-row ar-row-clean"{row_font_attr}>{" ".join(spans_fg)}</div>'
            f'</div>'
        )

    return (
        f'<div class="ar-row-wrap"{wrap_attr}>'
        f'<div class="ar-row ar-row-stroke"{row_font_attr} aria-hidden="true">{" ".join(spans_bg)}</div>'
        f'<div class="ar-row ar-row-fill"{row_font_attr}>{" ".join(spans_fg)}</div>'
        f'</div>'
    )


def _format_hook_rows_html(
    hook_ar: str,
    highlight_word: str,
    max_width_px: int = 965,
    font_px_hint: Optional[int] = None,
    ink_only: bool = False,
) -> Tuple[str, int, List[List[str]]]:
    """Format balanced 2-row Arabic hook HTML and return (html, font_px, rows)."""
    rows, chosen_px = _split_arabic_rows(hook_ar, max_line_px=max_width_px + 35)
    if font_px_hint and 140 <= int(font_px_hint) <= 205:
        chosen_px = int(font_px_hint)

    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10), (0, 0, 0, 0)))
    f_final = get_system_font("Cairo-Black.ttf", chosen_px)
    max_line_w = max(
        probe.textbbox((0, 0), safe_arabic_text(" ".join(rw_list)), font=f_final)[2]
        for rw_list in rows
    )
    scale_x = min(1.0, float(max_width_px) / max(1, max_line_w))
    transform_css = f"transform:scaleX({scale_x:.4f});transform-origin:right center;" if scale_x < 0.995 else ""

    hl_clean = (highlight_word or "").strip()
    html_rows = [
        _render_seamfree_arabic_row_pair(rw_list, hl_clean, transform_css=transform_css, ink_only=ink_only)
        for rw_list in rows
    ]
    return "".join(html_rows), chosen_px, rows


def _resolve_subject_photo_path(
    concept: Dict[str, Any],
    archival_props: Optional[List[str]],
) -> Optional[Path]:
    """Pick the highest-priority local raster photograph for Z0 compositing."""
    candidates: List[str] = []
    if concept.get("subject_photo_path"):
        candidates.append(str(concept["subject_photo_path"]))
    for p in archival_props or []:
        if p:
            candidates.append(str(p))

    raster_exts = {".jpg", ".jpeg", ".png", ".webp"}
    for raw_p in candidates:
        p = Path(raw_p)
        if p.exists() and p.is_file() and p.suffix.lower() in raster_exts:
            return p
    return None


def _resolve_treatment_mode(concept: Dict[str, Any], geom: str) -> str:
    """Map concept treatment or legacy layout_geometry into treatment_a, treatment_b, or treatment_c."""
    t_raw = str(concept.get("typography_treatment") or "").strip().lower()
    if t_raw in ("treatment_a", "treatment_b", "treatment_c"):
        return t_raw
    if "treatment_b" in t_raw or geom == "split_comparison_arena":
        return "treatment_b"
    if "treatment_c" in t_raw or geom == "crisis_turnaround_banner":
        return "treatment_c"
    return "treatment_a"


def _is_ai_scene_path(subj_path: Optional[Path]) -> bool:
    """Distinguish custom Nano Banana / Flux AI scenes from raw Wikimedia archival photographs."""
    if subj_path is None:
        return False
    p = Path(subj_path)
    low_str = str(p).lower().replace("\\", "/")
    stem_low = p.stem.lower()
    return (
        "flux_scene" in stem_low
        or "custom_plate" in stem_low
        or "/custom_plates/" in low_str
    )


def _analyze_ai_scene_vertical_shift(subj_path: Optional[Path]) -> int:
    """Measure vertical luminance/edge saliency center in the left 62% and return upward Y shift (px)."""
    if subj_path is None or not Path(subj_path).exists():
        return 0
    try:
        img_bgr = cv2.imread(str(subj_path))
        if img_bgr is None:
            return 0
        h, w = img_bgr.shape[:2]
        left_w = max(32, int(w * 0.62))
        gray = cv2.cvtColor(img_bgr[:, :left_w], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
        edges = np.hypot(gx, gy)
        e_max = float(np.max(edges))
        norm_edges = edges / e_max if e_max > 1e-5 else edges
        # Ignore outer 4% border; weight luminance + edge richness toward salient objects
        saliency = 0.55 * (gray ** 1.35) + 0.45 * norm_edges
        y_lo, y_hi = int(h * 0.04), int(h * 0.96)
        row_energy = saliency[y_lo:y_hi].mean(axis=1)
        total = float(np.sum(row_energy))
        if total <= 1e-6:
            return 0
        ys = np.arange(y_lo, y_hi, dtype=np.float32)
        cy_norm = float(np.sum(ys * row_energy) / total) / float(max(1, h))
        # Target upper-left hero quadrant center (~32% height); shift upward when hero sits lower (>38%)
        if cy_norm <= 0.38:
            return 0
        return min(220, max(36, int((cy_norm - 0.32) * 760)))
    except Exception:
        return 0


def _prepare_z0_subject_layers(subj_path: Optional[Path]) -> Tuple[str, str]:
    """Return full-bleed (z0_scene_plate_uri, '') enforcing HARD BAN on rembg sticker cutouts."""
    if subj_path is None or not Path(subj_path).exists():
        return "", ""

    subj_path = Path(subj_path)
    mime_map = {".png": "image/png", ".webp": "image/webp"}
    mime = mime_map.get(subj_path.suffix.lower(), "image/jpeg")
    try:
        from PIL import ImageOps

        with Image.open(subj_path) as raw_im:
            rgb = ImageOps.exif_transpose(raw_im).convert("RGB")
            fitted = ImageOps.fit(rgb, (1920, 1080), method=Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        fitted.save(buf, format="JPEG", quality=92)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii"), ""
    except Exception:
        return _encode_file_data_uri(subj_path, mime), ""


def _build_benchmark_thumbnail_html(
    geom: str,
    concept: Dict[str, Any],
    hero_text: str,
    sublabel: str,
    entities: List[str],
    right_status: str,
    hook_ar: str,
    highlight_word: str,
    cutout_uri: str,
    cutout_x: int,
    cutout_w: int,
    cutout_h: int,
    logo_uri: str,
    font_black_uri: str,
    font_bold_uri: str,
    subject_photo_uri: str = "",
    subject_cutout_uri: str = "",
    style_overrides: Optional[Dict[str, Any]] = None,
    is_ai_scene: bool = False,
    scene_shift_y_px: int = 0,
) -> str:
    """Build 1920x1080 4-Plane Z-Depth HTML5/CSS3/SVG thumbnail with real subject photography & tactile Z3 typography."""
    treatment = _resolve_treatment_mode(concept, geom)
    base_directives = dict(concept.get("custom_css_directives") or {})
    directives = dict(base_directives)
    if style_overrides:
        directives.update({k: v for k, v in style_overrides.items() if v is not None})

    photo_scale = max(1.0, min(1.38, float(directives.get("photo_scale_boost", 1.06))))
    photo_bright = max(0.55, min(1.30, float(directives.get("photo_brightness", 0.90))))
    base_mg_x = max(480, min(780, int(base_directives.get("midground_offset_x", 640))))
    base_mg_y = max(24, min(90, int(base_directives.get("midground_offset_y", 38))))
    if style_overrides and style_overrides.get("midground_offset_x") is not None:
        ox = int(style_overrides["midground_offset_x"])
        mg_x = base_mg_x + ox if abs(ox) <= 300 else ox
    else:
        mg_x = base_mg_x
    mg_x = max(480, min(820, mg_x))

    if style_overrides and style_overrides.get("midground_offset_y") is not None:
        oy = int(style_overrides["midground_offset_y"])
        mg_y = base_mg_y + oy if abs(oy) <= 180 else oy
    else:
        mg_y = base_mg_y
    mg_y = max(20, min(110, mg_y))

    vignette_alpha = max(0.55, min(1.0, float(directives.get("vignette_strength", 0.88))))
    hook_px_hint = directives.get("hook_font_px")

    z_layout = concept.get("z_plane_layout") or {}
    raw_z1 = str(z_layout.get("z1_midground_text") or hero_text or "$250K").strip()
    z1_text = _compact_hero_metric(raw_z1, "forensic_metric_banner" if treatment != "treatment_c" else "crisis_turnaround_banner")
    if len(z1_text) > 7:
        z1_text = z1_text.split()[0][:7]
    z1_font_px = 380 if len(z1_text) <= 4 else (330 if len(z1_text) <= 6 else 290)
    show_z1 = bool(concept.get("pure_number_behind_head")) and not bool(subject_photo_uri or subject_cutout_uri)
    z1_display = "block" if show_z1 else "none"

    tracking_sub = str(concept.get("tracking_subtitle") or sublabel or "HONDA 1959 // THE ACCIDENTAL EMPIRE").strip().upper()
    badge_txt = str(concept.get("badge_text") or ("EPISODE 01 // 305CC VS 50CC" if treatment == "treatment_b" else "CLASSIFIED // 1959")).strip().upper()

    hl_clean = (highlight_word or "").strip()
    brand = _detect_corporate_brand(concept)
    emblem_svg = _build_corporate_emblem_svg(brand)

    # Build Z3 foreground typography according to the selected Treatment (A, B, or C)
    if treatment == "treatment_a":
        hook_rows_html, hook_px, _ = _format_hook_rows_html(
            hook_ar,
            highlight_word,
            max_width_px=965,
            font_px_hint=min(172, int(hook_px_hint)) if hook_px_hint else 172,
            ink_only=False,
        )
        z3_html = f"""
        <div class="z3-layer treatment-a">
          <div class="ar-stack aura-gold">{hook_rows_html}</div>
          <div class="tracking-subtitle">{html.escape(tracking_sub)}</div>
        </div>
        """
    elif treatment == "treatment_b":
        rows_b, base_px_b = _split_arabic_rows(hook_ar, max_line_px=950)
        if hook_px_hint and 145 <= int(hook_px_hint) <= 198:
            base_px_b = int(hook_px_hint)
        ribbon_row = rows_b[0] if rows_b else ["وهم", "الخطة"]
        explosion_row = rows_b[1] if len(rows_b) > 1 else [highlight_word or "المثالية"]
        probe = ImageDraw.Draw(Image.new("RGBA", (10, 10), (0, 0, 0, 0)))

        # Compute clean natural fit for skewed ribbon row without overflowing left margin
        ribbon_txt = safe_arabic_text(" ".join(ribbon_row))
        ribbon_px = min(152, base_px_b)
        for cand in range(min(152, base_px_b), 96, -4):
            w_cand = probe.textbbox((0, 0), ribbon_txt, font=get_system_font("Cairo-Black.ttf", cand))[2]
            if w_cand <= 660:
                ribbon_px = cand
                break
            ribbon_px = cand
        w_rib = probe.textbbox((0, 0), ribbon_txt, font=get_system_font("Cairo-Black.ttf", ribbon_px))[2]
        rib_scale = min(1.0, 680.0 / max(1, w_rib))
        rib_tcss = f"transform:scaleX({rib_scale:.4f});transform-origin:center center;" if rib_scale < 0.995 else ""

        exp_px = 205
        w_exp = probe.textbbox((0, 0), safe_arabic_text(" ".join(explosion_row)), font=get_system_font("Cairo-Black.ttf", exp_px))[2]
        if w_exp > 960:
            exp_px = max(172, int(exp_px * 960.0 / w_exp))
        w_exp2 = probe.textbbox((0, 0), safe_arabic_text(" ".join(explosion_row)), font=get_system_font("Cairo-Black.ttf", exp_px))[2]
        exp_scale = min(1.0, 955.0 / max(1, w_exp2))
        exp_tcss = f"transform:scaleX({exp_scale:.4f});transform-origin:right center;" if exp_scale < 0.995 else ""

        ribbon_inner_html = _render_seamfree_arabic_row_pair(
            ribbon_row,
            hl_clean="",  # Crisp stark white over skewed crimson ribbon
            transform_css=rib_tcss,
            ink_only=False,
            font_px_override=ribbon_px,
            no_black_stroke=True,
        )
        explosion_html = _render_seamfree_arabic_row_pair(
            explosion_row,
            hl_clean=explosion_row[0],  # Highlight explosion word in #FACC15
            transform_css=exp_tcss,
            ink_only=False,
            font_px_override=exp_px,
        )
        hook_px = exp_px
        z3_html = f"""
        <div class="z3-layer treatment-b">
          <div class="skewed-ribbon">
            <div class="unskew-text">{ribbon_inner_html}</div>
          </div>
          <div class="explosion-line">{explosion_html}</div>
        </div>
        """
    else:
        # Treatment C: Tilted Torn Archival Paper Slab + Classified Red Stamp
        hook_rows_html, hook_px, _ = _format_hook_rows_html(
            hook_ar,
            highlight_word,
            max_width_px=830,
            font_px_hint=int(hook_px_hint) if hook_px_hint else 176,
            ink_only=True,
        )
        z3_html = f"""
        <div class="z3-layer treatment-c">
          <div class="archival-slab-wrap">
            <div class="archival-slab">
              <div class="classified-stamp">{html.escape(badge_txt)}</div>
              <div class="slab-texture"></div>
              <div class="slab-paper-noise"></div>
              <div class="ar-stack slab-stack">{hook_rows_html}</div>
            </div>
          </div>
        </div>
        """

    logo_html = f'<img class="brand-logo" src="{logo_uri}" alt="Hawadeet Business" />' if logo_uri else ""
    host_html = (
        f'<img class="z2-host-cutout" src="{cutout_uri}" style="left:{cutout_x}px;width:{cutout_w}px;height:{cutout_h}px;" alt="Dr. Yahya Gaber" />'
        if cutout_uri
        else ""
    )
    if subject_photo_uri:
        if is_ai_scene and not subject_cutout_uri:
            # Frame the full 16:9 moody AI scene inside the upper-left 1200x675 stage above the bottom Arabic headline,
            # capping zoom at 1.06x so Draft 2 never crops off wheels/edges or drags ground clutter behind text.
            eff_scale = max(1.0, min(1.06, photo_scale))
            eff_bright = max(1.06, photo_bright)
            photo_html = (
                f'<img class="z0-scene-plate z0-subject-photo ai-scene-plate" src="{subject_photo_uri}" '
                f'style="transform:scale({eff_scale:.3f});transform-origin:center center;'
                f'filter:contrast(1.16) saturate(1.12) brightness({eff_bright:.3f});" alt="Subject Photo" />'
            )
        else:
            photo_html = (
                f'<img class="z0-scene-plate z0-subject-photo" src="{subject_photo_uri}" '
                f'style="transform:scale({photo_scale:.3f});'
                f'filter:contrast(1.10) saturate(1.08) brightness({photo_bright:.3f});" alt="Ambient Emerald Plate" />'
            )
    else:
        photo_html = ""
    wrap_cls = "z0-photo-wrap ai-scene-wrap" if (is_ai_scene and not subject_cutout_uri) else "z0-photo-wrap"
    cutout_hero_html = (
        f'<div class="z0-hero-backlight"></div><img class="z0-hero-cutout" src="{subject_cutout_uri}" alt="Hero Cutout" />'
        if subject_cutout_uri
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="ar">
<head>
<meta charset="utf-8" />
<style>
  @font-face {{
    font-family: 'Cairo';
    font-weight: 900;
    src: url('{font_black_uri}') format('truetype');
  }}
  @font-face {{
    font-family: 'Cairo';
    font-weight: 700;
    src: url('{font_bold_uri}') format('truetype');
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1920px;
    height: 1080px;
    overflow: hidden;
    background: #060E0B;
    font-family: 'Cairo', 'Segoe UI', Arial, sans-serif;
  }}
  .canvas {{
    position: relative;
    width: 1920px;
    height: 1080px;
    background: radial-gradient(ellipse at 72% 42%, #134E38 0%, #0D3B2A 38%, #060E0B 90%);
    overflow: hidden;
  }}
  /* Z0: ATMOSPHERIC PHOTOGRAPHIC SCENE LAYER */
  .z0-photo-wrap {{
    position: absolute;
    left: 0;
    top: 0;
    width: 1340px;
    height: 1080px;
    z-index: 1;
    overflow: hidden;
    -webkit-mask-image: linear-gradient(90deg, rgba(0,0,0,1) 0%, rgba(0,0,0,0.92) 58%, rgba(0,0,0,0.28) 84%, rgba(0,0,0,0) 100%);
    mask-image: linear-gradient(90deg, rgba(0,0,0,1) 0%, rgba(0,0,0,0.92) 58%, rgba(0,0,0,0.28) 84%, rgba(0,0,0,0) 100%);
  }}
  .z0-photo-wrap.ai-scene-wrap {{
    width: 1920px;
    height: 1080px;
    -webkit-mask-image: linear-gradient(90deg, rgba(0,0,0,1) 0%, rgba(0,0,0,0.96) 58%, rgba(0,0,0,0.28) 78%, rgba(0,0,0,0.06) 100%);
    mask-image: linear-gradient(90deg, rgba(0,0,0,1) 0%, rgba(0,0,0,0.96) 58%, rgba(0,0,0,0.28) 78%, rgba(0,0,0,0.06) 100%);
  }}
  .z0-scene-plate,
  .z0-subject-photo {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: left 15%;
    transform-origin: center center;
  }}
  .ai-scene-plate {{
    -webkit-mask-image: linear-gradient(180deg, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 66%, rgba(0,0,0,0.45) 84%, rgba(0,0,0,0) 100%);
    mask-image: linear-gradient(180deg, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 66%, rgba(0,0,0,0.45) 84%, rgba(0,0,0,0) 100%);
  }}
  .z0-atmosphere-mask {{
    position: absolute;
    inset: 0;
    z-index: 1;
    background:
      radial-gradient(circle at 26% 30%, rgba(212, 175, 55, 0.08) 0%, rgba(13, 59, 42, 0.04) 46%, rgba(6, 14, 11, 0.42) 88%),
      linear-gradient(180deg, rgba(5, 12, 9, 0.02) 0%, rgba(5, 12, 9, 0.04) 56%, rgba(5, 12, 9, 0.72) 72%, rgba(5, 12, 9, 0.96) 92%),
      linear-gradient(24deg, rgba(5, 12, 9, 0.88) 0%, rgba(6, 14, 11, 0.46) 34%, rgba(6, 14, 11, 0.02) 64%);
    pointer-events: none;
  }}
  .z0-flare-crimson {{
    position: absolute;
    left: -120px;
    bottom: 140px;
    width: 680px;
    height: 680px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(220, 38, 38, 0.24) 0%, rgba(220, 38, 38, 0.0) 68%);
    mix-blend-mode: screen;
    z-index: 1;
    pointer-events: none;
  }}
  .gold-grid {{
    position: absolute;
    inset: 0;
    z-index: 1;
    background-image:
      linear-gradient(to right, rgba(212, 175, 55, 0.055) 1.5px, transparent 1.5px),
      linear-gradient(to bottom, rgba(212, 175, 55, 0.055) 1.5px, transparent 1.5px);
    background-size: 96px 96px;
    pointer-events: none;
  }}
  /* Z1: GIANT MIDGROUND TYPOGRAPHY BEHIND HOST CUTOUT */
  .z0-hero-backlight {{
    position: absolute;
    left: 115px;
    top: 28px;
    width: 810px;
    height: 465px;
    border-radius: 50%;
    background: radial-gradient(ellipse at 50% 48%, rgba(250, 204, 21, 0.38) 0%, rgba(212, 175, 55, 0.18) 44%, rgba(0, 0, 0, 0) 74%);
    filter: blur(28px);
    z-index: 1;
    pointer-events: none;
  }}
  .z0-hero-cutout {{
    position: absolute;
    left: 145px;
    top: 52px;
    width: 750px;
    height: 425px;
    object-fit: contain;
    object-position: center top;
    z-index: 2;
    pointer-events: none;
    filter: contrast(1.16) saturate(1.12) brightness(1.08) drop-shadow(0 0 38px rgba(250, 204, 21, 0.36)) drop-shadow(0 0 20px rgba(217, 56, 30, 0.22)) drop-shadow(0 24px 36px rgba(0, 0, 0, 0.92));
  }}
  .z1-midground {{
    display: {z1_display};
    position: absolute;
    left: {mg_x}px;
    top: {mg_y}px;
    z-index: 3;
    font-family: 'Cairo', sans-serif;
    font-weight: 900;
    font-size: {z1_font_px}px;
    line-height: 0.92;
    letter-spacing: -8px;
    white-space: nowrap;
    background: linear-gradient(180deg, rgba(255, 251, 235, 0.88) 0%, rgba(250, 204, 21, 0.88) 50%, rgba(180, 83, 9, 0.88) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 16px 32px rgba(0, 0, 0, 0.92)) drop-shadow(0 4px 10px rgba(0, 0, 0, 0.88));
    pointer-events: none;
    user-select: none;
  }}
  /* Z2: HOST CUTOUT & BOTTOM TORSO VIGNETTE */
  .z2-host-aura {{
    position: absolute;
    right: 50px;
    top: 30px;
    width: 840px;
    height: 920px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(212, 175, 55, 0.16) 0%, rgba(212, 175, 55, 0.04) 45%, rgba(0, 0, 0, 0) 70%);
    filter: blur(36px);
    z-index: 1;
    pointer-events: none;
  }}
  .z2-host-cutout {{
    position: absolute;
    bottom: 0;
    object-fit: contain;
    filter: contrast(1.08) saturate(1.04) drop-shadow(-18px 10px 32px rgba(0, 0, 0, 0.92));
    z-index: 4;
    pointer-events: none;
  }}
  .z2-bottom-vignette {{
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 22%;
    z-index: 5;
    background: linear-gradient(180deg, rgba(5, 12, 9, 0) 0%, rgba(5, 12, 9, {vignette_alpha * 0.75:.2f}) 52%, rgba(5, 12, 9, {vignette_alpha:.2f}) 100%);
    pointer-events: none;
  }}
  .brand-scrim {{
    position: absolute;
    left: 0;
    top: 0;
    width: 420px;
    height: 165px;
    background: radial-gradient(ellipse at 28% 34%, rgba(5, 12, 9, 0.78) 0%, rgba(5, 12, 9, 0) 76%);
    z-index: 6;
    pointer-events: none;
  }}
  .brand-logo {{
    position: absolute;
    left: 64px;
    top: 34px;
    height: 78px;
    width: auto;
    z-index: 7;
    filter: drop-shadow(0 6px 16px rgba(0, 0, 0, 0.72));
  }}
  /* Z3: TACTILE FOREGROUND TYPOGRAPHY TREATMENTS */
  .z3-layer {{
    position: absolute;
    left: 72px;
    bottom: 48px;
    width: 950px;
    z-index: 6;
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    direction: rtl;
  }}
  .z3-layer.treatment-a {{
    bottom: 44px;
  }}
  .ar-stack {{
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    width: 100%;
    direction: rtl;
    text-align: right;
  }}
  .ar-stack.aura-gold {{
    filter: drop-shadow(0 12px 26px rgba(0, 0, 0, 0.94)) drop-shadow(0 0 32px rgba(250, 204, 21, 0.42));
  }}
  .ar-row-wrap {{
    position: relative;
    display: inline-block;
  }}
  .ar-row {{
    font-family: 'Cairo', sans-serif;
    font-weight: 900;
    font-size: {hook_px}px;
    line-height: 1.08;
    white-space: nowrap;
  }}
  .ar-row-stroke {{
    position: relative;
    z-index: 1;
    color: #000000;
    filter: drop-shadow(0 14px 20px rgba(0, 0, 0, 0.95));
  }}
  .ar-word-bg {{
    color: #000000;
    -webkit-text-stroke: 24px #000000;
  }}
  .ar-row-fill {{
    position: absolute;
    top: 0;
    right: 0;
    left: 0;
    z-index: 2;
    pointer-events: none;
  }}
  .ar-word {{
    color: #FFFFFF;
    -webkit-text-stroke: 3px #FFFFFF;
    paint-order: stroke fill;
  }}
  .ar-word.hl {{
    color: #FACC15;
    -webkit-text-stroke: 3px #FACC15;
    paint-order: stroke fill;
  }}
  .ar-row-ink {{
    color: #161412;
    text-shadow: 0 1px 0 rgba(255, 255, 255, 0.28);
  }}
  .ar-word.ink {{
    color: #161412;
    -webkit-text-stroke: 2px #161412;
    paint-order: stroke fill;
  }}
  .ar-word.ink.hl {{
    color: #991B1B;
    -webkit-text-stroke: 2px #991B1B;
    paint-order: stroke fill;
  }}
  .tracking-subtitle {{
    margin-top: 22px;
    align-self: flex-end;
    direction: ltr;
    font-size: 30px;
    font-weight: 900;
    letter-spacing: 10px;
    color: #FACC15;
    text-shadow: 0 4px 16px rgba(0, 0, 0, 0.96);
    white-space: nowrap;
  }}
  /* TREATMENT B: BORDERLESS SKEWED EDITORIAL TRAPEZOID */
  .z3-layer.treatment-b {{
    bottom: 60px;
    gap: 0;
  }}
  .skewed-ribbon {{
    position: relative;
    align-self: flex-start;
    width: fit-content;
    max-width: 920px;
    padding: 4px 40px;
  }}
  .skewed-ribbon::before {{
    content: "";
    position: absolute;
    inset: 0;
    border-radius: 0px;
    background: #D9381E;
    box-shadow: 0 18px 44px rgba(0, 0, 0, 0.82);
    transform: skewX(-11deg);
    z-index: 1;
  }}
  .unskew-text {{
    position: relative;
    z-index: 2;
    display: inline-block;
  }}
  .ar-row-clean {{
    position: relative;
    z-index: 2;
    color: #FFFFFF;
    text-shadow: 0 4px 12px rgba(0, 0, 0, 0.45);
  }}
  .ar-row-clean .ar-word {{
    color: #FFFFFF;
    -webkit-text-stroke: 2px #FFFFFF;
    paint-order: stroke fill;
  }}
  .explosion-line {{
    align-self: flex-start;
    margin-top: -18px;
    position: relative;
    z-index: 3;
    filter: drop-shadow(0 0 26px rgba(250, 204, 21, 0.36));
  }}
  /* TREATMENT C: TILTED 4-EDGE JAGGED TORN VINTAGE NEWSPAPER SLAB */
  .z3-layer.treatment-c {{
    bottom: 68px;
    left: 58px;
    width: 950px;
  }}
  .archival-slab-wrap {{
    position: relative;
    transform: rotate(-2.4deg);
    filter: drop-shadow(0 26px 46px rgba(0, 0, 0, 0.90)) drop-shadow(0 6px 14px rgba(0, 0, 0, 0.78));
  }}
  .archival-slab {{
    position: relative;
    width: 910px;
    padding: 62px 52px 48px 52px;
    background: radial-gradient(ellipse at 32% 30%, #F7F0E2 0%, #F3EAD8 56%, #E3D3B4 100%);
    box-shadow: inset 0 0 64px rgba(108, 70, 28, 0.42), inset 0 0 22px rgba(68, 38, 12, 0.34);
    clip-path: polygon(
      0.8% 2.4%, 6% 0.6%, 12% 2.8%, 19% 0.4%, 25% 2.2%, 33% 0.5%, 41% 2.9%, 49% 0.8%, 57% 2.5%, 65% 0.3%, 73% 2.7%, 81% 0.9%, 89% 2.4%, 95% 0.5%, 98.8% 1.8%,
      97.4% 11%, 99.6% 22%, 97.1% 34%, 99.4% 47%, 96.9% 60%, 99.5% 73%, 97.3% 86%, 99.2% 96.5%,
      93% 99.3%, 86% 97.0%, 78% 99.5%, 70% 97.2%, 62% 99.6%, 53% 97.1%, 44% 99.4%, 36% 96.9%, 27% 99.5%, 19% 97.3%, 11% 99.2%, 4% 97.1%, 1.2% 98.8%,
      2.8% 87%, 0.5% 75%, 2.9% 63%, 0.4% 50%, 2.7% 37%, 0.6% 25%, 2.9% 13%
    );
  }}
  .slab-paper-noise {{
    position: absolute;
    inset: 0;
    background: #F3EAD8;
    filter: url(#paper-roughness);
    opacity: 0.44;
    mix-blend-mode: multiply;
    pointer-events: none;
    z-index: 1;
  }}
  .slab-texture {{
    position: absolute;
    inset: 14px;
    background-image: repeating-linear-gradient(
      to bottom,
      transparent 0px,
      transparent 30px,
      rgba(92, 68, 38, 0.08) 30px,
      rgba(92, 68, 38, 0.08) 32px
    );
    pointer-events: none;
    z-index: 2;
  }}
  .classified-stamp {{
    position: absolute;
    top: 20px;
    left: 42px;
    transform: rotate(-4deg);
    padding: 6px 24px;
    border-radius: 6px;
    background: rgba(153, 27, 27, 0.94);
    border: 4px solid #991B1B;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.35);
    color: #F7F0E2;
    font-size: 48px;
    font-weight: 900;
    line-height: 1.05;
    letter-spacing: 1.5px;
    direction: ltr;
    z-index: 4;
    white-space: nowrap;
  }}
  .slab-stack {{
    position: relative;
    z-index: 3;
    margin-top: 32px;
    mix-blend-mode: multiply;
    opacity: 0.95;
  }}
</style>
</head>
<body>
  <svg width="0" height="0" style="position:absolute;left:-9999px;visibility:hidden;" aria-hidden="true">
    <defs>
      <filter id="paper-roughness" x="0%" y="0%" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves="5" seed="7" result="noise" />
        <feDiffuseLighting in="noise" lighting-color="#FFFDF5" surfaceScale="1.5" result="paperLight">
          <feDistantLight azimuth="45" elevation="58" />
        </feDiffuseLighting>
        <feBlend in="SourceGraphic" in2="paperLight" mode="multiply" />
      </filter>
    </defs>
  </svg>
  <div class="canvas">
    <div class="{wrap_cls}">{photo_html}</div>
    {cutout_hero_html}
    <div class="z0-atmosphere-mask"></div>
    <div class="z0-flare-crimson"></div>
    <div class="gold-grid"></div>
    <div class="z2-host-aura"></div>
    <div class="z1-midground">{html.escape(z1_text)}</div>
    {host_html}
    <div class="z2-bottom-vignette"></div>
    <div class="brand-scrim"></div>
    {logo_html}
    {z3_html}
  </div>
</body>
</html>"""


_PLAYWRIGHT_SHARED: Dict[str, Any] = {"pw": None, "browser": None, "page": None}


def _close_shared_playwright() -> None:
    """Tear down shared headless Edge/Chrome Playwright session at interpreter exit."""
    for key, method in (("page", "close"), ("browser", "close"), ("pw", "stop")):
        obj = _PLAYWRIGHT_SHARED.get(key)
        _PLAYWRIGHT_SHARED[key] = None
        if obj is not None:
            try:
                getattr(obj, method)()
            except Exception:
                pass


atexit.register(_close_shared_playwright)


def _render_thumbnail_with_playwright(html_doc: str, output_png: Path) -> bool:
    """Render 1920x1080 HTML5/CSS thumbnail via shared headless Edge/Chrome Playwright session."""
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return False
    browser_candidates = [
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    ]
    browser_exe = next((p for p in browser_candidates if p.exists()), None)
    if browser_exe is None:
        return False

    try:
        from playwright.sync_api import sync_playwright

        page = _PLAYWRIGHT_SHARED.get("page")
        browser = _PLAYWRIGHT_SHARED.get("browser")
        if page is None or browser is None or not browser.is_connected():
            _close_shared_playwright()
            pw = sync_playwright().start()
            browser = pw.chromium.launch(
                executable_path=str(browser_exe),
                headless=True,
                args=["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"],
                timeout=15000,
            )
            page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            _PLAYWRIGHT_SHARED["pw"] = pw
            _PLAYWRIGHT_SHARED["browser"] = browser
            _PLAYWRIGHT_SHARED["page"] = page

        page.set_content(html_doc, wait_until="domcontentloaded")
        try:
            page.evaluate("() => document.fonts.ready")
        except Exception:
            pass
        page.screenshot(path=str(output_png), type="png")
        return output_png.exists() and output_png.stat().st_size > 10_000
    except Exception as exc:
        _close_shared_playwright()
        logger.warning("Playwright HTML5 thumbnail renderer fallback (%s); using Pillow fallback.", exc)
        return False


def _render_hero_banner_card(
    mode: str,
    hero_text: str,
    sublabel: str,
    entities: List[str],
    left_status: str,
    right_status: str,
    trend_dir: str,
) -> Image.Image:
    """High-DPI Pillow fallback hero banner strictly enforcing >= 48px typography and brand palette."""
    bw_c, bh_c = 900, 266
    card = Image.new("RGBA", (bw_c, bh_c), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)

    if mode == "forensic_metric_banner":
        d.rounded_rectangle([0, 0, bw_c - 1, bh_c - 1], radius=26, fill=(10, 38, 28, 220), outline=(212, 175, 55, 255), width=4)
        compact_m = _compact_hero_metric(hero_text, mode)
        f_hero, _, _ = _fit_latin_font(d, compact_m, "Cairo-Black.ttf", 136, 68, 620)
        mbb = d.textbbox((0, 0), compact_m, font=f_hero)
        d.text((38 - mbb[0], 26 - mbb[1]), compact_m, font=f_hero, fill=(250, 204, 21, 255))

        pill = _compact_pill_label(sublabel, right_status, mode)
        f_pill, pw, _ = _fit_latin_font(d, pill, "Cairo-Black.ttf", 48, 48, 660)
        p_box = (38, bh_c - 90, min(bw_c - 24, 38 + pw + 60), bh_c - 20)
        d.rounded_rectangle(list(p_box), radius=34, fill=(13, 59, 42, 255), outline=(212, 175, 55, 255), width=3)
        _draw_centered_in_box(d, p_box, pill, f_pill, (255, 255, 255, 255))
        return card

    if mode == "split_comparison_arena":
        d.rounded_rectangle([0, 24, bw_c - 40, bh_c - 24], radius=22, fill=(185, 28, 28, 242), outline=(250, 204, 21, 255), width=4)
        badge = _compact_arena_label(entities[0] if entities else "", "305cc VS 50cc")
        f_lbl, _, _ = _fit_latin_font(d, badge, "Cairo-Black.ttf", 58, 48, bw_c - 100)
        _draw_centered_in_box(d, (20, 24, bw_c - 60, bh_c - 24), badge, f_lbl, (255, 255, 255, 255))
        return card

    d.rounded_rectangle([0, 22, bw_c - 20, bh_c - 1], radius=24, fill=(245, 239, 224, 255), outline=(220, 38, 38, 255), width=4)
    timeline_txt = _compact_hero_metric(hero_text, mode)
    f_tm, _, _ = _fit_latin_font(d, timeline_txt, "Cairo-Black.ttf", 122, 68, bw_c - 90)
    _draw_centered_in_box(d, (24, 68, bw_c - 44, bh_c - 16), timeline_txt, f_tm, (9, 20, 16, 255))
    stamp = _compact_pill_label(sublabel, "CLASSIFIED // 1959", mode)
    f_st, sw, _ = _fit_latin_font(d, stamp, "Cairo-Black.ttf", 48, 48, 560)
    st_box = (bw_c - sw - 84, 4, bw_c - 10, 68)
    d.rounded_rectangle(list(st_box), radius=12, fill=(185, 28, 28, 248), outline=(220, 38, 38, 255), width=4)
    _draw_centered_in_box(d, st_box, stamp, f_st, (255, 255, 255, 255))
    return card


def render_benchmark_concept_thumbnail(
    concept: Dict[str, Any],
    portrait_pointing_path: str,
    portrait_direct_path: str,
    output_path: str,
    logo_path: str,
    archival_props: Optional[List[str]] = None,
    prefer_playwright: bool = True,
    style_overrides: Optional[Dict[str, Any]] = None,
) -> str:
    """Render 1920x1080 4-Plane Z-Depth thumbnail via Playwright HTML5/CSS3/SVG with Vision reflexion support."""
    bw, bh = 1920, 1080
    raw_geom = str(concept.get("layout_geometry") or "forensic_metric_banner").strip()
    legacy_geom_map = {
        "right_host_z_number": "forensic_metric_banner",
        "center_host_flanked": "split_comparison_arena",
        "full_split_vs": "crisis_turnaround_banner",
    }
    geom = legacy_geom_map.get(raw_geom, raw_geom)
    if geom not in ("forensic_metric_banner", "split_comparison_arena", "crisis_turnaround_banner"):
        geom = "forensic_metric_banner"

    mg = concept.get("midground_element") or {}
    z_layout = concept.get("z_plane_layout") or {}
    hero_text = str(mg.get("hero_text") or z_layout.get("z1_midground_text") or "$250K").strip()
    sublabel = str(mg.get("sublabel") or concept.get("tracking_subtitle") or "HONDA 1959 // THE ACCIDENTAL EMPIRE").strip()
    entities = [str(e).strip() for e in (mg.get("entities") or ["305cc PLAN", "50cc PIVOT"])]
    if len(entities) < 2:
        entities = (entities + ["50% MARKET"])[:2]
    left_status = str(mg.get("left_status") or "FAILED").strip()
    right_status = str(mg.get("right_status") or concept.get("badge_text") or "50% US MARKET").strip()
    trend_dir = str(mg.get("trend_dir") or "crash_to_rally").strip()

    hook_source = str(concept.get("arabic_hook_2_to_3_words") or concept.get("hook_arabic") or "صدفة أنقذت هوندا!").strip()
    hook_words = " ".join(hook_source.split()).split()[:4]
    hook_ar = " ".join(hook_words)
    highlight_word = str(concept.get("focal_word") or concept.get("highlight_word") or (hook_words[-1] if hook_words else "")).strip()
    highlight_rgb = (250, 204, 21)  # #FACC15 Electric Amber Gold
    gold_rgb = (212, 175, 55)       # #D4AF37 Bullion Gold

    # Resolve Z0 Subject Photograph
    subj_path = _resolve_subject_photo_path(concept, archival_props)

    # Resolve Z2 Host Cutout pose
    z2_pose = str(z_layout.get("z2_pose") or "").strip().lower()
    use_pointing = (z2_pose == "pointing") if z2_pose in ("pointing", "direct") else (geom in ("forensic_metric_banner", "crisis_turnaround_banner"))
    chosen_portrait = (
        Path(portrait_pointing_path)
        if use_pointing and portrait_pointing_path and Path(portrait_pointing_path).exists()
        else Path(portrait_direct_path)
    )
    if not chosen_portrait.exists():
        chosen_portrait = (
            Path(portrait_pointing_path)
            if portrait_pointing_path and Path(portrait_pointing_path).exists()
            else Path("assets/yahya_portraits/dr_yahya_direct_camera.png")
        )

    relit: Optional[Image.Image] = None
    px, py = 1120, 65
    if chosen_portrait.exists():
        relit = _prepare_clean_relit_cutout(
            chosen_portrait,
            target_h=int(bh * 0.94),
            left_rim_rgb=gold_rgb,
            right_rim_rgb=(196, 158, 46),
        )
        px = max(1065, int(bw - relit.width * 0.95))
        py = bh - relit.height

    lp = Path(logo_path) if logo_path else Path("assets/brand/variations/logo_master_dark.png")
    if not lp.exists():
        lp = Path("assets/brand/variations/logo_crest_badge.png")

    # Primary Path: Playwright 4-Plane Z-Depth Compositor
    if prefer_playwright and not os.environ.get("PYTEST_CURRENT_TEST"):
        font_dir = _ensure_broadcast_arabic_fonts()
        font_black_uri = _encode_file_data_uri(font_dir / "Cairo-Black.ttf", "font/ttf")
        font_bold_uri = _encode_file_data_uri(font_dir / "Cairo-Bold.ttf", "font/ttf")
        logo_uri = _encode_file_data_uri(lp, "image/png") if lp.exists() else ""
        cutout_uri = _encode_pil_png_data_uri(relit) if relit is not None else ""
        subj_uri, subj_cutout_uri = _prepare_z0_subject_layers(subj_path)
        ai_scene_flag = _is_ai_scene_path(subj_path)
        ai_shift_y = _analyze_ai_scene_vertical_shift(subj_path) if ai_scene_flag else 0

        html_doc = _build_benchmark_thumbnail_html(
            geom=geom,
            concept=concept,
            hero_text=hero_text,
            sublabel=sublabel,
            entities=entities,
            right_status=right_status,
            hook_ar=hook_ar,
            highlight_word=highlight_word,
            cutout_uri=cutout_uri,
            cutout_x=px,
            cutout_w=relit.width if relit is not None else 0,
            cutout_h=relit.height if relit is not None else 0,
            logo_uri=logo_uri,
            font_black_uri=font_black_uri,
            font_bold_uri=font_bold_uri,
            subject_photo_uri=subj_uri,
            subject_cutout_uri=subj_cutout_uri,
            style_overrides=style_overrides,
            is_ai_scene=ai_scene_flag,
            scene_shift_y_px=ai_shift_y,
        )
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        tmp_png = out_p.with_suffix(".pw_tmp.png")
        try:
            if _render_thumbnail_with_playwright(html_doc, tmp_png):
                with Image.open(tmp_png) as rendered_im:
                    pw_rgba = rendered_im.convert("RGBA")
                return apply_finishing_touches(
                    base_layer=pw_rgba,
                    typography_layer=None,
                    noise_intensity=0.008,
                    apply_s_curve=False,
                    apply_teal_gold=False,
                    output_path=output_path,
                )
        finally:
            if tmp_png.exists():
                try:
                    tmp_png.unlink()
                except OSError:
                    pass

    # Deterministic 4-Plane Pillow Fallback (sandboxed pytest / offline no-browser fallback)
    canvas = _synthesize_brand_locked_backdrop(bw, bh)

    # Z0: Subject Photo Blended on Left 68% (enforce Anti-Clutter isolation for Wikimedia fallbacks)
    if subj_path is not None:
        try:
            from PIL import ImageChops, ImageOps

            with Image.open(subj_path) as sp_im:
                rgb = ImageOps.exif_transpose(sp_im).convert("RGB")
                sp_rgba = ImageOps.fit(rgb, (1380, bh), method=Image.Resampling.LANCZOS).convert("RGBA")
            mask_x = np.clip(1.0 - (np.linspace(0.0, 1.0, 1380)[None, :] - 0.58) / 0.42, 0.0, 1.0)
            alpha_arr = np.broadcast_to((mask_x * 235.0).astype(np.uint8), (bh, 1380)).copy()
            sp_rgba.putalpha(Image.fromarray(alpha_arr, mode="L"))
            photo_layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
            photo_layer.paste(sp_rgba, (0, 0), sp_rgba)
            canvas = Image.alpha_composite(canvas, photo_layer)
        except Exception as exc:
            logger.debug("Pillow fallback subject photo blend skipped: %s", exc)

    # Z1: Giant Translucent Depth Metric Behind Host (only when explicitly requested with no Z0 left scene)
    if subj_path is None and bool(concept.get("pure_number_behind_head")):
        z1_layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        z1_draw = ImageDraw.Draw(z1_layer)
        z1_str = _compact_hero_metric(hero_text, "forensic_metric_banner")[:7]
        f_z1 = get_system_font("Cairo-Black.ttf", 320)
        z1_draw.text((830, 55), z1_str, font=f_z1, fill=(250, 204, 21, 95))
        canvas = Image.alpha_composite(canvas, z1_layer)

    # Z2: Host Cutout & Bottom Torso Vignette
    if relit is not None:
        aura = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        ad = ImageDraw.Draw(aura)
        cx_a, cy_a = max(1180, px + relit.width // 2), int(bh * 0.50)
        rad_a = int(relit.width * 0.56)
        ad.ellipse([cx_a - rad_a, cy_a - rad_a, cx_a + rad_a, cy_a + rad_a], fill=gold_rgb + (86,))
        aura = aura.filter(ImageFilter.GaussianBlur(radius=90))
        canvas = Image.alpha_composite(canvas, aura)

        shad = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        shad.paste((0, 0, 0, 155), (max(0, px - 22), max(0, py + 12)), mask=relit.split()[3])
        shad = shad.filter(ImageFilter.GaussianBlur(radius=24))
        canvas = Image.alpha_composite(canvas, shad)
        canvas.paste(relit, (px, py), relit)

    scrim = np.zeros((bh, bw, 4), dtype=np.uint8)
    yg_bl = np.clip((np.linspace(0.0, 1.0, bh)[:, None] - 0.42) / 0.48, 0.0, 1.0)
    xg_bl = np.clip(1.0 - (np.linspace(0.0, 1.0, bw)[None, :] - 0.30) / 0.34, 0.0, 1.0)
    yg_btm = np.clip((np.linspace(0.0, 1.0, bh)[:, None] - 0.78) / 0.22, 0.0, 1.0)
    scrim[:, :, 0], scrim[:, :, 1], scrim[:, :, 2] = 5, 12, 9
    scrim[:, :, 3] = np.clip(np.maximum(yg_bl * xg_bl * 195.0, yg_btm * 235.0), 0, 240).astype(np.uint8)
    canvas = Image.alpha_composite(canvas, Image.fromarray(scrim, mode="RGBA"))

    banner_card = _render_hero_banner_card(
        mode=geom,
        hero_text=hero_text,
        sublabel=sublabel,
        entities=entities,
        left_status=left_status,
        right_status=right_status,
        trend_dir=trend_dir,
    )
    _paste_banner_with_shadow(canvas, banner_card, 88, 165)

    typo_layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    probe = ImageDraw.Draw(typo_layer)

    row_specs, uniform_px = _split_arabic_rows(hook_ar, max_line_px=965)
    f_uniform = get_system_font("Cairo-Black.ttf", uniform_px)
    right_anchor = 1010
    gap_w = 34
    row_metrics: List[Tuple[List[Tuple[str, Tuple[int, int, int, int], int]], int]] = []
    total_block_h = 0
    for r_words in row_specs:
        entries: List[Tuple[str, Tuple[int, int, int, int], int]] = []
        row_h = 0
        for rw in r_words:
            sw = safe_arabic_text(rw)
            bb = probe.textbbox((0, 0), sw, font=f_uniform, stroke_width=0)
            ww = max(1, bb[2] - bb[0])
            wh = max(1, bb[3] - bb[1])
            is_hl = bool(highlight_word and (highlight_word == rw or highlight_word in rw))
            col = highlight_rgb + (255,) if is_hl else (255, 255, 255, 255)
            entries.append((sw, col, ww))
            row_h = max(row_h, wh)
        row_metrics.append((entries, row_h))
        total_block_h += row_h
    line_gap = 24
    total_block_h += line_gap * max(0, len(row_metrics) - 1)

    y_cur = max(515, 535 + max(0, (440 - total_block_h) // 2))
    for entries, row_h in row_metrics:
        cursor_r = right_anchor
        for sw, col, ww in entries:
            _composite_seamfree_word_line(
                target_layer=typo_layer,
                reshaped_text=sw,
                draw_pos_x=cursor_r - ww,
                draw_pos_y=y_cur,
                font=f_uniform,
                fill_rgba=col,
                stroke_kernel_size=13,
            )
            cursor_r -= (ww + gap_w)
        y_cur += row_h + line_gap

    if lp.exists():
        try:
            lim = Image.open(lp).convert("RGBA")
            lh = 76
            lw = max(1, int(lim.width * (lh / max(1, lim.height))))
            lim = lim.resize((lw, lh), Image.Resampling.LANCZOS)
            typo_layer.paste(lim, (64, 34), lim)
        except Exception as exc:
            logger.debug("Benchmark logo overlay skipped: %s", exc)

    return apply_finishing_touches(
        base_layer=canvas,
        typography_layer=typo_layer,
        noise_intensity=0.010,
        apply_s_curve=False,
        apply_teal_gold=False,
        output_path=output_path,
    )



