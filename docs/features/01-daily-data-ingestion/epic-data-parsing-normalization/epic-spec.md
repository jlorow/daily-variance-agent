# Epic: Data Parsing & Normalization

**Feature:** Daily Data Ingestion
**PRD reference:** F1, NFR: Reliability, Security, Scalability

## Scope
Backend parsing of raw CSV/JSON/PDF files into the three ClickHouse tables
(`daily_actuals`, `crew_time`/`shooting_schedule`, `scene_status`), via
GCS + Cloud Functions, including graceful handling of incomplete data and
PII-safe normalization.

## Epic-level UX
- No direct end-user UX (backend epic) — user-facing outcomes are covered by
  `epic-file-upload-ux`. This epic's "UX" is data-quality trustworthiness: a
  user should never doubt whether their upload was interpreted correctly.

## Stories
- `story-parse-csv-json-timecards`
- `story-parse-pdf-wrap-reports`
- `story-handle-incomplete-data`

## Out of scope
- Querying/analyzing the normalized data (see Feature 2: Variance Analysis Engine).
