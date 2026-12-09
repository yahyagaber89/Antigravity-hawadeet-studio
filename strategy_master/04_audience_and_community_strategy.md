# 04. Audience & Community Strategy — Hawadeet Business (حواديت بيزنس)

**Co-Authored By:** `EngagementAgent` (`agents/engagement.py`) + `DidaAgent` (`agents/dida.py`)  
**Playbook Reference:** `.agents/skills/community-debate-and-b2b-crm/SKILL.md`  
**Architecture Baseline:** Hawadeet OS v5 (`specs/hawadeet_v5_architecture.md`)

---

## 1. The Community Funnel (Rented Land -> Owned Land)

YouTube, LinkedIn, and X are **rented distribution platforms**. Hawadeet Business systematically converts passive viewers into **owned executive relationships**:

```
Stage 1: Discovery (Rented)       ──> Sunday Main Episode + 3+2 Weekly Short-Form Ecosystem
Stage 2: Participation (Active)   ──> Wednesday–Friday Socratic Boardroom Debate & Poll
Stage 3: Value Exchange (Lead)    ──> 2-Page Executive Tear-Sheet ("ملخص مجلس الإدارة") via Pinned Comment
Stage 4: Owned Asset (Moat)       ──> «بريد مجلس الإدارة» Newsletter + Executive Telegram/WhatsApp Vault
```

---

## 2. The 2-Page Executive Tear-Sheet & Dual-Purpose Pinned Comment Engine

Implemented deterministically in `tools/skills.py` (`generate_executive_tear_sheet`) and wired into `EngagementAgent.build_executive_tear_sheet_and_pinned_comment()`:

### The 2-Page Executive Tear-Sheet (*ملخص مجلس الإدارة* — `04b_executive_tear_sheet.md`)
- **Page 1 (Case Autopsy & Timeline):** The core paradox, `human_conflict_matrix`, and verified strategic/financial turning points from `CaseDossierModel`.
- **Page 2 (Monday Morning Boardroom Checklist):** The MBA/DBA framework + Dr. Yahya's `boardroom_takeaway_ar` distilled into **3 diagnostic questions** an executive can ask their team on Monday morning.

### The Dual-Purpose Strategic Pinned Comment (`pinned_comment_ar`)
| Section | Content | Strategic Purpose |
| :--- | :--- | :--- |
| **Part A (Top)** | `core_debate_question_ar` Socratic Boardroom Dilemma | Sparks high-IQ executive debate & boosts comment velocity |
| **Part B (Bottom)** | Dual-Path Owned Capture Links: (1) *«بريد مجلس الإدارة»* Executive Newsletter + (2) Executive Telegram/WhatsApp Broadcast Vault | Converts YouTube viewers into owned subscribers with zero friction |

---

## 3. 4-Tier Comment Triage, Socratic Steel-Man Protocol & Pillar 4 Community Shield

Implemented in `EngagementAgent.triage_comment()` and `ENGAGEMENT_SYSTEM_PROMPT`:

| Tier | Comment Type | Handling Protocol | Action / Output |
| :-: | :--- | :--- | :--- |
| **Tier 1** | **Executive Insight & Counter-Thesis** | **Socratic "Steel-Man" Technique** in *عامية المثقفين*: validate business logic, add dossier nuance, ask a follow-up boardroom question | `SOCRATIC_STEEL_MAN_REPLY` |
| **Tier 2** | **Case Requests & Operational Questions** | Mine directly into next week's research & short-form backlog | `EXTRACT_TO_IDEATION_SEED` (`community_pulse.json`) |
| **Tier 3** | **Regional Defamation / Political Bait** | **Pillar 4 Community Shield:** Never validate or name-drop regional Arab companies/politics; pivot to universal global principles | `PILLAR_4_SHIELD_HOLD_OR_PIVOT` |
| **Tier 4** | **Crypto / WhatsApp Spam & Abuse** | Zero public engagement | `REJECT_AND_BLOCK` |

### The "Executive Comment Spotlight" Co-Creation Ritual
Every week, `EngagementAgent.select_spotlight_executive_comment()` selects the **#1 sharpest executive comment or counter-argument** (`spotlight_executive_comment` in `community_pulse.json`) to be featured on-screen in **Friday's Rapid Verdict Short** and in **Tuesday's «بريد مجلس الإدارة» Newsletter**—rewarding C-Suite viewers with intellectual prestige.

---

## 4. «بريد مجلس الإدارة» (Boardroom Briefing) Newsletter & Golden Hour HITL

### The 4-Block Weekly Executive Newsletter Blueprint
1. **Block 1 — Dr. Yahya's Voice-DNA Opening Note:** Personal Monday-morning boardroom reflection anchored in `02b_yahya_voice_dna.json`.
2. **Block 2 — The 2-Page Executive Tear-Sheet Download:** Direct access to `04b_executive_tear_sheet.md` / PDF.
3. **Block 3 — This Week's Boardroom Dilemma Poll:** Live link to Wednesday's Socratic debate.
4. **Block 4 — Last Week's `spotlight_executive_comment`:** Celebrating the sharpest reader/viewer insight.

### Sunday Golden Hour Community HITL (`DidaAgent` + `EngagementAgent`)
During the critical **First 60–120 Minutes** after Sunday's Main Episode launch:
- `EngagementAgent` drafts 5 Socratic Steel-Man replies + the Dual-Purpose Pinned Comment (`5` replies, `3` ideation seeds).
- `DidaAgent` sends the drafted replies + Pinned Comment to Dr. Yahya on Telegram for **1-tap HITL approval** before `YouTubeClient` / `post_youtube_reply()` publishes live.

---

## 5. Weekly Community Operations Rhythm

| Window | Owner | Action | Output Artifact |
| :--- | :--- | :--- | :--- |
| **Sunday +0h to +2h** | `EngagementAgent` + `DidaAgent` | Golden Hour HITL approval -> post 5 Steel-Man replies + Dual-Purpose Pinned Comment | `04b_executive_tear_sheet.md` + live replies |
| **Tuesday** | `EngagementAgent` + `CMOAgent` | Publish 4-Block *«بريد مجلس الإدارة»* Newsletter | Owned subscriber conversion |
| **Wednesday 13:00** | `EngagementAgent` + `CMOAgent` | Launch Boardroom Debate Poll across YouTube, LinkedIn, and X | `boardroom_inquiry` payload |
| **Friday 15:00** | `CMOAgent` | Publish Rapid Verdict Short featuring `spotlight_executive_comment` | Vertical Short + debate recap |
| **Sunday (`STATE_0`)** | `EngagementAgent` | Mine Tier 2 comments & select `spotlight_executive_comment` | `.specify/community_pulse.json` |

---

## 6. Community Health KPIs & Code Bindings

- **Golden Hour Response Rate:** `100%` of Tier 1 executive comments replied to within 2 hours of Sunday launch.
- **Subscriber Conversion Rate:** `15–20` new subscribers per `1,000` views (`sub_conversion_per_1k`).
- **Pillar 4 Shield Compliance:** `0` regional Arab defamation/political bait engagements in public replies.
- **Code Bindings:** `agents/engagement.py` (`EngagementAgent`, `triage_comment`, `select_spotlight_executive_comment`), `tools/skills.py` (`generate_executive_tear_sheet`), `.specify/community_pulse.json`, `.specify/04b_executive_tear_sheet.md`.

---

## 7. Socratic "Steel-Man" Reply Examples & Golden Hour HITL Checklist

### Steel-Man Reply Pattern (*عامية المثقفين*)
| Viewer Comment (Tier 1) | Weak Generic Reply (Banned) | Steel-Man Executive Reply (Required) |
| :--- | :--- | :--- |
| *"بس التوسع السريع كان ضروري عشان حصة السوق"* | *"شكراً لرأيك يا فندم"* | *"نقطة ذكية جداً — فعلاً في أسواق الشبكات السرعة بتفرق، بس الأرقام في ملف SEC بتوضح إن تكلفة الاستحواذ فضلت أعلى من العائد. تفتكر إيه المؤشر اللي كان المفروض يوقفهم بدري؟"* |

### Sunday Golden Hour HITL Checklist (`DidaAgent` -> Telegram)
- [ ] **Step 1:** `EngagementAgent.build_executive_tear_sheet_and_pinned_comment()` generates `04b_executive_tear_sheet.md` + `pinned_comment_ar`.
- [ ] **Step 2:** `EngagementAgent.triage_comment()` classifies incoming comments into Tiers 1–4 (blocking Tier 4, shielding Tier 3).
- [ ] **Step 3:** `DidaAgent` sends 5 drafted Steel-Man replies + Dual-Purpose Pinned Comment to Dr. Yahya on Telegram for 1-tap approval.
- [ ] **Step 4:** Approved replies publish via `YouTubeClient` / `post_youtube_reply()` within 120 minutes of launch.
- [ ] **Step 5:** `EngagementAgent.write_community_pulse()` persists `spotlight_executive_comment` for Tuesday's *«بريد مجلس الإدارة»* and Friday's Rapid Verdict Short.
