# RACI Matrix

**R** = Responsible &nbsp;|&nbsp; **A** = Accountable &nbsp;|&nbsp; **C** = Consulted &nbsp;|&nbsp; **I** = Informed

| Activity | Program Lead | Data Engineer | ML Engineer | Analytics Lead | Dashboard Dev | Exec Sponsor |
|---|---|---|---|---|---|---|
| Taxonomy design and update | A | I | R | C | I | I |
| Taxonomy approval gate | A | I | C | C | I | I |
| Pipeline execution (weekly) | A | R | I | I | I | I |
| Data quality gate sign-off | A | C | C | R | I | I |
| Classification quality review | A | I | R | C | I | I |
| Insight generation | R | I | C | A | I | C |
| Insight quality review | A | I | I | R | I | C |
| Dashboard publish | A | I | I | C | R | I |
| Incident response (P1) | A/R | R | C | I | C | I |
| Incident response (P2/P3) | A | R | C | C | C | I |
| Risk log maintenance | A/R | C | C | C | I | I |
| Budget tracking | A/R | I | I | I | I | C |
| Stakeholder reporting | A/R | I | I | C | I | I |
| CI/CD pipeline maintenance | A/R | R | C | I | C | I |
| Onboarding new operators | A/R | C | C | I | I | I |

---

## Role Definitions

| Role | Scope |
|---|---|
| **Program Lead** | Owns delivery end-to-end. Accountable for schedule, quality, budget, and stakeholder communication. |
| **Data Engineer** | Owns ingestion pipeline, cleaning, and DB operations. Executes weekly pipeline run. |
| **ML Engineer** | Owns taxonomy design, prompt strategy, classification quality, and embedding routing. |
| **Analytics Lead** | Owns aggregation logic, trend analysis, quality gate review, and insight framing. |
| **Dashboard Dev** | Owns Streamlit dashboard design, Plotly charts, and dashboard publish. |
| **Exec Sponsor** | Approves strategic direction, receives weekly dashboard, consulted on insight narratives. |
