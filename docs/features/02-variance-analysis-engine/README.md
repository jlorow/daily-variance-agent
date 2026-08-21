# Feature: Variance Analysis Engine

**Business outcome:** Every night's actuals are compared against plan and
history in ClickHouse, in real time, deterministically — the numbers the
agent reports must always be verifiably correct, never LLM arithmetic.

**PRD reference:** F2 (Real-Time Variance Querying), §7.4 (MCP Integration), §6 NFR (Accuracy, Scalability)

## Epics in this feature

1. `epic-planned-vs-actual-queries` — core variance/burn calculations
2. `epic-historical-benchmark-anomaly-detection` — comparison against past productions
3. `epic-query-guardrails-mcp-reliability` — the operational constraints that keep
   ClickHouse/MCP access safe and reliable
