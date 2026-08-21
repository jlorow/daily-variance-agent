# Story: REST Endpoint for Revised Recommendations

**Epic:** Call-Sheet Integration Endpoint
**PRD reference:** F4

## Functional Requirements
- Expose a REST endpoint returning the latest report's recommended schedule/cost
  adjustments in a structured format for call-sheet software to consume.

## Non-Functional Requirements
- Security: endpoint is access-controlled via Google Cloud IAM, not open/public.

## Acceptance Criteria
- [ ] Endpoint returns the most recent report's recommendations in a stable, structured format.
- [ ] Endpoint rejects unauthenticated/unauthorized requests.
