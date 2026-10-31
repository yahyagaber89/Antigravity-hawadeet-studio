# Data Model & Entity Specifications: Autonomous Executive C-Suite Network

**Feature Branch**: `003-executive-csuite`  
**Date**: 2026-10-31  
**Status**: Completed  
**References**: [spec.md](./spec.md) | [research.md](./research.md)

---

## 1. High-Level Entity Relationship Diagram

```mermaid
erDiagram
    FOUNDER_YAHYA ||--o{ SYSTEM_ROUTING_COMMAND : sends_via_dida
    DIDA ||--|| WHATSAPP_MESSAGE_PAYLOAD : synthesizes
    DIDA ||--o{ SYSTEM_ROUTING_COMMAND : dispatches

    CDO ||--|| ANALYTICS_PAYLOAD : generates
    CDO ||--|| EXECUTIVE_DASHBOARD : formats
    CSO ||--|| STRATEGIC_ROADMAP : formulates
    CSO }o--|| ANALYTICS_PAYLOAD : consumes_kaizen

    GUARDIAN ||--|| COMPLIANCE_AUDIT_REPORT : generates
    GUARDIAN }o--|| PRODUCTION_SCRIPT : audits

    CMO ||--|| MARKETING_CALENDAR : schedules
    CMO ||--|| COMPETITOR_MARKETING_REPORT : analyzes
    CMO }o--|| PRODUCTION_SCRIPT : atomizes

    ENGAGEMENT ||--|| COMMUNITY_PULSE : aggregates
    ENGAGEMENT ||--o{ DRAFTED_REPLY : drafts_for_dida
    ENGAGEMENT ||--o{ IDEATION_SEED : routes_to_ideation

    MONETIZATION ||--|| MONETIZATION_CAMPAIGN : builds
    MONETIZATION }o--|| ANALYTICS_PAYLOAD : embeds_data
```

---

## 2. Entity Definitions & Schema Specifications

### 2.1 StrategicRoadmap (`strategic_roadmap.json`)
**Author**: CSO Agent  
**Consumers**: Ideation Agent, Scriptwriter, Director, Executive Orchestrator

- **`schema_version`** (`string`, enum: `["1.0"]`): Contract version.
- **`quarter`** (`string`, pattern: `^Q[1-4]-[0-9]{4}$`): Target planning quarter (e.g., `Q1-2027`).
- **`season_theme`** (`string`): The active thematic direction for Hawadeet Business (e.g., *"Corporate Governance & Capital Allocation Fractures"*).
- **`societal_value_assessment`** (`object`):
  - `north_star_educational_thesis`: How this roadmap empowers Arab youth.
  - `target_skills_developed`: Analytical skills, strategic mindset, financial literacy.
- **`upcoming_strategic_initiatives`** (`array` of objects, min: 2, max: 3):
  - `initiative_id`: Unique identifier (`INIT-YYYY-XX`).
  - `category`: Enum (`Strategic Partnership`, `Offline/Educational Expansion`, `Format Innovation`).
  - `target_partner_or_entity`: Target company or institution (e.g., Thndr, Paymob, AUC).
  - `strategic_objective`: Actionable business and reach objective.
- **`quarterly_okrs_and_revenue_targets`** (`object`):
  - `audience_growth_okr`: Target subscribers, view velocity, retention benchmarks.
  - `societal_reach_okr`: Unique student and professional reach metrics.
  - `annual_revenue_target_usd`: Quantified revenue milestone.
- **`the_kaizen_directive`** (`object`):
  - `diagnosed_retention_issue`: Specific timestamp or pacing issue identified by CDO.
  - `scriptwriter_micro_optimization`: Narrative directive to eliminate drop-off.
  - `director_asset_optimization`: Visual, camera punch-in, or graphic cue adjustment.
- **`the_differentiation_play`** (`object`):
  - `macro_competitor_evaluated`: Peer channel analyzed (Al-Daheeh, Droos Online, AJ+, etc.).
  - `observed_format_limitation`: Pacing or depth gap identified in competitor format.
  - `our_blue_ocean_advantage`: How Hawadeet Business uniquely captures audience attention.
- **`innovation_experiment`** (`object`):
  - `experiment_name`: 20% innovation lab concept.
  - `hypothesis`: Expected retention or viral gain.
  - `execution_parameters`: Safe testing framework across upcoming videos.

---

### 2.2 AnalyticsPayload (`analytics_payload.json`)
**Author**: CDO Agent  
**Consumers**: CSO Agent, Monetization Agent, Dida

- **`reporting_period`** (`string`): ISO YYYY-MM period.
- **`channel_kpis`** (`object`):
  - `click_through_rate_percent`: Overall channel CTR (0-100%).
  - `average_view_duration_seconds`: AVD in seconds.
  - `average_percentage_viewed`: APV percentage.
  - `subscriber_conversion_rate`: Conversions per 1,000 views.
- **`retention_drop_off_diagnostics`** (`array` of objects):
  - `video_id`: YouTube video identifier.
  - `timestamp_marker`: Exact time of drop-off (e.g., `10:15`).
  - `percentage_drop`: Relative drop magnitude.
  - `content_phase_at_drop`: Script section (Hook, Genesis, Core Arc, Resolution, Masterclass).
- **`macro_competitor_benchmarks`** (`array` of objects):
  - `competitor_name`: Name of channel.
  - `monthly_view_velocity`: Estimated monthly views.
  - `subscriber_growth_rate`: Monthly percentage growth.
  - `format_style`: Deep-dive vs. rapid breakdown.
- **`format_topic_correlations`** (`array` of objects):
  - `topic_cluster`: e.g., Local Egyptian Startups vs. Global Tech Monopolies.
  - `relative_retention_differential`: Statistical delta (e.g., `+14.8%`).

---

### 2.3 ComplianceAuditReport (`compliance_audit_report.json`)
**Author**: The Guardian Agent  
**Consumers**: Scriptwriter, Virtual Director, Executive Orchestrator

- **`script_id`** (`string`): Associated production script ID.
- **`audit_timestamp`** (`string`): ISO 8601 UTC timestamp.
- **`approved`** (`boolean`): Master gate approval flag (`true` to film, `false` to block).
- **`societal_value_passed`** (`boolean`): Conformance to Constitution North Star.
- **`defamation_flags`** (`array` of objects):
  - `block_id`: Target script block.
  - `flagged_text`: Actionable text containing legal exposure.
  - `risk_level`: Enum (`High`, `Medium`, `Low`).
  - `neutralized_rewrite`: Factual, regulatory-grounded replacement prose.
  - `verified_regulatory_source`: URL or citation to SEC/EGX disclosure.
- **`fair_use_audit`** (`object`):
  - `all_broll_open_source`: Boolean verifying zero commercial stock requests (Law 2).
  - `founder_portraits_static_slideshow`: Boolean verifying zero artificial face animation.
- **`mandatory_edits`** (`array` of strings): Directives that must be applied before recording.

---

### 2.4 DidaCommunications (`whatsapp_message_payload.md` & `system_routing_command.json`)
**Author**: Dida Agent  
**Consumers**: Founder (Yahya mobile chat) & Studio Orchestrator

#### SystemRoutingCommand (`system_routing_command.json`)
- **`command_id`** (`string`): UUID or unique routing sequence.
- **`timestamp`** (`string`): ISO 8601 UTC.
- **`source_input`** (`string`): Raw text or transcribed voice note from Yahya.
- **`target_agent`** (`string`, enum: `["CSO", "CDO", "Guardian", "CMO", "Engagement", "Monetization", "Orchestrator"]`).
- **`action`** (`string`, enum: `["UPDATE_PARAMETERS", "TRIGGER_PIPELINE", "APPROVE_GATE", "REJECT_GATE", "REQUEST_BRIEFING"]`).
- **`payload_parameters`** (`object`): Key-value parameters passed to the target agent.

#### WhatsAppMessagePayload (`whatsapp_message_payload.md`)
- Single markdown message containing:
  - Header with status emoji (📊, 🚨, ✅, 🎬).
  - High-level metric summary (3 bullet points max).
  - Clear, bold decision prompt (e.g., **"هل أعتمد موضوع الموسم الجديد؟"**).

---

### 2.5 MarketingCalendar (`marketing_calendar.json`)
**Author**: CMO Agent  
**Consumers**: Publishing Agent, Social Automation Schedulers

- **`campaign_week`** (`string`): YYYY-WW format.
- **`main_episode_title`** (`string`): Associated YouTube documentary title.
- **`social_campaigns`** (`array` of objects):
  - **`platform`** (`string`, enum: `["LinkedIn", "X_Twitter", "Facebook", "Instagram", "Newsletter"]`).
  - **`post_format`** (`string`, enum: `["5_Slide_Carousel", "Thread", "Video_Teaser", "Deep_Dive_Essay"]`).
  - **`content_copy`** (`string`): Exact post text, thread tweets, or carousel slide outlines.
  - **`hashtags`** (`array` of strings): Optimized platform hashtags.
  - **`scheduled_timestamp`** (`string`): ISO 8601 UTC synchronized with matching YouTube short.
  - **`related_short_id`** (`string`, optional): `SHORT_1` through `SHORT_5`.

---

### 2.6 CommunityPulse (`community_pulse.json`)
**Author**: Engagement Agent  
**Consumers**: CDO Agent, Ideation Agent, Dida (for 1-click approval)

- **`reporting_window`** (`string`): Date range analyzed.
- **`sentiment_overview`** (`object`):
  - `percentages`: `{ "Inspired": 45, "Debating": 30, "Confused": 18, "Requesting": 7 }`.
  - `dominant_community_topic`: Core debate theme.
- **`drafted_replies`** (`array` of objects, length: 10-15):
  - `comment_id`: Platform comment identifier.
  - `platform`: YouTube, TikTok, LinkedIn.
  - `commenter_name`: User handle.
  - `commenter_text`: Original user question or praise.
  - `draft_reply_arabic`: Warm, intelligent mentor reply in Egyptian Arabic (عامية راقية).
  - `approved`: Boolean (defaults to false until Yahya 1-click approval).
- **`ideation_seeds`** (`array` of objects, length: 3):
  - `seed_id`: Unique identifier (`SEED-01`).
  - `extracted_from_debate`: The viewer question or misunderstanding.
  - `suggested_short_concept`: Pitch for upcoming 45-60s weekday short.

---

### 2.7 MonetizationCampaign (`monetization_campaign.json`)
**Author**: Monetization Agent  
**Consumers**: Founder (Yahya), CMO Agent

- **`campaign_id`** (`string`): `MONET-YYYY-WW`.
- **`target_leads`** (`array` of objects, length: 5):
  - `company_name`: Target enterprise (e.g., Paymob, Tabby, Thndr).
  - `industry`: Enterprise Tech / Fintech / B2B SaaS.
  - `decision_maker_title`: e.g., Chief Marketing Officer / VP Growth.
  - `sponsorship_fit_rationale`: Strategic alignment with Hawadeet Business audience.
- **`outreach_emails`** (`array` of objects, length: 5):
  - `recipient_company`: Target company name.
  - `subject_line`: Punchy, data-backed B2B subject line.
  - `email_body`: Personalized pitch weaving in CDO view velocity and audience demographics.
- **`consulting_cta`** (`object`):
  - `target_platform`: LinkedIn.
  - `cta_text`: Direct advisory funnel copy for Yahya's Digital Transformation practice.

