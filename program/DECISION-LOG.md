# Decision Log

Captures key program and architecture decisions with context, options considered, and trade-offs accepted. See `docs/adr/` for the corresponding engineering-level Architecture Decision Records.

---

## DL-001 — SQLite as primary storage

**Date:** February 2026
**Status:** Accepted

**Context:** Needed a storage layer for pipeline output. Evaluated: PostgreSQL (managed), SQLite (local), DuckDB (analytical).

**Decision:** SQLite with WAL mode and foreign key enforcement.

**Rationale:** Single-region, weekly batch frequency, zero infrastructure cost, zero operational overhead. DuckDB considered but SQLite's broader tooling ecosystem and team familiarity made it the lower-risk choice for an early-stage platform.

**Trade-offs accepted:** Not horizontally scalable. Migration to PostgreSQL required if cadence moves to daily or multi-region delivery. Acceptable for current scope.

---

## DL-002 — Hybrid classification routing (embeddings + AI API)

**Date:** March 2026
**Status:** Accepted

**Context:** Full AI API classification of 1,500 posts per cycle would cost ~$35–40/cycle at target batch sizes. Monthly budget cap is $75.

**Decision:** Route Pillar and Category assignment through sentence-transformers embeddings (cosine similarity against locked taxonomy vectors). The AI API handles Theme, Topic, Sentiment, Intent, and Emotion only.

**Rationale:** Embeddings cover 65–70% of Pillar/Category assignments deterministically at near-zero cost. AI API reasoning is reserved for the judgement-heavy classification layers where semantic understanding matters most.

**Trade-offs accepted:** Adds sentence-transformers dependency. Embedding model requires re-vectorization on taxonomy version change. Graceful fallback to full API pass if embeddings unavailable.

---

## DL-003 — Credential-free social media ingestion

**Date:** February 2026
**Status:** Accepted

**Context:** Platform APIs (Twitter v2, Reddit OAuth) require application credentials, rate-limited tiers, and token rotation operations. This creates operational overhead and dependency on platform approval.

**Decision:** Credential-free collectors: Reddit JSON API (public), Nitter RSS (public X mirror), YouTube comment downloader (yt-dlp), Trustpilot public review scraper, Google Play public review scraper.

**Rationale:** Eliminates credential rotation, API key management, and platform approval processes. Reduces ingestion operational overhead to zero.

**Trade-offs accepted:** Limited to public data. Nitter instance availability is variable — requires an 8-instance fallback list. No access to authenticated engagement metrics.

---

## DL-004 — Immutable append-only audit trail

**Date:** March 2026
**Status:** Accepted

**Context:** Classification outputs may require correction (prompt regression, taxonomy update, manual override). Options: overwrite in place, soft delete + reinsert, or append-only with supersede chain.

**Decision:** Append-only records. Corrections use a `supersedes` field pointing to the original `record_id`. No destructive updates to the classified posts table.

**Rationale:** Full lineage is required for executive-facing metrics. If a NSS number is questioned, every classification decision that contributed to it must be traceable to a specific pipeline run, prompt version, and taxonomy version.

**Trade-offs accepted:** Storage grows unbounded per cycle. Requires a rolling archive policy (current: 12-week retention) to manage DB size.

---

## DL-005 — Manual approval gates at taxonomy and insight stages

**Date:** March 2026
**Status:** Accepted

**Context:** Fully automated pipeline would reduce cycle time from ~4 hours to ~2 hours. Two manual gates add ~45 minutes of operator time per cycle.

**Decision:** Retain manual gates: (1) taxonomy approval before classification begins; (2) insight quality review before dashboard publish.

**Rationale:** Taxonomy drift and insight hallucination are the two failure modes that directly affect executive trust in the platform. Automated gates cannot catch semantic drift or confident but incorrect insight framing. The 45-minute operator cost is acceptable given the downstream impact of a bad cycle reaching executives.

**Trade-offs accepted:** Operator dependency per cycle. Addressed in Q2 2026 by `ONBOARDING.md` and second-operator training target (KR3).
