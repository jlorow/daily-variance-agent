# Epic: File Upload UX

**Feature:** Daily Data Ingestion
**PRD reference:** F1

## Scope
The Streamlit-based upload flow that lets a user hand the agent the day's raw
files and see, within seconds, that ingestion succeeded or what went wrong.

## Epic-level UX
- Single upload surface accepting CSV/JSON timecards and PDF wrap reports together.
- Immediate visual feedback on ingestion progress (PRD demo script: "Data normalized
  in 3 seconds").
- Clear, non-technical error messaging when a file fails to parse — never a raw
  stack trace.

## Stories
- `story-upload-timecard-wrap-report`
- `story-ingestion-feedback-validation-ui`

## Out of scope
- Actual parsing/normalization logic (see `epic-data-parsing-normalization`).
