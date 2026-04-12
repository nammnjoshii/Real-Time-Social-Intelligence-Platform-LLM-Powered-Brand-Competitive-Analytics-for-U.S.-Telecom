# Risk Log

Last updated: April 2026

| ID | Risk | Probability | Impact | Mitigation | Owner | Status |
|---|---|---|---|---|---|---|
| R-001 | API cost overrun due to classification retry loops or prompt regression | Medium | High | Token budget cap in `cost_tracker.py`; alert at 80% of $75/month cap; dry-run cost estimate before each cycle | Program Lead | Active |
| R-002 | Platform rate limiting (Reddit, Nitter/X) causes post volume below 1,200 threshold | High | Medium | Multi-instance Nitter fallback list (8 instances); Reddit JSON API as primary; minimum volume gate halts pipeline with alert | Data Engineer | Active |
| R-003 | Taxonomy drift across cycles degrades classification consistency | Low | High | Taxonomy locked per cycle (semantic versioning); schema validation gate rejects posts mapped to unlocked topics | ML Engineer | Active |
| R-004 | Brand detection false positives inflate competitor volume metrics | Medium | High | Confidence gating (Low-confidence posts flagged for manual review); per-brand volume sanity check (no brand >60% of corpus) | Analytics Lead | Active |
| R-005 | Dashboard reflects stale data if pipeline fails silently | Low | High | `pipeline_runs` audit log checked on dashboard load; CI health check workflow on every main branch merge | Program Lead | Active |
| R-006 | Sarcasm and negation misclassification skews NSS metric | Medium | Medium | Contextual sentiment prompting; confidence gating; spot-check 30 posts per cycle (10 per platform) | ML Engineer | Monitoring |
| R-007 | Single operator dependency — no backup for weekly cycle execution | High | Medium | `RUNBOOK.md` and `ONBOARDING.md` enable operator substitution within 1 week; Q2 KR3 targets second operator | Program Lead | Planned |
| R-008 | SQLite DB grows unbounded over multiple cycles | Medium | Low | 12-week rolling archive policy; archive job documented in `RUNBOOK.md` | Data Engineer | Planned |

---

## Risk Severity Matrix

| | Low Impact | Medium Impact | High Impact |
|---|---|---|---|
| **High Probability** | R-008 | R-002, R-007 | — |
| **Medium Probability** | — | R-006 | R-001, R-004 |
| **Low Probability** | — | — | R-003, R-005 |
