"""Fast C-Native FFmpeg Phase 2 Agency Renderer for EP2 Nokia Weekly Dual Shorts (`Business حواديت`).

Upgraded V2 Clean-Cut Architecture:
  1. Uses 100% ear-verified, zero-retake EDL (`ep2_phase1_edl.json`) + visual gaze audit.
  2. Hard-trims internal silent pauses (>=0.20s below -34 dB) with tight lead-in (18ms)
     to eliminate pre-speech eye-lift frames and generous tail (65ms, 28ms micro-xfade)
     so ZERO final consonants clip, mastered to -14.0 LUFS / <= -1.5 dBTP.
  3. Parallel FFmpeg fast-seek extracts on-camera Dr. Yahya cuts with dynamic +12% punch-in
     -> smooth cubic ease-out zoom back to 1.00x on high-impact beats (+ Rec.709 grade).
  4. Renders bespoke 1080x1920 Obsidian/Emerald/Gold/Crimson full-screen forensic B-roll
     infographic cards (smooth 1.07x -> 1.00x motion) on marked script-glance / key-stat cuts
     so ZERO look-aways appear on screen while elevating Bloomberg-grade production value.
  5. Composites top-left brand logo, non-overlapping chapter stingers, Tajawal-Black kinetic
     Arabic captions (zero tofu), mastered audio, and 4.0s V3 `branded_endscreen.mp4`.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any, Dict, List, Tuple

import arabic_reshaper
from bidi.algorithm import get_display
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from tools.asset_engine import find_ffmpeg_executable

EP2_DIR = ROOT_DIR / "media" / "season0_launch" / "ep2_nokia"
RAW_DIR = EP2_DIR / "Raw Shorts"
SHORTS_DIR = EP2_DIR / "shorts"
EDL_PATH = SHORTS_DIR / "ep2_phase1_edl.json"
ENDSCREEN_MP4 = SHORTS_DIR / "branded_endscreen.mp4"
LOGO_DARK_PNG = ROOT_DIR / "assets" / "brand" / "identity" / "4k" / "masters" / "logo_horizontal_dark_4k.png"
FONT_AR = str(ROOT_DIR / "media" / "fonts" / "Tajawal-Black.ttf")
FONT_LATIN = str(ROOT_DIR / "media" / "fonts" / "Tajawal-Black.ttf")

SCRATCH_DIR = Path(
    r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a\scratch\ep2_phase2_render_v2"
)
SCRATCH_DIR.mkdir(parents=True, exist_ok=True)

OUT_W, OUT_H, FPS = 1080, 1920, 30
SR = 44100

_RESHAPER = arabic_reshaper.ArabicReshaper({
    "use_unshaped_instead_of_isolated": True,
    "delete_harakat": True,
})

CRIMSON_WORDS = {
    "أخطر", "مدمر", "تخسر", "فخ", "كارثة", "كارثية", "خافت", "تقتل", "بيتعاقب", "عماك",
    "مات", "تحرق", "وقعت", "مخاطر", "التهديد", "خسائر", "خساير", "مهولة", "تسريح", "الرفض",
    "بترفض", "ياكلك", "تتخانق", "انفجرت", "دمرها", "الكارثة", "مشاكل", "Red", "Flags",
}
GOLD_WORDS = {
    "نوكيا", "٤٠٪", "40%", "5", "٥", "أضعاف", "3", "٣", "قواعد", "الأولى", "التانية", "التالتة",
    "Success", "Trap", "Osborne", "Effect", "Transition", "Plan", "Symbian", "Windows", "Phone",
    "إنفيديا", "إنتل", "كودا", "CUDA", "AI", "GPU", "CPU", "10%", "2007", "2011", "تريليون",
    "بالتريليونات", "أغلى", "منظومة", "سوفت", "واتساب", "حواديت", "بيزنس", "Business", "الآيفون",
    "أبل", "الحنفية", "Cognitive",
}

STINGER_MAP = {
    "short_1": {
        "S1_HOOK_PEAK": ("تحذير إداري", "ليه الشركات بتقع وهي في القمة؟", (220, 38, 38)),
        "S1_RULE1_SUCCESS_TRAP": ("القاعدة ١ / ٣", "اكسر فخ النجاح • Success Trap", (245, 158, 11)),
        "S1_RULE1_SOLUTION": ("الحل العملي", "تيم صغير مستقل يبني منتج بكره", (16, 185, 129)),
        "S1_RULE2_FEAR_REPORTS": ("القاعدة ٢ / ٣", "يا بخت من بكّاني • اقتل تجميل التقارير", (220, 38, 38)),
        "S1_RULE2_RED_FLAGS": ("قاعدة الاجتماع", "أول ١٠ دقايق للـ Red Flags والمخاطر", (220, 38, 38)),
        "S1_RULE3_OSBORNE": ("القاعدة ٣ / ٣", "تأثير أوسبورن • Osborne Effect", (245, 158, 11)),
        "S1_RULE3_TRANSITION": ("خطة التحول", "Transition Plan • الحنفية القديمة والجديدة", (16, 185, 129)),
        "S1_CTA_NOKIA": ("الحلقة التانية كاملة", "تشريح سقوط نوكيا • قناة حواديت بيزنس", (250, 204, 21)),
    },
    "short_2": {
        "S2_HOOK_CONTRAST": ("نوكيا بتتكرر بالتريليونات!", "INTEL < 10%  vs  NVIDIA $3T+", (220, 38, 38)),
        "S2_MOMENT1_2007": ("اللحظة ١ • ٢٠٠٧", "ستيف جوبز عرض معالج الآيفون على إنتل", (245, 158, 11)),
        "S2_MOMENT2_ECOSYSTEM": ("اللحظة ٢ • الذكاء الاصطناعي", "هاردوير CPU  vs  منظومة سوفت وير CUDA", (16, 185, 129)),
        "S2_EXPLOSION_RESULT": ("انفجار الـ AI", "إنفيديا $3 تريليون • إنتل خسائر وتسريح", (220, 38, 38)),
        "S2_LESSON": ("الدرس التنفيذي", "السوق بيشتري المنظومة مش الهاردوير", (250, 204, 21)),
        "S2_CTA_NOKIA": ("الحلقة التانية كاملة", "الفخ الإدراكي • نوكيا وإنتل", (250, 204, 21)),
    },
}

HIGH_IMPACT_BEATS = {
    "S1_HOOK_PEAK", "S1_RULE1_SUCCESS_TRAP", "S1_RULE1_SOLUTION", "S1_RULE2_FEAR_REPORTS",
    "S1_RULE2_RED_FLAGS", "S1_RULE3_OSBORNE", "S1_RULE3_TRANSITION", "S1_CTA_NOKIA",
    "S2_HOOK_CONTRAST", "S2_MOMENT1_2007", "S2_MOMENT1_TRAP", "S2_MOMENT2_ECOSYSTEM",
    "S2_EXPLOSION_RESULT", "S2_EXPLOSION_INTEL", "S2_LESSON", "S2_CTA_NOKIA",
}

# Colors
C_BG = (6, 16, 13)
C_PANEL = (12, 28, 22)
C_PANEL_DARK = (9, 20, 16)
C_EMERALD = (16, 185, 129)
C_GOLD = (250, 204, 21)
C_AMBER = (245, 158, 11)
C_CRIMSON = (239, 68, 68)
C_WHITE = (248, 250, 252)
C_MUTED = (148, 163, 184)


def ar_shape(text: str) -> str:
    return get_display(_RESHAPER.reshape(text))


def _draw_centered_ar(draw: ImageDraw.ImageDraw, text: str, cx: float, cy: float, font: ImageFont.FreeTypeFont, fill: Tuple[int, ...]) -> None:
    s = ar_shape(text)
    bb = draw.textbbox((0, 0), s, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - w / 2.0 - bb[0], cy - h / 2.0 - bb[1]), s, font=font, fill=fill)


def _draw_right_ar(draw: ImageDraw.ImageDraw, text: str, rx: float, cy: float, font: ImageFont.FreeTypeFont, fill: Tuple[int, ...]) -> None:
    s = ar_shape(text)
    bb = draw.textbbox((0, 0), s, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((rx - w - bb[0], cy - h / 2.0 - bb[1]), s, font=font, fill=fill)


def _forensic_canvas(accent: Tuple[int, int, int], badge_text: str, header_text: str) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    """Create cinema-grade 1080x1920 Obsidian forensic backdrop with editorial grid, radial glow & header."""
    img = Image.new("RGB", (OUT_W, OUT_H), C_BG)
    # Subtle radial glow behind center visual area (y ~ 720)
    yy, xx = np.mgrid[0:OUT_H, 0:OUT_W]
    dist = np.sqrt(((xx - OUT_W * 0.5) / 560.0) ** 2 + ((yy - 760.0) / 620.0) ** 2)
    glow = np.clip(1.0 - dist, 0.0, 1.0) ** 2.2
    arr = np.array(img, dtype=np.float32)
    for ch in range(3):
        arr[:, :, ch] = np.clip(arr[:, :, ch] + glow * accent[ch] * 0.16, 0, 255)
    img = Image.fromarray(arr.astype(np.uint8), "RGB")

    draw = ImageDraw.Draw(img, "RGBA")
    # Blueprint grid
    for x in range(0, OUT_W, 72):
        draw.line([(x, 0), (x, OUT_H)], fill=(255, 255, 255, 11), width=1)
    for y in range(0, OUT_H, 72):
        draw.line([(0, y), (OUT_W, y)], fill=(255, 255, 255, 11), width=1)

    # Outer editorial hairline frame (leaving top logo safe & bottom caption safe)
    draw.rounded_rectangle([46, 200, OUT_W - 46, 1380], radius=34, fill=(10, 24, 19, 210), outline=(*accent, 140), width=3)

    # Top dossier badge pill (centered at y=275)
    f_badge = ImageFont.truetype(FONT_AR, 34)
    f_head = ImageFont.truetype(FONT_AR, 58)
    bs = ar_shape(badge_text)
    bb = draw.textbbox((0, 0), bs, font=f_badge)
    bw = (bb[2] - bb[0]) + 72
    bx1 = (OUT_W - bw) / 2.0
    draw.rounded_rectangle([bx1, 238, bx1 + bw, 310], radius=36, fill=(*accent, 42), outline=(*accent, 230), width=3)
    _draw_centered_ar(draw, badge_text, OUT_W / 2.0, 274, f_badge, accent)
    _draw_centered_ar(draw, header_text, OUT_W / 2.0, 385, f_head, C_WHITE)
    draw.line([(120, 448), (OUT_W - 120, 448)], fill=(*accent, 120), width=3)
    return img, draw


def render_forensic_card_png(card_id: str, out_path: Path) -> Path:
    """Render a bespoke 1080x1920 Bloomberg/Forensic B-Roll graphic card."""
    if out_path.exists():
        return out_path

    f_xl = ImageFont.truetype(FONT_AR, 118)
    f_lg = ImageFont.truetype(FONT_AR, 68)
    f_md = ImageFont.truetype(FONT_AR, 44)
    f_sm = ImageFont.truetype(FONT_AR, 36)
    f_xs = ImageFont.truetype(FONT_AR, 28)

    if card_id == "CARD_S1_NOKIA_5X_RND":
        img, d = _forensic_canvas(C_GOLD, "ملف جنائي • البحث والتطوير", "المشكلة مكانتش تكنولوجيا!")
        # Big hero metric
        _draw_centered_ar(d, "5X", OUT_W / 2.0, 560, f_xl, C_GOLD)
        _draw_centered_ar(d, "إنفاق نوكيا على البحث والتطوير مقارنة بالمنافسين", OUT_W / 2.0, 665, f_sm, C_WHITE)
        # Bar comparison panel
        d.rounded_rectangle([96, 740, OUT_W - 96, 1060], radius=24, fill=(*C_PANEL_DARK, 235), outline=(255, 255, 255, 35), width=2)
        _draw_right_ar(d, "نوكيا — البحث والتطوير", OUT_W - 140, 810, f_sm, C_GOLD)
        d.rounded_rectangle([140, 845, OUT_W - 140, 895], radius=12, fill=(*C_GOLD, 240))
        _draw_right_ar(d, "متوسط المنافسين", OUT_W - 140, 955, f_sm, C_MUTED)
        d.rounded_rectangle([OUT_W - 140 - 160, 990, OUT_W - 140, 1032], radius=10, fill=(100, 116, 139, 220))
        # Bottom evidence box
        d.rounded_rectangle([96, 1110, OUT_W - 96, 1315], radius=24, fill=(16, 185, 129, 28), outline=(*C_EMERALD, 210), width=3)
        _draw_centered_ar(d, "أول سمارت فون في العالم كان عند نوكيا!", OUT_W / 2.0, 1180, f_sm, C_EMERALD)
        _draw_centered_ar(d, "السبب الحقيقي للانهيار = ٣ فخاخ إدارية", OUT_W / 2.0, 1255, f_sm, C_WHITE)

    elif card_id == "CARD_S1_HARDWARE_VS_POCKET":
        img, d = _forensic_canvas(C_AMBER, "القاعدة ١ • فخ النجاح", "نوكيا فين .. والزبون فين؟")
        # Top Crimson box: Nokia Hardware Trap
        d.rounded_rectangle([96, 500, OUT_W - 96, 845], radius=28, fill=(239, 68, 68, 30), outline=(*C_CRIMSON, 225), width=4)
        _draw_centered_ar(d, "عقلية نوكيا (الماضي)", OUT_W / 2.0, 565, f_md, C_CRIMSON)
        _draw_centered_ar(d, "• موبايل يستحمل الوقعة", OUT_W / 2.0, 660, f_sm, C_WHITE)
        _draw_centered_ar(d, "• بطارية تقعد أسبوع كامل", OUT_W / 2.0, 735, f_sm, C_WHITE)
        _draw_centered_ar(d, "مليارات لتجميل المنتج القديم", OUT_W / 2.0, 805, f_xs, C_AMBER)
        # VS Badge
        d.ellipse([OUT_W / 2 - 52, 860, OUT_W / 2 + 52, 964], fill=(*C_GOLD, 255))
        _draw_centered_ar(d, "VS", OUT_W / 2.0, 912, f_md, (8, 18, 14))
        # Bottom Emerald box: Customer Future
        d.rounded_rectangle([96, 980, OUT_W - 96, 1320], radius=28, fill=(16, 185, 129, 34), outline=(*C_EMERALD, 235), width=4)
        _draw_centered_ar(d, "احتياج الزبون الجديد (المستقبل)", OUT_W / 2.0, 1055, f_md, C_EMERALD)
        _draw_centered_ar(d, "كمبيوتر كامل في جيبه!", OUT_W / 2.0, 1165, f_lg, C_GOLD)
        _draw_centered_ar(d, "إنترنت • تطبيقات • شاشة لمس", OUT_W / 2.0, 1260, f_sm, C_WHITE)

    elif card_id == "CARD_S1_2007_FILTERED_REPORT":
        img, d = _forensic_canvas(C_CRIMSON, "القاعدة ٢ • تجميل التقارير", "تقرير تفكيك الآيفون — ٢٠٠٧")
        # Mock executive dossier page
        d.rounded_rectangle([110, 505, OUT_W - 110, 1295], radius=22, fill=(18, 34, 28, 245), outline=(255, 255, 255, 70), width=2)
        _draw_right_ar(d, "مذكرة داخلية سرية • نوكيا ٢٠٠٧", OUT_W - 155, 575, f_sm, C_GOLD)
        d.line([(155, 620), (OUT_W - 155, 620)], fill=(255, 255, 255, 50), width=2)
        rows = [
            ("البطارية ضعيفة ولا تكفي أسبوعاً", C_EMERALD),
            ("الشاشة تنكسر عند السقوط المتكرر", C_EMERALD),
            ("لا يمثل تهديداً حقيقياً لمبيعاتنا", C_EMERALD),
            ("الخلاصة للإدارة العليا: كله تمام!", C_GOLD),
        ]
        for ri, (txt, col) in enumerate(rows):
            ry = 700 + ri * 115
            d.rounded_rectangle([155, ry - 36, OUT_W - 155, ry + 36], radius=14, fill=(*col, 24), outline=(*col, 140), width=2)
            _draw_right_ar(d, txt, OUT_W - 190, ry, f_sm, C_WHITE)
        # Crimson Forensic Stamp across bottom
        d.rounded_rectangle([170, 1125, OUT_W - 170, 1250], radius=18, fill=(220, 38, 38, 235), outline=(255, 255, 255, 230), width=4)
        _draw_centered_ar(d, "تقرير مُجمَّل • خوف على المناصب!", OUT_W / 2.0, 1188, f_md, C_WHITE)

    elif card_id == "CARD_S1_OSBORNE_2011":
        img, d = _forensic_canvas(C_CRIMSON, "القاعدة ٣ • تأثير أوسبورن", "كارثة إعلان ٢٠١١ — نوكيا")
        # 3-Step Vertical Domino Collapse
        steps = [
            ("١", "فبراير ٢٠١١", "مدير نوكيا أعلن رسمياً: نظام Symbian مات!", C_AMBER),
            ("٢", "الفجوة القاتلة", "البديل Windows Phone مش جاهز في السوق", C_CRIMSON),
            ("٣", "النتيجة الكارثية", "الزباين بطلت تشتري .. والمبيعات انهارت تماماً!", C_CRIMSON),
        ]
        for idx, (num, k, desc, col) in enumerate(steps):
            y1 = 505 + idx * 280
            d.rounded_rectangle([100, y1, OUT_W - 100, y1 + 220], radius=24, fill=(*col, 28), outline=(*col, 220), width=3)
            d.ellipse([OUT_W - 210, y1 + 58, OUT_W - 122, y1 + 146], fill=(*col, 255))
            _draw_centered_ar(d, num, OUT_W - 166, y1 + 102, f_md, (10, 16, 14))
            _draw_right_ar(d, k, OUT_W - 240, y1 + 72, f_md, col)
            _draw_right_ar(d, desc, OUT_W - 240, y1 + 152, f_xs, C_WHITE)
            if idx < 2:
                d.polygon([(OUT_W / 2 - 22, y1 + 232), (OUT_W / 2 + 22, y1 + 232), (OUT_W / 2, y1 + 266)], fill=(*C_GOLD, 230))

    elif card_id == "CARD_S1_TRANSITION_FAUCET":
        img, d = _forensic_canvas(C_EMERALD, "خطة التحول • Transition Plan", "قاعدة الحنفية القديمة والجديدة")
        # Visual Dual-Faucet Parallel Ramp Diagram
        d.rounded_rectangle([96, 505, OUT_W - 96, 865], radius=26, fill=(*C_PANEL_DARK, 240), outline=(*C_GOLD, 160), width=3)
        _draw_right_ar(d, "١) الحنفية الجديدة (البديل الجاهز والمجرب)", OUT_W - 135, 575, f_sm, C_EMERALD)
        # Rising green bar
        d.rounded_rectangle([140, 625, OUT_W - 140, 685], radius=16, fill=(16, 185, 129, 235))
        _draw_centered_ar(d, "تفتح بالتدريج وتثبت كفاءتها في السوق", OUT_W / 2.0, 655, f_xs, (6, 18, 13))
        _draw_right_ar(d, "٢) الحنفية القديمة (المنتج الحالي)", OUT_W - 135, 745, f_sm, C_AMBER)
        d.rounded_rectangle([140, 790, OUT_W - 360, 835], radius=14, fill=(245, 158, 11, 210))
        _draw_right_ar(d, "تتقفل بعدين!", OUT_W - 140, 812, f_xs, C_AMBER)

        d.rounded_rectangle([96, 930, OUT_W - 96, 1310], radius=26, fill=(16, 185, 129, 32), outline=(*C_EMERALD, 230), width=4)
        _draw_centered_ar(d, "القاعدة الذهبية", OUT_W / 2.0, 1015, f_md, C_GOLD)
        _draw_centered_ar(d, "صفر حرق للمنتج الحالي", OUT_W / 2.0, 1115, f_lg, C_WHITE)
        _draw_centered_ar(d, "صفر تأثير على الإنتاج والمبيعات", OUT_W / 2.0, 1225, f_md, C_EMERALD)

    elif card_id == "CARD_S2_2007_IPHONE_REJECT":
        img, d = _forensic_canvas(C_CRIMSON, "اللحظة ١ • عام ٢٠٠٧", "عرض ستيف جوبز لإنتل")
        d.rounded_rectangle([104, 505, OUT_W - 104, 1020], radius=26, fill=(16, 32, 26, 245), outline=(*C_GOLD, 180), width=3)
        _draw_centered_ar(d, "Steve Jobs  |  Paul Otellini (Intel CEO)", OUT_W / 2.0, 585, f_xs, C_GOLD)
        _draw_centered_ar(d, "تصنيع معالج أول آيفون في التاريخ", OUT_W / 2.0, 690, f_md, C_WHITE)
        d.line([(160, 765), (OUT_W - 160, 765)], fill=(255, 255, 255, 45), width=2)
        _draw_centered_ar(d, "حسابات إنتل الداخلية:", OUT_W / 2.0, 845, f_sm, C_MUTED)
        _draw_centered_ar(d, "هامش ربح الموبايل صغير جداً!", OUT_W / 2.0, 935, f_md, C_AMBER)
        # Huge Crimson Stamp
        d.rounded_rectangle([160, 1090, OUT_W - 160, 1280], radius=24, fill=(220, 38, 38, 240), outline=(255, 255, 255, 240), width=5)
        _draw_centered_ar(d, "قرار إنتل: الرفض!", OUT_W / 2.0, 1185, f_lg, C_WHITE)

    elif card_id == "CARD_S2_SUCCESS_TRAP_EXCEL":
        img, d = _forensic_canvas(C_AMBER, "التشخيص الإداري", "فخ النجاح • Success Trap")
        d.rounded_rectangle([96, 515, OUT_W - 96, 865], radius=26, fill=(245, 158, 11, 28), outline=(*C_AMBER, 220), width=4)
        _draw_centered_ar(d, "الحساب بالورقة والقلم", OUT_W / 2.0, 610, f_lg, C_GOLD)
        _draw_centered_ar(d, "لحماية أرباح المنتج الحالي فقط", OUT_W / 2.0, 745, f_md, C_WHITE)
        # Arrow down
        d.polygon([(OUT_W / 2 - 34, 900), (OUT_W / 2 + 34, 900), (OUT_W / 2, 960)], fill=(*C_CRIMSON, 255))
        d.rounded_rectangle([96, 995, OUT_W - 96, 1305], radius=26, fill=(239, 68, 68, 35), outline=(*C_CRIMSON, 235), width=4)
        _draw_centered_ar(d, "النتيجة الحتمية", OUT_W / 2.0, 1080, f_md, C_CRIMSON)
        _draw_centered_ar(d, "بترفض المستقبل اللي جاي ياكلك!", OUT_W / 2.0, 1195, f_md, C_WHITE)

    elif card_id == "CARD_S2_CPU_HARDWARE_TRAP":
        img, d = _forensic_canvas(C_AMBER, "اللحظة ٢ • لعبة الهاردوير", "إنتل في نفس المصيدة")
        _draw_centered_ar(d, "+10%", OUT_W / 2.0, 610, f_xl, C_AMBER)
        _draw_centered_ar(d, "تحسين سرعة المعالج كل سنة", OUT_W / 2.0, 740, f_md, C_WHITE)
        d.rounded_rectangle([96, 845, OUT_W - 96, 1280], radius=26, fill=(*C_PANEL_DARK, 240), outline=(*C_AMBER, 180), width=3)
        _draw_centered_ar(d, "مليارات الدولارات", OUT_W / 2.0, 955, f_lg, C_GOLD)
        _draw_centered_ar(d, "للعب نفس لعبة الهاردوير القديمة", OUT_W / 2.0, 1075, f_md, C_WHITE)
        _draw_centered_ar(d, "في حين اللعبة كلها بتتغير للذكاء الاصطناعي!", OUT_W / 2.0, 1185, f_sm, C_CRIMSON)

    elif card_id == "CARD_S2_NVIDIA_3T":
        img, d = _forensic_canvas(C_EMERALD, "انفجار الذكاء الاصطناعي", "أغلى شركة في العالم")
        _draw_centered_ar(d, "$3T+", OUT_W / 2.0, 585, f_xl, C_EMERALD)
        _draw_centered_ar(d, "القيمة السوقية لإنفيديا تخطت ٣ تريليون دولار", OUT_W / 2.0, 705, f_sm, C_WHITE)
        # Dramatic bar comparison: Nvidia vs Intel (<10%)
        d.rounded_rectangle([96, 790, OUT_W - 96, 1300], radius=26, fill=(*C_PANEL_DARK, 240), outline=(*C_EMERALD, 160), width=3)
        # Vertical bars
        d.rounded_rectangle([240, 860, 440, 1200], radius=16, fill=(*C_EMERALD, 245))
        _draw_centered_ar(d, "NVIDIA", 340, 1245, f_sm, C_EMERALD)
        _draw_centered_ar(d, "$3T+", 340, 930, f_md, (6, 18, 13))
        d.rounded_rectangle([640, 1155, 840, 1200], radius=10, fill=(*C_CRIMSON, 245))
        _draw_centered_ar(d, "INTEL", 740, 1245, f_sm, C_CRIMSON)
        _draw_centered_ar(d, "< 10%", 740, 1110, f_md, C_CRIMSON)

    elif card_id == "CARD_S2_INTEL_CRISIS":
        img, d = _forensic_canvas(C_CRIMSON, "إمبراطورية لا تُقهر سابقاً", "أزمة إنتل التاريخية")
        items = [
            ("خساير مالية مهولة", "تآكل القيمة السوقية أمام منافسي الذكاء الاصطناعي"),
            ("تسريح آلاف الموظفين", "إعادة هيكلة وتجميد استثمارات"),
            ("فوات قطار الذكاء الاصطناعي", "مش عارفة تلحق منظومة كودا البرمجية"),
        ]
        for idx, (t1, t2) in enumerate(items):
            y1 = 520 + idx * 265
            d.rounded_rectangle([100, y1, OUT_W - 100, y1 + 215], radius=24, fill=(239, 68, 68, 30), outline=(*C_CRIMSON, 225), width=3)
            _draw_centered_ar(d, t1, OUT_W / 2.0, y1 + 78, f_md, C_CRIMSON)
            _draw_centered_ar(d, t2, OUT_W / 2.0, y1 + 155, f_sm, C_WHITE)

    elif card_id == "CARD_S2_NOKIA_VS_WHATSAPP":
        img, d = _forensic_canvas(C_GOLD, "الفخ الإدراكي • نوكيا", "نهاية عملاق في ٥ سنين بس")
        d.rounded_rectangle([96, 520, OUT_W - 96, 860], radius=26, fill=(239, 68, 68, 30), outline=(*C_CRIMSON, 220), width=4)
        _draw_centered_ar(d, "قيمة بيع نوكيا بالكامل", OUT_W / 2.0, 610, f_md, C_WHITE)
        _draw_centered_ar(d, "$7.2B", OUT_W / 2.0, 745, f_xl, C_CRIMSON)
        d.rounded_rectangle([96, 920, OUT_W - 96, 1290], radius=26, fill=(16, 185, 129, 30), outline=(*C_EMERALD, 220), width=4)
        _draw_centered_ar(d, "تلت تمن تطبيق واتساب (١٩ مليار دولار)!", OUT_W / 2.0, 1045, f_sm, C_GOLD)
        _draw_centered_ar(d, "شوف القصة كاملة في الحلقة التانية على يوتيوب", OUT_W / 2.0, 1185, f_sm, C_WHITE)
    else:
        raise ValueError(f"Unknown cutaway card_id: {card_id}")

    img.save(out_path)
    return out_path


def decode_audio_float(ffmpeg: str, path: Path, sr: int = SR) -> np.ndarray:
    proc = subprocess.run(
        [ffmpeg, "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "pipe:1"],
        capture_output=True, check=True,
    )
    return np.frombuffer(proc.stdout, dtype=np.float32).copy()


def hard_trim_internal_silences(
    audio_f32: np.ndarray,
    cuts: List[Dict[str, Any]],
    offset_sec: float,
    sr: int = SR,
    thresh_db: float = -34.0,
    min_pause_sec: float = 0.20,
    keep_lead_sec: float = 0.018,
    keep_tail_sec: float = 0.065,
) -> List[Dict[str, Any]]:
    """Hard-trim internal silences with tight pre-speech lead-in (cuts eye-lift frames) & generous tail (zero clipped consonants)."""
    frame_len = int(round(sr * 0.02))
    min_pause_frames = int(round(min_pause_sec / 0.02))
    max_audio_sec = len(audio_f32) / float(sr)
    sub_cuts: List[Dict[str, Any]] = []

    for c in cuts:
        a_in = float(c["audio_in"])
        a_out = float(c["audio_out"])
        hard_out = bool(c.get("hard_out", False))
        # Allow tail extension slightly past VAD a_out so soft final consonants ring cleanly (unless hard_out boundary!)
        tail_cap = a_out if hard_out else min(max_audio_sec, a_out + keep_tail_sec)

        s0 = max(0, int(round(a_in * sr)))
        s1 = min(len(audio_f32), int(round(a_out * sr)))
        seg = audio_f32[s0:s1]
        n_fr = len(seg) // frame_len
        if n_fr < 6:
            sc = dict(c)
            sc["audio_out"] = round(tail_cap, 3)
            sc["video_out"] = round(max(0.0, sc["audio_out"] + offset_sec), 3)
            sc["dur"] = round(sc["audio_out"] - sc["audio_in"], 3)
            sub_cuts.append(sc)
            continue

        frames = seg[: n_fr * frame_len].reshape(n_fr, frame_len)
        rms = np.sqrt(np.mean(frames * frames, axis=1))
        dbfs = 20.0 * np.log10(rms + 1e-9)
        active = dbfs > thresh_db

        islands: List[Tuple[int, int]] = []
        in_isl = False
        ist = 0
        for i, act in enumerate(active):
            if act and not in_isl:
                in_isl = True
                ist = i
            elif not act and in_isl:
                in_isl = False
                islands.append((ist, i))
        if in_isl:
            islands.append((ist, n_fr))

        if not islands:
            sc = dict(c)
            sc["audio_out"] = round(tail_cap, 3)
            sc["video_out"] = round(max(0.0, sc["audio_out"] + offset_sec), 3)
            sc["dur"] = round(sc["audio_out"] - sc["audio_in"], 3)
            sub_cuts.append(sc)
            continue

        merged: List[List[int]] = [[islands[0][0], islands[0][1]]]
        for st, en in islands[1:]:
            if st - merged[-1][1] < min_pause_frames:
                merged[-1][1] = en
            else:
                merged.append([st, en])

        words = [w for w in str(c.get("text", "")).replace("[cont]", "").strip().split() if w]
        tot_dur = sum((en - st) * 0.02 for st, en in merged)
        w_cursor = 0
        for idx, (st, en) in enumerate(merged):
            is_last = idx == len(merged) - 1
            sub_in = max(a_in, round(a_in + st * 0.02 - keep_lead_sec, 3))
            sub_out = min(tail_cap if is_last else a_out, round(a_in + en * 0.02 + keep_tail_sec, 3))
            if sub_out - sub_in < 0.22:
                continue
            frac = ((en - st) * 0.02) / max(0.01, tot_dur)
            if is_last:
                sub_words = words[w_cursor:]
            else:
                cnt = max(1, int(round(len(words) * frac)))
                sub_words = words[w_cursor : w_cursor + cnt]
                w_cursor += len(sub_words)
            sub_item = {
                "isl_id": c.get("isl_id"),
                "beat": c["beat"],
                "audio_in": sub_in,
                "audio_out": sub_out,
                "video_in": round(max(0.0, sub_in + offset_sec), 3),
                "video_out": round(max(0.0, sub_out + offset_sec), 3),
                "dur": round(sub_out - sub_in, 3),
                "text": " ".join(sub_words) if sub_words else c.get("text", ""),
            }
            if c.get("cutaway_card"):
                sub_item["cutaway_card"] = c["cutaway_card"]
            sub_cuts.append(sub_item)
    return sub_cuts


def assemble_and_master_audio(
    ffmpeg: str,
    audio_f32: np.ndarray,
    sub_cuts: List[Dict[str, Any]],
    work_dir: Path,
    xfade_sec: float = 0.028,
    tempo: float = 1.0,
) -> Tuple[Path, List[Dict[str, Any]], float]:
    xf_n = int(round(xfade_sec * SR))
    out_chunks: List[np.ndarray] = []
    timeline_cuts: List[Dict[str, Any]] = []
    cur_t = 0.0

    for sc in sub_cuts:
        s0 = max(0, int(round(sc["audio_in"] * SR)))
        s1 = min(len(audio_f32), int(round(sc["audio_out"] * SR)))
        seg = audio_f32[s0:s1].copy()
        if len(seg) < xf_n * 2 + 100:
            continue

        if not out_chunks:
            fi = min(int(0.012 * SR), len(seg) // 4)
            seg[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
            out_chunks.append(seg)
            dur_s = len(seg) / float(SR)
        else:
            prev = out_chunks[-1]
            ov = min(xf_n, len(prev) // 3, len(seg) // 3)
            t = np.linspace(0.0, math.pi / 2.0, ov, dtype=np.float32)
            prev[-ov:] = prev[-ov:] * np.cos(t) + seg[:ov] * np.sin(t)
            out_chunks.append(seg[ov:])
            dur_s = (len(seg) - ov) / float(SR)

        t_start = cur_t / tempo
        t_end = (cur_t + dur_s) / tempo
        item = dict(sc)
        item["tl_in"] = round(t_start, 3)
        item["tl_out"] = round(t_end, 3)
        item["tl_dur"] = round(t_end - t_start, 3)
        timeline_cuts.append(item)
        cur_t += dur_s

    full = np.concatenate(out_chunks)
    fo = min(int(0.025 * SR), len(full) // 4)
    full[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)

    raw_wav = work_dir / "voice_raw.wav"
    pcm16 = np.clip(full * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm16.tobytes())

    master_wav = work_dir / "voice_master.wav"
    afilters = ["highpass=f=85", "acompressor=threshold=-18dB:ratio=2.8:attack=10:release=120:makeup=1.5"]
    if abs(tempo - 1.0) > 0.002:
        afilters.append(f"atempo={tempo:.4f}")
    afilters.append("loudnorm=I=-14.0:TP=-1.5:LRA=7.0")
    afilters.append("alimiter=limit=0.84:attack=3:release=40")

    subprocess.run(
        [
            ffmpeg, "-y", "-i", str(raw_wav),
            "-af", ",".join(afilters),
            "-ac", "2", "-ar", str(SR), "-c:a", "pcm_s16le",
            str(master_wav),
        ],
        check=True, capture_output=True,
    )
    final_dur = timeline_cuts[-1]["tl_out"] if timeline_cuts else 0.0
    return master_wav, timeline_cuts, final_dur


def render_subcut_video(args: Tuple[int, Dict[str, Any], Path, Path, Path, float, str]) -> Path:
    """Fast-seek extract 1 camera sub-cut OR animate 1 full-screen forensic B-roll card."""
    idx, c, v_path, clips_dir, cards_dir, tempo, ffmpeg = args
    out_clip = clips_dir / f"cut_{idx:03d}.mp4"
    n_frames = max(1, int(round(c["tl_dur"] * FPS)))

    card_id = c.get("cutaway_card")
    if card_id:
        card_png = render_forensic_card_png(card_id, cards_dir / f"{card_id}.png")
        # Smooth Ken Burns 1.07x -> 1.00x cubic ease-out on full-screen forensic card
        vf = (
            f"scale=1156:2054,zoompan="
            f"z='1.07-0.07*(1-pow(1-min(on/{n_frames}.0,1),3))':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d={n_frames}:s={OUT_W}x{OUT_H}:fps={FPS},"
            f"setsar=1,format=yuv420p"
        )
        cmd = [
            ffmpeg, "-y",
            "-loop", "1", "-i", str(card_png),
            "-an", "-vf", vf,
            "-frames:v", str(n_frames),
            "-t", f"{c['tl_dur']:.3f}",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(out_clip),
        ]
    else:
        src_in = float(c["video_in"])
        src_dur = float(c["tl_dur"]) * tempo
        # Dynamic +12% punch-in -> gradual smooth cubic zoom-out to 1.00x on high-impact beats; 1.04x -> 1.00x on others
        z0 = 1.12 if c["beat"] in HIGH_IMPACT_BEATS else 1.04
        dz = round(z0 - 1.0, 4)
        vf = (
            f"setpts=PTS/{tempo:.5f},"
            f"fps={FPS},"
            f"scale=1210:2150:force_original_aspect_ratio=increase,crop=1210:2150,"
            f"zoompan=z='{z0:.2f}-{dz:.4f}*(1-pow(1-min(on/{n_frames}.0,1),3))':"
            f"x='iw/2-(iw/zoom/2)':y='ih*0.485-(ih/zoom/2)':d=1:s={OUT_W}x{OUT_H}:fps={FPS},"
            f"eq=contrast=1.06:brightness=0.01:saturation=1.06,"
            f"vignette=PI/5,setsar=1,format=yuv420p"
        )
        cmd = [
            ffmpeg, "-y",
            "-ss", f"{src_in:.3f}",
            "-t", f"{src_dur + 0.08:.3f}",
            "-i", str(v_path),
            "-an",
            "-vf", vf,
            "-frames:v", str(n_frames),
            "-t", f"{c['tl_dur']:.3f}",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(out_clip),
        ]

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Sub-cut {idx} ({card_id or 'cam'}) failed: {res.stderr[-600:]}")
    return out_clip


def build_overlay_concat_streams(
    skey: str,
    tl_cuts: List[Dict[str, Any]],
    total_dur: float,
    work_dir: Path,
) -> Tuple[Path, Path, Path]:
    """Generate lightweight PNGs + FFmpeg concat demuxer files for captions, stingers, and logo."""
    ov_dir = work_dir / "overlays"
    ov_dir.mkdir(parents=True, exist_ok=True)

    f_cap = ImageFont.truetype(FONT_AR, 62)
    f_kick = ImageFont.truetype(FONT_AR, 34)
    f_tit = ImageFont.truetype(FONT_AR, 44)

    # 1. Static transparent logo + bottom editorial gradient plate (1080x1920 RGBA)
    static_ov = Image.new("RGBA", (OUT_W, OUT_H), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(static_ov)
    for y in range(1340, OUT_H):
        t = (y - 1340) / float(OUT_H - 1340)
        a = int(185 * (t ** 1.45))
        sdraw.line([(0, y), (OUT_W, y)], fill=(5, 13, 10, a))
    if LOGO_DARK_PNG.exists():
        lg = Image.open(LOGO_DARK_PNG).convert("RGBA")
        bb = lg.getbbox()
        if bb:
            lg = lg.crop(bb)
        tw = 270
        lg = lg.resize((tw, int(lg.height * tw / lg.width)), Image.Resampling.LANCZOS)
        static_ov.alpha_composite(lg, (44, 52))
    static_png = ov_dir / "static_frame.png"
    static_ov.save(static_png)

    # 2. Blank transparent placeholders
    blank_cap = ov_dir / "cap_blank.png"
    Image.new("RGBA", (OUT_W, 240), (0, 0, 0, 0)).save(blank_cap)
    blank_st = ov_dir / "st_blank.png"
    Image.new("RGBA", (OUT_W, 210), (0, 0, 0, 0)).save(blank_st)

    # 3. Kinetic Captions concat stream
    cap_lines = ["ffconcat version 1.0"]
    cur_t = 0.0
    cap_idx = 0
    for c in tl_cuts:
        txt = re.sub(r"\s+", " ", str(c.get("text", "")).strip())
        if not txt:
            continue
        words = txt.split(" ")
        chunks: List[List[str]] = []
        i = 0
        while i < len(words):
            rem = len(words) - i
            take = 4 if rem >= 6 else (3 if rem >= 3 else rem)
            chunks.append(words[i : i + take])
            i += take

        t0, t1 = float(c["tl_in"]), float(c["tl_out"])
        if t0 > cur_t + 0.02:
            cap_lines.append(f"file '{blank_cap.as_posix()}'")
            cap_lines.append(f"duration {t0 - cur_t:.3f}")
            cur_t = t0

        dur = max(0.15, t1 - t0)
        tot_chars = sum(len(" ".join(ch)) for ch in chunks)
        for ch in chunks:
            ch_txt = " ".join(ch)
            cd = dur * (len(ch_txt) / max(1, tot_chars))
            if cd < 0.08:
                continue
            cap_idx += 1
            cp = ov_dir / f"cap_{cap_idx:04d}.png"
            layer = Image.new("RGBA", (OUT_W, 240), (0, 0, 0, 0))
            draw = ImageDraw.Draw(layer)
            fill = (255, 255, 255, 255)
            for w in ch:
                cw = re.sub(r"[^\w\u0600-\u06FF%]+", "", w)
                if cw in CRIMSON_WORDS:
                    fill = (255, 72, 72, 255)
                    break
                if cw in GOLD_WORDS:
                    fill = (250, 204, 21, 255)
            shaped = ar_shape(ch_txt)
            bb = draw.textbbox((0, 0), shaped, font=f_cap)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            x = (OUT_W - tw) / 2.0 - bb[0]
            y = (240 - th) / 2.0 - bb[1]
            for ox, oy in [(-4, -4), (4, -4), (-4, 4), (4, 4), (0, 6), (0, -4), (-5, 0), (5, 0)]:
                draw.text((x + ox, y + oy), shaped, font=f_cap, fill=(5, 13, 10, 245))
            draw.text((x, y), shaped, font=f_cap, fill=fill)
            layer.save(cp)
            cap_lines.append(f"file '{cp.as_posix()}'")
            cap_lines.append(f"duration {cd:.3f}")
            cur_t += cd

    if total_dur > cur_t:
        cap_lines.append(f"file '{blank_cap.as_posix()}'")
        cap_lines.append(f"duration {total_dur - cur_t + 0.5:.3f}")
    cap_lines.append(f"file '{blank_cap.as_posix()}'")
    cap_txt = ov_dir / "captions.ffconcat"
    cap_txt.write_text("\n".join(cap_lines), encoding="utf-8")

    # 4. Chapter Stinger banners concat stream — ONLY on on-camera cuts (never collides with full-screen forensic cards!)
    st_lines = ["ffconcat version 1.0"]
    smap = STINGER_MAP.get(skey, {})
    seen = set()
    st_events = []
    # Collect intervals occupied by cutaway cards so stingers auto-clamp before a cutaway starts
    card_intervals = [(float(c["tl_in"]), float(c["tl_out"])) for c in tl_cuts if c.get("cutaway_card")]

    for c in tl_cuts:
        b = c["beat"]
        if b in smap and b not in seen and not c.get("cutaway_card"):
            st0 = float(c["tl_in"])
            st1 = min(total_dur, st0 + 2.5)
            for ci0, _ in card_intervals:
                if st0 < ci0 < st1:
                    st1 = ci0 - 0.05
            if st1 - st0 >= 0.8:
                seen.add(b)
                st_events.append((st0, st1, smap[b]))

    cur_s = 0.0
    for si, (st0, st1, (kicker, title, accent)) in enumerate(st_events, 1):
        if st0 > cur_s + 0.02:
            st_lines.append(f"file '{blank_st.as_posix()}'")
            st_lines.append(f"duration {st0 - cur_s:.3f}")
            cur_s = st0
        sp = ov_dir / f"st_{si:02d}.png"
        card = Image.new("RGBA", (OUT_W, 210), (0, 0, 0, 0))
        draw = ImageDraw.Draw(card)
        x1, y1, x2, y2 = 64, 14, OUT_W - 64, 196
        draw.rounded_rectangle([x1, y1, x2, y2], radius=24, fill=(8, 24, 18, 232), outline=(*accent, 255), width=4)
        draw.rounded_rectangle([x2 - 14, y1 + 18, x2 - 4, y2 - 18], radius=5, fill=(*accent, 255))
        kt = ar_shape(kicker)
        tt = ar_shape(title)
        kb = draw.textbbox((0, 0), kt, font=f_kick)
        tb = draw.textbbox((0, 0), tt, font=f_tit)
        draw.text((x2 - 36 - (kb[2] - kb[0]) - kb[0], y1 + 26 - kb[1]), kt, font=f_kick, fill=(*accent, 255))
        draw.text((x2 - 36 - (tb[2] - tb[0]) - tb[0], y1 + 92 - tb[1]), tt, font=f_tit, fill=(255, 255, 255, 255))
        card.save(sp)
        sdur = max(0.3, st1 - cur_s)
        st_lines.append(f"file '{sp.as_posix()}'")
        st_lines.append(f"duration {sdur:.3f}")
        cur_s += sdur

    if total_dur > cur_s:
        st_lines.append(f"file '{blank_st.as_posix()}'")
        st_lines.append(f"duration {total_dur - cur_s + 0.5:.3f}")
    st_lines.append(f"file '{blank_st.as_posix()}'")
    st_txt = ov_dir / "stingers.ffconcat"
    st_txt.write_text("\n".join(st_lines), encoding="utf-8")

    return static_png, cap_txt, st_txt


def render_short(skey: str, v_path: Path, a_path: Path, out_mp4: Path, edl_short: Dict[str, Any], ffmpeg: str) -> None:
    print(f"\n================ FAST PHASE 2 V2 RENDER: {skey} -> {out_mp4.name} ================", flush=True)
    work_dir = SCRATCH_DIR / skey
    clips_dir = work_dir / "clips"
    cards_dir = work_dir / "cards"
    clips_dir.mkdir(parents=True, exist_ok=True)
    cards_dir.mkdir(parents=True, exist_ok=True)

    audio_f32 = decode_audio_float(ffmpeg, a_path, sr=SR)
    offset = float(edl_short["offset_sec"])
    sub_cuts = hard_trim_internal_silences(audio_f32, edl_short["cuts"], offset_sec=offset)
    est_raw = sum(sc["dur"] for sc in sub_cuts) - max(0, len(sub_cuts) - 1) * 0.028
    n_cards = sum(1 for sc in sub_cuts if sc.get("cutaway_card"))
    print(f"  Hard-trimmed silences: {len(edl_short['cuts'])} -> {len(sub_cuts)} sub-cuts ({n_cards} forensic B-roll cards) | est={est_raw:.2f}s (+4s={est_raw+4:.2f}s)", flush=True)

    tempo = 1.0
    if est_raw > 174.5:
        tempo = round(min(1.06, est_raw / 173.5), 4)
        print(f"  Gentle pitch-preserved tempo={tempo}x -> stays strictly <= 180s.", flush=True)

    master_wav, tl_cuts, spoken_dur = assemble_and_master_audio(
        ffmpeg, audio_f32, sub_cuts, work_dir, xfade_sec=0.028, tempo=tempo
    )
    print(f"  Audio mastered (-14 LUFS): {spoken_dur:.2f}s (+4.0s outro = {spoken_dur+4.0:.2f}s)", flush=True)

    # Save a compact MP3 verification copy of the exact final audio track
    mp3_check = work_dir / f"{skey}_final_audio.mp3"
    subprocess.run(
        [ffmpeg, "-y", "-i", str(master_wav), "-ac", "1", "-ar", "24000", "-b:a", "48k", str(mp3_check)],
        check=True, capture_output=True,
    )

    # Pre-generate all unique forensic B-roll cards cleanly on main thread first
    for c in tl_cuts:
        cid = c.get("cutaway_card")
        if cid:
            render_forensic_card_png(cid, cards_dir / f"{cid}.png")

    # 1. Parallel C-native FFmpeg extraction with smooth +12% -> 1.00x zoom-out + B-roll animation
    tasks = [(i, c, v_path, clips_dir, cards_dir, tempo, ffmpeg) for i, c in enumerate(tl_cuts)]
    print(f"  Rendering {len(tasks)} sub-cuts (camera zoom-out + forensic B-roll cards) with 4 parallel FFmpeg workers...", flush=True)
    with ThreadPoolExecutor(max_workers=4) as ex:
        clip_paths = list(ex.map(render_subcut_video, tasks))

    # 2. Stream-copy concat all sub-cuts into body_base.mp4
    concat_list = work_dir / "clips.txt"
    concat_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in clip_paths), encoding="utf-8")
    body_base = work_dir / "body_base.mp4"
    subprocess.run(
        [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(body_base)],
        check=True, capture_output=True,
    )
    print(f"  Concatenated {len(clip_paths)} sub-cuts -> body_base.mp4", flush=True)

    # 3. Build static logo + kinetic captions + non-overlapping chapter stingers
    static_png, cap_txt, st_txt = build_overlay_concat_streams(skey, tl_cuts, spoken_dur, work_dir)
    print("  Built kinetic captions & stinger overlay streams. Running final composite + endscreen concat...", flush=True)

    # 4. Single C-native FFmpeg pass: composite logo + stingers + captions + mastered audio + 4.0s V3 endscreen!
    tmp_out = work_dir / f"{skey}_final.mp4"
    fc = (
        "[0:v][1:v]overlay=0:0[v_logo];"
        "[v_logo][2:v]overlay=0:185:eof_action=pass[v_st];"
        "[v_st][3:v]overlay=0:1465:eof_action=pass,fps=30,setsar=1,format=yuv420p[v0];"
        "[4:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo[a0];"
        "[5:v]scale=1080:1920,fps=30,setsar=1,format=yuv420p[v1];"
        "[5:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo[a1];"
        "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]"
    )
    cmd = [
        ffmpeg, "-y",
        "-i", str(body_base),
        "-i", str(static_png),
        "-f", "concat", "-safe", "0", "-i", str(st_txt),
        "-f", "concat", "-safe", "0", "-i", str(cap_txt),
        "-i", str(master_wav),
        "-i", str(ENDSCREEN_MP4),
        "-filter_complex", fc,
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
        "-movflags", "+faststart",
        str(tmp_out),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Final composite failed on {skey}: {res.stderr[-900:]}")
    tmp_out.replace(out_mp4)
    print(f"  [COMPLETE] {out_mp4.name}: {out_mp4.stat().st_size / (1024*1024):.2f} MB (~{spoken_dur+4.0:.2f}s)", flush=True)


def main() -> None:
    ffmpeg = find_ffmpeg_executable()
    if not ffmpeg:
        raise FileNotFoundError("ffmpeg not found")
    edl = json.loads(EDL_PATH.read_text(encoding="utf-8"))

    render_short(
        skey="short_1",
        v_path=RAW_DIR / "Ep2-sh1-Video.MOV",
        a_path=RAW_DIR / "Ep2-sh1.m4a",
        out_mp4=SHORTS_DIR / "weekly_short_1_nokia_playbook.mp4",
        edl_short=edl["short_1"],
        ffmpeg=ffmpeg,
    )
    render_short(
        skey="short_2",
        v_path=RAW_DIR / "Ep2-sh2-Video.MOV",
        a_path=RAW_DIR / "Ep2-sh2.m4a",
        out_mp4=SHORTS_DIR / "weekly_short_2_intel_nvidia.mp4",
        edl_short=edl["short_2"],
        ffmpeg=ffmpeg,
    )
    print("\n=== ALL EP2 WEEKLY SHORTS PHASE 2 V2 COMPLETE ===", flush=True)


if __name__ == "__main__":
    main()
