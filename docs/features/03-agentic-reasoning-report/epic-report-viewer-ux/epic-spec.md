# Epic: Report Viewer UX

**Feature:** Agentic Reasoning & Producer's Report
**PRD reference:** F3, §7.1 (Frontend: Streamlit)

## Scope
How the finished report is displayed inside the Streamlit app once generated.

## Epic-level UX
- Report renders as a scannable, sectioned view (matching the four report sections),
  not a wall of text.
- Loading state while the agent reasons should reflect real progress, not a generic spinner
  with no context, given the report can take up to the ~30s latency budget.

## Stories
- `story-display-report-streamlit`
