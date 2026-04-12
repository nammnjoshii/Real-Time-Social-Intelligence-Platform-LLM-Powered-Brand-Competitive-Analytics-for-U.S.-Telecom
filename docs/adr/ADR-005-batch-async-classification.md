# ADR-005: Batch Async Classification with Exponential Backoff

**Date:** March 2026
**Status:** Accepted

---

## Context

Classifying 1,500 posts requires making API calls for each post (or batch of posts). The execution strategy significantly affects cycle time, cost, and failure resilience. Three approaches were evaluated:

```mermaid
quadrant-chart
    accTitle: Classification Execution Strategy Comparison
    accDescr: Comparison of serial single-post calls, batch async with backoff, and parallel max-concurrency strategies across failure resilience and cycle time efficiency dimensions.
    x-axis Low Cycle Time Efficiency --> High Cycle Time Efficiency
    y-axis Low Failure Resilience --> High Failure Resilience
    quadrant-1 High efficiency, high resilience
    quadrant-2 Low efficiency, high resilience
    quadrant-3 Low efficiency, low resilience
    quadrant-4 High efficiency, low resilience
    Serial Single-Post: [0.05, 0.40]
    Batch Async + Backoff: [0.80, 0.90]
    Max Concurrency: [0.95, 0.20]
```

---

## Decision

Batch async classification: 50-post batches, 5 concurrent requests maximum, tenacity retry with exponential backoff (2s → 4s → 8s → 16s, max 4 retries per batch). Failed records are tracked per run for a targeted retry pass after the main classification completes.

---

## Consequences

**What becomes easier:**
- Classification completes in ~45 minutes for 1,500 posts — well within the 4-hour cycle SLA
- Rate limit errors are handled automatically without operator intervention
- Per-batch failure tracking means a single bad post does not abort the entire classification run
- Retry pass after main classification recovers transient failures without re-running the full batch

**What becomes harder:**
- Async code requires `asyncio` and `tenacity` dependencies
- Concurrency limit (5) must be tuned if API rate limits change — currently conservative to avoid 429s
- Debugging async failures requires careful log inspection (batch ID + post range logged per failure)

**Accepted trade-offs:** The 5-concurrent-request limit leaves ~40% of potential throughput unused, but avoids rate limit exhaustion that would cause cascading retries. The conservative setting is appropriate until rate limit headroom is validated over multiple production cycles.

---

## Configuration

Current values in `src/classify.py`:

| Parameter | Value | Notes |
|---|---|---|
| `BATCH_SIZE` | 50 | Posts per API call |
| `MAX_CONCURRENCY` | 5 | Simultaneous requests |
| `RETRY_INITIAL_WAIT` | 2s | First retry delay |
| `RETRY_MAX_WAIT` | 16s | Maximum retry delay |
| `RETRY_MAX_ATTEMPTS` | 4 | Per batch |
