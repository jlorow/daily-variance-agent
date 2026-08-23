"""CSV timecard uploader for daily_actuals ingestion."""

import pandas as pd
from src.database.client import get_clickhouse_client


REQUIRED_COLUMNS = [
    "shoot_day",
    "scene_id",
    "actual_hours",
    "actual_cost",
    "crew_overtime_hours",
    "delay_reason",
    "weather_impact",
]


def upload_timecard_csv(file_path: str) -> dict:
    """
    Parse a CSV timecard file and insert rows into ClickHouse daily_actuals.

    Returns a summary dict with rows_inserted and shoot_days affected.
    """
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        return {"status": "error", "error": f"Failed to read CSV: {e}"}

    # Validate required columns
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        return {
            "status": "error",
            "error": f"Missing required columns: {missing}",
        }

    # Convert weather_impact to bool if string
    if df["weather_impact"].dtype == object:
        df["weather_impact"] = df["weather_impact"].map(
            lambda x: str(x).strip().lower() == "true" if pd.notna(x) else False
        )

    # Convert delay_reason empty strings to None
    df["delay_reason"] = df["delay_reason"].replace(r"^\s*$", None, regex=True)

    # Ensure numeric columns are correct type
    df["shoot_day"] = pd.to_numeric(df["shoot_day"], errors="coerce")
    df["actual_hours"] = pd.to_numeric(df["actual_hours"], errors="coerce")
    df["actual_cost"] = pd.to_numeric(df["actual_cost"], errors="coerce")
    df["crew_overtime_hours"] = pd.to_numeric(df["crew_overtime_hours"], errors="coerce")

    # Drop rows with NaN in critical columns after coercion
    df = df.dropna(subset=["shoot_day", "scene_id", "actual_hours", "actual_cost"])

    if df.empty:
        return {"status": "error", "error": "No valid rows to insert after validation."}

    # Prepare data as list of tuples for clickhouse-connect insert
    rows = [
        (
            int(row["shoot_day"]),
            str(row["scene_id"]),
            float(row["actual_hours"]),
            float(row["actual_cost"]),
            float(row["crew_overtime_hours"]),
            row["delay_reason"] if pd.notna(row["delay_reason"]) else None,
            bool(row["weather_impact"]),
        )
        for _, row in df.iterrows()
    ]

    client = get_clickhouse_client()
    try:
        client.insert(
            "daily_actuals",
            rows,
            column_names=REQUIRED_COLUMNS,
        )
    except Exception as e:
        return {"status": "error", "error": f"ClickHouse insert failed: {e}"}

    shoot_days = sorted(df["shoot_day"].astype(int).unique().tolist())

    return {
        "rows_inserted": len(rows),
        "shoot_days": shoot_days,
        "status": "success",
    }


def upload_shooting_schedule_csv(file_path: str) -> dict:
    """
    Parse a CSV shooting schedule and insert rows into ClickHouse shooting_schedule.
    Returns a summary dict with rows_inserted and status.
    """
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        return {"status": "error", "error": f"Failed to read CSV: {e}"}

    required_columns = [
        "shoot_day", "scene_id", "location", "int_ext",
        "estimated_hours", "estimated_cost", "crew_count",
    ]

    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        return {"status": "error", "error": f"Missing columns: {missing}"}

    # Ensure correct types
    df["shoot_day"] = df["shoot_day"].astype(int)
    df["crew_count"] = df["crew_count"].astype(int)
    df["estimated_hours"] = df["estimated_hours"].astype(float)
    df["estimated_cost"] = df["estimated_cost"].astype(float)

    client = get_clickhouse_client()
    rows = [
        (
            int(row["shoot_day"]),
            str(row["scene_id"]),
            str(row["location"]),
            str(row["int_ext"]),
            float(row["estimated_hours"]),
            float(row["estimated_cost"]),
            int(row["crew_count"]),
        )
        for _, row in df.iterrows()
    ]

    try:
        client.insert(
            "shooting_schedule",
            rows,
            column_names=required_columns,
        )
    except Exception as e:
        return {"status": "error", "error": f"ClickHouse insert failed: {e}"}

    return {
        "status": "success",
        "rows_inserted": len(rows),
        "shoot_days": sorted(df["shoot_day"].astype(int).unique().tolist()),
    }


def get_next_shoot_day() -> int:
    """
    Get the next available shoot_day from daily_actuals.

    Returns max(shoot_day) + 1, or 1 if table is empty.
    """
    client = get_clickhouse_client()
    try:
        result = client.query("SELECT MAX(shoot_day) FROM daily_actuals")
        max_day = result.first_row[0] if result.result_rows else None
        return int(max_day) + 1 if max_day is not None else 1
    except Exception:
        return 1