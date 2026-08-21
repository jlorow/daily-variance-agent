"""Standalone async test script for ClickHouse Cloud MCP connectivity."""

import asyncio
import logging
import os
import sys
from pathlib import Path

# Ensure the project root is on sys.path so `src` imports resolve when
# running the script directly (e.g. `python scripts/test_mcp_connection.py`).
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv

from src.auth.clickhouse_mcp_auth import ClickHouseMCPClient

# Configure logging so that warnings/errors from the client are visible.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

load_dotenv()


async def main():
    print("Testing ClickHouse Cloud MCP connection...")
    client = ClickHouseMCPClient()

    try:
        # Test 1: Wake service
        print("Step 1: Waking service...")
        # (wake happens inside connect)

        # Test 2: Connect via MCP
        print("Step 2: Connecting via MCP...")
        async with client.connect() as session:
            print("  Connected successfully")

            # Test 3: List tables
            print("Step 3: Listing tables...")
            tables = await client.list_tables(session)
            print(f"  Tables found: {tables}")

            # Test 4: Run a simple query
            print("Step 4: Running test query...")
            result = await client.execute_query(session, "SELECT 1")
            print(f"  Query result: {result}")

            # Test 5: Run SHOW TABLES
            print("Step 5: Running SHOW TABLES...")
            result = await client.execute_query(session, "SHOW TABLES")
            print(f"  SHOW TABLES result: {result}")

        print("\nAll MCP tests passed.")

    except Exception as e:
        print(f"\nMCP test failed: {type(e).__name__}: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())