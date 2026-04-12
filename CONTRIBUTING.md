# Contributing

This document covers how to contribute to the U.S. Telecom Social Listening platform.

---

## Branch Naming

```
feature/<short-description>    # New functionality
fix/<short-description>        # Bug fix
ops/<short-description>        # Operational or infrastructure change
docs/<short-description>       # Documentation only
```

---

## Pull Request Process

1. Branch from `main`
2. Make changes, run local checks (see below)
3. Open a PR — fill out the PR template completely
4. All CI checks must pass before merge
5. Update `CHANGELOG.md` under `[Unreleased]`
6. Update relevant documentation (`RUNBOOK.md`, ADR, `DECISION-LOG.md`) if the change affects operations or architecture

---

## Local Checks (run before opening a PR)

```bash
# Lint
ruff check src/ app/ tests/

# Type check
mypy src/ --ignore-missing-imports

# Unit tests
pytest tests/ --ignore=tests/integration -v

# Coverage gate
pytest tests/ --ignore=tests/integration --cov=src --cov-fail-under=70

# Integration tests (requires data/telecom.db)
pytest tests/integration/ -v
```

---

## Adding a New Data Source

1. Add collector class to `src/ingest.py` following the existing `RedditCollector` pattern
2. Collector must be credential-free or document credential requirements in `ops/RUNBOOK.md`
3. Add unit tests in `tests/test_ingest.py`
4. Update `WORKFLOW.md` Step 1 with the new source
5. Update `ops/RUNBOOK.md` pre-flight checklist

---

## Updating the Taxonomy

Taxonomy updates require a program-level approval gate. Do not modify the locked taxonomy mid-cycle.

1. Propose changes in a feature branch
2. Run classification on a 50-post sample with the proposed taxonomy
3. Compare accuracy against the current locked version
4. Document rationale in `program/DECISION-LOG.md`
5. Get sign-off from Analytics Lead before merging
6. Increment taxonomy version in `src/classify.py` (`TAXONOMY_VERSION`)

---

## Schema Changes

Any change to the DB schema requires:

1. Migration script in `sql/migrations/`
2. Updated `sql/schema.sql`
3. Updated Pydantic models in `src/models.py`
4. Updated tests
5. ADR in `docs/adr/` if the change represents a significant architectural decision

---

## Code Standards

- Python 3.11+
- Type annotations on all public functions — `X | None` not `Optional[X]`
- Google-style docstrings on all public modules and classes
- No hardcoded API keys or credentials — use `.env` via `python-dotenv`
- No `print()` in `src/` — use `rich` console or `logging`
- No bare `except Exception` — catch specific exception types

---

## Architecture Decisions

For any significant technical choice (storage, processing strategy, external dependency), create an ADR in `docs/adr/` following the format: Status → Context → Decision → Consequences. See existing ADRs for reference.
