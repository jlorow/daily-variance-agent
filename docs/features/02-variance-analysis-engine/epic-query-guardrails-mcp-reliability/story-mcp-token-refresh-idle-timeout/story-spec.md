# Story: MCP Token Refresh & Idle-Timeout Handling

**Epic:** Query Guardrails & MCP Reliability
**PRD reference:** §7.4

## Functional Requirements
- MCP session token is refreshed on an hourly cadence automatically.
- Connections idle for 15+ minutes are detected and re-established rather than
  assumed valid.

## Non-Functional Requirements
- Reliability: agent invocations after a long idle gap must not silently fail auth.

## Acceptance Criteria
- [ ] A session held open past 1 hour still authenticates successfully.
- [ ] A connection idle past 15 minutes is transparently re-established before use.
