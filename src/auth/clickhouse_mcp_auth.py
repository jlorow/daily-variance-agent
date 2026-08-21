"""MCP client wrapper for ClickHouse Cloud with auth refresh and idle wake handling."""

from __future__ import annotations

import asyncio
import base64
import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime, timedelta

from mcp import ClientSession
from mcp.client.sse import sse_client

from src.database.client import get_clickhouse_client

logger = logging.getLogger(__name__)


class ClickHouseMCPClient:
    """Async MCP client for ClickHouse Cloud.

    Handles Basic/Bearer authentication, hourly token refresh, and idle
    service wake-up via SQL ping before establishing MCP sessions.
    """

    # ------------------------------------------------------------------ #
    # Construction
    # ------------------------------------------------------------------ #

    def __init__(self) -> None:
        self.mcp_url = os.getenv("CLICKHOUSE_MCP_URL")
        self.service_id = os.getenv("CLICKHOUSE_SERVICE_ID")
        self.username = os.getenv("CLICKHOUSE_USERNAME")
        self.password = os.getenv("CLICKHOUSE_PASSWORD")
        self.host = os.getenv("CLICKHOUSE_HOST")

        if not all([self.mcp_url, self.username, self.password]):
            raise ValueError(
                "Missing required ClickHouse credentials. "
                "Ensure CLICKHOUSE_MCP_URL, CLICKHOUSE_USERNAME, and CLICKHOUSE_PASSWORD are set."
            )

        self.access_token: str | None = None
        self.token_expires_at: datetime | None = None

    # ------------------------------------------------------------------ #
    # Auth helpers
    # ------------------------------------------------------------------ #

    def _get_auth_headers(self) -> dict[str, str]:
        """Return headers dict with Authorization header.

        Uses Bearer token if available and not expired; otherwise falls
        back to Basic auth (username:password base64).
        """
        if self.access_token and self.token_expires_at and datetime.now() < self.token_expires_at:
            return {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json",
            }

        credentials = f"{self.username}:{self.password}"
        encoded = base64.b64encode(credentials.encode()).decode()
        return {
            "Authorization": f"Basic {encoded}",
            "Content-Type": "application/json",
        }

    def _refresh_token(self) -> dict[str, str]:
        """Force a token refresh and return fresh auth headers.

        For ClickHouse Cloud MCP, password-based Basic auth is accepted
        continuously, so we treat re-deriving the Basic header as a
        \"refresh\" and reset the expiry window.
        """
        self.access_token = None
        self.token_expires_at = datetime.now() + timedelta(minutes=55)
        logger.info("Token refreshed — new expiry at %s", self.token_expires_at.isoformat())
        return self._get_auth_headers()

    # ------------------------------------------------------------------ #
    # Idle wake
    # ------------------------------------------------------------------ #

    async def _wake_service(self) -> None:
        """Ping the ClickHouse SQL endpoint to wake the service from idle.

        Retries up to 3 times with 5-second delays. Logs warnings on
        failure but does not raise, allowing the MCP connect to proceed.
        """
        logger.info("Waking ClickHouse Cloud service from idle...")
        max_retries = 3
        for attempt in range(1, max_retries + 1):
            try:
                client = get_clickhouse_client()
                client.command("SELECT 1")
                logger.info("ClickHouse Cloud service is awake.")
                return
            except Exception as exc:  # noqa: BLE001
                logger.warning(
                    "Wake ping attempt %d/%d failed: %s: %s",
                    attempt,
                    max_retries,
                    type(exc).__name__,
                    exc,
                )
                if attempt < max_retries:
                    await asyncio.sleep(5.0)
        logger.warning("All wake ping attempts failed. Proceeding anyway...")

    # ------------------------------------------------------------------ #
    # Connection
    # ------------------------------------------------------------------ #

    @staticmethod
    def _is_status_in_exception(exc: Exception, status_code: int) -> bool:
        """Recursively check if *exc* or any nested exception carries the given HTTP status."""
        if hasattr(exc, "response") and getattr(exc.response, "status_code", None) == status_code:
            return True
        error_str = str(exc).lower()
        if str(status_code) in error_str:
            return True
        if hasattr(exc, "exceptions"):
            for sub in exc.exceptions:
                if ClickHouseMCPClient._is_status_in_exception(sub, status_code):
                    return True
        return False

    async def _create_session(self) -> tuple:
        """Create and return (sse_cm, session) with auth retry on 401/403/405.

        Internal helper used by ``connect()``.
        """
        headers = self._get_auth_headers()

        urls_to_try = [self.mcp_url]
        if not self.mcp_url.endswith("/sse"):
            urls_to_try.append(self.mcp_url.rstrip("/") + "/sse")

        last_exc = None
        for url in urls_to_try:

            async def _try_connect(hdrs: dict[str, str], target_url: str = url):
                logger.info("Connecting to MCP SSE endpoint: %s", target_url)
                cm = sse_client(target_url, headers=hdrs, timeout=30)
                read_stream, write_stream = await cm.__aenter__()
                session = ClientSession(read_stream, write_stream)
                await session.__aenter__()
                await session.initialize()
                return cm, session

            try:
                return await _try_connect(headers)
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
                is_405 = self._is_status_in_exception(exc, 405)
                is_auth_error = (
                    self._is_status_in_exception(exc, 401)
                    or self._is_status_in_exception(exc, 403)
                    or "unauthorized" in str(exc).lower()
                    or "authentication" in str(exc).lower()
                )

                if is_405 and url != urls_to_try[-1]:
                    logger.warning("Got 405 on %s, trying %s...", url, urls_to_try[-1])
                    continue

                if is_auth_error:
                    logger.warning("Authentication failed (%s), attempting token refresh...", exc)
                    headers = self._refresh_token()
                    try:
                        return await _try_connect(headers)
                    except Exception as exc2:
                        logger.error("MCP connection failed after token refresh: %s: %s", type(exc2).__name__, exc2)
                        raise

                logger.error("MCP connection failed: %s: %s", type(exc).__name__, exc)
                raise

        raise last_exc

    @asynccontextmanager
    async def connect(self) -> ClientSession:
        """Async context manager that yields an initialized ``ClientSession``.

        Steps:
        1. Wake the ClickHouse service (idle timeout handling).
        2. Obtain fresh auth headers.
        3. Open SSE transport and initialize the MCP session.
        4. Yield the session for tool calls.
        """
        await self._wake_service()

        sse_cm = None
        session = None
        try:
            sse_cm, session = await self._create_session()
            yield session
        finally:
            if session is not None:
                await session.__aexit__(None, None, None)
            if sse_cm is not None:
                await sse_cm.__aexit__(None, None, None)

    # ------------------------------------------------------------------ #
    # Tool wrappers
    # ------------------------------------------------------------------ #

    async def list_tables(self, session: ClientSession) -> list:
        """Call the MCP ``list_tables`` tool and return the table names."""
        result = await session.call_tool("list_tables", {})
        content = getattr(result, "content", result)
        if isinstance(content, list) and len(content) == 1:
            text = getattr(content[0], "text", str(content[0]))
            return [t.strip() for t in text.split(",") if t.strip()]
        return content

    async def execute_query(self, session: ClientSession, sql: str) -> dict:
        """Call the MCP query tool with guardrail settings.

        Settings:
        - max_execution_time=30
        - max_result_rows=1000
        - max_result_rows_to_read=100000
        """
        arguments = {
            "query": sql,
            "settings": {
                "max_execution_time": 30,
                "max_result_rows": 1000,
                "max_result_rows_to_read": 100000,
            },
        }
        result = await session.call_tool("run_query", arguments)
        content = getattr(result, "content", result)
        return {"content": content, "isError": getattr(result, "isError", False)}

    # ------------------------------------------------------------------ #
    # Cleanup
    # ------------------------------------------------------------------ #

    async def close(self, session: ClientSession) -> None:
        """Cleanly close an MCP session."""
        await session.__aexit__(None, None, None)