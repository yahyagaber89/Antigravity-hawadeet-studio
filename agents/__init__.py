"""Agents package for Hawadeet Business AI Digital Media Empire (Single Source of Truth).

Uses PEP 562 lazy attribute resolution so lightweight strategy, research, scriptwriting,
and orchestration agents can execute in minimal cloud containers without eagerly importing
heavy computer-vision dependencies until a visual rendering agent is instantiated.
"""

from __future__ import annotations

import importlib
from typing import Any

_EXPORT_MAP = {
    "StudioAssetEngine": ("agents.asset_engine", "StudioAssetEngine"),
    "CDOAgent": ("agents.cdo", "CDOAgent"),
    "CMOAgent": ("agents.cmo", "CMOAgent"),
    "CSOAgent": ("agents.cso", "CSOAgent"),
    "DesignerAgent": ("agents.designer_agent", "DesignerAgent"),
    "DidaAgent": ("agents.dida", "DidaAgent"),
    "EngagementAgent": ("agents.engagement", "EngagementAgent"),
    "BRAND_PALETTE": ("agents.graphic_designer", "BRAND_PALETTE"),
    "GraphicDesignAgent": ("agents.graphic_designer", "GraphicDesignAgent"),
    "GraphicDesignerAgent": ("agents.graphic_designer", "GraphicDesignAgent"),
    "GuardianAgent": ("agents.guardian", "GuardianAgent"),
    "IdeationAgent": ("agents.ideation", "IdeationAgent"),
    "MonetizationAgent": ("agents.monetization", "MonetizationAgent"),
    "PostProductionAgent": ("agents.post_production", "PostProductionAgent"),
    "PublishingAgent": ("agents.publishing", "PublishingAgent"),
    "ResearchAgent": ("agents.research", "ResearchAgent"),
    "ScriptwriterAgent": ("agents.scriptwriter", "ScriptwriterAgent"),
    "VirtualDirectorAgent": ("agents.virtual_director", "VirtualDirectorAgent"),
}

__all__ = [
    "DidaAgent",
    "CSOAgent",
    "ScriptwriterAgent",
    "GuardianAgent",
    "IdeationAgent",
    "ResearchAgent",
    "CDOAgent",
    "CMOAgent",
    "DesignerAgent",
    "MonetizationAgent",
    "EngagementAgent",
    "GraphicDesignAgent",
    "GraphicDesignerAgent",
    "BRAND_PALETTE",
    "PostProductionAgent",
    "VirtualDirectorAgent",
    "StudioAssetEngine",
    "PublishingAgent",
]


def __getattr__(name: str) -> Any:
    if name in _EXPORT_MAP:
        mod_name, attr_name = _EXPORT_MAP[name]
        module = importlib.import_module(mod_name)
        val = getattr(module, attr_name)
        globals()[name] = val
        return val
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
