# Story: Parse CSV/JSON Timecards

**Epic:** Data Parsing & Normalization
**PRD reference:** F1, §7.2 (data model)

## Functional Requirements
- Parse CSV/JSON timecard exports (crew ID, role, call time, wrap time, meal penalties).
- Normalize parsed rows into ClickHouse `crew_time` / `daily_actuals` tables per the
  locked schema in the tech-stack spec.

## Non-Functional Requirements
- Security: only anonymized crew IDs and role categories are persisted downstream
  to anything the LLM will read — no PII in fields the agent can access.
- Scalability: schema/pipeline must handle 10,000+ rows/day per production.

## Acceptance Criteria
- [ ] Valid CSV and JSON timecard files both parse into the same normalized shape.
- [ ] Rows land in ClickHouse matching the locked schema.
- [ ] No PII fields beyond anonymized crew ID/role reach downstream tables.
