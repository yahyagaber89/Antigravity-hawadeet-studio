"""Pydantic v2 model definitions for CaseDossier and 5 micro-content zones."""

from typing import Any, Dict, List
from pydantic import BaseModel, Field, HttpUrl


class ExecutiveSummary(BaseModel):
    paradox_mystery: str = Field(..., min_length=20, description="2-3 sentence counter-intuitive opening paradox")
    thesis: str = Field(..., min_length=20, description="How the case illustrates the academic framework")


class ProtagonistAntagonist(BaseModel):
    name: str = Field(..., min_length=2)
    role: str = Field(..., min_length=2)
    profile_or_dynamic: str = Field(..., min_length=10, description="Psychological biases or executive dynamics")


class QuantitativeFinancialProof(BaseModel):
    peak_valuation_or_revenue: str = Field(..., description="Peak number and year from audited filings")
    trough_valuation_or_revenue: str = Field(..., description="Trough number or acquisition price and year")
    key_metric_shift: str = Field(..., description="Quantified market shift or margin change")
    filing_citations: List[str] = Field(..., min_length=1, description="SEC, EGX, or audited disclosure links")


class ChronologicalTimeline(BaseModel):
    phase_1_genesis: List[str] = Field(..., min_length=2, description="Founding conditions and early strategy")
    phase_2_core_arc: List[str] = Field(..., min_length=3, description="Friction points linked to academic theory")
    phase_3_resolution: List[str] = Field(..., min_length=2, description="Fallout, turnaround, or bankruptcy")


class MicroContentExtractionZones(BaseModel):
    short_1_hook_catalyst: str = Field(
        ..., min_length=20,
        description="In-episode: Episode opening paradox, mystery, or shocking metric"
    )
    short_2_catchy_conflict: str = Field(
        ..., min_length=20,
        description="In-episode: Disastrous strategic blunder, boardroom fight, or friction point"
    )
    short_3_strategic_recommendation: str = Field(
        ..., min_length=20,
        description="In-episode: Distilled managerial takeaway from the Masterclass"
    )
    short_4_theory_simplified: str = Field(
        ..., min_length=20,
        description="Bespoke on-set take: Framework translated into plain Arabic with a simple metaphor"
    )
    short_5_trend_reflection: str = Field(
        ..., min_length=20,
        description="Bespoke on-set take: Reflection connecting framework to a modern business trend"
    )


class FrameworkApplicationMasterclass(BaseModel):
    primary_hook: str = Field(..., min_length=10, description="Episode watch-through motivation hook")
    theory_breakdown: str = Field(..., min_length=20, description="Formal academic theory definition")
    case_application: str = Field(..., min_length=20, description="Exact causal explanation connecting theory and events")
    second_hook: str = Field(..., min_length=10, description="Mid-episode viral sharing hook")
    actionable_takeaway: str = Field(..., min_length=20, description="Smart entrepreneurial guidance for Arab professionals")


class VerifiedSource(BaseModel):
    title: str = Field(...)
    url: HttpUrl = Field(...)


class CaseDossierModel(BaseModel):
    pitch_id: str = Field(...)
    company_or_case_study: str = Field(..., min_length=2)
    core_theory_or_framework: str = Field(..., min_length=5)
    executive_summary: ExecutiveSummary
    key_protagonists_and_antagonists: List[ProtagonistAntagonist] = Field(..., min_length=2)
    quantitative_financial_proof: QuantitativeFinancialProof
    chronological_timeline: ChronologicalTimeline
    micro_content_extraction_zones: MicroContentExtractionZones
    framework_application_masterclass: FrameworkApplicationMasterclass
    verified_sources: List[VerifiedSource] = Field(..., min_length=2)
    executive_5_bullets_ar: List[str] = Field(default_factory=list, description="5 executive Arabic bullet takeaways")
    core_debate_question_ar: str = Field(default="", description="Socratic boardroom debate question in Arabic")
    dramatic_plot_twists: List[str] = Field(default_factory=list, description="Key narrative turning points and plot twists")
    lessons_learned_ar: List[str] = Field(default_factory=list, description="Executive lessons learned in Arabic")
    linked_reel_articles: List[Dict[str, Any]] = Field(default_factory=list, description="Paired thematic reel seeds/articles")
    human_conflict_matrix: Dict[str, str] = Field(
        default_factory=dict,
        description="Human protagonist, psychological blind spot, opposing rival/faction, and decisive boardroom turning point",
    )
