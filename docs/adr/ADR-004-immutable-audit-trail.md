# ADR-004: Immutable Append-Only Audit Trail

**Date:** March 2026
**Status:** Accepted

---

## Context

Classification outputs may need correction after the fact — due to prompt regression, taxonomy updates, or manual quality review overrides. Three record management strategies were considered for how to handle corrections:

```mermaid
quadrant-chart
    accTitle: Record Management Strategy Comparison
    accDescr: Comparison of in-place overwrite, soft delete with reinsert, and append-only with supersede chain across data lineage completeness and operational simplicity dimensions.
    x-axis Low Operational Simplicity --> High Operational Simplicity
    y-axis Low Lineage Completeness --> High Lineage Completeness
    quadrant-1 High simplicity, complete lineage
    quadrant-2 Low simplicity, complete lineage
    quadrant-3 Low simplicity, incomplete lineage
    quadrant-4 High simplicity, incomplete lineage
    In-place Overwrite: [0.85, 0.10]
    Soft Delete + Reinsert: [0.40, 0.60]
    Append-Only + Supersede: [0.55, 0.95]
```

---

## Decision

Append-only records. All classified post records are immutable. Corrections create a new record with a `supersedes` field referencing the original `record_id`. The original record is never modified or deleted.

---

## Consequences

**What becomes easier:**
- Full audit trail for every NSS figure — any metric can be traced to the exact pipeline run, taxonomy version, prompt version, and classification decision that produced it
- Correction history is preserved — the record of what was corrected, when, and by which run is fully queryable
- Executive trust: if a metric is questioned, the lineage is provable
- Compliance-friendly: no destructive operations on classified data

**What becomes harder:**
- Storage grows per cycle — each correction adds rows rather than replacing them
- Queries for "current" state require filtering by `supersedes IS NULL` or selecting the most recent `pipeline_run_id`
- 12-week rolling archive policy required to prevent unbounded DB growth (documented in `RUNBOOK.md`)

**Accepted trade-offs:** Storage growth is manageable at weekly cadence with a 12-week retention window. The audit trail value for an executive-facing platform justifies the added query complexity.
