"""Pydantic v2 Data Models for Autonomous Executive C-Suite Multi-Agent Network.

Models:
1. SystemRoutingCommand (Dida)
2. StrategicRoadmap (CSO)
3. AnalyticsPayload (CDO)
4. ComplianceAuditReport (The Guardian)
5. MarketingCalendar (CMO)
6. CommunityPulse (Engagement Agent)
7. MonetizationCampaign (Monetization Agent)
"""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


# ==========================================
# 1. Dida: System Routing Command
# ==========================================
class SystemRoutingCommand(BaseModel):
    command_id: str = Field(..., description="Unique command ID e.g. CMD-20261031-001")
    timestamp: str = Field(..., description="ISO 8601 UTC timestamp")
    source_input: str = Field(..., description="Original text or transcribed voice note from founder")
    target_agent: Literal["CSO", "CDO", "Guardian", "CMO", "Engagement", "Monetization", "Orchestrator"]
    action: Literal["UPDATE_PARAMETERS", "TRIGGER_PIPELINE", "APPROVE_GATE", "REJECT_GATE", "REQUEST_BRIEFING"]
    payload_parameters: Dict[str, Any] = Field(default_factory=dict)


# ==========================================
# 2. CSO: Strategic Roadmap
# ==========================================
class StrategicInitiative(BaseModel):
    initiative_id: str
    category: Literal["Strategic Partnership", "Offline/Educational Expansion", "Format Innovation"]
    target_partner_or_entity: str
    strategic_objective: str


class SocietalValueAssessment(BaseModel):
    north_star_educational_thesis: str
    target_skills_developed: List[str]


class QuarterlyOKRs(BaseModel):
    audience_growth_okr: str
    societal_reach_okr: str
    annual_revenue_target_usd: float


class KaizenDirective(BaseModel):
    diagnosed_retention_issue: str
    scriptwriter_micro_optimization: str
    director_asset_optimization: str


class DifferentiationPlay(BaseModel):
    macro_competitor_evaluated: str
    observed_format_limitation: str
    our_blue_ocean_advantage: str


class InnovationExperiment(BaseModel):
    experiment_name: str
    hypothesis: str
    execution_parameters: str


class StrategicRoadmap(BaseModel):
    schema_version: str = Field(default="1.0")
    quarter: str = Field(..., pattern=r"^Q[1-4]-[0-9]{4}$")
    season_theme: str
    societal_value_assessment: SocietalValueAssessment
    upcoming_strategic_initiatives: List[StrategicInitiative] = Field(..., min_length=2, max_length=3)
    quarterly_okrs_and_revenue_targets: QuarterlyOKRs
    the_kaizen_directive: KaizenDirective
    the_differentiation_play: DifferentiationPlay
    innovation_experiment: InnovationExperiment


# ==========================================
# 3. CDO: Analytics Payload
# ==========================================
class ChannelKPIs(BaseModel):
    click_through_rate_percent: float = Field(..., ge=0.0, le=100.0)
    average_view_duration_seconds: int = Field(..., ge=0)
    average_percentage_viewed: float = Field(..., ge=0.0, le=100.0)
    subscriber_conversion_rate: float = Field(..., ge=0.0)


class RetentionDropDiagnostic(BaseModel):
    video_id: str
    timestamp_marker: str
    percentage_drop: float
    content_phase_at_drop: Literal["The Hook", "The Genesis", "The Core Arc", "The Resolution", "The Masterclass"]


class MacroCompetitorBenchmark(BaseModel):
    competitor_name: str
    monthly_view_velocity: int
    subscriber_growth_rate: float
    format_style: Literal["Deep-Dive Masterclass", "Rapid Breakdown", "Editorial Essay"]


class FormatCorrelation(BaseModel):
    topic_cluster: str
    relative_retention_differential: str


class AnalyticsPayload(BaseModel):
    reporting_period: str
    channel_kpis: ChannelKPIs
    retention_drop_off_diagnostics: List[RetentionDropDiagnostic]
    macro_competitor_benchmarks: List[MacroCompetitorBenchmark]
    format_topic_correlations: List[FormatCorrelation]


# ==========================================
# 4. The Guardian: Compliance Audit Report
# ==========================================
class DefamationFlag(BaseModel):
    block_id: int
    flagged_text: str
    risk_level: Literal["High", "Medium", "Low"]
    neutralized_rewrite: str
    verified_regulatory_source: str


class FairUseAudit(BaseModel):
    all_broll_open_source: bool
    founder_portraits_static_slideshow: bool
    notes: Optional[str] = None


class ComplianceAuditReport(BaseModel):
    script_id: str
    audit_timestamp: str
    approved: bool
    societal_value_passed: bool
    defamation_flags: List[DefamationFlag] = Field(default_factory=list)
    fair_use_audit: FairUseAudit
    mandatory_edits: List[str] = Field(default_factory=list)


# ==========================================
# 5. CMO: Marketing Calendar
# ==========================================
class SocialPost(BaseModel):
    platform: Literal["LinkedIn", "X_Twitter", "Facebook", "Instagram", "Newsletter"]
    post_format: Literal["5_Slide_Carousel", "Thread", "Video_Teaser", "Deep_Dive_Essay"]
    content_copy: str
    hashtags: List[str] = Field(default_factory=list)
    scheduled_timestamp: str
    related_short_id: Optional[str] = None


class MarketingCalendar(BaseModel):
    campaign_week: str = Field(..., pattern=r"^[0-9]{4}-W[0-9]{2}$")
    main_episode_title: str
    social_campaigns: List[SocialPost]


# ==========================================
# 6. Engagement: Community Pulse
# ==========================================
class SentimentOverview(BaseModel):
    inspired_percent: float = Field(..., ge=0.0, le=100.0)
    debating_percent: float = Field(..., ge=0.0, le=100.0)
    confused_percent: float = Field(..., ge=0.0, le=100.0)
    requesting_percent: float = Field(..., ge=0.0, le=100.0)
    dominant_community_topic: str


class DraftedReply(BaseModel):
    comment_id: str
    platform: Literal["YouTube", "TikTok", "LinkedIn", "Instagram"]
    commenter_name: str
    commenter_text: str
    draft_reply_arabic: str = Field(..., min_length=10)
    approved: bool = False


class IdeationSeed(BaseModel):
    seed_id: str
    extracted_from_debate: str
    suggested_short_concept: str


class CommunityPulse(BaseModel):
    reporting_window: str
    sentiment_overview: SentimentOverview
    drafted_replies: List[DraftedReply] = Field(..., min_length=5, max_length=20)
    ideation_seeds: List[IdeationSeed] = Field(..., min_length=3, max_length=5)


# ==========================================
# 7. Monetization: Monetization Campaign
# ==========================================
class TargetLead(BaseModel):
    company_name: str
    industry: str
    decision_maker_title: str
    sponsorship_fit_rationale: str


class OutreachEmail(BaseModel):
    recipient_company: str
    subject_line: str
    email_body_embedding_cdo_stats: str = Field(..., min_length=50)


class ConsultingCTA(BaseModel):
    target_platform: Literal["LinkedIn", "Newsletter", "YouTube_Pinned_Comment"]
    cta_text: str = Field(..., min_length=20)


class MonetizationCampaign(BaseModel):
    campaign_id: str = Field(..., pattern=r"^MONET-[0-9]{4}-W[0-9]{2}$")
    target_leads: List[TargetLead] = Field(..., min_length=3, max_length=10)
    outreach_emails: List[OutreachEmail] = Field(..., min_length=3, max_length=10)
    consulting_cta: ConsultingCTA
