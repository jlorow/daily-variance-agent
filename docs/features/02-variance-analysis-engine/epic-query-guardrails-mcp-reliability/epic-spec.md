# Epic: Query Guardrails & MCP Reliability

**Feature:** Variance Analysis Engine
**PRD reference:** §7.4 (MCP Integration)

## Scope
The operational safety net around every ClickHouse MCP call: guardrails against
runaway queries, and handling the managed MCP server's known quirks (hourly token
refresh, 15-minute idle timeout).

## Stories
- `story-query-guardrails`
- `story-mcp-token-refresh-idle-timeout`
