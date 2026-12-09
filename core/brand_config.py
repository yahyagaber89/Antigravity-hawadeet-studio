"""Single Source of Truth Brand Identity loader for Hawadeet Business."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

_REPO_ROOT = Path(__file__).resolve().parent.parent
_DEFAULT_CONFIG_PATH = _REPO_ROOT / "config" / "brand_identity.json"

_DEFAULT_BRAND_IDENTITY: Dict[str, Any] = {
    "brand_name": "Business حواديت",
    "channel_name_ar": "Business حواديت",
    "channel_name_en": "Business حواديت",
    "host_name_ar": "يحيى جابر",
    "host_name_en": "Yahya Gaber",
    "humility_rule": "100% Content, 0% Self-Intro: Strip all mentions of years of experience, digital transformation background, academic titles (Dr./د., MBA, DBA), or personal biography from all Day 1, Day 2, and weekly launch posts, carousels, and Shorts unless explicitly requested. Open 100% inside the scene. Only the clean channel signature ('Business حواديت — يحيى جابر' or 'Business حواديت') appears in the footer.",
    "sign_off_ar": "Business حواديت — يحيى جابر",
    "sign_off_en": "Business حواديت",
    "footer_line_1": "Business storytelling | Business حواديت",
    "footer_line_2": "@7awadeetbusiness",
    "short_outro_cta_ar": "شوف الحدوتة كاملة على اليوتيوب",
    "boardroom_ammiya_replacements": {
        "الخطة فشلت فشل ذريع والميزانية نفدت": "الخطة لبست في الحيط، والكاش كان بيتحرق والعداد بيعد على الفاضي",
        "التمسك الأعمى بالخطة المسبقة": "عناد الإدارة لما تقفل دماغها على خطة مكتوبة على الورق في التكييف والواقع في الشارع بيقول عكس كده",
        "الاستراتيجية الناشئة من السوق": "الفرصة اللي بتطلعلك من قلب الزبون في الشارع وإنت مش عامل حسابها",
        "نقطة التحول الاستراتيجية": "اللحظة اللي قلبت الترابيزة وأنقذت الشركة من القفل",
        "استراتيجية التبني من أسفل لأعلى": "دخلوا للشركة من باب الموظفين الصغيرين لحد ما الإدارة لقت نفسها مضطرة تشتري",
    },
    "palette": {
        "obsidian_emerald_bg": "#050D0A",
        "studio_emerald_surface": "#081C15",
        "brand_emerald_accent": "#1B4D3E",
        "bullion_gold": "#F59E0B",
        "bullion_gold_alt": "#D4AF37",
        "forensic_crimson": "#DC2626",
    },
    "logo_path": "assets/brand/Final Logo - No background.png",
    "logo_horizontal_path": "assets/brand/identity/4k/masters/logo_horizontal_emerald_4k.png",
    "logo_horizontal_dark_path": "assets/brand/identity/4k/masters/logo_horizontal_dark_4k.png",
    "logo_horizontal_light_path": "assets/brand/identity/4k/masters/logo_horizontal_light_4k.png",
    "font_path": "assets/fonts/Cairo-Black.ttf",
}


def _resolve_asset(rel_or_abs: str, fallbacks: tuple[str, ...]) -> str:
    cand = Path(rel_or_abs)
    if not cand.is_absolute():
        cand = _REPO_ROOT / cand
    if cand.exists():
        return str(cand)
    for fb in fallbacks:
        p = _REPO_ROOT / fb
        if p.exists():
            return str(p)
    return str(cand)


def load_brand_identity(config_path: str | Path | None = None) -> Dict[str, Any]:
    """Load canonical brand identity config and resolve logo/font paths from assets/."""
    target = Path(config_path) if config_path else _DEFAULT_CONFIG_PATH
    data: Dict[str, Any] = dict(_DEFAULT_BRAND_IDENTITY)
    if target.exists():
        loaded = json.loads(target.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            data.update(loaded)

    data["logo_path"] = _resolve_asset(
        str(data.get("logo_path") or ""),
        ("assets/brand/Final Logo - No background.png", "assets/brand/Final Logo.png"),
    )
    data["logo_horizontal_path"] = _resolve_asset(
        str(data.get("logo_horizontal_path") or ""),
        ("assets/brand/identity/4k/masters/logo_horizontal_emerald_4k.png",),
    )
    data["logo_horizontal_dark_path"] = _resolve_asset(
        str(data.get("logo_horizontal_dark_path") or ""),
        ("assets/brand/identity/4k/masters/logo_horizontal_dark_4k.png",),
    )
    data["logo_horizontal_light_path"] = _resolve_asset(
        str(data.get("logo_horizontal_light_path") or ""),
        ("assets/brand/identity/4k/masters/logo_horizontal_light_4k.png",),
    )
    data["font_path"] = _resolve_asset(
        str(data.get("font_path") or ""),
        ("assets/fonts/Cairo-Black.ttf", "assets/fonts/Cairo-Bold.ttf", "media/fonts/Cairo.ttf"),
    )
    return data
