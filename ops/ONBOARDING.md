# Operator Onboarding Guide

**Platform:** U.S. Telecom Social Listening Intelligence Platform
**Goal:** New operator productive within 1 week. First live cycle owned within 2 weeks.

---

## Day 1 — Environment Setup

### Clone and install

```bash
git clone https://github.com/nammnjoshii/social-listening-UStelecom.git
cd social-listening-UStelecom
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-pipeline.txt
```

### Configure environment

```bash
cp .env.example .env
# Fill in: ANTHROPIC_API_KEY, DB_PATH (default: data/telecom.db)
```

### Verify installation

```bash
pytest tests/ --ignore=tests/integration -v
```

Expected: all unit tests pass.

### Inspect the database

```bash
python -c "
import sqlite3
conn = sqlite3.connect('data/telecom.db')
tables = conn.execute(\"SELECT name FROM sqlite_master WHERE type='table'\").fetchall()
for t in tables:
    count = conn.execute(f'SELECT COUNT(*) FROM {t[0]}').fetchone()[0]
    print(f'{t[0]}: {count} rows')
"
```

### Read today

- [program/CHARTER.md](../program/CHARTER.md) — program scope and goals
- [WORKFLOW.md](../WORKFLOW.md) — end-to-end pipeline steps
- [ARCHITECTURE.md](../ARCHITECTURE.md) — system design

---

## Week 1 — Learn the System

### Day 2–3: Run a dry-run pipeline

```bash
# Run pipeline on existing cached data — no live ingestion, no API calls
python -m src.pipeline --dry-run
```

Review the output at each stage. Compare with the `pipeline_runs` table to understand the audit trail.

### Day 3–4: Explore the dashboard

```bash
python -m streamlit run app/dashboard.py
```

Navigate every tab. Understand what each KPI means:
- **NSS** — Net Sentiment Score (% Positive − % Negative). T-Mobile's headline competitive metric.
- **Conversation share** — proportion of total posts mentioning each brand.
- **Complaint-to-Praise ratio** — lower is better. Competitive gap indicator.

### Day 4–5: Read the architecture decisions

Read all 5 ADRs in [`docs/adr/`](../docs/adr/). Understand why these choices were made before proposing changes.

- [ADR-001](../docs/adr/ADR-001-sqlite-vs-postgres.md) — Why SQLite, not PostgreSQL
- [ADR-002](../docs/adr/ADR-002-hybrid-classification.md) — Why hybrid embedding + API routing
- [ADR-003](../docs/adr/ADR-003-credential-free-ingestion.md) — Why credential-free collectors
- [ADR-004](../docs/adr/ADR-004-immutable-audit-trail.md) — Why append-only records
- [ADR-005](../docs/adr/ADR-005-batch-async-classification.md) — Why batch async with backoff

### Day 5: Read governance docs

- [program/RACI.md](../program/RACI.md) — Find your role and what you own
- [program/RISK-LOG.md](../program/RISK-LOG.md) — Know the active risks before your first cycle
- [ops/ESCALATION-PATHS.md](ESCALATION-PATHS.md) — Know what to do when something goes wrong

---

## First Live Cycle — Shadow Run

**Goal:** Shadow a full cycle with the Program Lead. Own one section end-to-end.

### Your responsibilities this cycle

1. Run the **pre-flight checklist** from `RUNBOOK.md` independently
2. Monitor Stage 3 (Brand Recognition) — review Low-confidence posts
3. Own the **validation gate** review — interpret the quality report and make the pass/fail call
4. File the post-run ops log entry (pipeline run ID, post count, cost, any issues)

### After the cycle

Complete this self-check:
- [ ] I can explain T-Mobile's NSS this cycle and what drove it
- [ ] I know which topics were flagged as emerging and why
- [ ] I can locate any classified post in the DB and trace it to its pipeline run
- [ ] I know the escalation path for a P1 dashboard outage before an executive review
- [ ] I have run the pre-flight checklist without help

If any box is unchecked, schedule a 30-min walkthrough with the Program Lead before owning a cycle solo.

---

## Key Commands Reference

```bash
# Run full pipeline
python -m src.pipeline

# Run single stage
python -m src.pipeline --stage [ingest|clean|brand|classify|validate|aggregate|insights]

# Dry run (no live data, no API calls)
python -m src.pipeline --dry-run

# Validation report
python -m src.validate --report

# Cost report for last run
python -c "from src.cost_tracker import generate_cost_report; ..."

# Run unit tests
pytest tests/ --ignore=tests/integration -v

# Run integration tests
pytest tests/integration/ -v

# Launch dashboard
python -m streamlit run app/dashboard.py
```
