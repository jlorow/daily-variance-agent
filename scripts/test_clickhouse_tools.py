import os
import sys
from pathlib import Path

# Ensure project root is on Python path for src/ imports
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv

load_dotenv()

from src.database.client import get_clickhouse_client
from src.database.tools import list_tables, get_table_schema, execute_query, get_variance_for_day, get_historical_benchmark


def test_connection():
    print("Test 1: Direct connection...")
    client = get_clickhouse_client()
    result = client.query("SELECT 1")
    assert result.result_rows == [(1,)], f"Expected [(1,)], got {result.result_rows}"
    print("  PASS: Direct connection works")


def test_schema_creation():
    print("Test 2: Creating schema...")
    client = get_clickhouse_client()
    with open("src/database/schema.sql", "r", encoding="utf-8") as f:
        schema = f.read()
    # Split by semicolon and execute each statement
    for statement in schema.split(";"):
        stmt = statement.strip()
        if stmt:
            client.command(stmt)
    print("  PASS: Schema created")


def test_tables_exist():
    print("Test 3: Listing tables...")
    tables = list_tables()
    print(f"  Tables: {tables}")
    assert "shooting_schedule" in tables, f"Missing shooting_schedule in {tables}"
    assert "daily_actuals" in tables, f"Missing daily_actuals in {tables}"
    assert "production_benchmarks" in tables, f"Missing production_benchmarks in {tables}"
    print("  PASS: All 3 tables exist")


def test_seed_data():
    print("Test 4: Loading seed data...")
    # Import and run seed_data.py insertion
    from src.database.seed_data import generate_all_data
    generate_all_data(insert=True)
    print("  PASS: Seed data loaded")


def test_tools():
    print("Test 5: Testing tools...")
    tables = list_tables()
    print(f"  list_tables: {tables}")

    schema = get_table_schema("shooting_schedule")
    print(f"  shooting_schedule schema: {schema}")

    result = execute_query("SELECT COUNT(*) FROM shooting_schedule")
    print(f"  shooting_schedule count: {result}")

    # Test variance tool
    variance = get_variance_for_day(12)
    print(f"  variance for day 12: {variance['row_count']} rows")

    # Test benchmark tool
    benchmark = get_historical_benchmark("dialogue_int")
    print(f"  benchmark for dialogue_int: {benchmark}")

    print("  PASS: All tools work")


if __name__ == "__main__":
    test_connection()
    test_schema_creation()
    test_tables_exist()
    test_seed_data()
    test_tools()
    print("\n=== ALL TESTS PASSED ===")