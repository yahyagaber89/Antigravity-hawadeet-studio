"""Agent 4: ArabicTypographerAgent — Z3 Arabic Lockup & Crest Overlay Renderer.

Renders ONLY the razor-sharp 'حواديت BUSINESS' top-left crest and massive bottom-left
Arabic curiosity hook strictly inside y=580..1010 (keeping y=0..570 unobstructed)
via Playwright HTML5/CSS across 3 authentic competitor lockups:
1) 'cinematic_glow'    (El-Ghandour / Al-Daheeh)
2) 'crimson_trapezoid' (El-Sharq)
3) 'archival_newspaper' (Fath El-Hadara)
"""

from __future__ import annotations

import base64
import html
import io
import logging
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image, ImageDraw

from tools.design_studio import (
    _composite_seamfree_word_line,
    _encode_file_data_uri,
    _ensure_broadcast_arabic_fonts,
    _format_hook_rows_html,
    _render_seamfree_arabic_row_pair,
    _render_thumbnail_with_playwright,
    _split_arabic_rows,
    apply_finishing_touches,
    get_system_font,
    safe_arabic_text,
)

logger = logging.getLogger("studio.creative_agency.arabic_typographer")


class ArabicTypographerAgent:
    """Renders competitor-authentic Z3 Arabic typography & crest onto composited 1920x1080 plates."""

    @staticmethod
    def _resolve_style(concept: Dict[str, Any]) -> str:
        raw = str(
            concept.get("layout_variant")
            or concept.get("typography_style")
            or ""
        ).strip().lower()
        if raw in ("cinematic_glow", "crimson_trapezoid", "archival_newspaper"):
            return raw
        trt = str(concept.get("typography_treatment") or "").strip().lower()
        geom = str(concept.get("layout_geometry") or concept.get("archetype") or "").strip().lower()
        if "b" in trt or "arena" in geom or "comparison" in geom or "crimson" in geom:
            return "crimson_trapezoid"
        if "c" in trt or "crisis" in geom or "turnaround" in geom or "newspaper" in geom or "archival" in geom:
            return "archival_newspaper"
        return "cinematic_glow"

    @staticmethod
    def compute_optical_block_justification(
        hook_ar: str,
        highlight_word: str,
        target_block_width_px: int = 850,
        line1_bounds: Tuple[int, int] = (148, 175),
        line2_bounds: Tuple[int, int] = (175, 210),
        ink_only: bool = False,
        min_px: Optional[int] = None,
        max_px: Optional[int] = None,
        explicit_rows: Optional[List[List[str]]] = None,
    ) -> Tuple[str, List[int]]:
        """
        Independently calibrate Line 1 & Line 2 Cairo-Black font sizes
        so multi-line Arabic copy locks cleanly inside `target_block_width_px`
        with strictly zero horizontal/vertical glyph stretching (`transform: none`).
        """
        if explicit_rows and all(r for r in explicit_rows):
            rows = [list(r) for r in explicit_rows[:2]]
        else:
            rows, _ = _split_arabic_rows(hook_ar, max_line_px=target_block_width_px)
        if not rows:
            rows = [[hook_ar or "الحقيقة"]]

        probe = ImageDraw.Draw(Image.new("RGBA", (10, 10), (0, 0, 0, 0)))
        row_html_blocks: List[str] = []
        chosen_sizes: List[int] = []
        hl_clean = " ".join((highlight_word or "").split())

        num_rows = min(2, len(rows))
        for idx, rw_list in enumerate(rows[:2]):
            if min_px is not None and max_px is not None:
                lo_px, hi_px = int(min_px), int(max_px)
            elif num_rows > 1 and idx == 0:
                lo_px, hi_px = int(line1_bounds[0]), int(line1_bounds[1])
            else:
                lo_px, hi_px = int(line2_bounds[0]), int(line2_bounds[1])

            row_txt = safe_arabic_text(" ".join(rw_list))
            best_px = lo_px
            fitted = False
            for cand in range(hi_px, lo_px - 1, -2):
                bb = probe.textbbox((0, 0), row_txt, font=get_system_font("Cairo-Black.ttf", cand), stroke_width=0)
                w_cand = max(1, bb[2] - bb[0])
                best_px = cand
                if w_cand <= target_block_width_px:
                    fitted = True
                    break
            if not fitted and min_px is None and max_px is None:
                for cand in range(lo_px - 2, 47, -2):
                    bb = probe.textbbox((0, 0), row_txt, font=get_system_font("Cairo-Black.ttf", cand), stroke_width=0)
                    w_cand = max(1, bb[2] - bb[0])
                    best_px = cand
                    if w_cand <= target_block_width_px:
                        break

            inner_html = _render_seamfree_arabic_row_pair(
                rw_list,
                hl_clean=hl_clean,
                transform_css="",
                ink_only=ink_only,
                font_px_override=best_px,
            )
            row_html_blocks.append(f'<div class="opt-block-row" style="font-size:{best_px}px;">{inner_html}</div>')
            chosen_sizes.append(best_px)

        return "".join(row_html_blocks), chosen_sizes

    @staticmethod
    def _build_overlay_html(
        composited_uri: str,
        logo_uri: str,
        font_black_uri: str,
        font_bold_uri: str,
        style_mode: str,
        concept: Dict[str, Any],
        adjustments: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Build 1920x1080 Playwright HTML5/CSS overlay locked strictly inside bottom-left safe zone (x:72..962, bottom:64px)."""
        adj = dict(adjustments or {})
        hook_source = str(
            concept.get("hook_ar")
            or concept.get("arabic_hook")
            or concept.get("arabic_hook_2_to_3_words")
            or concept.get("hook_arabic")
            or "خدعة السوق"
        ).strip()
        hook_source = re.sub(r"(?:^|\s)الـ\s+(?=[0-9])", " ", hook_source).strip()
        words = " ".join(hook_source.split()).split()[:8]
        hook_ar = " ".join(words)
        line_1_words = [w for w in str(concept.get("line_1") or "").split()[:5] if w]
        line_2_words = [w for w in str(concept.get("line_2") or "").split()[:5] if w]
        explicit_rows: Optional[List[List[str]]] = (
            [line_1_words, line_2_words] if (line_1_words and line_2_words) else None
        )
        highlight_word = str(
            concept.get("focal_word")
            or concept.get("highlight_word")
            or (words[-1] if words else "")
        ).strip()
        tracking_sub = str(
            concept.get("tracking_subtitle")
            or concept.get("subtitle_or_label")
            or ""
        ).strip()
        badge_txt = str(
            concept.get("verdict_stamp")
            or concept.get("badge_text")
            or "CLASSIFIED"
        ).strip()

        bottom_px = max(56, min(88, int(adj.get("bottom_offset_px", 62))))
        hook_hint = adj.get("hook_font_px")

        if style_mode == "cinematic_glow":
            l2_cap = max(175, min(210, int(hook_hint))) if hook_hint else 206
            longest_row_chars = max(
                [len(" ".join(r)) for r in explicit_rows],
                default=len(hook_ar),
            )
            glow_target_w = 770 if longest_row_chars >= 20 else 860
            hook_rows_html, _ = ArabicTypographerAgent.compute_optical_block_justification(
                hook_ar=hook_ar,
                highlight_word=highlight_word,
                target_block_width_px=glow_target_w,
                line1_bounds=(148, 175),
                line2_bounds=(175, l2_cap),
                ink_only=False,
                explicit_rows=explicit_rows,
            )
            sub_html = ""
            if tracking_sub:
                is_ar_sub = any("\u0600" <= c <= "\u06FF" for c in tracking_sub)
                sub_cls = "tracking-subtitle rtl-sub" if is_ar_sub else "tracking-subtitle"
                if not is_ar_sub and len(tracking_sub) > 38:
                    fit_style = ' style="font-size:20px;letter-spacing:4.5px;"'
                elif not is_ar_sub and len(tracking_sub) > 35:
                    fit_style = ' style="font-size:21px;letter-spacing:5px;"'
                else:
                    fit_style = ""
                sub_html = f'<div class="{sub_cls}"{fit_style}>{html.escape(tracking_sub.upper() if not is_ar_sub else tracking_sub)}</div>'
            z3_html = f"""
            <div class="z3-layer style-glow" style="bottom:{bottom_px}px;">
              <div class="ar-stack aura-gold">{hook_rows_html}</div>
              {sub_html}
            </div>
            """
        elif style_mode == "crimson_trapezoid":
            # Line 1 in borderless skewed crimson parallelogram + massive #FACC15 gold Line 2
            rows_b = explicit_rows if explicit_rows else _split_arabic_rows(hook_ar, max_line_px=860)[0]
            ribbon_row = rows_b[0] if rows_b else [words[0] if words else "القرار"]
            explosion_row = rows_b[1] if len(rows_b) > 1 else [highlight_word or (words[-1] if words else "القاتل")]
            probe = ImageDraw.Draw(Image.new("RGBA", (10, 10), (0, 0, 0, 0)))

            ribbon_txt = safe_arabic_text(" ".join(ribbon_row))
            ribbon_px = 136
            for cand in range(174, 80, -2):
                w_cand = probe.textbbox((0, 0), ribbon_txt, font=get_system_font("Cairo-Black.ttf", cand))[2]
                ribbon_px = cand
                if w_cand <= 665:
                    break

            exp_txt = safe_arabic_text(" ".join(explosion_row))
            exp_px = 172
            for cand in range(202, 90, -2):
                w_cand = probe.textbbox((0, 0), exp_txt, font=get_system_font("Cairo-Black.ttf", cand))[2]
                exp_px = cand
                if w_cand <= 835:
                    break

            ribbon_inner = _render_seamfree_arabic_row_pair(
                ribbon_row,
                hl_clean="",
                transform_css="",
                ink_only=False,
                font_px_override=ribbon_px,
                no_black_stroke=True,
            )
            explosion_inner = _render_seamfree_arabic_row_pair(
                explosion_row,
                hl_clean=highlight_word,
                transform_css="",
                ink_only=False,
                font_px_override=exp_px,
            )
            z3_html = f"""
            <div class="z3-layer style-trapezoid" style="bottom:{bottom_px}px;">
              <div class="skewed-ribbon"><div class="unskew-text" style="font-size:{ribbon_px}px;">{ribbon_inner}</div></div>
              <div class="explosion-line" style="font-size:{exp_px}px;">{explosion_inner}</div>
            </div>
            """
        else:
            # Tilted torn aged newsprint slab (#E6D7BC -> #D4BF9A) with distressed ink + crimson verdict stamp
            archival_rows = explicit_rows if explicit_rows else _split_arabic_rows(hook_ar, max_line_px=758)[0]
            archival_hl = (
                " ".join(archival_rows[1])
                if len(archival_rows) >= 2 and (len(highlight_word.split()) >= 2 or not highlight_word)
                else highlight_word
            )
            hook_rows_html, _ = ArabicTypographerAgent.compute_optical_block_justification(
                hook_ar=hook_ar,
                highlight_word=archival_hl,
                target_block_width_px=710,
                line1_bounds=(128, 162),
                line2_bounds=(110, 165),
                ink_only=True,
                explicit_rows=archival_rows,
            )
            stamp_dir = "rtl" if any("\u0600" <= c <= "\u06FF" for c in badge_txt) else "ltr"
            z3_html = f"""
            <div class="z3-layer style-archival" style="bottom:{bottom_px}px;">
              <div class="archival-slab-wrap">
                <div class="archival-slab">
                  <div class="classified-stamp" style="direction:{stamp_dir};">{html.escape(badge_txt.upper() if stamp_dir == "ltr" else badge_txt)}</div>
                  <div class="slab-texture"></div>
                  <div class="slab-paper-noise"></div>
                  <div class="ar-stack slab-stack">{hook_rows_html}</div>
                </div>
              </div>
            </div>
            """

        logo_html = (
            f'<div class="brand-logo-wrap"><img class="brand-logo" src="{logo_uri}" alt="Hawadeet Business" /></div>'
            if logo_uri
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
    overflow: hidden;
  }}
  .composited-bg {{
    position: absolute;
    inset: 0;
    width: 1920px;
    height: 1080px;
    object-fit: cover;
    z-index: 1;
  }}
  .brand-logo-wrap {{
    position: absolute;
    left: 52px;
    top: 40px;
    padding: 10px 16px;
    background: radial-gradient(ellipse at center, rgba(5, 12, 9, 0.84) 0%, rgba(5, 12, 9, 0.45) 55%, transparent 78%);
    z-index: 7;
    display: inline-block;
    pointer-events: none;
  }}
  .brand-logo {{
    width: 235px;
    height: auto;
    display: block;
    filter: drop-shadow(0 4px 14px rgba(0, 0, 0, 0.85)) drop-shadow(0 0 10px rgba(212, 175, 55, 0.25));
  }}
  .z3-layer {{
    position: absolute;
    left: 72px;
    bottom: 62px;
    width: 870px;
    max-width: 870px;
    max-height: 490px;
    z-index: 6;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    direction: rtl;
    text-align: right;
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
    filter:
      drop-shadow(0 5px 0 #050A08)
      drop-shadow(0 14px 28px rgba(0, 0, 0, 0.92))
      drop-shadow(0 0 32px rgba(250, 204, 21, 0.36));
  }}
  .opt-block-row {{
    display: inline-block;
    line-height: 1.05;
    transform: none;
  }}
  .ar-row-wrap {{
    position: relative;
    display: inline-block;
    transform: none;
  }}
  .ar-row {{
    font-family: 'Cairo', sans-serif;
    font-weight: 900;
    font-size: inherit;
    line-height: 1.05;
    letter-spacing: 0px;
    transform: none;
    white-space: nowrap;
  }}
  .ar-row-stroke {{
    position: relative;
    z-index: 1;
    color: #050A08;
    filter: drop-shadow(0 14px 28px rgba(0, 0, 0, 0.92));
  }}
  .ar-word-bg {{
    color: #050A08;
    -webkit-text-stroke: 24px #050A08;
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
    -webkit-text-stroke: 2px #FFFFFF;
    paint-order: stroke fill;
  }}
  .ar-word.hl {{
    color: #FACC15;
    background: linear-gradient(180deg, #FEF08A 0%, #FACC15 52%, #EAB308 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    -webkit-text-stroke: 2px #FACC15;
    paint-order: stroke fill;
    padding: 0.14em 0.04em;
    margin: -0.14em -0.04em;
  }}
  .ar-row-ink {{
    color: #141210;
    text-shadow: 0 1px 0 rgba(255, 255, 255, 0.22);
  }}
  .ar-word.ink {{
    color: #141210;
    -webkit-text-stroke: 2px #141210;
    -webkit-text-fill-color: #141210;
    paint-order: stroke fill;
  }}
  .ar-word.ink.hl {{
    color: #B91C1C;
    background: none;
    -webkit-background-clip: initial;
    -webkit-text-fill-color: #B91C1C;
    -webkit-text-stroke: 2px #B91C1C;
    paint-order: stroke fill;
    padding: 0;
    margin: 0;
  }}
  .tracking-subtitle {{
    position: relative;
    z-index: 10;
    margin-top: 16px;
    align-self: flex-start;
    direction: ltr;
    text-align: right;
    font-size: 25px;
    font-weight: 900;
    letter-spacing: 8px;
    text-transform: uppercase;
    color: #D4AF37;
    text-shadow: 0 3px 0 #050A08, 0 8px 20px rgba(0, 0, 0, 0.96);
    white-space: nowrap;
  }}
  .tracking-subtitle.rtl-sub {{
    direction: rtl;
    letter-spacing: 0px;
    text-transform: none;
    font-size: 34px;
  }}
  /* STYLE 2: BORDERLESS SKEWED CRIMSON PARALLELOGRAM */
  .z3-layer.style-trapezoid {{
    gap: 0;
  }}
  .skewed-ribbon {{
    position: relative;
    align-self: flex-start;
    width: fit-content;
    max-width: 870px;
    padding: 6px 40px 10px 40px;
    border-radius: 4px;
    background: linear-gradient(135deg, #DC2626 0%, #991B1B 100%);
    box-shadow: 0 14px 30px rgba(0, 0, 0, 0.75);
    transform: skewX(-11deg);
    z-index: 2;
  }}
  .unskew-text {{
    position: relative;
    z-index: 2;
    display: inline-block;
    transform: skewX(11deg);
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
    margin-top: -10px;
    position: relative;
    z-index: 3;
    filter:
      drop-shadow(0 5px 0 #050A08)
      drop-shadow(0 14px 28px rgba(0, 0, 0, 0.92))
      drop-shadow(0 0 28px rgba(250, 204, 21, 0.36));
  }}
  .explosion-line .ar-word {{
    color: #FACC15;
    background: linear-gradient(180deg, #FEF08A 0%, #FACC15 52%, #EAB308 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    -webkit-text-stroke: 2px #FACC15;
    paint-order: stroke fill;
    padding: 0.14em 0.04em;
    margin: -0.14em -0.04em;
  }}
  /* STYLE 3: TORN ARCHIVAL PARCHMENT SLAB */
  .z3-layer.style-archival {{
    left: 72px;
    width: 870px;
    max-width: 870px;
  }}
  .archival-slab-wrap {{
    position: relative;
    width: 100%;
    transform: rotate(-2.5deg);
    filter: drop-shadow(0 24px 48px rgba(0, 0, 0, 0.90)) drop-shadow(0 6px 14px rgba(0, 0, 0, 0.78));
  }}
  .archival-slab {{
    position: relative;
    box-sizing: border-box;
    width: 868px;
    padding: 42px 46px 32px 46px;
    background: linear-gradient(155deg, #E6D7BC 0%, #D4BF9A 100%);
    box-shadow: inset 0 0 58px rgba(52, 34, 14, 0.68), 0 24px 48px rgba(0, 0, 0, 0.90);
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
    background: #F2E8D5;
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
    top: 12px;
    left: 32px;
    transform: rotate(-3.5deg);
    padding: 4px 16px;
    border-radius: 4px;
    background: rgba(185, 28, 28, 0.94);
    border: 2px solid #991B1B;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.35);
    color: #F2E8D5;
    font-size: 26px;
    font-weight: 900;
    line-height: 1.05;
    letter-spacing: 2px;
    direction: ltr;
    z-index: 4;
    white-space: nowrap;
  }}
  .slab-stack {{
    position: relative;
    z-index: 3;
    margin-top: 28px;
    mix-blend-mode: multiply;
    opacity: 0.97;
  }}
</style>
</head>
<body>
  <svg width="0" height="0" style="position:absolute;left:-9999px;visibility:hidden;" aria-hidden="true">
    <defs>
      <filter id="paper-roughness" x="0%" y="0%" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves="5" seed="7" result="noise" />
        <feColorMatrix type="saturate" values="0" in="noise" result="mono" />
        <feComponentTransfer in="mono" result="contrast">
          <feFuncR type="linear" slope="1.7" intercept="-0.3" />
          <feFuncG type="linear" slope="1.7" intercept="-0.3" />
          <feFuncB type="linear" slope="1.7" intercept="-0.3" />
        </feComponentTransfer>
      </filter>
    </defs>
  </svg>
  <div class="canvas">
    <img class="composited-bg" src="{composited_uri}" alt="Cinematic Scene" />
    {logo_html}
    {z3_html}
  </div>
</body>
</html>"""

    @staticmethod
    def _pillow_fallback_overlay(
        composited_image_path: Path,
        concept: Dict[str, Any],
        logo_path: Path,
        output_path: Path,
        style_mode: str,
    ) -> str:
        """Offline/pytest fallback rendering Z3 Arabic lockup & crest inside exact safe zone (x:72..962, y>=540)."""
        bw, bh = 1920, 1080
        with Image.open(composited_image_path) as im:
            base = im.convert("RGBA")
        typo_layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        d = ImageDraw.Draw(typo_layer)

        hook_source = str(
            concept.get("hook_ar")
            or concept.get("arabic_hook")
            or concept.get("arabic_hook_2_to_3_words")
            or concept.get("hook_arabic")
            or "خدعة السوق"
        ).strip()
        hook_source = re.sub(r"(?:^|\s)الـ\s+(?=[0-9])", " ", hook_source).strip()
        words = " ".join(hook_source.split()).split()[:6]
        hook_ar = " ".join(words)
        highlight_word = str(
            concept.get("focal_word")
            or concept.get("highlight_word")
            or (words[-1] if words else "")
        ).strip()

        l1_w = [w for w in str(concept.get("line_1") or "").split()[:5] if w]
        l2_w = [w for w in str(concept.get("line_2") or "").split()[:5] if w]
        if l1_w and l2_w:
            row_specs = [l1_w, l2_w]
        else:
            row_specs, _ = _split_arabic_rows(hook_ar, max_line_px=850)
        if not row_specs:
            row_specs = [[hook_ar or "الحقيقة"]]
        right_anchor = 960
        max_row_w = 860

        def _fit_row_font(r_words: List[str], bounds: Tuple[int, int]):
            txt = safe_arabic_text(" ".join(r_words))
            for cand in range(bounds[1], bounds[0] - 1, -4):
                f = get_system_font("Cairo-Black.ttf", cand)
                w_row = probe_d.textbbox((0, 0), txt, font=f, stroke_width=0)[2]
                if w_row <= max_row_w:
                    return f
            f_min = get_system_font("Cairo-Black.ttf", max(92, bounds[0] - 32))
            for cand in range(bounds[0] - 4, 88, -4):
                f_min = get_system_font("Cairo-Black.ttf", cand)
                w_row = probe_d.textbbox((0, 0), txt, font=f_min, stroke_width=0)[2]
                if w_row <= max_row_w:
                    return f_min
            return f_min

        probe_d = d
        row_fonts = [
            _fit_row_font(
                rw_list,
                (148, 175) if (len(row_specs) > 1 and idx == 0) else (175, 206),
            )
            for idx, rw_list in enumerate(row_specs[:2])
        ]

        if style_mode == "archival_newspaper":
            d.polygon(
                [(74, 578), (946, 560), (958, 1002), (62, 1020)],
                fill=(242, 232, 213, 250),
                outline=(153, 27, 27, 255),
            )
            stamp_txt = str(concept.get("verdict_stamp") or "CLASSIFIED").upper()[:30]
            f_stamp = get_system_font("Cairo-Black.ttf", 28)
            d.rounded_rectangle([94, 594, 330, 646], radius=6, fill=(153, 27, 27, 242))
            d.text((112, 603), stamp_txt, font=f_stamp, fill=(242, 232, 213, 255))
            text_def = (22, 20, 18, 255)
            hl_col = (153, 27, 27, 255)
            y_cur = 648
        elif style_mode == "crimson_trapezoid":
            d.polygon([(92, 595), (944, 595), (918, 765), (66, 765)], fill=(217, 56, 30, 248))
            text_def = (255, 255, 255, 255)
            hl_col = (250, 204, 21, 255)
            y_cur = 602
        else:
            text_def = (255, 255, 255, 255)
            hl_col = (250, 204, 21, 255)
            y_cur = 595

        punct_strip = "!؟?.,،:؛\"'«»()[]"
        hl_norm = highlight_word.strip(punct_strip).strip()

        for row_idx, r_words in enumerate(row_specs[:2]):
            f_row = row_fonts[row_idx]
            cursor_r = right_anchor
            row_h = 0
            for rw in r_words:
                sw = safe_arabic_text(rw)
                bb = d.textbbox((0, 0), sw, font=f_row, stroke_width=0)
                ww = max(1, bb[2] - bb[0])
                wh = max(1, bb[3] - bb[1])
                rw_norm = rw.strip(punct_strip).strip()
                is_hl = bool(
                    (style_mode == "crimson_trapezoid" and row_idx == 1)
                    or (
                        hl_norm
                        and (rw_norm == hl_norm or (len(hl_norm) >= 3 and hl_norm in rw_norm))
                    )
                )
                fill_col = (255, 255, 255, 255) if (style_mode == "crimson_trapezoid" and row_idx == 0) else (hl_col if is_hl else text_def)
                draw_x = max(72, cursor_r - ww)
                if style_mode == "archival_newspaper":
                    d.text((draw_x, y_cur), sw, font=f_row, fill=fill_col)
                else:
                    _composite_seamfree_word_line(
                        target_layer=typo_layer,
                        reshaped_text=sw,
                        draw_pos_x=draw_x,
                        draw_pos_y=y_cur,
                        font=f_row,
                        fill_rgba=fill_col,
                        stroke_kernel_size=12,
                    )
                cursor_r = draw_x - 28
                row_h = max(row_h, wh)
            y_cur += max(150, row_h + 18)

        track_sub = str(concept.get("tracking_subtitle") or "").strip()
        if style_mode == "cinematic_glow" and track_sub:
            f_sub = get_system_font("Cairo-Black.ttf", 26)
            sub_disp = track_sub.upper()
            sb = d.textbbox((0, 0), sub_disp, font=f_sub)
            sw_px = max(1, sb[2] - sb[0])
            sx = max(72, right_anchor - sw_px)
            d.text((sx, min(1012, y_cur + 8)), sub_disp, font=f_sub, fill=(212, 175, 55, 255), stroke_width=4, stroke_fill=(5, 10, 8, 255))

        if logo_path and Path(logo_path).exists():
            try:
                with Image.open(logo_path) as lim:
                    lr = lim.convert("RGBA")
                lw = 235
                lh = max(1, int(lr.height * (lw / max(1, lr.width))))
                lr = lr.resize((lw, lh), Image.Resampling.LANCZOS)
                typo_layer.paste(lr, (52, 40), lr)
            except Exception:
                pass

        return apply_finishing_touches(
            base_layer=base,
            typography_layer=typo_layer,
            noise_intensity=0.008,
            apply_s_curve=False,
            apply_teal_gold=False,
            output_path=str(output_path),
        )

    def render_typography_overlay(
        self,
        composited_image_path: Path,
        concept: Dict[str, Any],
        logo_path: Path,
        output_path: Path,
        typo_adjustments: Optional[Dict[str, Any]] = None,
        prefer_playwright: bool = True,
        version: Optional[str] = None,
    ) -> str:
        """Render final 1920x1080 thumbnail combining optical composite with Z3 Arabic lockup & brand crest."""
        effective_version = str(
            version or (concept.get("typography_version") if isinstance(concept, dict) else "") or "v1"
        ).strip().lower()
        if effective_version == "v2":
            from studio.creative_agency.arabic_typographer_v2 import render_v2_typography_overlay

            return render_v2_typography_overlay(
                composited_image_path=Path(composited_image_path),
                concept=concept,
                logo_path=Path(logo_path) if logo_path else Path("assets/brand/variations/logo_master_dark.png"),
                output_path=Path(output_path),
                typo_adjustments=typo_adjustments,
                prefer_playwright=prefer_playwright,
            )

        style_mode = self._resolve_style(concept)
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        comp_p = Path(composited_image_path)

        if prefer_playwright and not os.environ.get("PYTEST_CURRENT_TEST"):
            font_dir = _ensure_broadcast_arabic_fonts()
            font_black_uri = _encode_file_data_uri(font_dir / "Cairo-Black.ttf", "font/ttf")
            font_bold_uri = _encode_file_data_uri(font_dir / "Cairo-Bold.ttf", "font/ttf")
            buf = io.BytesIO()
            with Image.open(comp_p) as cim:
                cim.convert("RGB").save(buf, format="JPEG", quality=95)
            comp_uri = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
            lp = Path(logo_path) if logo_path else Path("assets/brand/variations/logo_master_dark.png")
            logo_uri = _encode_file_data_uri(lp, "image/png") if lp.exists() else ""

            html_doc = self._build_overlay_html(
                composited_uri=comp_uri,
                logo_uri=logo_uri,
                font_black_uri=font_black_uri,
                font_bold_uri=font_bold_uri,
                style_mode=style_mode,
                concept=concept,
                adjustments=typo_adjustments,
            )
            tmp_png = out_p.with_suffix(".typo_tmp.png")
            try:
                if _render_thumbnail_with_playwright(html_doc, tmp_png):
                    with Image.open(tmp_png) as pw_im:
                        rgba = pw_im.convert("RGBA")
                    return apply_finishing_touches(
                        base_layer=rgba,
                        typography_layer=None,
                        noise_intensity=0.008,
                        apply_s_curve=False,
                        apply_teal_gold=False,
                        output_path=str(out_p),
                    )
            finally:
                if tmp_png.exists():
                    try:
                        tmp_png.unlink()
                    except OSError:
                        pass

        return self._pillow_fallback_overlay(
            composited_image_path=comp_p,
            concept=concept,
            logo_path=Path(logo_path) if logo_path else Path("assets/brand/variations/logo_master_dark.png"),
            output_path=out_p,
            style_mode=style_mode,
        )
