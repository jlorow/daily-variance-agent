# Story: Handle Missing/Incomplete Data Gracefully

**Epic:** Data Parsing & Normalization
**PRD reference:** §6 NFR (Reliability)

## Functional Requirements
- When a required field is missing (e.g. incomplete timecard), the pipeline flags
  the gap explicitly rather than guessing or dropping the record silently.
- Flagged gaps are visible downstream so the agent can note them in the report
  rather than presenting incomplete data as complete.

## Non-Functional Requirements
- Reliability (§6): "Agent must gracefully handle missing data fields by flagging
  gaps rather than hallucinating."

## Acceptance Criteria
- [ ] A file with a missing required field ingests successfully with the gap flagged.
- [ ] Flagged gaps are queryable/visible to the agent's reasoning layer.
- [ ] No missing field is ever silently defaulted to a fabricated value.
