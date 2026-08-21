# Epic: Planned vs Actual Variance Queries

**Feature:** Variance Analysis Engine
**PRD reference:** F2

## Scope
Deterministic SQL (via MCP tool calls) comparing planned schedule/budget against
actuals, and calculating cumulative budget burn.

## Epic-level UX
- No direct UI — this epic's output feeds the report (Feature 3). "UX" here means
  every number the agent later narrates must trace back to one of these queries.

## Stories
- `story-query-planned-vs-actual`
- `story-cumulative-budget-burn`
