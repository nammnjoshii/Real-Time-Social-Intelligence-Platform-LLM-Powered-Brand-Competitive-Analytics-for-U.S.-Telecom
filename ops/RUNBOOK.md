# Pipeline Operator Runbook

**Service:** U.S. Telecom Social Listening Intelligence Platform
**Owner:** Nammn Joshii
**Cadence:** Weekly — Sunday 02:00 UTC ingest → Monday 07:00 UTC dashboard live
**Escalation:** See [ESCALATION-PATHS.md](ESCALATION-PATHS.md)

---

## Pre-flight Checklist

Run before every cycle. Do not proceed if any item fails.

```bash
# 1. Confirm DB is accessible
python -c "import sqlite3; sqlite3.connect('data/telecom.db').execute('SELECT 1')" && echo "DB OK"

# 2. Confirm API key is set
python -c "import os; from dotenv import load_dotenv; load_dotenv(); key=os.getenv('ANTHROPIC_API_KEY'); print('API KEY OK' if key else 'MISSING API KEY')"

# 3. Check Nitter instance health (expect at least 5 of 8 reachable)
python -m src.ingest --check-nitter

# 4. Confirm disk space (need >500MB free)
df -h . | awk 'NR==2 {print "Available: " $4}'

# 5. Confirm previous run completed cleanly
python -c "
import sqlite3
conn = sqlite3.connect('data/telecom.db')
row = conn.execute('SELECT run_id, status, completed_at FROM pipeline_runs ORDER BY started_at DESC LIMIT 1').fetchone()
print(f'Last run: {row[0]} | Status: {row[1]} | Completed: {row[2]}')
"
```

Expected: all checks pass. If any fail, see [ESCALATION-PATHS.md](ESCALATION-PATHS.md).

---

## Step-by-Step Execution

### Stage 1 — Ingestion (~45 min)

```bash
python -m src.pipeline --stage ingest
```

Expected output:
```
[INGEST] Reddit: 500 posts collected
[INGEST] X (Nitter): 498 posts collected
[INGEST] Trustpilot: 502 posts collected
[INGEST] Total: 1,500 posts → raw_posts table
```

Failure mode: `Volume below minimum threshold (1,200)` → check Nitter fallback list, re-run with `--retry-ingest`

---

### Stage 2 — Cleaning (~10 min)

```bash
python -m src.pipeline --stage clean
```

Expected output:
```
[CLEAN] 1,500 raw posts → 1,487 after dedup + spam removal
[CLEAN] MinHash LSH: 8 near-duplicates removed
[CLEAN] Spam/promotional: 5 removed
```

Failure mode: `<1,200 posts after cleaning` → review `filter_applied` column in `cleaned_posts` table

---

### Stage 3 — Brand Recognition (~5 min)

```bash
python -m src.pipeline --stage brand
```

Expected output:
```
[BRAND] High confidence: 1,102 | Medium: 312 | Low: 73
[BRAND] Multi-brand posts: 87
```

Failure mode: `Low-confidence > 20%` → manual review prompt. Check `brand_confidence = 'Low'` in `branded_posts`.

---

### Stage 4 — Classification (~45 min)

```bash
python -m src.pipeline --stage classify
```

Expected output:
```
[CLASSIFY] Embedding fast-path: 67% of Pillar/Category assignments
[CLASSIFY] API calls: 487 batches of 50 posts
[CLASSIFY] Success: 1,471 | Low-confidence: 16 (1.1%) | Failed: 0
[CLASSIFY] Estimated cost: $11.20
```

Failure mode: `Low-confidence > 20%` → manual review prompt. Decision: approve continuation or abort cycle.

---

### GATE 1 — Taxonomy Approval

Review the classification quality report:

```bash
python -m src.validate --report
```

Check: topic distribution is reasonable, no single topic >30% of posts, sentiment distribution not extreme (no brand >80% Negative). If taxonomy drift detected, consult ML Engineer before proceeding.

```bash
# Approve and lock taxonomy for this cycle
python -m src.pipeline --approve-taxonomy
```

---

### Stage 5 — Validation (~5 min)

```bash
python -m src.pipeline --stage validate
```

Expected output:
```
[VALIDATE] Schema pass rate: 94.2%
[VALIDATE] Confidence gate: PASS (1.1% Low-confidence)
[VALIDATE] Distribution sanity: PASS
[VALIDATE] Platform parity: PASS (T-Mobile 42%, Verizon 31%, AT&T 27%)
```

Failure mode: `Schema pass rate < 90%` → P2 incident. See ESCALATION-PATHS.md.

---

### Stage 6 — Aggregation + Trends (~5 min)

```bash
python -m src.pipeline --stage aggregate
```

Expected output:
```
[AGGREGATE] brand_metrics: 3 rows written
[AGGREGATE] daily_trends: 21 rows written (7 days × 3 brands)
[AGGREGATE] top_topics: 150 rows written (50 per brand)
[AGGREGATE] T-Mobile NSS: -12.4 | Verizon NSS: -18.7 | AT&T NSS: -21.2
```

---

### Stage 7 — Insight Generation (~5 min)

```bash
python -m src.pipeline --stage insights
```

Expected output:
```
[INSIGHTS] Executive brief generated
[INSIGHTS] Top complaints: 3 identified
[INSIGHTS] Emerging topics: 2 flagged
[INSIGHTS] Estimated cost: $1.80
```

---

### GATE 2 — Insight Quality Review

Read the generated executive brief:

```bash
python -m src.insights --print-brief
```

Check: recommendations are coherent, no hallucinated statistics, emerging topics are genuinely new (>1% this cycle, <1% prior cycle). If issues found, regenerate:

```bash
python -m src.pipeline --regenerate-insights
```

Once satisfied:
```bash
python -m src.pipeline --approve-insights
```

---

### Stage 8 — Dashboard Publish

```bash
python -m streamlit run app/dashboard.py
```

Verify:
- KPI cards show current cycle data
- All three brands appear in charts
- 7-day trend lines are populated
- No error messages in the Streamlit console

---

## Post-Run Verification

```bash
python -c "
import sqlite3
conn = sqlite3.connect('data/telecom.db')
run = conn.execute('SELECT run_id, status, post_count, classified_count FROM pipeline_runs ORDER BY started_at DESC LIMIT 1').fetchone()
print(f'Run: {run[0]}')
print(f'Status: {run[1]}')
print(f'Posts: {run[2]} | Classified: {run[3]}')
"
```

Expected: `status = completed`, `classified_count` between 1,200 and 1,600.

Record the cycle cost:
```bash
python -c "from src.cost_tracker import generate_cost_report; import json; print(json.dumps(generate_cost_report('<run_id>'), indent=2))"
```

---

## Common Failures and Resolution

| Failure | Stage | Resolution | Severity |
|---|---|---|---|
| Nitter instances unreachable | Ingest | Switch to fallback list: `--nitter-instance backup` | P3 |
| Post volume < 1,200 | Ingest | Check Nitter health, retry with `--retry-ingest` | P2 if unresolved |
| Low-confidence gate triggered | Classify | Review Low-confidence posts, adjust threshold if justified | P3 |
| Schema pass rate < 90% | Validate | Review failed posts in `posts` table, check prompt version | P2 |
| Dashboard not loading | Publish | Check `pipeline_runs.status`, restart Streamlit | P1 if before exec review |
| Budget alert triggered | Any | Review `token_usage` table, identify retry loop | P2 |

---

## Communication Templates

**Cycle start notification:**
> Pipeline run started [TIME] UTC. Estimated completion: [TIME+4h] UTC. Dashboard refresh on track for Monday 07:00 UTC.

**Delay notification:**
> Pipeline run delayed at [STAGE] stage. Root cause under investigation. Dashboard refresh may be impacted. Next update: [TIME+1h] UTC.

**Completion notification:**
> Pipeline run complete [TIME] UTC. [N] posts classified across 3 brands. Dashboard live. T-Mobile NSS: [X]% | Verizon: [X]% | AT&T: [X]%.

**Issue notification:**
> Pipeline issue detected at [STAGE]. [DESCRIPTION]. Estimated resolution: [TIME]. Dashboard publish may be delayed. Escalation path activated per ESCALATION-PATHS.md.
