"""Tools package for Hawadeet Business automation studio."""

from __future__ import annotations

import importlib
from typing import Any

_EXPORT_MAP = {
    "AssetEngineObserver": ("tools.asset_engine", "AssetEngineObserver"),
    "start_hawadeet_raw_observer": ("tools.asset_engine", "start_hawadeet_raw_observer"),
    "nanobanana_generate": ("tools.design_studio", "nanobanana_generate"),
    "nanobanana_reference_edit": ("tools.design_studio", "nanobanana_reference_edit"),
    "render_arabic_typography": ("tools.design_studio", "render_arabic_typography"),
    "apply_finishing_touches": ("tools.design_studio", "apply_finishing_touches"),
    "fetch_google_trends": ("tools.skills", "fetch_google_trends"),
    "fetch_stock_history": ("tools.skills", "fetch_stock_history"),
    "fetch_youtube_comments": ("tools.skills", "fetch_youtube_comments"),
    "fetch_youtube_metrics": ("tools.skills", "fetch_youtube_metrics"),
    "generate_image_assets": ("tools.skills", "generate_image_assets"),
    "parse_pdf_report": ("tools.skills", "parse_pdf_report"),
    "post_to_linkedin": ("tools.skills", "post_to_linkedin"),
    "post_to_twitter": ("tools.skills", "post_to_twitter"),
    "post_youtube_reply": ("tools.skills", "post_youtube_reply"),
    "query_channel_memory": ("tools.skills", "query_channel_memory"),
    "read_rss_feeds": ("tools.skills", "read_rss_feeds"),
    "scrape_competitor_stats": ("tools.skills", "scrape_competitor_stats"),
    "scrape_sec_edgar": ("tools.skills", "scrape_sec_edgar"),
    "search_linkedin_b2b_leads": ("tools.skills", "search_linkedin_b2b_leads"),
    "send_gmail_pitch": ("tools.skills", "send_gmail_pitch"),
    "update_crm_pipeline": ("tools.skills", "update_crm_pipeline"),
    "verify_factual_claim": ("tools.skills", "verify_factual_claim"),
    "web_search": ("tools.skills", "web_search"),
}

__all__ = list(_EXPORT_MAP.keys())


def __getattr__(name: str) -> Any:
    if name in _EXPORT_MAP:
        mod_name, attr_name = _EXPORT_MAP[name]
        module = importlib.import_module(mod_name)
        val = getattr(module, attr_name)
        globals()[name] = val
        return val
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
