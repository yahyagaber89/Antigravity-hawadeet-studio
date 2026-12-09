"""Build uncropped 4K Horizontal Master Logo Suite (BUSINESS ↗ | حواديت) from 4K stacked masters."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parent.parent
LAYERS_DIR = REPO_ROOT / "assets" / "brand" / "identity" / "4k" / "layers"
MASTERS_DIR = REPO_ROOT / "assets" / "brand" / "identity" / "4k" / "masters"
PREVIEW_PATH = REPO_ROOT / "assets" / "brand" / "identity" / "4k" / "preview_logo_horizontal_4k.jpg"

CANVAS_W = 3840
CANVAS_H = 960


def _extract_component_masks(rgba: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Segment stacked 4K logo into uncropped calligraphy, arrow, and BUSINESS masks."""
    alpha = rgba[:, :, 3]
    core_mask = (alpha > 12).astype(np.uint8)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(core_mask)

    cal_seed = np.zeros_like(alpha, dtype=bool)
    arr_seed = np.zeros_like(alpha, dtype=bool)
    biz_seed = np.zeros_like(alpha, dtype=bool)

    for idx in range(1, num_labels):
        x, y, w, h, area = stats[idx]
        if area < 20:
            continue
        x_max = x + w
        y_max = y + h
        comp = labels == idx
        if x >= 2650 and 1280 <= y <= 1450 and 1800 <= y_max <= 2050:
            arr_seed |= comp
        elif y_max < 1650:
            cal_seed |= comp
        elif y >= 1750:
            biz_seed |= comp
        else:
            raise ValueError(
                f"Ambiguous connected component idx={idx} bbox=({x},{y},{x_max},{y_max}) area={area}"
            )

    # Ensure every remaining component & soft anti-aliased edge pixel (alpha > 0) maps cleanly
    unassigned_visible = (alpha > 12) & ~(cal_seed | arr_seed | biz_seed)
    if np.any(unassigned_visible):
        # Assign tiny speckles (<20px) to nearest major group by distance transform
        pass

    _, cal_idx = cv2.distanceTransformWithLabels((~cal_seed).astype(np.uint8), cv2.DIST_L2, 5)
    d_cal = cv2.distanceTransform((~cal_seed).astype(np.uint8), cv2.DIST_L2, 5)
    d_arr = cv2.distanceTransform((~arr_seed).astype(np.uint8), cv2.DIST_L2, 5)
    d_biz = cv2.distanceTransform((~biz_seed).astype(np.uint8), cv2.DIST_L2, 5)
    _ = cal_idx

    nearest = np.argmin(np.stack([d_cal, d_arr, d_biz], axis=0), axis=0)
    nonzero_alpha = alpha > 0
    cal_mask = cal_seed | (nonzero_alpha & (nearest == 0) & (d_cal <= 10.0))
    arr_mask = arr_seed | (nonzero_alpha & (nearest == 1) & (d_arr <= 10.0))
    biz_mask = biz_seed | (nonzero_alpha & (nearest == 2) & (d_biz <= 10.0))

    if not (np.any(cal_mask) and np.any(arr_mask) and np.any(biz_mask)):
        raise RuntimeError("Failed to extract all three logo groups cleanly.")
    return cal_mask, arr_mask, biz_mask


def _mask_to_cropped_pil(rgba: np.ndarray, mask: np.ndarray) -> Image.Image:
    out = np.zeros_like(rgba)
    out[mask] = rgba[mask]
    im = Image.fromarray(out, mode="RGBA")
    bbox = im.getbbox()
    if not bbox:
        raise RuntimeError("Empty bounding box after mask extraction.")
    return im.crop(bbox)


def _boost_emerald_business(biz_arr_rgba: np.ndarray, biz_only_mask: np.ndarray) -> np.ndarray:
    """Boost emerald BUSINESS letters in HSV/RGB for crisp obsidian contrast while keeping gold arrow untouched."""
    out = biz_arr_rgba.copy()
    sub = out[:, :, :3].astype(np.uint8)
    hsv = cv2.cvtColor(sub, cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2] * 1.45, 0, 255)
    bright_rgb = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
    bright_rgb[:, :, 1] = np.clip(bright_rgb[:, :, 1] * 1.35, 0, 255)
    out[biz_only_mask, :3] = np.clip(bright_rgb[biz_only_mask], 0, 255).astype(np.uint8)
    return out


def _draw_gold_divider(canvas: Image.Image, x_center: int = 1840, width: int = 8, y_top: int = 140, y_bot: int = 820) -> None:
    """Draw a vertical brushed-gold divider with smooth 60px top/bottom alpha fade."""
    div = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    arr = np.zeros((CANVAS_H, CANVAS_W, 4), dtype=np.uint8)
    x0 = x_center - width // 2
    x1 = x0 + width
    fade = 60.0
    for y in range(y_top, y_bot):
        dist_edge = min(y - y_top, (y_bot - 1) - y)
        alpha = int(round(255.0 * min(1.0, max(0.0, dist_edge / fade))))
        # Subtle vertical gold gradient (#D4AF37 -> #FACC15 -> #D4AF37)
        t = (y - y_top) / max(1, y_bot - y_top - 1)
        sheen = 1.0 - abs(2.0 * t - 1.0)
        r = int(round(212 + (250 - 212) * sheen))
        g = int(round(175 + (204 - 175) * sheen))
        b = int(round(55 + (21 - 55) * sheen))
        arr[y, x0:x1] = (r, g, b, alpha)
    div = Image.fromarray(arr, mode="RGBA")
    canvas.alpha_composite(div)


def _compose_horizontal_lockup(biz_plus_arrow: Image.Image, calligraphy: Image.Image, out_path: Path) -> Path:
    canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))

    biz_w = 1700
    biz_h = round(biz_plus_arrow.height * (biz_w / biz_plus_arrow.width))
    biz_resized = biz_plus_arrow.resize((biz_w, biz_h), Image.Resampling.LANCZOS)
    biz_y = (CANVAS_H - biz_h) // 2
    canvas.alpha_composite(biz_resized, dest=(56, biz_y))

    _draw_gold_divider(canvas, x_center=1840, width=8, y_top=140, y_bot=820)

    cal_w = 1860
    cal_h = round(calligraphy.height * (cal_w / calligraphy.width))
    cal_resized = calligraphy.resize((cal_w, cal_h), Image.Resampling.LANCZOS)
    cal_y = (CANVAS_H - cal_h) // 2
    canvas.alpha_composite(cal_resized, dest=(1924, cal_y))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format="PNG")
    return out_path


def _repair_calligraphy_layer(rgba_light: np.ndarray, cal_mask: np.ndarray) -> Tuple[Path, Tuple[int, int], Tuple[int, int, int, int]]:
    full_cal = np.zeros_like(rgba_light)
    full_cal[cal_mask] = rgba_light[cal_mask]
    cal_im = Image.fromarray(full_cal, mode="RGBA")
    LAYERS_DIR.mkdir(parents=True, exist_ok=True)
    out = LAYERS_DIR / "calligraphy_hawadeet_4k.png"
    cal_im.save(out, format="PNG")
    bbox = cal_im.getbbox() or (0, 0, 0, 0)
    return out, cal_im.size, bbox


def _build_preview_sheet(paths: Dict[str, Path]) -> Path:
    sheet_w = 1920
    band_h = 540
    sheet = Image.new("RGB", (sheet_w, band_h * 3), (5, 13, 10))
    draw = ImageDraw.Draw(sheet)

    specs = [
        ("logo_horizontal_emerald_4k.png (on #050D0A Obsidian Emerald)", paths["emerald"], (5, 13, 10), (212, 175, 55)),
        ("logo_horizontal_dark_4k.png (on #050D0A Obsidian Emerald)", paths["dark"], (5, 13, 10), (212, 175, 55)),
        ("logo_horizontal_light_4k.png (on #F5F0E6 Financial Parchment)", paths["light"], (245, 240, 230), (27, 77, 62)),
    ]
    for idx, (label, path, bg_rgb, txt_rgb) in enumerate(specs):
        y0 = idx * band_h
        draw.rectangle([0, y0, sheet_w, y0 + band_h], fill=bg_rgb)
        with Image.open(path) as im:
            rgba = im.convert("RGBA")
            w = 1760
            h = round(rgba.height * (w / rgba.width))
            resized = rgba.resize((w, h), Image.Resampling.LANCZOS)
            band_rgba = Image.new("RGBA", (sheet_w, band_h), (*bg_rgb, 255))
            band_rgba.alpha_composite(resized, dest=((sheet_w - w) // 2, (band_h - h) // 2 + 12))
            sheet.paste(band_rgba.convert("RGB"), (0, y0))
        draw.text((40, y0 + 22), label, fill=txt_rgb)

    PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(PREVIEW_PATH, format="JPEG", quality=94)
    return PREVIEW_PATH


def main() -> None:
    light_path = MASTERS_DIR / "logo_master_light_4k.png"
    dark_path = MASTERS_DIR / "logo_master_dark_4k.png"

    rgba_light = np.array(Image.open(light_path).convert("RGBA"))
    rgba_dark = np.array(Image.open(dark_path).convert("RGBA"))

    cal_mask, arr_mask, biz_mask = _extract_component_masks(rgba_light)
    cal_layer_path, cal_size, cal_bbox = _repair_calligraphy_layer(rgba_light, cal_mask)

    cal_pil = _mask_to_cropped_pil(rgba_light, cal_mask)
    biz_arr_mask = biz_mask | arr_mask
    biz_light_pil = _mask_to_cropped_pil(rgba_light, biz_arr_mask)

    # Emerald variant boosts emerald BUSINESS letters while keeping gold arrow pure
    rgba_emerald = _boost_emerald_business(rgba_light, biz_mask)
    biz_emerald_pil = _mask_to_cropped_pil(rgba_emerald, biz_arr_mask)

    # Dark variant (ivory BUSINESS letters + gold arrow) from logo_master_dark_4k.png
    cal_d_mask, arr_d_mask, biz_d_mask = _extract_component_masks(rgba_dark)
    cal_dark_pil = _mask_to_cropped_pil(rgba_dark, cal_d_mask)
    biz_dark_pil = _mask_to_cropped_pil(rgba_dark, biz_d_mask | arr_d_mask)

    out_emerald = _compose_horizontal_lockup(
        biz_emerald_pil, cal_pil, MASTERS_DIR / "logo_horizontal_emerald_4k.png"
    )
    out_dark = _compose_horizontal_lockup(
        biz_dark_pil, cal_dark_pil, MASTERS_DIR / "logo_horizontal_dark_4k.png"
    )
    out_light = _compose_horizontal_lockup(
        biz_light_pil, cal_pil, MASTERS_DIR / "logo_horizontal_light_4k.png"
    )
    preview = _build_preview_sheet({"emerald": out_emerald, "dark": out_dark, "light": out_light})

    print(
        f"REPAIRED_CALLIGRAPHY: {cal_layer_path} size={cal_size} bbox={cal_bbox}\n"
        f"EMERALD_HORIZONTAL: {out_emerald}\n"
        f"DARK_HORIZONTAL: {out_dark}\n"
        f"LIGHT_HORIZONTAL: {out_light}\n"
        f"PREVIEW_SHEET: {preview}"
    )


if __name__ == "__main__":
    main()
