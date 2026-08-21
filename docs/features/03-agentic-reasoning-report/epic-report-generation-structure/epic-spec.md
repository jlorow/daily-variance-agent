# Epic: Report Generation & Structure

**Feature:** Agentic Reasoning & Producer's Report
**PRD reference:** F3

## Scope
The four structured sections of the producer's report, each grounded in
deterministic query results (Feature 2) and narrated by the LLM.

## Epic-level UX
- Sections must read as a single coherent briefing, not four disconnected blurbs.
- Every dollar/hour figure quoted in prose must trace back to a SQL result — never
  LLM-computed math (top PRD risk, §10).

## Stories
- `story-executive-summary-section`
- `story-critical-alerts-section`
- `story-risk-forecast-section`
- `story-recommended-actions-section`
