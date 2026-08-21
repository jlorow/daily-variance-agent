# Story: Dynamic Query Planning Based on Daily Anomalies

**Epic:** Agent Reasoning Orchestration
**PRD reference:** F3

## Functional Requirements
- Agent selects which ClickHouse MCP tool calls to make based on anomalies surfaced
  by `epic-historical-benchmark-anomaly-detection`, not a hardcoded query sequence.

## Non-Functional Requirements
- Latency: full reasoning + query loop must complete within the <30s report-generation budget.

## Acceptance Criteria
- [ ] Given different anomaly profiles, the agent issues different query sequences.
- [ ] End-to-end reasoning loop completes within the latency budget in a normal case.
