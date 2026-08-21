import logging
from typing import Any

from src.database.client import get_clickhouse_client

logger = logging.getLogger(__name__)


def list_tables() -> list[str]:
    """
    List all tables in the current ClickHouse database.
    Returns a list of table names.
    """
    client = get_clickhouse_client()
    try:
        result = client.query("SHOW TABLES")
        return [row[0] for row in result.result_rows]
    except Exception as e:
        logger.error("Failed to list tables: %s", e)
        raise


def get_table_schema(table_name: str) -> list[dict]:
    """
    Get the schema (columns and types) for a given table.
    Returns a list of dicts with 'name' and 'type' keys.
    """
    client = get_clickhouse_client()
    try:
        result = client.query("DESCRIBE TABLE %(table_name)s", parameters={"table_name": table_name})
        return [
            {"name": row[0], "type": row[1]}
            for row in result.result_rows
        ]
    except Exception as e:
        logger.error("Failed to get table schema for %s: %s", table_name, e)
        raise


def execute_query(sql: str) -> dict[str, Any]:
    """
    Execute a SELECT query against ClickHouse with guardrails.
    Returns a dict with 'columns' and 'rows' keys.
    """
    stripped = sql.strip().upper()
    if not (stripped.startswith("SELECT") or stripped.startswith("SHOW")):
        return {"error": "Only SELECT and SHOW queries are allowed."}

    guardrailed_sql = f"{sql} SETTINGS max_execution_time=30, max_result_rows=1000"

    client = get_clickhouse_client()
    try:
        result = client.query(guardrailed_sql)
        columns = result.column_names
        rows = [list(row) for row in result.result_rows]
        return {
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
        }
    except Exception as e:
        logger.error("Query execution failed: %s", e)
        return {"error": str(e)}


def get_variance_for_day(shoot_day: int) -> dict[str, Any]:
    """
    Get planned vs actual variance for a specific shooting day.
    Joins shooting_schedule and daily_actuals.
    """
    sql = """
    SELECT
        s.scene_id,
        s.location,
        s.estimated_hours,
        a.actual_hours,
        a.actual_hours - s.estimated_hours AS variance_hours,
        s.estimated_cost,
        a.actual_cost,
        a.actual_cost - s.estimated_cost AS variance_cost,
        a.delay_reason,
        a.weather_impact
    FROM shooting_schedule AS s
    LEFT JOIN daily_actuals AS a
        ON s.shoot_day = a.shoot_day AND s.scene_id = a.scene_id
    WHERE s.shoot_day = %(shoot_day)s
    SETTINGS max_execution_time=30, max_result_rows=1000
    """

    client = get_clickhouse_client()
    try:
        result = client.query(sql, parameters={"shoot_day": shoot_day})
        columns = result.column_names
        rows = [list(row) for row in result.result_rows]
        return {
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
        }
    except Exception as e:
        logger.error("Failed to get variance for day %s: %s", shoot_day, e)
        return {"error": str(e)}


def get_historical_benchmark(scene_type: str) -> dict[str, Any]:
    """
    Get historical benchmark data for a scene type.
    """
    sql = """
    SELECT
        scene_type,
        avg_setup_time,
        avg_overtime_pct,
        weather_failure_rate
    FROM production_benchmarks
    WHERE scene_type = %(scene_type)s
    SETTINGS max_execution_time=30, max_result_rows=1000
    """

    client = get_clickhouse_client()
    try:
        result = client.query(sql, parameters={"scene_type": scene_type})
        columns = result.column_names
        rows = [list(row) for row in result.result_rows]
        return {
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
        }
    except Exception as e:
        logger.error("Failed to get benchmark for %s: %s", scene_type, e)
        return {"error": str(e)}