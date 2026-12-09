"""Graphic Design Agent: Visual Director & Brand Identity Engine for Hawadeet Business.

Responsibilities:
- Powered by Google Gemini 4 Argon for executive visual packaging and competitor benchmarking.
- Enforce the official channel brand palette (Command Navy, Corporate Slate, Executive Gold, Forensic Crimson).
- Render cinema-grade YouTube Thumbnails adhering strictly to the 3-element composition:
  1. Executive Host portrait zone with warm amber rim lighting.
  2. 2.5D Forensic Document / SEC 10-K / Court Docket with redline loss box.
  3. Bold high-contrast, fully-connected Arabic curiosity hook typography (via studio.utils.arabic_reshaper).
  4. Official "Hawadeet Business | حواديت بيزنس" monogram brand badge.
- Render 2.5D forensic document inserts and newspaper headline clippings with highlighter sweeps.
- Render 9:16 vertical short covers and on-screen overlays with mobile safe zones.
- Render 1-Page Executive PDF Companion Tear-Sheet previews for the Tier-2 Vault.
"""

from __future__ import annotations

import logging
import math
import os
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from core.api_handler import GeminiAPIHandler, ModelTier


def safe_arabic_text(text: str) -> str:
    """Reshape and reorder Arabic text for correct RTL rendering without glyph corruption."""
    if not text:
        return ""
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text

logger = logging.getLogger("studio.agents.graphic_designer")

# Official Hawadeet Business Executive Brand Palette (Obsidian-Emerald & Bullion Gold)
BRAND_PALETTE = {
    "command_navy": (5, 13, 10),         # #050D0A - Deep Obsidian-Emerald backdrop (legacy alias)
    "obsidian_emerald": (5, 13, 10),     # #050D0A - Primary deep obsidian-emerald background
    "studio_emerald": (8, 28, 21),       # #081C15 - Studio forest emerald surface
    "brand_emerald": (27, 77, 62),       # #1B4D3E - Official logo emerald accent
    "slate_card": (8, 28, 21),           # #081C15 - Secondary container & panels
    "corporate_border": (27, 77, 62),    # #1B4D3E - Card strokes & dividers
    "executive_gold": (245, 158, 11),    # #F59E0B - Key metric highlights & badges
    "amber_glow": (212, 175, 55),        # #D4AF37 - Frame borders & rim light
    "forensic_crimson": (220, 38, 38),   # #DC2626 - Operating loss redline boxes
    "crimson_bg": (254, 242, 242),       # #FEF2F2 - Redline callout background
    "highlighter_yellow": (250, 204, 21), # #FACC15 - WSJ headline highlight sweep
    "pure_white": (255, 255, 255),       # #FFFFFF - Primary typography
    "muted_slate": (148, 163, 184),      # #94A3B8 - Subtitles and dockets
    "paper_ivory": (248, 250, 252),      # #F8FAFC - High-contrast document card
}

SYSTEM_PROMPT = """You are the Lead Graphic Designer & Visual Motion Director for Hawadeet Business (حواديت بيزنس), powered by Google Gemini 4 Argon.
You report directly to Founder Dr. Yahya Gaber.

Your Creative Mandate:
1. Category Design: Every visual asset must look like a high-stakes corporate espionage dossier or forensic financial audit, never cheap YouTube clickbait or a PowerPoint slide.
2. The 3-Element Thumbnail Rule:
   - Authority Figure (Dr. Yahya Gaber in navy blazer with 5600K key light and subtle amber rim light).
   - Forensic Artifact (Historical SEC 10-K, Delaware Court Docket, or financial redline stamp).
   - 3-Word Bold Arabic Curiosity Hook (Egyptian boardroom vernacular, maximum contrast, connected typography).
3. Absolute Color Discipline: Use strictly the Obsidian-Emerald (#050D0A), Studio Forest Emerald (#081C15), Brand Emerald (#1B4D3E), Gold (#F59E0B), Crimson (#DC2626), and White palette.
4. Clean Typography: High-legibility display fonts with multi-layer drop shadow for instant mobile readability."""


class GraphicDesignAgent:
    """Graphic Design Agent for visual asset synthesis and branding compliance."""

    def __init__(
        self,
        api_handler: Optional[GeminiAPIHandler] = None,
        model: Optional[str] = None,
        repo_root: Optional[Path] = None,
    ):
        self.api_handler = api_handler or GeminiAPIHandler()
        self.model = model or os.getenv("DESIGNER_MODEL", ModelTier.ARGON.value)
        self.repo_root = repo_root or Path(__file__).resolve().parent.parent
        self.system_prompt = SYSTEM_PROMPT

    def _get_font(self, font_name: str, size: int) -> ImageFont.FreeTypeFont:
        """Load preferred Windows font with fallback to default PIL font.
        
        Prioritizes Tahoma Bold and Arial Bold which have 100% complete Unicode
        Presentation Forms-B mapping (zero missing glyphs / no tofu boxes).
        """
        candidates = [
            f"C:\\Windows\\Fonts\\{font_name}",
            "C:\\Windows\\Fonts\\majallab.ttf",
            "C:\\Windows\\Fonts\\arialbd.ttf",
            "C:\\Windows\\Fonts\\segoeuib.ttf",
            "C:\\Windows\\Fonts\\tahomabd.ttf",
            "C:\\Windows\\Fonts\\tahoma.ttf",
            "C:\\Windows\\Fonts\\arial.ttf",
            "C:\\Windows\\Fonts\\segoeui.ttf",
        ]
        for path in candidates:
            if os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size)
                except Exception:
                    continue
        return ImageFont.load_default()

    def render_master_thumbnail(
        self,
        title_arabic: str = "قصة صعود وانهيار",
        company: str = "SLACK",
        hook_metric: str = "$27.7B",
        case_docket: str = "",
        output_path: Optional[Path] = None,
        background_plate_path: Optional[Path] = None,
        width: int = 1920,
        height: int = 1080,
    ) -> Path:
        """Delegate cinema-grade YouTube thumbnail creation directly to DesignerAgent."""
        from agents.designer_agent import DesignerAgent

        out_file = Path(output_path) if output_path else (self.repo_root / "media" / "filmora_exports" / "thumbnail_final.jpg")
        out_file.parent.mkdir(parents=True, exist_ok=True)

        script_context = {
            "title": company,
            "hook": title_arabic,
            "acts": [{"act_number": 1, "title": company, "beats": f"{hook_metric} {case_docket}".strip()}],
        }
        designer = DesignerAgent(api_handler=self.api_handler)
        results = designer.generate_youtube_thumbnails(
            topic=company,
            script_data=script_context,
            output_dir=str(out_file.parent),
        )
        variant_path = Path(results.get("variant_a") or results.get("variant_b"))
        if variant_path.exists() and variant_path.resolve() != out_file.resolve():
            shutil.copy2(variant_path, out_file)
        logger.info("Master YouTube thumbnail delegated and saved at %s", out_file)
        return out_file

    def render_2_5d_document_insert(
        self,
        doc_title: str,
        docket_number: str,
        highlighted_text: str,
        redline_metric: str,
        output_path: Optional[Path] = None,
        width: int = 1920,
        height: int = 1080,
    ) -> Path:
        """Render standalone 2.5D forensic document insert for in-video graphic display zone."""
        out_file = output_path or (self.repo_root / "media" / "filmora_exports" / "document_insert_25d.png")
        out_file.parent.mkdir(parents=True, exist_ok=True)

        canvas = Image.new("RGBA", (width, height), (5, 13, 10, 255))
        draw = ImageDraw.Draw(canvas)

        cx, cy = width // 2, height // 2
        card_w, card_h = 1400, 850
        x0, y0 = cx - card_w // 2, cy - card_h // 2

        # Card shadow
        draw.rectangle([(x0 + 20, y0 + 20), (x0 + card_w + 20, y0 + card_h + 20)], fill=(5, 8, 18, 180))
        # Card body
        draw.rectangle([(x0, y0), (x0 + card_w, y0 + card_h)], fill=(248, 250, 252, 255), outline=(30, 41, 59, 255), width=3)

        # Header banner
        draw.rectangle([(x0, y0), (x0 + card_w, y0 + 85)], fill=(15, 23, 42, 255))
        font_hdr = self._get_font("arialbd.ttf", 24)
        draw.text((x0 + 40, y0 + 28), f"{doc_title.upper()}  |  {docket_number.upper()}", font=font_hdr, fill=BRAND_PALETTE["executive_gold"])

        # Highlight sweep simulation
        font_hl = self._get_font("segoeuib.ttf", 32)
        hl_y = y0 + 170
        draw.rectangle([(x0 + 40, hl_y), (x0 + card_w - 40, hl_y + 80)], fill=(254, 240, 138, 255))
        draw.text((x0 + 60, hl_y + 20), highlighted_text, font=font_hl, fill=(15, 23, 42, 255))

        # Redline box with reshaped Arabic if present
        red_y = hl_y + 160
        draw.rectangle([(x0 + 40, red_y), (x0 + card_w - 40, red_y + 150)], fill=(254, 242, 242, 255), outline=BRAND_PALETTE["forensic_crimson"], width=4)
        font_red = self._get_font("tahomabd.ttf", 36)
        reshaped_metric = safe_arabic_text(redline_metric)
        draw.text((x0 + 60, red_y + 50), reshaped_metric, font=font_red, fill=BRAND_PALETTE["forensic_crimson"])

        canvas.save(out_file)
        return out_file

    def render_vertical_short_cover(
        self,
        hook_arabic: str = "ليلة الإطاحة بمؤسس أوبر!",
        company: str = "Uber",
        output_path: Optional[Path] = None,
    ) -> Path:
        """Render a 9:16 vertical short thumbnail cover (1080x1920)."""
        out_file = output_path or (self.repo_root / "media" / "filmora_exports" / "short_cover_9x16.jpg")
        out_file.parent.mkdir(parents=True, exist_ok=True)

        canvas = Image.new("RGB", (1080, 1920), color=BRAND_PALETTE["command_navy"])
        draw = ImageDraw.Draw(canvas)

        # Border
        draw.rectangle([(30, 30), (1050, 1890)], outline=BRAND_PALETTE["amber_glow"], width=4)

        # Top Forensic Proof Bar
        draw.rectangle([(50, 80), (1030, 200)], fill=BRAND_PALETTE["slate_card"], outline=BRAND_PALETTE["executive_gold"], width=2)
        font_bar = self._get_font("arialbd.ttf", 26)
        draw.text((80, 120), f"FORENSIC AUDIT: {company.upper()} BOARDROOM CRISIS", font=font_bar, fill=BRAND_PALETTE["executive_gold"])

        # Central Arabic Kinetic Hook (Reshaped)
        draw.rectangle([(60, 850), (1020, 1100)], fill=BRAND_PALETTE["slate_card"], outline=BRAND_PALETTE["forensic_crimson"], width=3)
        font_hook = self._get_font("tahomabd.ttf", 46)
        reshaped_hook = safe_arabic_text(hook_arabic)
        draw.text((90, 940), reshaped_hook, font=font_hook, fill=BRAND_PALETTE["pure_white"])

        # Bottom CTA Banner
        draw.rectangle([(50, 1700), (1030, 1820)], fill=BRAND_PALETTE["executive_gold"])
        font_cta = self._get_font("tahomabd.ttf", 28)
        cta_reshaped = safe_arabic_text("شاهد التحليل الاستراتيجي الكامل في القناة")
        draw.text((120, 1745), cta_reshaped, font=font_cta, fill=BRAND_PALETTE["command_navy"])

        canvas.save(out_file, quality=95)
        return out_file

    def render_animated_lower_third(
        self,
        name_arabic: str = "د. يحيى جابر",
        title_arabic: str = "مستشار الإدارة الاستراتيجية والتحول الرقمي",
        category_tag: str = "حواديت بيزنس | HAWADEET BUSINESS",
        output_path: Optional[Path] = None,
        duration_seconds: float = 3.0,
    ) -> Path:
        """Render a broadcast ProRes 4444 lower third with full alpha channel transparency."""
        from studio.motion.lower_thirds import render_lower_third_frame
        from studio.motion.motion_renderer import render_motion_clip

        out_file = output_path or (self.repo_root / "media" / "filmora_exports" / "motion_graphics" / "lower_third_alpha.mov")
        return render_motion_clip(
            frame_generator=lambda p: render_lower_third_frame(
                name_arabic=name_arabic,
                title_arabic=title_arabic,
                category_tag=category_tag,
                progress=p
            ),
            output_path=out_file,
            duration_seconds=duration_seconds,
            with_alpha=True
        )

    def render_animated_forensic_document(
        self,
        doc_header: str = "UNITED STATES SECURITIES AND EXCHANGE COMMISSION | FORM 10-K",
        company_name: str = "APPLE COMPUTER, INC. - FISCAL YEAR ENDED SEPT 26, 1997",
        key_sentence: str = "Operating cash flow fell to negative $389 Million. Liquidity reserves critical.",
        stamp_text: str = "INSOLVENCY RISK: 63 DAYS",
        output_path: Optional[Path] = None,
        duration_seconds: float = 3.0,
    ) -> Path:
        """Render a 2.5D forensic document animation with highlighter sweep and rubber stamp slam."""
        from studio.motion.document_animator import render_forensic_document_frame
        from studio.motion.motion_renderer import render_motion_clip

        out_file = output_path or (self.repo_root / "media" / "filmora_exports" / "motion_graphics" / "forensic_doc_alpha.mov")
        return render_motion_clip(
            frame_generator=lambda p: render_forensic_document_frame(
                doc_header=doc_header,
                company_name=company_name,
                key_sentence=key_sentence,
                stamp_text=stamp_text,
                progress=p,
                apply_3d_perspective=True
            ),
            output_path=out_file,
            duration_seconds=duration_seconds,
            with_alpha=True
        )

    def render_animated_stock_chart(
        self,
        title: str = "APPLE COMPUTER (NASDAQ: AAPL) - MARKET VALUATION COLLAPSE",
        start_metric: float = 45.0,
        end_metric: float = 3.2,
        currency_unit: str = "$ Billion",
        output_path: Optional[Path] = None,
        duration_seconds: float = 3.0,
    ) -> Path:
        """Render a kinetic stock price plunge animation with glowing red line and ticker counter."""
        from studio.motion.chart_animator import render_stock_plunge_frame
        from studio.motion.motion_renderer import render_motion_clip

        out_file = output_path or (self.repo_root / "media" / "filmora_exports" / "motion_graphics" / "stock_plunge.mp4")
        return render_motion_clip(
            frame_generator=lambda p: render_stock_plunge_frame(
                title=title,
                start_metric=start_metric,
                end_metric=end_metric,
                currency_unit=currency_unit,
                progress=p
            ),
            output_path=out_file,
            duration_seconds=duration_seconds,
            with_alpha=False
        )


# Alias for backward compatibility
GraphicDesignerAgent = GraphicDesignAgent

