---
name: "forensic-and-historical-research"
description: "Multi-Dimensional Documentary Research Playbook combining strategic/historical case narratives (HBR, biographies, market-share battles, Wikipedia timelines) with supporting financial, SEC EDGAR, and stock market proof."
---

# Forensic & Historical Research Playbook

## 1. Multi-Dimensional Evidence Architecture
Hawadeet Business documentaries are **investigative strategic stories**, not dry accounting spreadsheets. Every `02_case_dossier.json` must synthesize **two complementary pillars**:

1. **Pillar A — Strategic & Historical Narrative (`fetch_global_business_and_financial_sources`)**:
   - **Historical Timeline & Turning Points:** Founding context, early market battles, internal memos, cultural shifts, and boardroom power dynamics (via Wikipedia MediaWiki API, archival press, founder biographies, and HBR case summaries).
   - **Protagonists & Antagonists:** Named decision-makers, their incentives, strategic bets, and blind spots.
   - **Academic / Management Lens:** Explicit mapping to MBA/DBA frameworks (Porter's Five Forces, Mintzberg's Schools, Christensen's Innovator's Dilemma, Unit Economics, Agency Theory).

2. **Pillar B — Supporting Financial & Market Proof**:
   - **SEC EDGAR (`scrape_sec_edgar`):** 10-K, 20-F, 8-K, S-1 filings and footnote disclosures used as concrete documentary evidence.
   - **Market Trajectory (`fetch_stock_history`):** Peak vs. trough valuations, market-share shifts, operating burn, and margin deltas via `yfinance`.
   - **Zero-Hallucination Discipline:** Every dollar figure, percentage, and date must trace to a named filing, investor report, or verified archival source.

---

## 2. Anti-Duplication Micro-Content Extraction Zones
Every dossier prepares 5 distinct, non-overlapping short-form extraction zones (`verify_micro_content_anti_duplication`):
1. `short_1_hook_catalyst` — The opening paradox / cognitive dissonance shock.
2. `short_2_catchy_conflict` — The boardroom clash or operational turning point.
3. `short_3_strategic_recommendation` — The decisive executive rule for leaders.
4. `short_4_theory_simplified` — The academic framework explained via an everyday Egyptian analogy.
5. `short_5_trend_reflection` — Why this historical lesson matters in global business today.

---

## 3. Gate 2 Preparation (Founder Voice-Note Prompt)
Output a concise **5-bullet Arabic executive summary** of the dossier so `DidaAgent` can collect Dr. Yahya's 2–3 minute `.ogg` voice note before scriptwriting begins.
