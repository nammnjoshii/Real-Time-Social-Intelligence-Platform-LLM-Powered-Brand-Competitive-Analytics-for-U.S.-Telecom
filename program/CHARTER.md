# Program Charter: U.S. Telecom Social Listening Intelligence Platform

## Program Identity

| Field | Value |
|---|---|
| **Program name** | U.S. Telecom Social Listening Intelligence Platform |
| **DRI** | Nammn Joshii |
| **Executive sponsor** | VP of Consumer Insights, T-Mobile US |
| **Program start** | February 2026 |
| **Current phase** | Production operations (Phase 4 complete) |

---

## Problem Statement

T-Mobile US lacks a systematic, AI-driven view of how customers discuss network performance, pricing, and service quality across social platforms. Without this, competitive intelligence gaps persist — product and marketing teams rely on anecdotal signals rather than structured, weekly data on how T-Mobile compares to Verizon and AT&T Mobility in public conversation.

This program builds and operates the infrastructure to close that gap: a weekly AI classification pipeline producing executive-grade competitive intelligence at a cost of under $15 per cycle.

---

## Scope

**In scope:**
- Reddit, X (Twitter), Trustpilot, Google Play, YouTube — public posts only
- T-Mobile US, Verizon, AT&T Mobility brand coverage
- Weekly ingestion cadence (1,500 posts per cycle, 500 per platform)
- Sentiment, intent, emotion, and topic classification
- Executive dashboard with 7-day trend views and competitive gap analysis
- Structured JSON output for downstream analytics integration

**Out of scope:**
- Real-time or near-real-time ingestion
- Sentiment-driven alerting or push notifications
- Non-English post analysis
- Paid media or sponsored content analysis
- TikTok, LinkedIn, Facebook coverage

---

## Success Criteria

| Metric | Target |
|---|---|
| Classification schema validation pass rate | >90% per cycle |
| Pipeline end-to-end runtime | <4 hours |
| Dashboard refresh SLA | Live by Monday 07:00 UTC |
| API cost per cycle | <$15 |
| Post volume per cycle | 1,200–1,600 (target 1,500) |
| NSS delta detection sensitivity | ±3 points |

---

## Delivery Milestones

| Milestone | Target Date | Status |
|---|---|---|
| Data infrastructure complete | Feb 28, 2026 | Done |
| Classification pipeline live | Mar 10, 2026 | Done |
| Analytics layer complete | Mar 14, 2026 | Done |
| Executive dashboard v1 published | Mar 16, 2026 | Done |
| Dashboard v5 (production) | Mar 31, 2026 | Done |
| CI/CD and operational hardening | Apr 30, 2026 | In progress |

---

## Stakeholder Map

| Role | Function | Involvement |
|---|---|---|
| Program Lead / DRI | Nammn Joshii | Owns delivery, quality gates, escalation, budget |
| Executive Sponsor | VP Consumer Insights, T-Mobile | Approves insights, receives dashboard weekly |
| Data Engineering | Pipeline team | Ingestion, cleaning, DB operations |
| ML / AI Engineering | Classification team | Taxonomy, prompt strategy, model routing |
| Analytics | Insights team | Aggregation, trend analysis, quality review |
| Dashboard Consumer | Marketing, Product, Strategy | Weekly dashboard recipients |

---

## Budget

| Item | Estimate |
|---|---|
| Claude API — classification | ~$12–13 per cycle |
| Claude API — insight generation | ~$1–2 per cycle |
| Infrastructure (local SQLite) | $0 |
| Monthly budget cap | $75 |

Budget is enforced programmatically via `src/cost_tracker.py` — pipeline alerts at 80% of monthly cap and halts if cap is reached.
