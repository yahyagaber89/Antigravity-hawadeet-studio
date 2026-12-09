"""Agents package for Hawadeet Business AI Digital Media Empire (Single Source of Truth)."""

from agents.asset_engine import StudioAssetEngine
from agents.cdo import CDOAgent
from agents.cmo import CMOAgent
from agents.cso import CSOAgent
from agents.designer_agent import DesignerAgent
from agents.dida import DidaAgent
from agents.engagement import EngagementAgent
from agents.graphic_designer import BRAND_PALETTE, GraphicDesignAgent
from agents.guardian import GuardianAgent
from agents.ideation import IdeationAgent
from agents.monetization import MonetizationAgent
from agents.post_production import PostProductionAgent
from agents.publishing import PublishingAgent
from agents.research import ResearchAgent
from agents.scriptwriter import ScriptwriterAgent
from agents.virtual_director import VirtualDirectorAgent

# Backwards-compatible alias if any caller expects GraphicDesignerAgent
GraphicDesignerAgent = GraphicDesignAgent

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
