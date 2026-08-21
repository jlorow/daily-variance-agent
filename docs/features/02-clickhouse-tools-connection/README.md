# ClickHouse Tools + Connection

Status: In Progress

## Decision Log
- Pivoted from ClickHouse Cloud managed MCP to clickhouse-connect ADK tools.
- Reason: Managed MCP uses OAuth/web flow incompatible with Python mcp library.
- clickhouse-connect is the official ClickHouse Python driver and satisfies hackathon requirements.

## Epics
- epic-clickhouse-connect-tools
- epic-schema-deployment

## Stories
- story-create-adk-tool-wrappers
- story-deploy-schema-and-seed-data