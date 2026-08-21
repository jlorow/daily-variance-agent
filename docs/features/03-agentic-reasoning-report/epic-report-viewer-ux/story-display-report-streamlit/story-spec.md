# Story: Display Structured Report in Streamlit UI

**Epic:** Report Viewer UX
**PRD reference:** F3

## Functional Requirements
- Render the four report sections (Executive Summary, Critical Alerts, Risk Forecast,
  Recommended Actions) as distinct, clearly labeled blocks in the Streamlit app.
- Show a progress indicator while the agent is reasoning (up to ~30s).

## Story-level UX
- Critical Alerts visually distinct (e.g. flagged/highlighted) from the more
  narrative Executive Summary and Risk Forecast sections.

## Acceptance Criteria
- [ ] All four sections render distinctly once the report completes.
- [ ] A progress/loading state is visible for the full duration of report generation.
