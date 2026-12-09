"""Kinetic Financial Chart & Stock Plunge Motion Graphics Engine.

Renders animated stock price collapses, market share drops, and capital allocation
trajectories with glowing neon lines, gradient area fills, and live ticker counters.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import List, Tuple
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from studio.motion.easing import ease_out_cubic, interpolate

# Colors
SLATE_BG = (15, 23, 42, 230)
BORDER = (30, 41, 59, 255)
GOLD = (245, 158, 11)
RED_LINE = (239, 68, 68)
RED_GLOW = (220, 38, 38, 70)
WHITE = (255, 255, 255)
MUTED = (148, 163, 184)


def get_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    names = ["segoeuib.ttf", "arialbd.ttf"] if bold else ["segoeui.ttf", "arial.ttf"]
    for name in names:
        path = f"C:/Windows/Fonts/{name}"
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def render_stock_plunge_frame(
    title: str = "APPLE COMPUTER (NASDAQ: AAPL) - MARKET VALUATION COLLAPSE",
    data_points: Optional[List[float]] = None,
    time_labels: Optional[List[str]] = None,
    start_metric: float = 45.0,
    end_metric: float = 3.2,
    currency_unit: str = "$ Billion",
    progress: float = 1.0,  # 0.0 to 1.0
    width: int = 1920,
    height: int = 1080,
) -> np.ndarray:
    """Render a single 1920x1080 RGBA frame of the kinetic stock plunge chart."""
    if data_points is None:
        # Default Apple 1991-1997 collapse trajectory
        data_points = [45.0, 38.5, 31.0, 26.2, 18.0, 11.5, 5.8, 3.2]
    if time_labels is None:
        time_labels = ["1991", "1992", "1993", "1994", "1995", "1996", "Q1-97", "Q3-97"]

    cw, ch = 1420, 780
    chart_im = Image.new("RGBA", (cw, ch), (15, 23, 42, 240))
    draw = ImageDraw.Draw(chart_im)

    # 1. Outer Box & Header
    draw.rectangle([(0, 0), (cw - 1, ch - 1)], outline=(30, 41, 59, 255), width=2)
    draw.rectangle([(0, 0), (cw - 1, 90)], fill=(10, 17, 40, 255))
    draw.line([(0, 90), (cw - 1, 90)], fill=(245, 158, 11), width=3)

    font_title = get_font(24, bold=True)
    draw.text((45, 32), title.upper(), font=font_title, fill=WHITE)

    # 2. Live Kinetic Ticker Counter (Top Right)
    ease_p = ease_out_cubic(progress)
    cur_val = interpolate(start_metric, end_metric, ease_p)
    font_ticker = get_font(34, bold=True)
    ticker_str = f"{cur_val:.1f} {currency_unit}"
    tb = font_ticker.getbbox(ticker_str)
    tw = tb[2] - tb[0]
    draw.text((cw - tw - 45, 26), ticker_str, font=font_ticker, fill=(239, 68, 68))

    # 3. Grid Lines & Axis
    gx0, gy0 = 100, 150
    gw = cw - 180
    gh = ch - 250
    gx1, gy1 = gx0 + gw, gy0 + gh

    # Horizontal grid lines
    font_axis = get_font(18, bold=False)
    for i in range(5):
        y = gy0 + int(i * (gh / 4.0))
        val = 50.0 - i * 12.5
        draw.line([(gx0, y), (gx1, y)], fill=(30, 41, 59, 180), width=1)
        draw.text((35, y - 10), f"${val:.0f}B", font=font_axis, fill=MUTED)

    # Vertical time labels
    num_pts = len(data_points)
    pts_coords: List[Tuple[int, int]] = []
    for i, (label, val) in enumerate(zip(time_labels, data_points)):
        x = gx0 + int(i * (gw / float(num_pts - 1)))
        y = gy0 + int((50.0 - val) / 50.0 * gh)
        pts_coords.append((x, y))
        draw.text((x - 20, gy1 + 18), label, font=font_axis, fill=MUTED)

    # 4. Animated Line & Area Fill
    max_idx = (num_pts - 1) * ease_p
    drawn_pts: List[Tuple[int, int]] = []

    for i in range(num_pts):
        if i <= max_idx:
            drawn_pts.append(pts_coords[i])
        elif i - 1 < max_idx < i:
            # Interpolate partial line segment
            seg_p = max_idx - (i - 1)
            p0 = pts_coords[i - 1]
            p1 = pts_coords[i]
            ix = int(p0[0] + (p1[0] - p0[0]) * seg_p)
            iy = int(p0[1] + (p1[1] - p0[1]) * seg_p)
            drawn_pts.append((ix, iy))
            break

    if len(drawn_pts) >= 2:
        # Draw translucent red fill under curve
        poly = list(drawn_pts) + [(drawn_pts[-1][0], gy1), (drawn_pts[0][0], gy1)]
        fill_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        fill_draw = ImageDraw.Draw(fill_layer)
        fill_draw.polygon(poly, fill=RED_GLOW)
        chart_im = Image.alpha_composite(chart_im, fill_layer)
        draw = ImageDraw.Draw(chart_im)

        # Draw bold glowing red line
        for k in range(len(drawn_pts) - 1):
            draw.line([drawn_pts[k], drawn_pts[k + 1]], fill=RED_LINE, width=5)

        # Draw point dots
        for pt in drawn_pts:
            draw.ellipse([(pt[0] - 6, pt[1] - 6), (pt[0] + 6, pt[1] + 6)], fill=(255, 255, 255), outline=RED_LINE, width=2)

    # Place on 1920x1080 Canvas
    canvas = np.zeros((height, width, 4), dtype=np.uint8)
    cx = (width - cw) // 2
    cy = (height - ch) // 2
    canvas[cy:cy + ch, cx:cx + cw] = np.array(chart_im)
    return canvas

