# Escalation Paths

**Platform:** U.S. Telecom Social Listening Intelligence Platform
**Primary contact:** Nammn Joshii (Program Lead)

---

## Severity Definitions

| Severity | Definition | Response SLA | Example |
|---|---|---|---|
| **P1** | Dashboard unavailable before scheduled executive review | 1 hour | Dashboard down, DB corrupted |
| **P2** | Pipeline failure causing missed Monday 07:00 UTC refresh | 4 hours | Classification stage failed, schema pass rate < 90% |
| **P3** | Data quality issue or degraded cycle — non-blocking | Next business day | Post volume low, low-confidence spike |

---

## P1 — Dashboard Down Before Executive Review

**Trigger:** Dashboard unreachable or showing no data within 2 hours of scheduled executive review.

**First 15 minutes:**

```bash
# Step 1: Confirm failure
python -m streamlit run app/dashboard.py
# Check: does it load? Is data populated?

# Step 2: Check last pipeline run
python -c "
import sqlite3
conn = sqlite3.connect('data/telecom.db')
row = conn.execute('SELECT run_id, status, completed_at FROM pipeline_runs ORDER BY started_at DESC LIMIT 1').fetchone()
print(row)
"
# Expected: status = 'completed'. If 'running' or 'failed', pipeline did not finish.

# Step 3: Check DB integrity
python -c "import sqlite3; sqlite3.connect('data/telecom.db').execute('PRAGMA integrity_check').fetchone()"
# Expected: ('ok',)
```

**If DB is intact, app crash:**
```bash
# Restart Streamlit
python -m streamlit run app/dashboard.py --server.port 8502
```

**If DB is corrupted:**
```bash
# Restore from last weekly snapshot
cp data/backups/telecom_<last_date>.db data/telecom.db
python -m streamlit run app/dashboard.py
```

**If unresolvable in 30 minutes:**
- Notify Executive Sponsor: "Dashboard issue under investigation. Providing metrics summary now."
- Pull current metrics manually:
  ```bash
  python -c "
  import sqlite3, json
  conn = sqlite3.connect('data/telecom.db')
  rows = conn.execute('SELECT brand, net_sentiment_score, conversation_share_pct, complaint_pct FROM brand_metrics ORDER BY pipeline_run_id DESC LIMIT 3').fetchall()
  for r in rows: print(r)
  "
  ```
- File P1 issue using `.github/ISSUE_TEMPLATE/pipeline-failure.md`

**Communication template:**
> P1 declared [TIME]. Dashboard experiencing [ISSUE]. Engineers engaged. Manual metrics summary being prepared for executive review. Next update: [TIME+30min].

---

## P2 — Pipeline Failure, Missed Dashboard Refresh

**Trigger:** Pipeline did not complete by Sunday 06:00 UTC, or validation gate failed and cycle was aborted.

**Investigation:**

```bash
# Identify failed stage
python -c "
import sqlite3
conn = sqlite3.connect('data/telecom.db')
row = conn.execute('SELECT run_id, status, failed_count, low_confidence_pct FROM pipeline_runs ORDER BY started_at DESC LIMIT 1').fetchone()
print(row)
"

# Check application logs
tail -100 logs/pipeline.log
```

**By stage:**

| Failed Stage | First Action |
|---|---|
| Ingest | Check Nitter health, switch to fallback list, re-run `--stage ingest` |
| Classify | Check API key validity, review `token_usage` for budget exhaustion |
| Validate | Review quality report, adjust confidence gate if justified |
| Any | Check `logs/pipeline.log` for exception traceback |

**If unresolvable in 4 hours:**
- Publish prior week's dashboard with a staleness notice
- File P2 issue

**Communication template:**
> Pipeline run delayed — [STAGE] stage encountered [ISSUE]. Root cause under investigation. Dashboard refresh will be delayed beyond Monday 07:00 UTC. Prior week's data is available. Next update: [TIME+1h].

---

## P3 — Post-Publish Data Quality Issue

**Trigger:** Metric anomaly detected after dashboard is live (e.g., NSS swing >15 points week-over-week, single brand >60% of corpus).

**Investigation:**

```bash
# Trace affected posts
python -c "
import sqlite3
conn = sqlite3.connect('data/telecom.db')
# Replace <run_id> with current run
rows = conn.execute(\"SELECT brand, sentiment, COUNT(*) FROM posts WHERE pipeline_run_id='<run_id>' GROUP BY brand, sentiment\").fetchall()
for r in rows: print(r)
"
```

**Options:**
1. **Aggregation error only** → recalculate `brand_metrics` from existing `posts` table, re-publish
2. **Classification error** → run targeted re-classification on affected posts with `supersedes` chain
3. **Ingestion anomaly** → flag in `RISK-LOG.md`, note in next cycle's retrospective

**Communication template:**
> Data quality review in progress for [METRIC] on [BRAND]. Root cause: [DESCRIPTION]. Dashboard will be updated by [TIME]. Prior cycle data unaffected.

---

## Escalation Matrix Summary

| Condition | Action | Contact |
|---|---|---|
| P1 unresolved > 30 min | Manual metrics summary + stakeholder notify | Program Lead → Exec Sponsor |
| P2 unresolved > 4 hours | Publish prior week's data with staleness notice | Program Lead |
| P3 detected | Trace root cause, correct or note | Program Lead + Analytics Lead |
| Budget cap reached | Halt pipeline, review `token_usage` | Program Lead |
| Taxonomy drift suspected | Do not classify — consult ML Engineer | Program Lead → ML Engineer |
