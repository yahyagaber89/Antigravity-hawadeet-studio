"""Backwards-compatible re-export shim for legacy `studio.agents.*` imports.

All canonical agents live exclusively in `agents/` (Hawadeet OS v5 Single Source of Truth).
"""

from __future__ import annotations

import importlib
import sys

from agents import *  # noqa: F401,F403
from agents import __all__ as _AGENTS_ALL

__all__ = list(_AGENTS_ALL)

_SUBMODULE_NAMES = (
    "asset_engine",
    "cdo",
    "cmo",
    "cso",
    "designer_agent",
    "dida",
    "engagement",
    "graphic_designer",
    "guardian",
    "ideation",
    "monetization",
    "post_production",
    "publishing",
    "research",
    "scriptwriter",
    "virtual_director",
)

for _sub in _SUBMODULE_NAMES:
    _canonical = importlib.import_module(f"agents.{_sub}")
    sys.modules.setdefault(f"{__name__}.{_sub}", _canonical)
    globals()[_sub] = _canonical
