# Story: Query Planned vs Actual

**Epic:** Planned vs Actual Variance Queries
**PRD reference:** F2

## Functional Requirements
- Join `daily_actuals` against `shooting_schedule` to compute variance per scene
  (hours, cost, crew count vs plan).
- Query is invoked dynamically by the agent via MCP tool calls, not hardcoded
  into a fixed pipeline.

## Non-Functional Requirements
- Accuracy: all variance figures are computed in SQL, never approximated by the LLM.

## Acceptance Criteria
- [ ] Given actuals and a matching planned schedule, variance per scene is correct
      to the dollar/hour.
- [ ] Query respects the guardrails defined in `epic-query-guardrails-mcp-reliability`.
