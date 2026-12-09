"""Extract anatomically accurate studio cutouts using rembg human segmentation + GrabCut/Chroma refinement."""

import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Prefer cached rembg model directory inside workspace/scratch if ~/.rembg is blocked
_DEFAULT_CACHE_CANDIDATES = [
    Path("assets/.rembg_cache"),
    Path(r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\scratch\rembg_home"),
]
for _cand in _DEFAULT_CACHE_CANDIDATES:
    if (_cand / "models" / "u2net_human_seg" / "u2net_human_seg.onnx").exists():
        os.environ.setdefault("REMBG_HOME", str(_cand))
        os.environ.setdefault("U2NET_HOME", str(_cand))
        break

import cv2
import numpy as np
from PIL import Image
from rembg import new_session, remove
from studio.post_production.chroma_keyer import despill_natural


def _decontaminate_boundary_rgb(bgr: np.ndarray, alpha_u8: np.ndarray) -> np.ndarray:
    """Replace semi-transparent boundary colors (alpha < 210) with nearby solid foreground RGB."""
    solid = (alpha_u8 >= 210).astype(np.float32)
    if not np.any(solid > 0.5):
        return bgr
    weight = cv2.GaussianBlur(solid, (11, 11), 3.0)
    num = cv2.GaussianBlur(bgr.astype(np.float32) * solid[:, :, None], (11, 11), 3.0)
    clean_rgb = num / np.maximum(weight, 1e-4)[:, :, None]
    edge_mask = ((alpha_u8 > 0) & (alpha_u8 < 210) & (weight > 0.02))[:, :, None]
    return np.clip(np.where(edge_mask, clean_rgb, bgr.astype(np.float32)), 0, 255).astype(np.uint8)


def _keep_largest_component(alpha_u8: np.ndarray, thresh: int = 40) -> np.ndarray:
    """Eliminate disconnected ghost patches outside the main human contour."""
    cleaned = alpha_u8.copy()
    cleaned[cleaned < 40] = 0
    mask = (cleaned >= thresh).astype(np.uint8)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        return cleaned
    largest = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    keep = (labels == largest).astype(np.uint8)
    return (cleaned * keep).astype(np.uint8)


def _crop_rgba_tight(bgra: np.ndarray, pad: int = 12) -> np.ndarray:
    """Crop tightly around visible foreground pixels with padding."""
    pts = cv2.findNonZero((bgra[:, :, 3] > 12).astype(np.uint8))
    if pts is None:
        return bgra
    x, y, w, h = cv2.boundingRect(pts)
    x0 = max(0, x - pad)
    y0 = max(0, y - pad)
    x1 = min(bgra.shape[1], x + w + pad)
    y1 = min(bgra.shape[0], y + h + pad)
    return bgra[y0:y1, x0:x1]


def extract_pointing_cutout(
    src_path: Path = Path("assets/yahya_portraits/dr_yahya_raw_162857.png"),
    out_path: Path = Path("assets/yahya_portraits/dr_yahya_clean_cutout.png"),
    sess=None,
) -> Path:
    """Generate anatomically clean pointing-pose RGBA cutout from original full studio RGB frame."""
    bgr = cv2.imread(str(src_path), cv2.IMREAD_COLOR)
    if bgr is None:
        raise FileNotFoundError(f"Cannot load {src_path}")
    h, w = bgr.shape[:2]
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)

    sess = sess or new_session("u2net_human_seg")
    u2_rgba = np.array(remove(Image.fromarray(rgb), session=sess))
    u2 = u2_rgba[:, :, 3].astype(np.float32) / 255.0

    yy, xx = np.ogrid[:h, :w]
    b_ch, g_ch, r_ch = [bgr[:, :, i].astype(np.float32) for i in range(3)]

    # Pixel-exact left-ear boundary curve isolating ear helix/lobe from the wall dartboard
    ear_y_knots = np.array([345.0, 365.0, 385.0, 415.0, 440.0, 452.0, 464.0, 520.0])
    ear_x_knots = np.array([798.0, 782.0, 774.0, 780.0, 790.0, 801.0, 811.0, 815.0])
    row_x_min = np.interp(np.arange(h, dtype=np.float32), ear_y_knots, ear_x_knots)

    bg_clear = np.zeros((h, w), dtype=bool)
    bg_clear |= (yy >= 260) & (yy < 545) & (xx < row_x_min[:, None])
    # Clear right-side dark studio slats cleanly without carving a vertical notch out of the ear helix
    right_ear_dark_bg = (yy >= 340) & (yy <= 525) & (xx >= 1040) & (r_ch < 65) & (g_ch < 65)
    bg_clear |= (yy >= 340) & (yy <= 525) & (xx >= 1059)
    bg_clear |= (yy >= 340) & (yy <= 372) & (xx >= 1044)
    bg_clear |= right_ear_dark_bg
    bg_clear |= (yy >= 530) & (yy <= 620) & (xx >= 1015) & ((r_ch - b_ch) > 40) & (r_ch > 95)
    # Remove bottom-right brown wooden upright peeking through sleeve hem slit
    bg_clear |= (yy >= 1005) & (xx >= 1152) & (xx <= 1192) & (r_ch > 18) & ((r_ch - b_ch) > 8)
    # Remove viewer-left warm brown wooden furniture strip outside black sleeve edge
    bg_clear |= (yy >= int(h * 0.78)) & (xx <= 492) & (r_ch > g_ch + 10) & (r_ch > b_ch + 15) & (r_ch > 28) & (r_ch < 145)

    u2[bg_clear] = 0.0

    # GrabCut refinement inside full-resolution padded ROI
    ry0, ry1, rx0, rx1 = 180, h, 420, 1420
    roi_bgr = bgr[ry0:ry1, rx0:rx1]
    roi_u2 = u2[ry0:ry1, rx0:rx1]
    roi_clear = bg_clear[ry0:ry1, rx0:rx1]
    roi_y, roi_x = np.ogrid[ry0:ry1, rx0:rx1]

    gc_mask = np.full(roi_u2.shape, cv2.GC_PR_BGD, dtype=np.uint8)
    gc_mask[roi_u2 > 0.55] = cv2.GC_PR_FGD
    sure_fg = cv2.erode(
        (roi_u2 > 0.90).astype(np.uint8),
        cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)),
        iterations=1,
    ) > 0
    gc_mask[sure_fg] = cv2.GC_FGD
    # Preserve top-right eyeglass temple rim and continuous warm skin contour of the right-side ear helix
    gc_mask[(roi_y >= 340) & (roi_y <= 372) & (roi_x >= 1015) & (roi_x <= 1043)] = cv2.GC_FGD

    roi_b, _, roi_r = [roi_bgr[:, :, i].astype(np.float32) for i in range(3)]
    ear_skin_mask = (
        (roi_y >= 373) & (roi_y <= 456)
        & (roi_x >= 1038) & (roi_x <= 1057)
        & (roi_r > 95) & ((roi_r - roi_b) > 25)
    )
    gc_mask[ear_skin_mask] = cv2.GC_FGD
    lower_right_books = (roi_y >= 880) & (roi_x >= 1275) & ((roi_r > 65) | (roi_b > 65))
    gc_mask[((roi_u2 < 0.05) & (~ear_skin_mask)) | roi_clear | lower_right_books] = cv2.GC_BGD

    bgd_model = np.zeros((1, 65), dtype=np.float64)
    fgd_model = np.zeros((1, 65), dtype=np.float64)
    cv2.grabCut(roi_bgr, gc_mask, None, bgd_model, fgd_model, 7, cv2.GC_INIT_WITH_MASK)

    fg_bin = np.where((gc_mask == cv2.GC_FGD) | (gc_mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    fg_bin = cv2.morphologyEx(fg_bin, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    fg_bin = cv2.morphologyEx(fg_bin, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    fg_bin[fg_bin < 40] = 0
    fg_bin = _keep_largest_component(fg_bin, thresh=128)
    # Enforce hard exclusion of background regions even after morphological close
    fg_bin[roi_clear] = 0

    alpha_full = np.zeros((h, w), dtype=np.uint8)
    roi_alpha = cv2.GaussianBlur(fg_bin, (3, 3), 0.70)
    alpha_full[ry0:ry1, rx0:rx1] = roi_alpha
    alpha_full[alpha_full < 40] = 0
    alpha_full = _keep_largest_component(alpha_full, thresh=40)

    clean_bgr = _decontaminate_boundary_rgb(bgr, alpha_full)
    b, g, r = cv2.split(clean_bgr)
    cropped_rgba = _crop_rgba_tight(cv2.merge([b, g, r, alpha_full]), pad=12)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), cropped_rgba)
    print(f"Saved clean pointing cutout: {cropped_rgba.shape[1]}x{cropped_rgba.shape[0]} to {out_path}")
    return out_path


def extract_direct_cutout(
    frame_path: Path = Path("media/raw_footage/fine_candidates/frame_89.70s.jpg"),
    out_path: Path = Path("assets/yahya_portraits/dr_yahya_direct_camera.png"),
    sess=None,
) -> Path:
    """Extract clean direct-camera portrait using u2net_human_seg + native green-screen edge refinement."""
    img_bgr = cv2.imread(str(frame_path), cv2.IMREAD_COLOR)
    if img_bgr is None:
        raise FileNotFoundError(f"Cannot load {frame_path}")

    rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    sess = sess or new_session("u2net_human_seg")
    u2_rgba = np.array(remove(Image.fromarray(rgb), session=sess))
    a_human = u2_rgba[:, :, 3].astype(np.float32) / 255.0

    # Natural despill removes green cast from bald scalp & t-shirt shoulders without darkening skin
    despilled = despill_natural(img_bgr)
    b_f, g_f, r_f = [img_bgr[:, :, i].astype(np.float32) for i in range(3)]
    g_excess = g_f - np.maximum(r_f, b_f)
    a_chroma = np.clip(1.0 - (g_excess - 8.0) / 22.0, 0.0, 1.0)

    k11 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
    sure_interior = cv2.erode((a_human > 0.85).astype(np.uint8), k11, iterations=1) > 0
    near_edge = (cv2.dilate((a_human > 0.20).astype(np.uint8), k11, iterations=1) > 0) & (~sure_interior)

    a_refined = a_human.copy()
    a_refined[near_edge] = np.minimum(a_human[near_edge], a_chroma[near_edge])
    a_refined[~sure_interior & ~near_edge] = 0.0

    a_tight = np.clip((a_refined - 0.35) * 1.8 + 0.35, 0.0, 1.0)
    alpha_u8 = (a_tight * 255.0).astype(np.uint8)
    alpha_u8[alpha_u8 < 40] = 0
    alpha_u8 = _keep_largest_component(alpha_u8, thresh=40)
    alpha_u8 = cv2.GaussianBlur(alpha_u8, (3, 3), 0.6)
    alpha_u8[alpha_u8 < 40] = 0
    alpha_u8 = _keep_largest_component(alpha_u8, thresh=40)

    clean_bgr = _decontaminate_boundary_rgb(despilled, alpha_u8)
    b, g, r = cv2.split(clean_bgr)
    cropped_rgba = _crop_rgba_tight(cv2.merge([b, g, r, alpha_u8]), pad=12)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), cropped_rgba)
    print(f"Saved direct-camera cutout: {cropped_rgba.shape[1]}x{cropped_rgba.shape[0]} to {out_path}")

    mirror_path = Path("media/filmora_exports/dr_yahya_direct_camera_cutout.png")
    if mirror_path.parent.exists():
        cv2.imwrite(str(mirror_path), cropped_rgba)
    return out_path


if __name__ == "__main__":
    session = new_session("u2net_human_seg")
    extract_pointing_cutout(sess=session)
    extract_direct_cutout(sess=session)
