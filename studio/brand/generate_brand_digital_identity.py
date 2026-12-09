"""Brand Digital Identity & Color Grades Catalogue Generator for Hawadeet Business.

Executes complete digital brand engineering:
1. Upgraded 4K Logo Variations Suite (Light, Dark, Pure Gold, Crest Plaque, Corner Bug).
2. Comprehensive Color Grades Catalogue (5 Core Brand Tokens, 3 Broadcast LUT Profiles, Typography).
3. 4K Brand Identity Style Guide Master Plate.
"""

from __future__ import annotations

import json
import logging
import math
import os
import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# Set up logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("studio.brand.digital_identity")

# Canonical Brand Colors
COLOR_IMPERIAL_EMERALD_HEX = "#0D3B2A"
COLOR_BULLION_GOLD_HEX = "#D4AF37"
COLOR_FINANCIAL_PARCHMENT_HEX = "#F5F2EB"
COLOR_OBSIDIAN_SLATE_HEX = "#091410"
COLOR_MARKET_CRIMSON_HEX = "#C81E1E"

# RGB / BGR tuples
COLOR_IMPERIAL_EMERALD = (13, 59, 42)
COLOR_BULLION_GOLD = (212, 175, 55)
COLOR_FINANCIAL_PARCHMENT = (245, 242, 235)
COLOR_OBSIDIAN_SLATE = (9, 20, 16)
COLOR_MARKET_CRIMSON = (200, 30, 30)

COLOR_IMPERIAL_EMERALD_BGR = (42, 59, 13)
COLOR_BULLION_GOLD_BGR = (55, 175, 212)
COLOR_FINANCIAL_PARCHMENT_BGR = (235, 242, 245)
COLOR_OBSIDIAN_SLATE_BGR = (16, 20, 9)
COLOR_MARKET_CRIMSON_BGR = (30, 30, 200)


def get_font(font_name: str = "segoeuib.ttf", size: int = 40) -> ImageFont.FreeTypeFont:
    """Load font with system fallbacks."""
    for fn in [font_name, "segoeui.ttf", "arialbd.ttf", "arial.ttf", "tahoma.ttf"]:
        try:
            return ImageFont.truetype(fn, size)
        except Exception:
            pass
    return ImageFont.load_default()


def safe_arabic(text: str) -> str:
    """Format Arabic text for PIL rendering without glyph corruption."""
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        reshaped = arabic_reshaper.reshape(text)
        return get_display(reshaped)
    except Exception:
        return text


class BrandDigitalIdentityGenerator:
    """Master generator for Hawadeet Business Brand Identity & Color Grades Catalogue."""

    def __init__(
        self,
        seed_path: str = "assets/brand/Final Logo - No background.png",
        output_dir: str = "assets/brand/identity",
    ):
        self.seed_path = Path(seed_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    # -------------------------------------------------------------------------
    # PART 1: LOGO UPGRADE & VARIATION SUITE (NATIVE 4K REDRAW)
    # -------------------------------------------------------------------------
    def generate_logo_variations_suite(self) -> Dict[str, Path]:
        """Generate 5 production-ready transparent 4K PNG logo variations using Native 4K Drawer."""
        logger.info("[Step 1] Executing Native 4K Vector Redraw...")
        from studio.brand.draw_native_4k_logo import Native4KLogoDrawer
        drawer = Native4KLogoDrawer(seed_path=str(self.seed_path))
        results = drawer.execute_complete_redraw()

        # Copy primary master assets to identity root for backward compatibility
        import shutil
        m_dir = drawer.masters_dir
        path_light = self.output_dir / "logo_master_light_4k.png"
        path_dark = self.output_dir / "logo_master_dark_4k.png"
        path_gold = self.output_dir / "logo_master_gold_4k.png"
        path_crest = self.output_dir / "logo_crest_badge_4k.png"
        path_bug = self.output_dir / "logo_corner_bug_4k.png"

        shutil.copyfile(str(m_dir / "logo_master_light_4k.png"), str(path_light))
        shutil.copyfile(str(m_dir / "logo_master_dark_4k.png"), str(path_dark))
        shutil.copyfile(str(m_dir / "logo_master_gold_4k.png"), str(path_gold))
        shutil.copyfile(str(m_dir / "logo_crest_plaque_4k.png"), str(path_crest))
        shutil.copyfile(str(m_dir / "logo_watermark_bug_4k.png"), str(path_bug))

        suite = {
            "master_light": path_light,
            "master_dark": path_dark,
            "master_gold": path_gold,
            "crest_badge": path_crest,
            "corner_bug": path_bug,
        }
        logger.info("[Step 1 Done] Logo variations suite generated successfully!")
        return suite

    # -------------------------------------------------------------------------
    # PART 2 & 3: COLOR GRADES CATALOGUE & 4K STYLE GUIDE MASTER PLATE
    # -------------------------------------------------------------------------
    def render_brand_catalogue_master_plate(
        self,
        logo_suite: Dict[str, Path],
        output_filename: str = "hawadeet_color_grades_catalogue_4k.jpg",
    ) -> Path:
        """Render cinema-grade 4K Color Grades Catalogue and Brand Identity Plate."""
        logger.info("[Step 2] Rendering 4K Brand Identity & Color Grades Catalogue...")
        w, h = 3840, 2160
        plate = np.full((h, w, 3), COLOR_OBSIDIAN_SLATE_BGR, dtype=np.uint8)

        # Atmospheric studio lighting: Imperial Emerald gradient beam
        spot = np.zeros((h // 4, w // 4, 3), dtype=np.uint8)
        cv2.circle(spot, (int(w * 0.25 // 4), int(h * 0.35 // 4)), 320, COLOR_IMPERIAL_EMERALD_BGR, -1)
        spot = cv2.GaussianBlur(spot, (0, 0), 50)
        spot_4k = cv2.resize(spot, (w, h), interpolation=cv2.INTER_CUBIC)
        plate = cv2.addWeighted(plate, 0.75, spot_4k, 0.45, 0)

        # Fine background grid
        for gy in range(200, 2050, 160):
            cv2.line(plate, (120, gy), (3720, gy), (22, 30, 20), 1)
        for gx in range(160, 3700, 200):
            cv2.line(plate, (gx, 180), (gx, 2050), (22, 30, 20), 1)

        pil_plate = Image.fromarray(cv2.cvtColor(plate, cv2.COLOR_BGR2RGB))
        draw = ImageDraw.Draw(pil_plate, "RGBA")

        # Fonts
        f_masthead = get_font("timesbd.ttf", 36)
        f_title = get_font("segoeuib.ttf", 72)
        f_subtitle = get_font("segoeui.ttf", 34)
        f_sec_hdr = get_font("timesbd.ttf", 46)
        f_card_title = get_font("segoeuib.ttf", 38)
        f_code = get_font("segoeui.ttf", 26)
        f_body = get_font("segoeui.ttf", 24)
        f_metric = get_font("impact.ttf", 48)

        # 1. Header Banner & Masthead
        top_y = 100
        draw.text((160, top_y), "HAWADEET BUSINESS // EXECUTIVE BRAND IDENTITY SYSTEM", font=f_masthead, fill=(212, 175, 55, 255))
        draw.text((3100, top_y), "C-SUITE SPECIFICATION // V4.0", font=f_masthead, fill=(180, 195, 185, 230))
        draw.line([(160, top_y + 55), (3680, top_y + 55)], fill=(212, 175, 55, 255), width=4)
        draw.line([(160, top_y + 65), (3680, top_y + 65)], fill=(212, 175, 55, 140), width=1)

        draw.text((160, top_y + 90), safe_arabic("كتالوج الهوية الرقمية وتدرجات الألوان الرسمية"), font=f_title, fill=(245, 242, 235, 255))
        draw.text((160, top_y + 190), "OFFICIAL CINEMATIC COLOR GRADES, LOGO VARIATIONS & BROADCAST LUT DIRECTIVES", font=f_subtitle, fill=(212, 175, 55, 240))

        # ---------------------------------------------------------------------
        # SECTION 1: THE CORE FIVE BRAND COLOR TOKENS (Large Swatch Cards)
        # ---------------------------------------------------------------------
        sec1_y = 440
        draw.text((160, sec1_y), "01 / CORE BRAND COLOR TOKENS", font=f_sec_hdr, fill=(212, 175, 55, 255))
        draw.line([(160, sec1_y + 65), (1050, sec1_y + 65)], fill=(212, 175, 55, 180), width=2)

        swatches = [
            {
                "name_en": "IMPERIAL EMERALD",
                "name_ar": "الزمرد الإمبراطوري",
                "hex": "#0D3B2A",
                "rgb": "RGB: (13, 59, 42)",
                "cmyk": "CMYK: (85, 35, 75, 60)",
                "pantone": "PANTONE: 5535 C",
                "role": "Flagship institutional identity & dark backdrops",
                "fill": (13, 59, 42),
                "text_fill": (245, 242, 235),
            },
            {
                "name_en": "BULLION GOLD",
                "name_ar": "الذهب الخالص",
                "hex": "#D4AF37",
                "rgb": "RGB: (212, 175, 55)",
                "cmyk": "CMYK: (15, 25, 90, 10)",
                "pantone": "PANTONE: 7753 C",
                "role": "Primary curiosity hooks, rim light & financial metrics",
                "fill": (212, 175, 55),
                "text_fill": (9, 20, 16),
            },
            {
                "name_en": "FINANCIAL PARCHMENT",
                "name_ar": "ورق الفايننشال تايمز",
                "hex": "#F5F2EB",
                "rgb": "RGB: (245, 242, 235)",
                "cmyk": "CMYK: (2, 3, 6, 0)",
                "pantone": "PANTONE: 7527 C",
                "role": "Editorial readability, dockets & secondary headlines",
                "fill": (245, 242, 235),
                "text_fill": (13, 59, 42),
            },
            {
                "name_en": "OBSIDIAN SLATE",
                "name_ar": "الإردواز البركاني",
                "hex": "#091410",
                "rgb": "RGB: (9, 20, 16)",
                "cmyk": "CMYK: (75, 60, 65, 80)",
                "pantone": "PANTONE: Black 7 C",
                "role": "Deep dark-mode canvas, shadows & high-contrast base",
                "fill": (9, 20, 16),
                "text_fill": (245, 242, 235),
            },
            {
                "name_en": "MARKET CRIMSON",
                "name_ar": "أحمر الأسواق والاستقصاء",
                "hex": "#C81E1E",
                "rgb": "RGB: (200, 30, 30)",
                "cmyk": "CMYK: (10, 100, 100, 15)",
                "pantone": "PANTONE: 186 C",
                "role": "Forensic audit stamps, operating loss redlines & tags",
                "fill": (200, 30, 30),
                "text_fill": (255, 255, 255),
            },
        ]

        card_w = 660
        card_h = 420
        gap = 55
        start_x = 160
        start_y = sec1_y + 90

        for idx, sw in enumerate(swatches):
            cx = start_x + idx * (card_w + gap)
            # Outer Card Plaque
            draw.rounded_rectangle(
                [cx, start_y, cx + card_w, start_y + card_h],
                radius=16,
                fill=(18, 25, 22, 240),
                outline=(212, 175, 55, 180),
                width=2,
            )
            # Large Color Chip (Top half)
            draw.rounded_rectangle(
                [cx + 12, start_y + 12, cx + card_w - 12, start_y + 190],
                radius=10,
                fill=sw["fill"],
                outline=(255, 255, 255, 60),
                width=1,
            )
            # Chip Header on swatch
            draw.text((cx + 30, start_y + 30), sw["name_en"], font=f_card_title, fill=sw["text_fill"])
            draw.text((cx + 30, start_y + 80), safe_arabic(sw["name_ar"]), font=f_subtitle, fill=sw["text_fill"])
            draw.text((cx + 30, start_y + 135), sw["hex"], font=f_metric, fill=sw["text_fill"])

            # Color Coordinates (Bottom half)
            text_y = start_y + 215
            draw.text((cx + 30, text_y), sw["rgb"], font=f_code, fill=(245, 242, 235, 240))
            draw.text((cx + 30, text_y + 35), sw["cmyk"], font=f_code, fill=(200, 210, 205, 220))
            draw.text((cx + 30, text_y + 70), sw["pantone"], font=f_code, fill=(212, 175, 55, 255))
            draw.text((cx + 30, text_y + 115), sw["role"], font=f_body, fill=(160, 175, 170, 240))

        # ---------------------------------------------------------------------
        # SECTION 2: LOGO VARIATIONS SHOWCASE
        # ---------------------------------------------------------------------
        sec2_y = 1000
        draw.text((160, sec2_y), "02 / UPGRADED LOGO VARIATIONS SUITE", font=f_sec_hdr, fill=(212, 175, 55, 255))
        draw.line([(160, sec2_y + 65), (1200, sec2_y + 65)], fill=(212, 175, 55, 180), width=2)

        # 4 Showroom Showcases side-by-side
        logo_boxes = [
            {
                "title": "MASTER LIGHT EDITION",
                "subtitle": "Primary Identity (Financial Parchment Base)",
                "bg_color": (245, 242, 235),
                "path": logo_suite["master_light"],
            },
            {
                "title": "MASTER DARK / MIDNIGHT",
                "subtitle": "Broadcast Dark Mode & Thumbnails",
                "bg_color": (9, 20, 16),
                "path": logo_suite["master_dark"],
            },
            {
                "title": "MONOCHROME PURE GOLD",
                "subtitle": "Luxury Foil Embossing & Stings",
                "bg_color": (13, 59, 42),
                "path": logo_suite["master_gold"],
            },
            {
                "title": "CREST PLAQUE & CORNER BUG",
                "subtitle": "Broadcast Video Watermark & Player Avatars",
                "bg_color": (16, 20, 9),
                "path": logo_suite["crest_badge"],
            },
        ]

        l_w = 830
        l_h = 490
        l_gap = 60
        l_start_x = 160
        l_start_y = sec2_y + 90

        for idx, lb in enumerate(logo_boxes):
            lx = l_start_x + idx * (l_w + l_gap)
            # Display Box Container
            draw.rounded_rectangle(
                [lx, l_start_y, lx + l_w, l_start_y + l_h],
                radius=18,
                fill=lb["bg_color"],
                outline=(212, 175, 55, 220),
                width=3,
            )

            # Paste logo inside display box
            l_img = Image.open(lb["path"]).convert("RGBA")
            target_lw = 680
            target_lh = int(l_img.height * (target_lw / l_img.width))
            if target_lh > 320:
                target_lh = 320
                target_lw = int(l_img.width * (target_lh / l_img.height))
            l_resized = l_img.resize((target_lw, target_lh), Image.Resampling.LANCZOS)

            paste_x = lx + (l_w - target_lw) // 2
            paste_y = l_start_y + 40 + (320 - target_lh) // 2
            pil_plate.paste(l_resized, (paste_x, paste_y), l_resized)

            # Footer Tag
            draw.line([(lx + 30, l_start_y + l_h - 90), (lx + l_w - 30, l_start_y + l_h - 90)], fill=(212, 175, 55, 140), width=1)
            f_title_color = (13, 59, 42) if lb["bg_color"] == (245, 242, 235) else (212, 175, 55)
            f_sub_color = (60, 70, 65) if lb["bg_color"] == (245, 242, 235) else (200, 210, 205)
            draw.text((lx + 35, l_start_y + l_h - 75), lb["title"], font=f_code, fill=f_title_color)
            draw.text((lx + 35, l_start_y + l_h - 45), lb["subtitle"], font=f_body, fill=f_sub_color)

        # ---------------------------------------------------------------------
        # SECTION 3: BROADCAST COLOR GRADING LUTS & LIGHTING DIRECTIVES
        # ---------------------------------------------------------------------
        sec3_y = 1630
        draw.text((160, sec3_y), "03 / BROADCAST COLOR GRADING & CAMERA LIGHTING DIRECTIVES", font=f_sec_hdr, fill=(212, 175, 55, 255))
        draw.line([(160, sec3_y + 65), (1550, sec3_y + 65)], fill=(212, 175, 55, 180), width=2)

        lut_profiles = [
            {
                "title": "PROFILE A: FORENSIC CHIAROSCURO",
                "tag": "PRIMARY YOUTUBE MASTERCLASS",
                "specs": [
                    "• Key Light: 5600K Clean daylight on presenter (COOPIC bounce umbrella).",
                    "• Rim Light: 3200K Bullion Gold (#D4AF37) along presenter jawline & shoulders.",
                    "• Fill Light: 2:1 ratio soft cyan fill (#38BDF8) with 18% light-wrap bleeding.",
                    "• Grading: Filmic S-curve contrast, deep emerald shadow tint (#0D3B2A), 1.5% grain.",
                ],
            },
            {
                "title": "PROFILE B: WALL STREET MIDNIGHT",
                "tag": "FORENSIC MOTION GRAPHICS (DARK)",
                "specs": [
                    "• Canvas Base: Obsidian Slate (#091410) with Imperial Emerald radial spotlight.",
                    "• Trendlines: 60fps parametric drawing in Bullion Gold (#D4AF37) with glowing head.",
                    "• Metrics: Number tickers spinning up in Financial Parchment (#F5F2EB).",
                    "• Audit Seals: Market Crimson (#C81E1E) tilted stamp impact with bounce physics.",
                ],
            },
            {
                "title": "PROFILE C: FINANCIAL TIMES ARCHIVAL",
                "tag": "2.5D DOCKET & REPORT MOTION PLATES",
                "specs": [
                    "• Canvas Base: Financial Parchment (#F5F2EB) with 1.2% archival paper grain.",
                    "• Table Structure: Pure white cards with Imperial Emerald (#0D3B2A) header bar.",
                    "• Data Highlighting: Bullion Gold (#D4AF37) semi-transparent highlighter sweep.",
                    "• Typography: Times New Roman Bold & DIN Condensed for maximum financial gravity.",
                ],
            },
        ]

        lut_w = 1120
        lut_h = 360
        lut_gap = 80
        lut_start_x = 160
        lut_start_y = sec3_y + 90

        for idx, lut in enumerate(lut_profiles):
            lux = lut_start_x + idx * (lut_w + lut_gap)
            draw.rounded_rectangle(
                [lux, lut_start_y, lux + lut_w, lut_start_y + lut_h],
                radius=14,
                fill=(14, 22, 18, 240),
                outline=(212, 175, 55, 160),
                width=2,
            )
            # Header
            draw.text((lux + 30, lut_start_y + 25), lut["title"], font=f_card_title, fill=(212, 175, 55, 255))
            draw.text((lux + 30, lut_start_y + 70), lut["tag"], font=f_code, fill=(180, 200, 190, 220))
            draw.line([(lux + 30, lut_start_y + 110), (lux + lut_w - 30, lut_start_y + 110)], fill=(212, 175, 55, 120), width=1)

            # Specs
            sy = lut_start_y + 130
            for spec_line in lut["specs"]:
                draw.text((lux + 30, sy), spec_line, font=f_body, fill=(245, 242, 235, 230))
                sy += 48

        # Final Save
        final_rgb = np.array(pil_plate)
        final_bgr = cv2.cvtColor(final_rgb, cv2.COLOR_RGB2BGR)

        out_path = self.output_dir / output_filename
        cv2.imwrite(str(out_path), final_bgr, [cv2.IMWRITE_JPEG_QUALITY, 96])
        logger.info("Saved 4K Brand Catalogue Master Plate to: %s", out_path)

        # Generate 720p fast inspection preview
        preview_path = self.output_dir / "preview_catalogue_720p.jpg"
        prev_img = cv2.resize(final_bgr, (1280, 720), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(preview_path), prev_img, [cv2.IMWRITE_JPEG_QUALITY, 85])
        logger.info("Saved 720p inspection preview to: %s", preview_path)

        return out_path

    # -------------------------------------------------------------------------
    # PART 4: LOCK DESIGN TOKENS TO CORE REPOSITORY
    # -------------------------------------------------------------------------
    def update_brand_identity_tokens(self, output_json: str = "core/brand_identity_system.json") -> Path:
        """Lock in updated brand design tokens and color grade specifications."""
        tokens = {
            "brand_name": "Hawadeet Business",
            "brand_name_ar": "حواديت بيزنس",
            "version": "4.0",
            "status": "RATIFIED_BY_CEO",
            "palette": {
                "imperial_emerald": {
                    "hex": COLOR_IMPERIAL_EMERALD_HEX,
                    "rgb": list(COLOR_IMPERIAL_EMERALD),
                    "cmyk": [85, 35, 75, 60],
                    "pantone": "5535 C",
                    "role": "Primary institutional green, luxury dark plates, sovereign authority",
                },
                "bullion_gold": {
                    "hex": COLOR_BULLION_GOLD_HEX,
                    "rgb": list(COLOR_BULLION_GOLD),
                    "cmyk": [15, 25, 90, 10],
                    "pantone": "7753 C",
                    "role": "Curiosity hook highlights, metallic calligraphy, rim lighting, financial metrics",
                },
                "financial_parchment": {
                    "hex": COLOR_FINANCIAL_PARCHMENT_HEX,
                    "rgb": list(COLOR_FINANCIAL_PARCHMENT),
                    "cmyk": [2, 3, 6, 0],
                    "pantone": "7527 C",
                    "role": "Editorial readability, Financial Times dockets, secondary headlines",
                },
                "obsidian_slate": {
                    "hex": COLOR_OBSIDIAN_SLATE_HEX,
                    "rgb": list(COLOR_OBSIDIAN_SLATE),
                    "cmyk": [75, 60, 65, 80],
                    "pantone": "Black 7 C",
                    "role": "Deep dark-mode canvas, volumetric shadows, high-contrast studio backdrop",
                },
                "market_crimson": {
                    "hex": COLOR_MARKET_CRIMSON_HEX,
                    "rgb": list(COLOR_MARKET_CRIMSON),
                    "cmyk": [10, 100, 100, 15],
                    "pantone": "186 C",
                    "role": "Forensic audit seals, operating deficits, breaking investigative tags",
                },
            },
            "typography": {
                "primary_arabic_display": "29LT Bukra Bold / IBM Plex Sans Arabic Bold / Segoe UI Bold",
                "english_financial_metrics": "DIN Condensed Bold / Impact / Bebas Neue",
                "teleprompter_body": "IBM Plex Sans Arabic Regular / Segoe UI Regular",
            },
            "color_grading_luts": {
                "profile_a_forensic_chiaroscuro": {
                    "use_case": "Standard YouTube Masterclass Host Footage",
                    "key_temp": "5600K Clean daylight",
                    "rim_temp": "3200K Bullion Gold (#D4AF37)",
                    "fill_tint": "Soft Cool Cyan (#38BDF8) at 2:1 key-to-fill ratio",
                    "contrast": "Filmic S-curve with deep emerald shadow tint (#0D3B2A)",
                    "grain": "1.5% monochromatic 35mm Gaussian grain",
                },
                "profile_b_wall_street_midnight": {
                    "use_case": "Dark-Mode Motion Graphics & Valuation Trendlines",
                    "background": "Obsidian Slate (#091410) with radial Imperial Emerald beam",
                    "accent": "Bullion Gold (#D4AF37) glowing parametric trendlines",
                },
                "profile_c_financial_times_archival": {
                    "use_case": "2.5D SEC Docket & Annual Report Motion Plates",
                    "background": "Financial Parchment (#F5F2EB) with 1.2% archival grain",
                    "highlighter": "Bullion Gold (#D4AF37) 45% alpha sweep",
                },
            },
            "logo_variations": {
                "master_light": "assets/brand/identity/logo_master_light_4k.png",
                "master_dark": "assets/brand/identity/logo_master_dark_4k.png",
                "master_gold": "assets/brand/identity/logo_master_gold_4k.png",
                "crest_badge": "assets/brand/identity/logo_crest_badge_4k.png",
                "corner_bug": "assets/brand/identity/logo_corner_bug_4k.png",
                "vector_svg_dir": "assets/brand/vector/",
            },
        }

        p = Path(output_json)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(tokens, indent=2, ensure_ascii=False), encoding="utf-8")
        logger.info("Updated Brand Design Tokens in: %s", p)
        return p


def execute_brand_digital_identity_pipeline():
    """Execute complete brand digital identity generation pipeline."""
    gen = BrandDigitalIdentityGenerator()
    suite = gen.generate_logo_variations_suite()
    poster_path = gen.render_brand_catalogue_master_plate(suite)
    tokens_path = gen.update_brand_identity_tokens()
    print("\n--- Brand Digital Identity Pipeline Completed Successfully ---")
    return suite, poster_path, tokens_path


if __name__ == "__main__":
    execute_brand_digital_identity_pipeline()
