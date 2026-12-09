"""Kinetic Lower Thirds & Broadcast Motion Graphic Overlays.

Renders cinema-grade executive lower thirds, chapter cards, and title bugs
with RGBA alpha channel transparency for direct overlay on Filmora / Premiere.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional, Tuple
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import arabic_reshaper
from bidi.algorithm import get_display

from studio.motion.easing import ease_out_cubic, ease_in_cubic, ease_out_back

REPO_ROOT = Path(__file__).resolve().parent.parent.parent

# Brand Colors
NAVY = (10, 17, 40)
SLATE = (15, 23, 42)
BORDER = (30, 41, 59)
GOLD = (245, 158, 11)
CRIMSON = (220, 38, 38)
WHITE = (255, 255, 255)
MUTED = (148, 163, 184)


def get_arabic(text: str) -> str:
    """Reshape and reorder Arabic text for correct RTL display."""
    if not text:
        return ""
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text


def get_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    names = ["segoeuib.ttf", "arialbd.ttf", "majallab.ttf"] if bold else ["segoeui.ttf", "arial.ttf"]
    for name in names:
        path = f"C:/Windows/Fonts/{name}"
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def render_lower_third_frame(
    name_arabic: str = "د. يحيى جابر",
    title_arabic: str = "مستشار الإدارة الاستراتيجية والتحول الرقمي",
    category_tag: str = "حواديت بيزنس | HAWADEET BUSINESS",
    progress: float = 1.0,  # 0.0 to 1.0 entrance
    width: int = 1920,
    height: int = 1080,
) -> np.ndarray:
    """Render a single 1920x1080 RGBA frame of the animated executive lower third."""
    # Blank transparent canvas
    im = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    if progress <= 0.0:
        return np.array(im)

    # Calculate animated slide & scale factors
    slide_ease = ease_out_cubic(min(1.0, progress * 1.2))
    gold_bar_ease = ease_out_back(min(1.0, progress * 1.5))
    alpha_factor = min(1.0, progress * 2.0)
    alpha_int = int(255 * alpha_factor)

    # Geometry
    bx = 90
    by = height - 230
    card_w = int(720 * slide_ease)
    card_h = 135

    if card_w < 50:
        return np.array(im)

    # 1. Drop Shadow Block
    shadow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.rectangle([(bx + 8, by + 8), (bx + card_w + 8, by + card_h + 8)], fill=(0, 0, 0, int(160 * alpha_factor)))
    im.paste(shadow, (0, 0), shadow)

    # 2. Main Executive Slate Slab
    draw.rectangle([(bx, by), (bx + card_w, by + card_h)], fill=(15, 23, 42, alpha_int), outline=(30, 41, 59, alpha_int), width=2)

    # 3. Expanding Gold Accent Bar on Left
    bar_w = 10
    bar_h = int(card_h * gold_bar_ease)
    if bar_h > 0:
        draw.rectangle([(bx, by + (card_h - bar_h) // 2), (bx + bar_w, by + (card_h + bar_h) // 2)], fill=(245, 158, 11, alpha_int))

    # 4. Animated Text Elements (Fade in when card is wide enough)
    if progress > 0.35:
        txt_fade = min(1.0, (progress - 0.35) / 0.5)
        txt_alpha = int(255 * txt_fade)

        # Top Category Tag
        font_tag = get_font(18, bold=True)
        txt_tag = get_arabic(category_tag)
        draw.text((bx + 32, by + 16), txt_tag, font=font_tag, fill=(245, 158, 11, txt_alpha))

        # Main Name
        font_name = get_font(42, bold=True)
        txt_name = get_arabic(name_arabic)
        draw.text((bx + 32, by + 42), txt_name, font=font_name, fill=(255, 255, 255, txt_alpha))

        # Subtitle / Credentials
        font_sub = get_font(22, bold=False)
        txt_sub = get_arabic(title_arabic)
        draw.text((bx + 32, by + 94), txt_sub, font=font_sub, fill=(148, 163, 184, txt_alpha))

    return np.array(im)

