# Story: Upload Timecard & Wrap Report Files

**Epic:** File Upload UX
**PRD reference:** F1

## Functional Requirements
- User can upload CSV/JSON timecard exports and PDF wrap reports from the
  Streamlit UI in a single session.
- Multiple files can be attached before triggering ingestion.
- Uploaded files are handed off to the ingestion pipeline (GCS + Cloud Functions).

## Non-Functional Requirements
- Accepts file types matching F1 spec only (CSV, JSON, PDF); reject others client-side.

## Story-level UX
- Drag-and-drop + click-to-browse upload widget.
- Uploaded file list shown with name and type before submission.

## Acceptance Criteria
- [ ] User can select/drag one or more valid files and see them listed before submit.
- [ ] Submitting triggers the ingestion pipeline for all attached files.
- [ ] Invalid file types are rejected with an inline message before upload.
