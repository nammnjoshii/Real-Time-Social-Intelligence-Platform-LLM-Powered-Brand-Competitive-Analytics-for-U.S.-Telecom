# U.S. Telecom Social Listening Intelligence Platform

> **Client:** T-Mobile US &nbsp;|&nbsp; **Competitors:** AT&T Mobility, Verizon &nbsp;|&nbsp; **DRI:** Nammn Joshii

An end-to-end AI social listening program — from data infrastructure to executive dashboard — delivering weekly competitive intelligence on 1,500 classified social media posts across three telecom brands.

---

## Program Brief

T-Mobile US lacked a systematic, data-driven view of how customers discuss network performance, pricing, and service quality across social platforms. Without this, competitive intelligence gaps persisted — product and marketing teams relied on anecdotal signals rather than structured weekly data comparing T-Mobile to Verizon and AT&T Mobility in public conversation.

This program delivered a production-grade AI classification pipeline and executive dashboard, operational on a weekly cadence with full audit trail and governance controls.

| Dimension | Detail |
|---|---|
| **Client** | T-Mobile US |
| **Competitors tracked** | Verizon · AT&T Mobility |
| **Data sources** | Reddit · X (Twitter) · Trustpilot · Google Play · YouTube |
| **Dataset size** | 1,500 posts per cycle (500 per platform, stratified) |
| **Time window** | Last 7 days |
| **Execution cadence** | Weekly (Sunday 02:00 UTC → Monday 07:00 UTC) |
| **API cost per cycle** | ~$13–15 |
| **Posts classified (Cycle 1)** | 2,631 |

---

## Delivery Phases

```mermaid
gantt
    accTitle: Program Delivery Timeline
    accDescr: Four delivery phases from February to April 2026 covering infrastructure, classification pipeline, analytics layer, and production operations.
    dateFormat YYYY-MM-DD
    axisFormat %b %d

    section Phase 1 — Data Infrastructure
    Ingestion pipeline (5 collectors)   :done, p1a, 2026-02-10, 2026-02-20
    SQLite schema (11 tables)           :done, p1b, 2026-02-18, 2026-02-28
    Brand entity recognition            :done, p1c, 2026-02-24, 2026-02-28

    section Phase 2 — Classification Pipeline
    Claude API integration              :done, p2a, 2026-03-01, 2026-03-07
    Hybrid embedding routing            :done, p2b, 2026-03-05, 2026-03-10
    Pydantic validation layer           :done, p2c, 2026-03-08, 2026-03-10

    section Phase 3 — Analytics Layer
    Aggregation engine                  :done, p3a, 2026-03-10, 2026-03-14
    Trend detection & NSS computation   :done, p3b, 2026-03-12, 2026-03-14

    section Phase 4 — Dashboard & Operations
    Streamlit dashboard v1–v5           :done, p4a, 2026-03-14, 2026-03-31
    CI/CD & operational hardening       :active, p4b, 2026-04-01, 2026-04-30
```

---

## Pipeline Architecture

```mermaid
flowchart LR
    accTitle: Social Listening Pipeline Architecture
    accDescr: Seven-stage pipeline from social media ingestion through credential-free collectors to executive dashboard, with Claude API handling classification.

    A["📥 Ingest\nReddit · X · Trustpilot\nGoogle Play · YouTube"]
    B["🧹 Clean\nDedup · Spam · Normalize"]
    C["🏷️ Brand Tag\nT-Mobile · Verizon · AT&T"]
    D["🤖 Classify\nClaude API\nSentiment · Intent · Emotion · Topic"]
    E["✅ Validate\nPydantic · Confidence Gate"]
    F["📊 Aggregate\nNSS · Trends · Topics"]
    G["📈 Dashboard\nStreamlit · Plotly"]

    A --> B --> C --> D --> E --> F --> G

    classDef ingest fill:#dbeafe,stroke:#2563eb,color:#1e3a5f
    classDef process fill:#f0fdf4,stroke:#16a34a,color:#14532d
    classDef output fill:#fef9c3,stroke:#ca8a04,color:#713f12

    class A ingest
    class B,C,D,E,F process
    class G output
```

---

## Outcomes

| Metric | Result |
|---|---|
| Posts classified (Cycle 1) | 2,631 across 3 brands |
| Schema validation pass rate | 94% |
| API cost (Cycle 1) | $13.40 |
| Dashboard versions shipped | 5 (v1 → v5) |
| Pipeline runtime | ~3.5 hours end-to-end |
| Git commits | 27 |

---

## Governance Model

| Control | Implementation |
|---|---|
| **Taxonomy approval gate** | Human sign-off before classification begins each cycle |
| **Insight quality gate** | Human review before dashboard publish |
| **Immutable audit trail** | Append-only records with `supersedes` chain for corrections |
| **Versioned records** | Every row tagged: `pipeline_run_id`, `taxonomy_version`, `schema_version` |
| **Weekly execution schedule** | Sunday 02:00 UTC ingest → Monday 07:00 UTC dashboard live |
| **Budget guardrail** | `cost_tracker.py` alerts at 80% of $75/month cap |

Full governance documentation: [program/CHARTER.md](program/CHARTER.md)

---

## Project Structure

```
.
├── program/                      # Program governance (charter, OKRs, RACI, risks, decisions)
├── ops/                          # Operational docs (runbook, onboarding, escalation, SLA)
├── docs/
│   └── adr/                      # Architecture Decision Records (ADR-001 through ADR-005)
├── reports/                      # Sample pipeline outputs (executive brief, metrics snapshot)
├── app/
│   └── dashboard.py              # Streamlit executive dashboard
├── src/
│   ├── pipeline.py               # End-to-end pipeline orchestrator
│   ├── ingest.py                 # Social media data collection (5 credential-free collectors)
│   ├── clean.py                  # Text normalization & deduplication (MinHash LSH)
│   ├── brand.py                  # Brand entity recognition with confidence scoring
│   ├── classify.py               # Classification (sentiment/intent/emotion/topic)
│   ├── aggregate.py              # Metrics aggregation & trend computation
│   ├── validate.py               # Schema & confidence validation
│   ├── db.py                     # SQLite read/write helpers
│   ├── models.py                 # Pydantic data models
│   ├── insights.py               # Executive insight generation
│   └── cost_tracker.py           # Token usage tracking & budget guardrails
├── sql/
│   └── schema.sql                # Database schema (11 tables + indexes)
├── data/
│   └── telecom.db                # SQLite database (pipeline output)
├── tests/
│   └── integration/              # End-to-end pipeline and dashboard smoke tests
├── .github/
│   └── workflows/                # CI/CD (lint, type-check, tests, pipeline validation)
├── CHANGELOG.md
├── CONTRIBUTING.md
├── ARCHITECTURE.md
├── WORKFLOW.md
└── OUTPUT-SCHEMA.md
```

---

## Quick Start

### 1. Clone & install dependencies

```bash
git clone https://github.com/nammnjoshii/social-listening-UStelecom.git
cd social-listening-UStelecom
python -m venv .venv && source .venv/bin/activate

# Dashboard only
pip install -r requirements.txt

# Full pipeline (data collection + classification)
pip install -r requirements-pipeline.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Add your API key to .env
```

### 3. Run the pipeline

```bash
python -m src.pipeline
```

### 4. Launch the dashboard

```bash
python -m streamlit run app/dashboard.py
```

The dashboard opens at `http://localhost:8501`.

---

## Output Schema

Each classified post is stored as a structured record:

```json
{
  "post_id": "string",
  "platform": "Reddit | X | Trustpilot | Google Play | YouTube",
  "brand": "T-Mobile US | Verizon | AT&T Mobility",
  "sentiment": "Positive | Neutral | Negative",
  "intent": "Complaint | Inquiry | Praise | Recommendation",
  "emotion": "Frustration | Satisfaction | Confusion | Excitement",
  "pillar": "string",
  "category": "string",
  "theme": "string",
  "topic": "string",
  "confidence": "High | Medium | Low",
  "pipeline_run_id": "string",
  "taxonomy_version": "v1.0.0"
}
```

Full schema: [OUTPUT-SCHEMA.md](OUTPUT-SCHEMA.md) &nbsp;|&nbsp; Sample output: [reports/executive-brief-sample.json](reports/executive-brief-sample.json)

---

## Documentation

| Document | Description |
|---|---|
| [program/CHARTER.md](program/CHARTER.md) | Program scope, success criteria, stakeholders, milestones |
| [program/OKRs.md](program/OKRs.md) | Q1–Q2 2026 objectives and key results |
| [program/RACI.md](program/RACI.md) | Roles and responsibilities matrix |
| [program/RISK-LOG.md](program/RISK-LOG.md) | Risk register with mitigations |
| [program/DECISION-LOG.md](program/DECISION-LOG.md) | Key program and architecture decisions |
| [ops/RUNBOOK.md](ops/RUNBOOK.md) | Step-by-step operator guide |
| [ops/ONBOARDING.md](ops/ONBOARDING.md) | New team member guide |
| [ops/ESCALATION-PATHS.md](ops/ESCALATION-PATHS.md) | Incident response and escalation |
| [ops/SLA.md](ops/SLA.md) | Pipeline SLAs and uptime commitments |
| [docs/adr/](docs/adr/) | Architecture Decision Records (5) |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System design and component overview |
| [WORKFLOW.md](WORKFLOW.md) | Step-by-step pipeline workflow |
| [OUTPUT-SCHEMA.md](OUTPUT-SCHEMA.md) | Canonical output schema |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Team contribution guide |
| [versions/](versions/) | Dashboard iteration history — v1 through v5, committed separately for delivery traceability |
| [skills/](skills/) | Prompt engineering library — reusable prompt patterns for classification, taxonomy, and insight generation |

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Intelligence API** | Claude (Anthropic) — classification + insight generation |
| **Data models** | Pydantic v2 |
| **Data processing** | Pandas · NumPy |
| **Embeddings** | sentence-transformers (hybrid routing) |
| **Dashboard** | Streamlit · Plotly |
| **Storage** | SQLite (WAL mode, foreign keys) |
| **NLP utilities** | langdetect · datasketch (MinHash LSH) |
| **Async** | asyncio · tenacity (exponential backoff) |
| **Testing** | pytest · pytest-asyncio · pytest-cov |
| **CI/CD** | GitHub Actions |

---

## License

Private — Nammn AI Practice. All rights reserved.
