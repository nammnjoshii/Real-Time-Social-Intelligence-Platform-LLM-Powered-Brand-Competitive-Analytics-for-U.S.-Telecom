# ADR-001: SQLite as Primary Pipeline Storage

**Date:** February 2026
**Status:** Accepted

---

## Context

The pipeline needs a storage layer for classified posts, aggregated metrics, trend snapshots, and audit logs. The requirements at program launch: single-region deployment, weekly batch cadence (~1,500 posts/cycle), zero infrastructure cost constraint, and no dedicated database operations role on the team.

Three options were evaluated:

```mermaid
quadrant-chart
    accTitle: Storage Option Comparison
    accDescr: Comparison of SQLite, PostgreSQL, and DuckDB across operational complexity and query flexibility dimensions. SQLite scores low complexity and medium flexibility; PostgreSQL scores high complexity and high flexibility; DuckDB scores medium complexity and high flexibility.
    x-axis Low Operational Complexity --> High Operational Complexity
    y-axis Low Query Flexibility --> High Query Flexibility
    quadrant-1 High complexity, high flexibility
    quadrant-2 Low complexity, high flexibility
    quadrant-3 Low complexity, low flexibility
    quadrant-4 High complexity, low flexibility
    SQLite: [0.15, 0.45]
    DuckDB: [0.35, 0.75]
    PostgreSQL: [0.80, 0.90]
```

---

## Decision

Use SQLite with WAL (Write-Ahead Logging) mode enabled and foreign key enforcement on.

---

## Consequences

**What becomes easier:**
- Zero infrastructure provisioning — DB is a single file checked into `data/`
- Zero connection management — no pool sizing, no auth, no network config
- Full SQL query support for all aggregation and reporting needs
- Easy inspection: any operator can open the DB in DB Browser for SQLite
- Portable: the entire dataset ships with the repo clone

**What becomes harder:**
- Not horizontally scalable — a single writer at a time; not suitable for concurrent pipeline runs
- No native replication or point-in-time recovery (mitigated by weekly backup to `data/backups/`)
- Migration to PostgreSQL required if cadence moves from weekly to daily or if multi-region delivery is needed

**Accepted trade-offs:** Scalability limitations are acceptable for the current program scope. A migration path to PostgreSQL is documented in `WORKFLOW.md` under infrastructure upgrade notes.
