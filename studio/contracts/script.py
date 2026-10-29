"""Pydantic v2 model definitions for ProductionScript, ScriptBlock, and enums."""

from enum import Enum
from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class NarrativePhase(str, Enum):
    HOOK = "The Hook"
    GENESIS = "The Genesis"
    CORE_ARC = "The Core Arc"
    RESOLUTION = "The Resolution"
    MASTERCLASS = "The Masterclass"


class AssetType(str, Enum):
    NONE = "None"
    B_ROLL = "B-Roll"
    CHART = "Chart"
    FRAMEWORK_GRAPHIC = "Framework Graphic"
    ON_SCREEN_TEXT = "On-Screen Text"


class ShortsExtractionMarker(str, Enum):
    NONE = "None"
    SHORT_1_START = "SHORT_1_START"
    SHORT_1_END = "SHORT_1_END"
    SHORT_2_START = "SHORT_2_START"
    SHORT_2_END = "SHORT_2_END"
    SHORT_3_START = "SHORT_3_START"
    SHORT_3_END = "SHORT_3_END"
    SHORT_4_START = "SHORT_4_START"
    SHORT_4_END = "SHORT_4_END"
    SHORT_5_START = "SHORT_5_START"
    SHORT_5_END = "SHORT_5_END"


class VisualAssetPrompt(BaseModel):
    asset_type: AssetType
    generation_instruction: str = Field(..., description="Prompt for Midjourney / Flux or matplotlib code spec")


class ScriptBlock(BaseModel):
    block_id: int = Field(..., ge=1, description="Sequential integer 1 to N")
    narrative_phase: NarrativePhase
    teleprompter_text_arabic: str = Field(
        ..., min_length=10,
        description="Spoken Egyptian Arabic text (strict street slang prohibition)"
    )
    performance_cue: str = Field(..., description="Acting, pacing, pause, or body gesture directive for Yahya")
    visual_asset_prompt: VisualAssetPrompt
    shorts_extraction_marker: ShortsExtractionMarker = ShortsExtractionMarker.NONE


class VirtualDirectorSetup(BaseModel):
    lighting_schematic: str = Field(
        ...,
        description="Placement and bounce directives for COOPIC speedlite flash umbrellas on tripod stands"
    )
    wardrobe_suggestion: str = Field(..., description="Attire matching the episode mood")
    global_pacing_notes: str = Field(..., description="Overall vocal cadence, pause frequency, and energy for Yahya")


class EpisodeMetadata(BaseModel):
    pitch_id: str = Field(...)
    working_title_arabic: str = Field(..., min_length=5)
    target_duration_minutes: int = Field(25, ge=25, le=30)


class YouTubeChapter(BaseModel):
    timestamp_marker: str = Field(..., description="Timestamp linked to block_id")
    chapter_title_arabic: str = Field(...)


class SEOPublishingPayload(BaseModel):
    youtube_chapters: List[YouTubeChapter] = Field(..., min_length=4)
    suggested_video_tags: List[str] = Field(..., min_length=5)
    scheduled_release_time: Optional[str] = Field(
        "Friday 15:00 Cairo Time",
        description="Default target release schedule"
    )


class ProductionScriptModel(BaseModel):
    schema_version: Literal["1.0"] = "1.0"
    channel: Literal["Hawadeet Business"] = "Hawadeet Business"
    episode_metadata: EpisodeMetadata
    virtual_director_setup: VirtualDirectorSetup
    script_blocks: List[ScriptBlock] = Field(..., min_length=10)
    seo_and_publishing_payload: SEOPublishingPayload
