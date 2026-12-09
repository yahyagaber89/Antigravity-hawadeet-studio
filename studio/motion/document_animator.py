"""2.5D Forensic Document Animation Engine.

Renders cinema-grade SEC 10-K filings and court dockets with:
- 3D isometric perspective camera tilting.
- Animated dynamic yellow highlighter sweep.
- Forensic Crimson rubber stamp impact with physical bounce physics.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional, Tuple
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from studio.motion.easing import ease_out_cubic, ease_out_bounce, interpolate

# Colors
IVORY = (248, 250, 252)
SLATE_BORDER = (30, 41, 59)
TEXT_DARK = (15, 23, 42)
CRIMSON = (220, 38, 38)
HIGHLIGHT_YELLOW = (254, 240, 138, 175)


def get_mono_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    names = ["consolab.ttf", "courbd.ttf", "arialbd.ttf"] if bold else ["consola.ttf", "cour.ttf", "arial.ttf"]
    for name in names:
        path = f"C:/Windows/Fonts/{name}"
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def render_forensic_document_frame(
    doc_header: str = "UNITED STATES SECURITIES AND EXCHANGE COMMISSION | FORM 10-K",
    company_name: str = "APPLE COMPUTER, INC. - FISCAL YEAR ENDED SEPT 26, 1997",
    key_sentence: str = "Operating cash flow fell to negative $389 Million. Liquidity reserves critical.",
    stamp_text: str = "INSOLVENCY RISK: 63 DAYS",
    progress: float = 1.0,  # 0.0 to 1.0
    width: int = 1920,
    height: int = 1080,
    apply_3d_perspective: bool = True,
) -> np.ndarray:
    """Render a single 1920x1080 RGBA frame of the animated 2.5D forensic document."""
    doc_w, doc_h = 1380, 820
    doc_im = Image.new("RGBA", (doc_w, doc_h), (248, 250, 252, 255))
    draw = ImageDraw.Draw(doc_im)

    # 1. Document Frame Border & Seal
    draw.rectangle([(0, 0), (doc_w - 1, doc_h - 1)], outline=(148, 163, 184), width=2)
    draw.rectangle([(25, 25), (doc_w - 26, doc_h - 26)], outline=(203, 213, 225), width=1)

    # 2. Top Header Bar
    draw.rectangle([(26, 26), (doc_w - 27, 110)], fill=(15, 23, 42, 255))
    font_hdr = get_mono_font(22, bold=True)
    draw.text((50, 48), doc_header.upper(), font=font_hdr, fill=(245, 158, 11))

    # 3. Company & Filing Metadata
    font_sub = get_mono_font(26, bold=True)
    draw.text((50, 140), company_name.upper(), font=font_sub, fill=(15, 23, 42))

    # Divider Line
    draw.line([(50, 190), (doc_w - 50, 190)], fill=(203, 213, 225), width=2)

    # 4. Body Paragraphs (Legal / Financial text simulation)
    font_body = get_mono_font(22, bold=False)
    lines = [
        "ITEM 7. MANAGEMENT'S DISCUSSION AND ANALYSIS OF FINANCIAL CONDITION",
        "The Company's ongoing operations experienced unprecedented revenue contraction.",
        "Total net sales declined 28% year-over-year to $7.08 Billion due to competitive pressures.",
        key_sentence,
        "Unless substantial capital restructuring is achieved, operations cannot be sustained.",
        "Requisite filings under Section 13(a) confirm emergency credit line expiration within Q4."
    ]

    y_cur = 220
    hl_y_start = 0
    hl_y_end = 0

    for i, line in enumerate(lines):
        if line == key_sentence:
            hl_y_start = y_cur - 4
            hl_y_end = y_cur + 38
        draw.text((50, y_cur), line, font=font_body, fill=(30, 41, 59))
        y_cur += 52

    # 5. Animated Yellow Highlighter Sweep (progress 0.20 to 0.65)
    if progress > 0.20 and hl_y_start > 0:
        hl_progress = min(1.0, (progress - 0.20) / 0.45)
        hl_ease = ease_out_cubic(hl_progress)
        max_hl_w = doc_w - 100
        cur_hl_w = int(max_hl_w * hl_ease)

        if cur_hl_w > 10:
            hl_layer = Image.new("RGBA", (doc_w, doc_h), (0, 0, 0, 0))
            hl_draw = ImageDraw.Draw(hl_layer)
            hl_draw.rectangle([(45, hl_y_start), (45 + cur_hl_w, hl_y_end)], fill=HIGHLIGHT_YELLOW)
            doc_im = Image.alpha_composite(doc_im, hl_layer)
            draw = ImageDraw.Draw(doc_im)

    # 6. Forensic Crimson Rubber Stamp Slam (progress 0.65 to 1.0)
    if progress > 0.65:
        stamp_progress = min(1.0, (progress - 0.65) / 0.35)
        stamp_bounce = ease_out_bounce(stamp_progress)

        # Stamp geometry
        sw, sh = 560, 130
        stamp_im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        s_draw = ImageDraw.Draw(stamp_im)
        s_draw.rectangle([(4, 4), (sw - 5, sh - 5)], outline=CRIMSON, width=6)
        s_draw.rectangle([(14, 14), (sw - 15, sh - 15)], outline=CRIMSON, width=2)
        font_stamp = get_mono_font(34, bold=True)
        st_bbox = font_stamp.getbbox(stamp_text)
        st_w = st_bbox[2] - st_bbox[0]
        st_h = st_bbox[3] - st_bbox[1]
        s_draw.text(((sw - st_w) // 2, (sh - st_h) // 2 - 4), stamp_text, font=font_stamp, fill=CRIMSON)

        # Scale down & rotate
        scale = interpolate(2.2, 1.0, stamp_progress, ease_out_bounce)
        scaled_w = int(sw * scale)
        scaled_h = int(sh * scale)
        stamp_scaled = stamp_im.resize((max(1, scaled_w), max(1, scaled_h)), Image.Resampling.LANCZOS)
        stamp_rot = stamp_scaled.rotate(-11, expand=True, resample=Image.Resampling.BICUBIC)

        # Paste stamp centered over lower document
        target_x = (doc_w - stamp_rot.width) // 2 + 180
        target_y = doc_h - stamp_rot.height - 110
        doc_im.paste(stamp_rot, (target_x, target_y), stamp_rot)

    # 7. Place on 1920x1080 Transparent Canvas with 2.5D Camera Warp
    canvas = np.zeros((height, width, 4), dtype=np.uint8)
    doc_np = np.array(doc_im)

    if apply_3d_perspective:
        # Subtle 3D isometric camera perspective tilt
        cam_ease = ease_out_cubic(progress)
        pts_src = np.float32([
            [0, 0],
            [doc_w, 0],
            [doc_w, doc_h],
            [0, doc_h]
        ])
        # Slightly trapezoidal projection: top narrower and pushed back in Z-space
        pad_x = 270
        pad_y = 130
        skew_top = 45 * cam_ease
        pts_dst = np.float32([
            [pad_x + skew_top, pad_y],
            [pad_x + doc_w - skew_top, pad_y + 15 * cam_ease],
            [pad_x + doc_w + 10, pad_y + doc_h],
            [pad_x - 10, pad_y + doc_h - 10]
        ])
        matrix = cv2.getPerspectiveTransform(pts_src, pts_dst)
        warped = cv2.warpPerspective(doc_np, matrix, (width, height), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT)
        return warped
    else:
        # Centered flat
        cx = (width - doc_w) // 2
        cy = (height - doc_h) // 2
        canvas[cy:cy + doc_h, cx:cx + doc_w] = doc_np
        return canvas

