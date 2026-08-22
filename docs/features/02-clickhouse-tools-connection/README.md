# ClickHouse Tools + Connection

Status: Done

## Decision Log
- **Pivoted from ClickHouse Cloud managed MCP to clickhouse-connect ADK tools.**
- Date: August 2026
- Reason: ClickHouse Cloud managed MCP (https://mcp.clickhouse.cloud/mcp) uses OAuth/web flow incompatible with the Python `mcp` library (v1.29.0). The `sse_client` transport expects an SSE endpoint; the managed MCP returns HTML (OAuth redirect) and 404 on /sse.
- Alternative evaluated: Self-hosted mcp-clickhouse server. Rejected due to infrastructure overhead for a time-constrained hackathon.
- Chosen path: Direct `clickhouse-connect` for ingestion + agent SQL queries. This satisfies the hackathon rule "partner service must be imported and called in code" via the official ClickHouse Python driver.

## Epics
- epic-clickhouse-connect-tools
- epic-schema-deployment

## Stories
- story-create-adk-tool-wrappers
- story-deploy-schema-and-seed-data

## Files
- src/database/client.py
- src/database/tools.py
- scripts/test_clickhouse_tools.py

## Notes
- mcp library remains in pyproject.toml as a harmless dependency but is unused.
- All database interactions use clickhouse-connect with query guardrails.
