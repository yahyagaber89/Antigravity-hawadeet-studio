"""Brand Asset Engineering Pipeline for Hawadeet Business (حواديت بيزنس).

Executes Step 1: Logo Uplifting & Variation Suite (/assets/brand/variations/):
a) logo_master_light.png: 3D Bullion Gold calligraphy + Imperial Emerald BUSINESS + gold arrow + 15% thicker diacritics.
b) logo_master_dark.png: Dark-mode version where 'BUSINESS' is Financial Parchment (#F5F2EB) with subtle dark emerald shadow.
c) logo_crest_badge.png: Sleek horizontal Imperial Emerald (#0D3B2A) & Bullion Gold (#D4AF37) glassmorphic plaque.
d) logo_monogram_bug.png: Compact square emblem combining the golden 'ح' script and rising gold arrow on emerald base.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


BRAND_COLORS = {
    "imperial_emerald": (42, 59, 13),       # BGR for #0D3B2A
    "obsidian_slate": (16, 20, 9),          # BGR for #091410
    "bullion_gold": (55, 175, 212),         # BGR for #D4AF37
    "financial_parchment": (235, 242, 245), # BGR for #F5F2EB
    "market_crimson": (30, 30, 200),        # BGR for #C81E1E
    "gold_highlight": (120, 215, 250),      # Specular gold
}


def load_and_segment_master_seed(
    seed_path: str = "assets/brand/Final Logo - No background.png",
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Segment the logo into BUSINESS (all 8 letters), Arrow, Calligraphy, and Diacritics."""
    img = cv2.imread(seed_path, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise FileNotFoundError(f"Cannot load master seed: {seed_path}")
        
    h, w = img.shape[:2]
    alpha = img[:, :, 3]
    solid = (alpha > 30).astype(np.uint8)
    
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(solid)
    
    business_mask = np.zeros((h, w), dtype=np.uint8)
    arrow_mask = np.zeros((h, w), dtype=np.uint8)
    calligraphy_mask = np.zeros((h, w), dtype=np.uint8)
    diacritics_mask = np.zeros((h, w), dtype=np.uint8)
    
    for i in range(1, num_labels):
        x, y, cw, ch, area = stats[i]
        # In OpenCV, centroids are (cx, cy)
        cx, cy = centroids[i]
        
        # All 8 letters of 'BUSINESS' have centroid cy > 950 and y >= 880
        if cy > 940 and y >= 880:
            business_mask[labels == i] = 1
        # Rising Chevron Arrow is Comp 16 (cx > 1050, cy in [700, 950], area > 10000)
        elif cx > 1050 and 700 < cy < 970 and area > 12000:
            arrow_mask[labels == i] = 1
        else:
            # Calligraphy region: small components (area < 7000) are diacritics (tashkeel/dots)
            if area < 7000:
                diacritics_mask[labels == i] = 1
            else:
                calligraphy_mask[labels == i] = 1
                
    return img, business_mask, arrow_mask, calligraphy_mask, diacritics_mask


def thicken_diacritics_organically(
    img: np.ndarray,
    diacritics_mask: np.ndarray,
    dilation_px: int = 2,
) -> np.ndarray:
    """Thicken diacritics by 15% using smooth texture extrapolation instead of flat outline."""
    out = img.copy()
    h, w = img.shape[:2]
    
    k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    dilated_mask = cv2.dilate(diacritics_mask, k3, iterations=dilation_px)
    
    expansion_zone = (dilated_mask == 1) & (diacritics_mask == 0)
    
    # Smoothly propagate existing gold texture to expanded boundary using Telea inpainting on BGR
    bgr_clean = out[:, :, :3].copy()
    # Mask for inpainting the expansion
    inpaint_mask = expansion_zone.astype(np.uint8) * 255
    inpaint_bgr = cv2.inpaint(bgr_clean, inpaint_mask, 3, cv2.INPAINT_TELEA)
    
    out[expansion_zone, :3] = inpaint_bgr[expansion_zone]
    out[dilated_mask == 1, 3] = 255
    return out


def generate_logo_master_light(
    img: np.ndarray,
    business_mask: np.ndarray,
    arrow_mask: np.ndarray,
    calligraphy_mask: np.ndarray,
    diacritics_mask: np.ndarray,
    output_path: str = "assets/brand/variations/logo_master_light.png",
) -> str:
    """Generate Asset A: Refined 3D metallic gold calligraphy + Imperial Emerald BUSINESS + 15% thicker diacritics."""
    h, w = img.shape[:2]
    
    # 1. Thicken diacritics organically
    thickened = thicken_diacritics_organically(img, diacritics_mask, dilation_px=2)
    out = thickened.copy()
    
    # 2. Golden Calligraphy & Arrow Micro-Contrast & Luster
    gold_full = (calligraphy_mask == 1) | (diacritics_mask == 1) | (arrow_mask == 1)
    hsv = cv2.cvtColor(out[:, :, :3], cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[gold_full, 1] = np.clip(hsv[gold_full, 1] * 1.08, 0, 255)
    hsv[gold_full, 2] = np.clip(hsv[gold_full, 2] * 1.06, 0, 255)
    out[:, :, :3] = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    
    # 3. Enhance Imperial Emerald on 'BUSINESS' (#0D3B2A)
    emerald_target = np.array(BRAND_COLORS["imperial_emerald"], dtype=np.float32)
    luma_bus = cv2.cvtColor(img[:, :, :3], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    mod_emerald = emerald_target * (luma_bus[..., None] * 2.0 + 0.35)
    
    bus_cond = business_mask == 1
    out[bus_cond, :3] = np.clip(mod_emerald[bus_cond], 0, 255).astype(np.uint8)
    
    # 4. Anti-aliased subpixel alpha smoothing
    alpha_clean = cv2.GaussianBlur(out[:, :, 3], (0, 0), 0.5)
    out[:, :, 3] = alpha_clean
    
    # Crop to bounding box with 60px padding
    y_idxs, x_idxs = np.where(out[:, :, 3] > 10)
    y0, y1 = max(0, y_idxs.min() - 60), min(h, y_idxs.max() + 60)
    x0, x1 = max(0, x_idxs.min() - 60), min(w, x_idxs.max() + 60)
    cropped = out[y0:y1, x0:x1]
    
    cv2.imwrite(output_path, cropped)
    print(f"  [+] Saved logo_master_light: {output_path} ({cropped.shape[1]}x{cropped.shape[0]})")
    return output_path


def generate_logo_master_dark(
    img: np.ndarray,
    business_mask: np.ndarray,
    arrow_mask: np.ndarray,
    calligraphy_mask: np.ndarray,
    diacritics_mask: np.ndarray,
    output_path: str = "assets/brand/variations/logo_master_dark.png",
) -> str:
    """Generate Asset B: Dark-mode version where ALL 'BUSINESS' letters are Financial Parchment (#F5F2EB) with emerald shadow."""
    h, w = img.shape[:2]
    
    # 1. Thicken diacritics organically
    thickened = thicken_diacritics_organically(img, diacritics_mask, dilation_px=2)
    out = thickened.copy()
    
    # 2. Golden Calligraphy & Arrow Luster
    gold_full = (calligraphy_mask == 1) | (diacritics_mask == 1) | (arrow_mask == 1)
    hsv = cv2.cvtColor(out[:, :, :3], cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[gold_full, 1] = np.clip(hsv[gold_full, 1] * 1.08, 0, 255)
    hsv[gold_full, 2] = np.clip(hsv[gold_full, 2] * 1.06, 0, 255)
    out[:, :, :3] = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    
    # 3. Render ALL 8 letters of 'BUSINESS' in Financial Parchment (#F5F2EB)
    parchment_base = np.array(BRAND_COLORS["financial_parchment"], dtype=np.float32)
    gray_letters = cv2.cvtColor(img[:, :, :3], cv2.COLOR_BGR2GRAY).astype(np.float32)
    norm_shade = np.clip((gray_letters - 25.0) / 75.0, 0.75, 1.15)
    parchment_letters = np.clip(parchment_base * norm_shade[..., None], 0, 255).astype(np.uint8)
    
    bus_cond = business_mask == 1
    out[bus_cond, :3] = parchment_letters[bus_cond]
    
    # 4. Subtle Dark Emerald Ambient Shadow (#0D3B2A) behind 'BUSINESS'
    emerald_bgr = np.array(BRAND_COLORS["imperial_emerald"], dtype=np.float32)
    bus_alpha = (business_mask * 255).astype(np.uint8)
    bus_shadow_alpha = cv2.GaussianBlur(bus_alpha, (0, 0), 8.0).astype(np.float32) / 255.0 * 0.70
    
    # Blend emerald shadow behind the parchment letters
    bg_shadow = np.zeros((h, w, 4), dtype=np.float32)
    bg_shadow[:, :, :3] = emerald_bgr
    bg_shadow[:, :, 3] = bus_shadow_alpha * 255.0
    
    out_a = (out[:, :, 3].astype(np.float32) / 255.0)[..., None]
    final_bgr = bg_shadow[:, :, :3] * (1.0 - out_a) + out[:, :, :3].astype(np.float32) * out_a
    final_a = np.clip(bg_shadow[:, :, 3] + out[:, :, 3].astype(np.float32), 0, 255)
    
    dark_mode_logo = np.dstack([final_bgr, final_a]).astype(np.uint8)
    
    # Crop with 60px padding
    y_idxs, x_idxs = np.where(dark_mode_logo[:, :, 3] > 10)
    y0, y1 = max(0, y_idxs.min() - 60), min(h, y_idxs.max() + 60)
    x0, x1 = max(0, x_idxs.min() - 60), min(w, x_idxs.max() + 60)
    cropped = dark_mode_logo[y0:y1, x0:x1]
    
    cv2.imwrite(output_path, cropped)
    print(f"  [+] Saved logo_master_dark: {output_path} ({cropped.shape[1]}x{cropped.shape[0]})")
    return output_path


def generate_logo_crest_badge(
    logo_dark_path: str = "assets/brand/variations/logo_master_dark.png",
    output_path: str = "assets/brand/variations/logo_crest_badge.png",
) -> str:
    """Generate Asset C: Sleek horizontal Imperial Emerald & Bullion Gold glassmorphic plaque."""
    logo = cv2.imread(logo_dark_path, cv2.IMREAD_UNCHANGED)
    lh, lw = logo.shape[:2]
    
    pw = lw + 180
    ph = lh + 140
    
    plaque = np.zeros((ph, pw, 4), dtype=np.uint8)
    pil_plaque = Image.fromarray(plaque)
    draw = ImageDraw.Draw(pil_plaque, "RGBA")
    
    pad_x, pad_y = 36, 26
    box_rect = [pad_x, pad_y, pw - pad_x, ph - pad_y]
    corner_r = 32
    
    # Glassmorphic Imperial Emerald (#0D3B2A) body with 92% opacity
    draw.rounded_rectangle(box_rect, radius=corner_r, fill=(13, 59, 42, 235), outline=(212, 175, 55, 255), width=5)
    # Inner gold hairline ring
    draw.rounded_rectangle([pad_x + 6, pad_y + 6, pw - pad_x - 6, ph - pad_y - 6], radius=corner_r - 6, fill=None, outline=(245, 215, 120, 160), width=2)
    
    plaque_cv = cv2.cvtColor(np.array(pil_plaque), cv2.COLOR_RGBA2BGRA)
    
    # Composite logo centered inside plaque
    ox = (pw - lw) // 2
    oy = (ph - lh) // 2
    
    logo_bgr = logo[:, :, :3].astype(np.float32)
    logo_a = (logo[:, :, 3].astype(np.float32) / 255.0)[..., None]
    
    roi_bgr = plaque_cv[oy:oy+lh, ox:ox+lw, :3].astype(np.float32)
    roi_a = plaque_cv[oy:oy+lh, ox:ox+lw, 3].astype(np.float32)
    
    comp_roi_bgr = roi_bgr * (1.0 - logo_a) + logo_bgr * logo_a
    comp_roi_a = np.clip(roi_a + logo[:, :, 3].astype(np.float32), 0, 255)
    
    plaque_cv[oy:oy+lh, ox:ox+lw, :3] = comp_roi_bgr.astype(np.uint8)
    plaque_cv[oy:oy+lh, ox:ox+lw, 3] = comp_roi_a.astype(np.uint8)
    
    cv2.imwrite(output_path, plaque_cv)
    print(f"  [+] Saved logo_crest_badge: {output_path} ({pw}x{ph})")
    return output_path


def generate_logo_monogram_bug(
    img: np.ndarray,
    arrow_mask: np.ndarray,
    output_path: str = "assets/brand/variations/logo_monogram_bug.png",
    size: int = 1024,
) -> str:
    """Generate Asset D: Compact square emblem combining golden 'ح' script and rising gold arrow on emerald base."""
    h, w = img.shape[:2]
    
    # 1. Cleanly isolate the pure 'ح' script and its tashkeel
    alpha = img[:, :, 3]
    solid = alpha > 30
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(solid.astype(np.uint8))
    
    ha_mask = np.zeros((h, w), dtype=np.uint8)
    Y_grid, X_grid = np.ogrid[:h, :w]
    # The 'ح' head is in Comp 11 where X >= 920 and Y <= 645
    ha_mask[(labels == 11) & (X_grid >= 920) & (Y_grid <= 645)] = 1
    # Trim the loop of 'و' where X < 1000 and Y > 570
    ha_mask[(labels == 11) & (X_grid < 1000) & (Y_grid > 570)] = 0
    
    # Include tashkeel above 'ح'
    for i in range(1, num_labels):
        cx, cy = centroids[i]
        if cx > 1000 and cy < 460 and stats[i][4] < 7000:
            ha_mask[labels == i] = 1
            
    ha_patch = np.zeros_like(img)
    ha_patch[ha_mask == 1] = img[ha_mask == 1]
    
    y_ha, x_ha = np.where(ha_mask == 1)
    ha_tight = ha_patch[y_ha.min():y_ha.max()+1, x_ha.min():x_ha.max()+1]
    
    # 2. Cleanly isolate rising arrow (strictly gold, zero green pixels)
    arrow_raw = np.zeros_like(img)
    arrow_raw[arrow_mask == 1] = img[arrow_mask == 1]
    y_arr, x_arr = np.where(arrow_mask == 1)
    arrow_tight = arrow_raw[y_arr.min():y_arr.max()+1, x_arr.min():x_arr.max()+1].copy()
    # Remove any non-gold edge pixels
    non_gold = (arrow_tight[:, :, 1] > arrow_tight[:, :, 2] + 10) & (arrow_tight[:, :, 3] > 0)
    arrow_tight[non_gold] = [0, 0, 0, 0]
    
    # 3. Canvas ($size x $size) with Imperial Emerald rounded square base
    canvas = np.zeros((size, size, 4), dtype=np.uint8)
    pil_canvas = Image.fromarray(canvas)
    draw = ImageDraw.Draw(pil_canvas, "RGBA")
    
    margin = 44
    corner_r = 180
    squircle_rect = [margin, margin, size - margin, size - margin]
    
    # Imperial Emerald (#0D3B2A) base
    draw.rounded_rectangle(squircle_rect, radius=corner_r, fill=(13, 59, 42, 255), outline=(212, 175, 55, 255), width=8)
    # Inner gold hairline ring (#D4AF37)
    draw.rounded_rectangle([margin + 12, margin + 12, size - margin - 12, size - margin - 12], radius=corner_r - 12, fill=None, outline=(245, 215, 120, 180), width=3)
    
    base_cv = cv2.cvtColor(np.array(pil_canvas), cv2.COLOR_RGBA2BGRA)
    
    # 4. Scale 'ح' script harmoniously
    th_h, th_w = ha_tight.shape[:2]
    scale_ha = min(640.0 / th_w, 420.0 / th_h)
    ha_scaled = cv2.resize(ha_tight, (int(th_w * scale_ha), int(th_h * scale_ha)), interpolation=cv2.INTER_LANCZOS4)
    shh, shw = ha_scaled.shape[:2]
    
    pos_x = (size - shw) // 2
    pos_y = 120
    
    # 5. Scale and position rising gold chevron arrow in lower half
    ta_h, ta_w = arrow_tight.shape[:2]
    scale_arr = min(560.0 / ta_w, 380.0 / ta_h)
    arrow_scaled = cv2.resize(arrow_tight, (int(ta_w * scale_arr), int(ta_h * scale_arr)), interpolation=cv2.INTER_LANCZOS4)
    sah, saw = arrow_scaled.shape[:2]
    
    arr_x = (size - saw) // 2 + 20
    arr_y = size - margin - sah - 75
    
    # Blend layers
    def blend_layer(base, overlay, ox, oy):
        oh, ow = overlay.shape[:2]
        ov_bgr = overlay[:, :, :3].astype(np.float32)
        ov_a = (overlay[:, :, 3].astype(np.float32) / 255.0)[..., None]
        bg_bgr = base[oy:oy+oh, ox:ox+ow, :3].astype(np.float32)
        blended_bgr = bg_bgr * (1.0 - ov_a) + ov_bgr * ov_a
        base[oy:oy+oh, ox:ox+ow, :3] = np.clip(blended_bgr, 0, 255).astype(np.uint8)
        
    blend_layer(base_cv, ha_scaled, pos_x, pos_y)
    blend_layer(base_cv, arrow_scaled, arr_x, arr_y)
    
    cv2.imwrite(output_path, base_cv)
    print(f"  [+] Saved logo_monogram_bug: {output_path} ({size}x{size})")
    return output_path


def execute_brand_identity_sprint():
    """Execute complete Step 1 Logo Uplifting and Variation Suite."""
    print("--- [Step 1] Executing Logo Uplifting & Variation Suite ---")
    os.makedirs("assets/brand/variations", exist_ok=True)
    
    img, bus_m, arr_m, cal_m, dia_m = load_and_segment_master_seed()
    
    path_light = generate_logo_master_light(img, bus_m, arr_m, cal_m, dia_m)
    path_dark = generate_logo_master_dark(img, bus_m, arr_m, cal_m, dia_m)
    path_crest = generate_logo_crest_badge(path_dark)
    path_monogram = generate_logo_monogram_bug(img, arr_m)
    
    print("--- Logo Suite Generated Successfully ---")
    return path_light, path_dark, path_crest, path_monogram


if __name__ == "__main__":
    execute_brand_identity_sprint()
