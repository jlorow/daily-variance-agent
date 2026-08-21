"""
ADK-compatible tool wrappers for the Daily Variance Agent.

These re-export the database tools so they can be registered directly with
google.adk.agents.Agent as plain Python functions (ADK 2.x infers tool
schemas from docstrings + type hints).
"""

from src.database.tools import (
    list_tables,
    get_table_schema,
    execute_query,
    get_variance_for_day,
    get_historical_benchmark,
)

__all__ = [
    "list_tables",
    "get_table_schema",
    "execute_query",
    "get_variance_for_day",
    "get_historical_benchmark",
]