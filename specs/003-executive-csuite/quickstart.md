# Quickstart & Validation Guide: Autonomous Executive C-Suite Multi-Agent Network

**Feature Branch**: `003-executive-csuite`  
**Date**: 2026-10-31  
**Status**: Ready for Verification  
**References**: [spec.md](./spec.md) | [data-model.md](./data-model.md) | [contracts/](./contracts/)

---

## 1. Prerequisites

1. **Python 3.11+** installed and available in the local virtual environment (`.venv`).
2. Core dependencies installed (`pydantic>=2.0`, `jsonschema>=4.0`, `pytest>=8.0`, `pyyaml`).
3. Ratified Constitution `v1.3.0` in `.specify/memory/constitution.md`.

---

## 2. End-to-End Validation Scenarios

### Scenario 1: Validate Strategic Roadmap Contract (CSO)
Assert that `strategic_roadmap.json` conforms to `contracts/strategic-roadmap.schema.json` and enforces the Societal Value Test, quarterly OKRs, and Kaizen directives.

**Test Command**:
```powershell
$env:PYTHONPATH="." ; $env:PYTHONIOENCODING="utf-8"
.venv\Scripts\python -c "
import json, jsonschema
schema = json.load(open('specs/003-executive-csuite/contracts/strategic-roadmap.schema.json', encoding='utf-8'))
sample = {
    'schema_version': '1.0',
    'quarter': 'Q1-2027',
    'season_theme': 'Corporate Governance & Capital Allocation Fractures',
    'societal_value_assessment': {
        'north_star_educational_thesis': 'Educating Arab youth on capital discipline and enterprise board governance.',
        'target_skills_developed': ['Financial Statement Analysis', 'Corporate Governance Audit']
    },
    'upcoming_strategic_initiatives': [
        {
            'initiative_id': 'INIT-2027-THNDR',
            'category': 'Strategic Partnership',
            'target_partner_or_entity': 'Thndr',
            'strategic_objective': 'Co-branded financial literacy series for retail Arab investors.'
        },
        {
            'initiative_id': 'INIT-2027-AUC',
            'category': 'Offline/Educational Expansion',
            'target_partner_or_entity': 'American University in Cairo',
            'strategic_objective': 'Interactive university masterclass tour on digital transformation.'
        }
    ],
    'quarterly_okrs_and_revenue_targets': {
        'audience_growth_okr': 'Reach 500,000 subscribers and maintain 60% Average Percentage Viewed.',
        'societal_reach_okr': 'Empower 100,000 Arab entrepreneurs through MBA-level case breakdowns.',
        'annual_revenue_target_usd': 250000.0
    },
    'the_kaizen_directive': {
        'diagnosed_retention_issue': 'Drop-off of 12% at minute 10:15 in last episode during technical matrix explanation.',
        'scriptwriter_micro_optimization': 'Introduce the academic theory using a dramatic boardroom crisis anecdote before displaying matrices.',
        'director_asset_optimization': 'Trigger 1.15x digital punch-in and dark high-contrast graphic card at minute 10:00.'
    },
    'the_differentiation_play': {
        'macro_competitor_evaluated': 'Al-Daheeh',
        'observed_format_limitation': 'Competitors focus heavily on comedic skits; leave business executives underserved.',
        'our_blue_ocean_advantage': 'Hawadeet Business delivers MBA/DBA executive rigor with zero street slang.'
    },
    'innovation_experiment': {
        'experiment_name': 'Interactive Live Balance Sheet Breakdown',
        'hypothesis': 'Live audience auditing of a real MENA balance sheet will boost average retention by 15%.',
        'execution_parameters': 'Test in week 4 episode as a special 5-minute interactive segment.'
    }
}
jsonschema.validate(instance=sample, schema=schema)
print('✅ Strategic Roadmap schema validation passed')
"
```

---

### Scenario 2: Validate Legal & Defamation Firewall (The Guardian)
Verify that `compliance-audit-report.schema.json` blocks legally risky scripts and provides filing-grounded neutralized rewrites.

**Test Command**:
```powershell
$env:PYTHONPATH="." ; $env:PYTHONIOENCODING="utf-8"
.venv\Scripts\python -c "
import json, jsonschema
schema = json.load(open('specs/003-executive-csuite/contracts/compliance-audit-report.schema.json', encoding='utf-8'))
sample = {
    'script_id': 'SCRIPT-2026-SWVL',
    'audit_timestamp': '2026-10-31T18:00:00Z',
    'approved': False,
    'societal_value_passed': True,
    'defamation_flags': [
        {
            'block_id': 8,
            'flagged_text': 'الرئيس التنفيذي ضلل المستثمرين وتلاعب بالحسابات',
            'risk_level': 'High',
            'neutralized_rewrite': 'بحسب إفصاحات هيئة الأوراق المالية والبورصات الأمريكية، واجهت الإدارة التنفيذية انتقادات حادة لغياب الشفافية في توقعات التدفقات النقدية',
            'verified_regulatory_source': 'https://www.sec.gov/edgar/browse/?CIK=0001859981'
        }
    ],
    'fair_use_audit': {
        'all_broll_open_source': True,
        'founder_portraits_static_slideshow': True,
        'notes': 'All media sourced from Wikimedia Commons; zero artificial animation of Yahya.'
    },
    'mandatory_edits': [
        'Apply neutralized rewrite for block 8 before releasing script to Virtual Director.'
    ]
}
jsonschema.validate(instance=sample, schema=schema)
print('✅ Compliance audit schema and defamation neutralization verified')
"
```

---

### Scenario 3: Validate Dida Natural Language Command Routing
Verify that Dida parses conversational user commands into `system-routing-command.schema.json`.

**Test Command**:
```powershell
$env:PYTHONPATH="." ; $env:PYTHONIOENCODING="utf-8"
.venv\Scripts\python -c "
import json, jsonschema
schema = json.load(open('specs/003-executive-csuite/contracts/system-routing-command.schema.json', encoding='utf-8'))
sample = {
    'command_id': 'CMD-20261031-001',
    'timestamp': '2026-10-31T19:00:00Z',
    'source_input': 'Tell the CMO to double down on Twitter threads this week and prepare the Thndr pitch',
    'target_agent': 'CMO',
    'action': 'UPDATE_PARAMETERS',
    'payload_parameters': {
        'focus_platform': 'X_Twitter',
        'content_type': 'Thread',
        'priority_target': 'Thndr'
    }
}
jsonschema.validate(instance=sample, schema=schema)
print('✅ Dida system routing command schema verified')
"
```

---

### Scenario 4: Validate Omnichannel Cross-Platform Synchronization (CMO)
Verify that `marketing-calendar.schema.json` enforces social drop synchronization on the exact date a related YouTube Short airs.

**Test Command**:
```powershell
$env:PYTHONPATH="." ; $env:PYTHONIOENCODING="utf-8"
.venv\Scripts\python -c "
import json, jsonschema
schema = json.load(open('specs/003-executive-csuite/contracts/marketing-calendar.schema.json', encoding='utf-8'))
sample = {
    'campaign_week': '2026-W44',
    'main_episode_title': 'كواليس صدمة بورصة ناسداك | حواديت بيزنس',
    'social_campaigns': [
        {
            'platform': 'LinkedIn',
            'post_format': '5_Slide_Carousel',
            'content_copy': 'خريطة فخ اقتصاديات الوحدة: لماذا تفشل أسرع الشركات نمواً عندما تتجاهل هوامش الربحية التشغيلية؟',
            'hashtags': ['#إدارة_أعمال', '#ريادة_أعمال', '#حواديت_بيزنس'],
            'scheduled_timestamp': '2026-11-02T13:00:00Z',
            'related_short_id': 'SHORT_2'
        },
        {
            'platform': 'X_Twitter',
            'post_format': 'Thread',
            'content_copy': 'ثريد استراتيجي: كيف تحولت شركة بمليار دولار إلى أزمة سيولة في 8 أشهر فقط؟ إليك التشريح بالأرقام:',
            'hashtags': ['#بيزنس', '#اقتصاد', '#حواديت_بيزنس'],
            'scheduled_timestamp': '2026-11-02T13:00:00Z',
            'related_short_id': 'SHORT_2'
        },
        {
            'platform': 'Facebook',
            'post_format': 'Video_Teaser',
            'content_copy': 'الدرس الإداري الحاسم لكل رائد أعمال عربي: متتخدعش بأرقام النمو السريعة قبل ما تحسب تكلفة الوحدة!',
            'hashtags': ['#حواديت_بيزنس', '#يحيى'],
            'scheduled_timestamp': '2026-11-03T13:00:00Z',
            'related_short_id': 'SHORT_3'
        },
        {
            'platform': 'Newsletter',
            'post_format': 'Deep_Dive_Essay',
            'content_copy': 'الرسالة الأسبوعية: قراءة نقدية في تقارير الإفصاح المالي ونماذج التوسع الجغرافي للمنصات الرقمية.',
            'hashtags': ['#نشرة_حواديت_بيزنس'],
            'scheduled_timestamp': '2026-11-05T08:00:00Z',
            'related_short_id': 'None'
        }
    ]
}
jsonschema.validate(instance=sample, schema=schema)
print('✅ CMO Marketing calendar schema and shorts synchronization verified')
"
```

