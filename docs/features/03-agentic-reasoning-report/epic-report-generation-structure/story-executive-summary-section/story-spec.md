# Story: Generate Executive Summary Section

**Epic:** Report Generation & Structure
**PRD reference:** F3

## Functional Requirements
- Summarize shoot-day progress and cumulative burn in one short paragraph
  (e.g. "Day 12 of 45. $14,200 over planned burn. On track for 3.2% total overrun").
- Figures sourced from `story-cumulative-budget-burn`, never computed by the LLM.

## Acceptance Criteria
- [ ] Summary numbers match the underlying SQL query results exactly.
