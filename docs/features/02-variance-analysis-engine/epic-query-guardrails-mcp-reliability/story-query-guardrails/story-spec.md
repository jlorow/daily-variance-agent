# Story: Query Guardrails

**Epic:** Query Guardrails & MCP Reliability
**PRD reference:** §7.4

## Functional Requirements
- Every agent-issued ClickHouse query sets `max_execution_time`, `max_result_rows`,
  and `max_result_rows_to_read`.
- Queries exceeding guardrails fail safely with a clear error, not a hang or crash.

## Acceptance Criteria
- [ ] A deliberately oversized/slow query is rejected by the guardrail, not left to run.
