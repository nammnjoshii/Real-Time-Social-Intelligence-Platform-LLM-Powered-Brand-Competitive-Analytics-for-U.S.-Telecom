---
name: Pipeline Failure
about: Report a pipeline execution failure or data quality incident
labels: pipeline, incident
---

## Incident Summary
<!-- One sentence: what failed, when, what was the impact -->

## Affected Stage
- [ ] Ingestion
- [ ] Cleaning
- [ ] Brand recognition
- [ ] Classification
- [ ] Validation
- [ ] Aggregation
- [ ] Insight generation
- [ ] Dashboard

## Pipeline Run ID
<!-- From pipeline_runs table: SELECT run_id FROM pipeline_runs ORDER BY started_at DESC LIMIT 1 -->

## Error Output
```
<!-- Paste relevant log output here -->
```

## Data Impact
<!-- Were any posts lost? Was the dashboard affected? Was an executive review impacted? -->

## Workaround Applied
<!-- What was done to mitigate immediately? -->

## Root Cause (if known)

## Resolution
<!-- What permanent fix was applied or is planned? -->
