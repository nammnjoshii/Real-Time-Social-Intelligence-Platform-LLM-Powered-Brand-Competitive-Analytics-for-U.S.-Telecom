# Platform SLA

**Platform:** U.S. Telecom Social Listening Intelligence Platform
**Effective:** March 2026

---

## Pipeline Delivery

| Commitment | Target | Measurement |
|---|---|---|
| Pipeline start | Sunday 02:00 UTC | `pipeline_runs.started_at` |
| Pipeline completion | Sunday 06:00 UTC (within 4 hours of start) | `pipeline_runs.completed_at` |
| Dashboard refresh | Monday 07:00 UTC | Dashboard last-updated timestamp |
| Post volume per cycle | 1,200–1,600 (target 1,500) | `pipeline_runs.post_count` |

---

## Data Quality

| Commitment | Target | Measurement |
|---|---|---|
| Schema validation pass rate | >90% | `pipeline_runs.low_confidence_pct` and Pydantic gate |
| Classification confidence | <20% Low-confidence posts | `pipeline_runs.low_confidence_pct` |
| Brand detection accuracy | >95% High or Medium confidence | Distribution in `branded_posts.brand_confidence` |
| Platform parity | 450–550 posts per platform (±10% of target) | Post count per platform in `posts` table |

---

## Infrastructure

| Commitment | Target |
|---|---|
| Data retention | 12 weeks rolling |
| Audit trail | Immutable — all records retained for the retention window |
| API cost per cycle | <$15 |
| Monthly API budget cap | $75 |
| DB backup | Weekly snapshot to `data/backups/` before each new cycle |

---

## Incident Response

| Severity | Response SLA | Resolution SLA |
|---|---|---|
| P1 — Dashboard down before exec review | 15 minutes | 1 hour |
| P2 — Pipeline failure / missed refresh | 1 hour | 4 hours |
| P3 — Post-publish data quality issue | 4 hours | Next business day |

---

## Exclusions

SLAs do not apply during:
- Platform-initiated rate limiting events that exceed all fallback capacity
- API provider outages affecting availability
- Scheduled maintenance windows communicated 48 hours in advance
- Force majeure events
