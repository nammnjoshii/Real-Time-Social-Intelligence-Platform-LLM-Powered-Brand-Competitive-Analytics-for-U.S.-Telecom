# Cycle 1 Retrospective

**Pipeline run:** March 16, 2026
**Posts classified:** 2,631
**Brands covered:** T-Mobile US · Verizon · AT&T Mobility
**Cycle cost:** $13.40
**Dashboard version published:** v5

---

## What Worked

**Hybrid classification routing** reduced API cost by ~35% versus a full API pass on the first run estimate ($13.40 vs. ~$20.50 projected). Embeddings handled 67% of Pillar/Category assignments without a single AI call.

**Pydantic validation contracts** caught 4 schema violations before DB writes on the first cycle. All were malformed JSON from edge-case posts with unusual Unicode characters — caught cleanly, retried successfully, zero records lost.

**Dashboard iteration velocity (v1→v5)** enabled rapid stakeholder feedback integration. Major changes between versions: layout reorganization (v2), Plotly chart upgrades (v3), KPI card redesign (v4), emotion heatmap axis fix and icon polish (v5). Each version committed separately for full traceability.

**Immutable audit trail** proved its value immediately. Was able to retrospectively trace exactly which posts contributed to T-Mobile's NSS score and verify that no brand detection false positives had inflated the figure before the executive review.

---

## What Didn't Work

**Nitter RSS instance instability** — 2 of 5 configured Nitter instances were unreachable during ingestion. Caused one retry loop and added ~35 minutes to cycle time beyond the 4-hour SLA target.

**Low-confidence classification gate set too tight** — initial 15% threshold triggered a false halt on the first run. 18.2% of posts returned Low-confidence on first pass, mostly short posts under 20 words. The halt was unexpected and required manual intervention to resume.

**No in-run cost tracking** — API cost was only known post-cycle by reviewing token logs manually. No in-run budget guardrail existed, meaning a runaway retry loop could have exceeded the monthly cap without any alert.

---

## Actions Taken

| Issue | Action | Status |
|---|---|---|
| Nitter instability | Expanded instance fallback list from 5 to 8 with health check before each run | Done |
| Low-confidence gate | Threshold raised to 20%; hard halt replaced with manual review prompt — operator can approve continuation or abort | Done |
| No in-run cost tracking | `src/cost_tracker.py` added with per-stage token logging, run cost computation, and 80% budget alert | In progress |

---

## Post-Incident Review Template

For any cycle where a P1 or P2 incident is declared, complete this template within 48 hours:

```
## PIR: [Incident ID] — [Date]

**Timeline:**
- [TIME] Alert or failure detected
- [TIME] Investigation began
- [TIME] Root cause identified
- [TIME] Mitigated
- [TIME] Resolved

**Root Cause:**

**Contributing Factors:**

**What Worked Well:**

**What Needs Improvement:**

**Action Items:**
| Action | Owner | Deadline |
|--------|-------|----------|
|        |       |          |
```
