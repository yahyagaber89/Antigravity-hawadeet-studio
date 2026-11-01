# Autonomous Executive C-Suite Architecture & CLI Reference

**Empire**: Hawadeet Business (حواديت بيزنس)  
**Host & Founder**: Yahya Gaber (Business Teacher, Strategist, MBA, ongoing DBA)  
**Ratified Governance**: Constitution `v1.3.0` (The Founder's Five Laws)

---

## 1. Architecture Scaffolding (`/core`, `/agents`, `/tools`)

```text
Automated Video Production Studio/
├── core/
│   ├── api_handler.py     # Gemini client with Tenacity exponential backoff & 35s rate limiter (2 RPM Pro)
│   └── memory.py          # Vector database (Cosine similarity & JSON persistence) for finalized scripts
├── agents/
│   ├── dida.py            # Dida (WhatsApp & Telegram gateway, multimodal .ogg audio transcription)
│   ├── cso.py             # CSO (Strategic roadmap, quarterly OKRs, Kaizen directives)
│   ├── scriptwriter.py    # Scriptwriter (query_channel_memory callbacks, 5-phase narrative arc)
│   ├── guardian.py        # The Guardian (Defamation firewall, SEC citations, Law 2 Fair Use audit)
│   ├── ideation.py        # Ideation (Google Trends EG, economic RSS feeds)
│   ├── research.py        # Research (SEC Edgar scraper, web search, PDF parser, yfinance)
│   ├── cdo.py             # CDO (Quantitative YouTube telemetry, retention drop-off diagnosis)
│   ├── cmo.py             # CMO (Omnichannel marketing calendar, LinkedIn carousels, Twitter threads)
│   ├── monetization.py    # Monetization (B2B CRM pipeline, empirical pitch emails, consulting CTAs)
│   └── engagement.py      # Engagement (Sentiment analysis, smart Egyptian Arabic replies, ideation seeds)
├── tools/
│   ├── asset_engine.py    # Watchdog observer on 'Hawadeet Raw', transcription, Filmora XML, YouTube API v3
│   └── skills.py          # Central binding of all agent tools and external integrations
├── studio/
│   ├── contracts/
│   │   ├── csuite.py      # Pydantic v2 data models for all 7 C-Suite contracts
│   │   └── validator.py   # Schema validation engine enforcing Draft-07 JSON schemas
│   └── orchestrator/
│       ├── pipeline.py    # Master DAG unifying 6 pipeline states with C-Suite feedback loop
│       └── state_manager.py # Persistent state machine with HITL veto hooks (Constitution Law 5)
```

---

## 2. Model Tiering & Rate Limits

| Model Tier | Agents | Rate Limiter Policy | Fail-Safe Handling |
| :--- | :--- | :--- | :--- |
| **`gemini-1.5-pro`** *(The Heavy Thinkers)* | Dida, CSO, Scriptwriter, Guardian | **Mandatory 35-second cooldown** between calls (enforcing 2 RPM free-tier limit) | `tenacity` exponential backoff (min 4s, max 60s) catching HTTP 429 |
| **`gemini-1.5-flash`** *(The Fast Executors)* | Ideation, Research, CDO, CMO, Monetization, Engagement | **Zero artificial wait time** (fast throughput) | `tenacity` exponential backoff catching HTTP 429 and network disconnects |

---

## 3. CLI Commands & Execution Reference

### Full Pipeline Run (Ideation $\rightarrow$ Research $\rightarrow$ Production $\rightarrow$ C-Suite Cycle)
```powershell
.venv\Scripts\python -m studio.orchestrator.pipeline --auto-approve
```

### Run C-Suite Growth & Intelligence Loop Only
```powershell
.venv\Scripts\python -m studio.orchestrator.pipeline --csuite-only
```

### Launch Hawadeet Raw Directory Observer (Asset Engine)
```powershell
.venv\Scripts\python -c "from tools.asset_engine import start_hawadeet_raw_observer; engine = start_hawadeet_raw_observer(); import time; time.sleep(5); engine.stop()"
```

### Run All Unit & Contract Tests
```powershell
$env:PYTHONPATH="." ; $env:PYTHONIOENCODING="utf-8"
.venv\Scripts\pytest
```

