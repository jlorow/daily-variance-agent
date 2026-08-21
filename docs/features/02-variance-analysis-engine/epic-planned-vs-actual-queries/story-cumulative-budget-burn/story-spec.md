# Story: Cumulative Budget Burn Calculation

**Epic:** Planned vs Actual Variance Queries
**PRD reference:** F2

## Functional Requirements
- Compute running cumulative cost burn across shoot days
  (`SUM(daily_cost) OVER (ORDER BY shoot_day)`).
- Result feeds the Executive Summary section of the report (e.g. "Day 12 of 45,
  $14,200 over planned burn").

## Non-Functional Requirements
- Accuracy: deterministic SQL only.

## Acceptance Criteria
- [ ] Cumulative burn is correct across a multi-day sequence including gaps.
- [ ] Output format matches what the report-generation epic expects as input.
