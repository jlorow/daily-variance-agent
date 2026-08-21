# Feature: Daily Data Ingestion

**Business outcome:** Production staff can hand the agent a day's raw files
(timecards, wrap reports) and trust that the data lands in ClickHouse, correctly
parsed and normalized, without manual reconciliation.

**PRD reference:** F1 (Daily Data Ingestion), NFR: Reliability, Security, Scalability (§6)

## Epics in this feature

1. `epic-file-upload-ux` — the Streamlit upload experience and ingestion feedback
2. `epic-data-parsing-normalization` — parsing raw files into ClickHouse tables,
   including graceful handling of incomplete data
