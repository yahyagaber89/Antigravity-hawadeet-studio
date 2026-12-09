"""Pydantic v2 model definitions for EpisodePitch and PitchCandidate."""

from enum import Enum
from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class OutcomeType(str, Enum):
    EPIC_SUCCESS = "Epic Success"
    CATASTROPHIC_FAILURE = "Catastrophic Failure"
    STRATEGIC_PIVOT = "Strategic Pivot"
    ACQUISITION = "Acquisition"


class ResearchDataAvailability(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class HostExpression(str, Enum):
    ANALYTICAL = "Analytical"
    SHOCKED = "Shocked"
    PENSIVE = "Pensive"
    SKEPTICAL = "Skeptical"
    SMIRKING = "Smirking"
    POINTING = "Pointing"
    SERIOUS = "Serious"


class NarrativeArcSummary(BaseModel):
    genesis: str = Field(..., min_length=10, description="1 sentence founder/market background")
    core_conflict: str = Field(..., min_length=10, description="1 sentence friction point or scaling blind spot")
    resolution: str = Field(..., min_length=10, description="1 sentence ultimate outcome")


class ThumbnailConcept(BaseModel):
    background_visual_prompt: str = Field(..., description="Prompt for Midjourney / Flux background graphic")
    host_expression_required: HostExpression = Field(..., description="Expression required from Yahya")
    arabic_text_hook: str = Field(..., min_length=2, max_length=50, description="Strict maximum 3 words in Arabic")


class WeeklyReelSeed(BaseModel):
    title: str = Field(..., min_length=3)
    theme_tag: str = Field(..., min_length=2)
    summary: str = Field(default="")
    link: str = Field(default="")
    tier: str = Field(default="Tier B (Thematic Weekly Reel)")


class PitchCandidate(BaseModel):
    pitch_id: str = Field(..., pattern=r"^PITCH-[0-9]{4}-[A-Z0-9_-]+$", description="Unique pitch identifier")
    company_or_case_study: str = Field(..., min_length=2)
    outcome_type: OutcomeType
    strategic_theme: str = Field(default="Strategy", description="Global business strategic theme")
    the_hook_mystery: str = Field(..., min_length=20, description="Counter-intuitive paradox or opening hook")
    core_theory_or_framework: str = Field(..., min_length=5, description="Academic model/framework applied")
    core_business_lesson: str = Field(..., min_length=20, description="Key actionable managerial takeaway")
    narrative_arc_summary: NarrativeArcSummary
    thumbnail_concept: ThumbnailConcept
    search_trend_score: int = Field(..., ge=1, le=100)
    research_data_availability: ResearchDataAvailability
    linked_weekly_reel_seeds: List[WeeklyReelSeed] = Field(
        default_factory=list,
        description="3 short/reel news seeds sharing the exact same strategic theme/lesson",
    )


class EpisodePitchManifest(BaseModel):
    schema_version: Literal["1.1"] = "1.1"
    channel: Literal["Hawadeet Business"] = "Hawadeet Business"
    season_theme: str = Field(..., min_length=3)
    delivery_date: str = Field(..., description="YYYY-MM-DD")
    proposed_pitches: List[PitchCandidate] = Field(..., min_length=1, max_length=10)
    linked_weekly_reel_seeds: List[WeeklyReelSeed] = Field(
        default_factory=list,
        description="Paired Tier B thematic weekly reel seeds aligned with the main episode theme",
    )
