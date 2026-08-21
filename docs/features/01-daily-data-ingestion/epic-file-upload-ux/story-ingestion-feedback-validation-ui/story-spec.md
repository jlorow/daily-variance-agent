# Story: Ingestion Feedback & Validation UI

**Epic:** File Upload UX
**PRD reference:** F1

## Functional Requirements
- After submission, UI shows a live progress/status indicator until ingestion completes.
- On success, UI confirms rows were normalized (per-file summary).
- On failure, UI surfaces a plain-language reason (e.g. "missing crew ID column"),
  not a raw error/stack trace.

## Non-Functional Requirements
- Reliability: failures on one file must not block ingestion of other valid files
  in the same batch.

## Story-level UX
- Success state matches the PRD demo beat ("Data normalized in N seconds").
- Failure state is visually distinct (not just a color change) and actionable.

## Acceptance Criteria
- [ ] Ingestion status updates without requiring page refresh.
- [ ] Successful ingestion shows a per-file confirmation summary.
- [ ] Failed files show a specific, non-technical reason and don't block the batch.
