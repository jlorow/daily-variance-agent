# Story: Anomaly Identification

**Epic:** Historical Benchmark Comparison & Anomaly Detection
**PRD reference:** F2

## Functional Requirements
- Flag deltas that exceed a meaningful threshold vs. historical benchmark
  (e.g. OT % far above historical average) as anomalies for the agent to reason about.
- Anomalies drive which follow-up queries the agent chooses to run next
  (see `epic-agent-reasoning-orchestration`).

## Acceptance Criteria
- [ ] A known-anomalous scenario (e.g. 340% OT vs. historical average) is correctly flagged.
- [ ] Non-anomalous data does not produce false positives.
