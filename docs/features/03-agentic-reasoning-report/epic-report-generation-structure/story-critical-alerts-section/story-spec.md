# Story: Generate Critical Alerts Section

**Epic:** Report Generation & Structure
**PRD reference:** F3

## Functional Requirements
- List specific scene-level overruns with cause and dollar impact
  (e.g. "Scene 23 ran 4.5 hours over. Cause: equipment delay. Impact: $8,400").
- Sourced from `story-query-planned-vs-actual` and `story-anomaly-identification`.

## Acceptance Criteria
- [ ] Each alert cites a specific scene, cause, and dollar/hour figure traceable to SQL.
