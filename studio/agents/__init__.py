"""Backwards-compatible re-export shim for legacy `studio.agents.*` imports.

All canonical agents live exclusively in `agents/` (Hawadeet OS v5 Single Source of Truth).
"""

from __future__ import annotations

import importlib
import sys
from typing import Any

import agents as _agents_pkg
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


def __getattr__(name: str) -> Any:
    if name in _SUBMODULE_NAMES:
        canonical = importlib.import_module(f"agents.{name}")
        sys.modules.setdefault(f"{__name__}.{name}", canonical)
        globals()[name] = canonical
        return canonical
    if name in _AGENTS_ALL:
        val = getattr(_agents_pkg, name)
        globals()[name] = val
        return val
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
