# Story: Parse PDF Wrap Reports

**Epic:** Data Parsing & Normalization
**PRD reference:** F1, §7.2 (data model)

## Functional Requirements
- Extract scenes shot, pages completed, setups, and delays from PDF wrap reports.
- Normalize into the `scene_status` / `daily_actuals` ClickHouse tables.

## Non-Functional Requirements
- Reliability: malformed or partially-scanned PDFs must not crash the ingestion job.

## Acceptance Criteria
- [ ] A standard wrap report PDF parses into structured scene-level rows.
- [ ] Extracted fields map correctly to the locked ClickHouse schema.
