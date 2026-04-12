# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versioning follows [Semantic Versioning](https://semver.org/).

---

## [Unreleased]

---

## [1.1.0] — April 2026

### Added
- `src/cost_tracker.py` — per-stage token usage tracking, run cost computation, monthly budget gate with 80% alert threshold
- `token_usage` table added to `sql/schema.sql`
- `tests/integration/` — end-to-end pipeline integration tests and dashboard smoke tests with happy path and error path coverage
- `.github/workflows/ci.yml` — parallel lint (ruff + mypy) and test jobs with pip caching and coverage gate
- `.github/workflows/pipeline-validation.yml` — schema and Pydantic model validation on `src/` changes
- `.github/workflows/dashboard-health.yml` — dashboard import and DB smoke test on merge to main
- `.github/CODEOWNERS` — ownership map for all directories
- `.github/PULL_REQUEST_TEMPLATE.md` — PR checklist with quality gates
- `.github/ISSUE_TEMPLATE/pipeline-failure.md` — structured incident report template
- `.github/ISSUE_TEMPLATE/bug-report.md` — standard bug report template
- `.github/dependabot.yml` — weekly auto-update of pinned GitHub Actions SHA digests
- `program/CHARTER.md` — program scope, success criteria, stakeholders, budget
- `program/OKRs.md` — Q1 and Q2 2026 objectives and key results
- `program/RACI.md` — roles and responsibilities matrix
- `program/RISK-LOG.md` — risk register with 8 active risks and mitigation strategies
- `program/DECISION-LOG.md` — 5 key program and architecture decision records
- `program/RETROSPECTIVE.md` — Cycle 1 retrospective with PIR template
- `ops/RUNBOOK.md` — step-by-step operator guide with communication templates
- `ops/ONBOARDING.md` — new operator guide (Day 1, Week 1, First Cycle)
- `ops/ESCALATION-PATHS.md` — P1/P2/P3 escalation procedures with exact commands
- `ops/SLA.md` — pipeline delivery, data quality, and infrastructure SLAs
- `docs/adr/ADR-001` through `ADR-005` — architecture decision records with Mermaid quadrant diagrams
- `reports/executive-brief-sample.json` — sample executive insight output from Cycle 1
- `reports/metrics-snapshot.json` — aggregated brand metrics from Cycle 1
- `pyproject.toml` — mypy strict mode and ruff configuration
- `CONTRIBUTING.md` — team contribution guide with branch naming, PR process, and standards
- Nitter instance fallback list expanded from 5 to 8 instances

### Changed
- `README.md` reframed as program delivery case study with Mermaid architecture flowchart and Gantt delivery timeline
- Low-confidence classification gate threshold raised from 15% to 20%; hard halt replaced with manual review prompt
- Project structure updated to include `program/`, `ops/`, `docs/adr/`, `reports/`

### Fixed
- Emotion heatmap x-axis moved to bottom, target labels below tick marks (dashboard v5)

---

## [1.0.0] — March 31, 2026

### Added
- Production dashboard v5 — final KPI card layout, SVG line-art icons, competitive intelligence tab
- Full pipeline run: 2,631 posts classified across T-Mobile US, Verizon, AT&T Mobility
- Executive insight generation for Cycle 1

---

## [0.5.0] — March 16, 2026

### Added
- Dashboard v1 — initial Streamlit implementation with KPI cards and brand comparison charts
- Aggregation layer: NSS, conversation share, intent/emotion distribution, 7-day trend charts
- Validation layer: Pydantic schema gates, low-confidence flagging, distribution sanity checks
- `executive_insights` table and insight generation pipeline

---

## [0.3.0] — March 10, 2026

### Added
- Classification pipeline: hybrid embedding + API routing, batch async with exponential backoff retry
- Brand entity recognition with confidence scoring (High / Medium / Low)
- SQLite schema: 11 tables with WAL mode, foreign keys, immutable audit trail
- Pydantic data models: `RawPost` → `CleanPost` → `BrandTaggedPost` → `PostClassification`

---

## [0.1.0] — February 28, 2026

### Added
- Initial data infrastructure: credential-free collectors (Reddit, Nitter/X, YouTube, Trustpilot, Google Play)
- Cleaning pipeline: MinHash LSH deduplication, spam removal, text normalization
- Stratified sampling: 500 posts per platform
