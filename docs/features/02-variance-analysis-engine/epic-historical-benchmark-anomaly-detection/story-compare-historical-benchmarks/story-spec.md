# Story: Compare Against Historical Production Benchmarks

**Epic:** Historical Benchmark Comparison & Anomaly Detection
**PRD reference:** F2

## Functional Requirements
- Query `production_benchmarks` (avg setup time, avg OT %, weather failure rate)
  and compare against today's `daily_actuals` by scene type.

## Acceptance Criteria
- [ ] Comparison query returns a per-scene-type delta against historical averages.
