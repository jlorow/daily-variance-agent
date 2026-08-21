</content>
<write_to_file>
<path>src/agent/__init__.py</path>
<content></content>
<write_to_file>
<path>src/agent/agent.py</path>
<content># Agent logic will be implemented in Story 3 (ADK Agent Scaffold)
</content>
<write_to_file>
<path>src/agent/tools.py</path>
<content># Agent tools will be implemented in Story 3 (ADK Agent Scaffold)
</content>
<write_to_file>
<path>src/agent/prompts.py</path>
<content># Agent prompts will be implemented in Story 3 (ADK Agent Scaffold)
</content>
<write_to_file>
<path>src/auth/__init__.py</path>
<content></content>
<write_to_file>
<path>src/auth/clickhouse_mcp_auth.py</path>
<content># ClickHouse MCP auth will be implemented in Story 2 (MCP Connection & Token Refresh)
</content>
<write_to_file>
<path>src/database/__init__.py</path>
<content></content>
<write_to_file>
<path>src/database/schema.sql</path>
<content>-- Planned shooting schedule
CREATE TABLE IF NOT EXISTS shooting_schedule (
    shoot_day UInt16,
    scene_id String,
    location String,
    int_ext Enum('INT', 'EXT'),
    estimated_hours Float32,
    estimated_cost Float32,
    crew_count UInt16
) ENGINE = MergeTree()
ORDER BY shoot_day;

-- Daily actuals (ingested each evening)
CREATE TABLE IF NOT EXISTS daily_actuals (
    shoot_day UInt16,
    scene_id String,
    actual_hours Float32,
    actual_cost Float32,
    crew_overtime_hours Float32,
    delay_reason Nullable(String),
    weather_impact Bool,
    inserted_at DateTime DEFAULT now()
) ENGINE = MergeTree()
ORDER BY (shoot_day, scene_id);

-- Historical benchmarks (seeded data)
CREATE TABLE IF NOT EXISTS production_benchmarks (
    scene_type String,
    avg_setup_time Float32,
    avg_overtime_pct Float32,
    weather_failure_rate Float32
) ENGINE = MergeTree()
ORDER BY scene_type;
</content>
<write_to_file>
<path>src/database/client.py</path>
<content>import os
from clickhouse_connect import get_client


def get_clickhouse_client():
    return get_client(
        host=os.getenv("CLICKHOUSE_HOST"),
        port=int(os.getenv("CLICKHOUSE_PORT", "8443")),
        username=os.getenv("CLICKHOUSE_USERNAME", "default"),
        password=os.getenv("CLICKHOUSE_PASSWORD"),
        database=os.getenv("CLICKHOUSE_DATABASE", "default"),
        secure=True,
    )
</content>
<write_to_file>
<path>src/database/seed_data.py</path>
<content>import argparse
import csv
import os
import random
from pathlib import Path

from .client import get_clickhouse_client


LOCATIONS = [
    "Stage A",
    "Stage B",
    "Downtown Rooftop",
    "Warehouse District",
    "Forest Preserve",
]

DELAY_REASONS = [
    "equipment delay",
    "talent availability",
    "weather hold",
    "lighting setup",
    "location access",
]

SCENE_TYPES = [
    "dialogue_int",
    "action_int",
    "dialogue_ext",
    "action_ext",
    "stunt_ext",
]

SHOOTING_SCHEDULE_CSV = Path("data/shooting_schedules/shooting_schedule.csv")
DAILY_ACTUALS_CSV = Path("data/timecards/daily_actuals.csv")
PRODUCTION_BENCHMARKS_CSV = Path("data/wrap_reports/production_benchmarks.csv")

random.seed(42)


def generate_shooting_schedule() -> list[dict]:
    rows = []
    for day in range(1, 16):
        num_scenes = random.randint(3, 5)
        for seq in range(1, num_scenes + 1):
            location = random.choice(LOCATIONS)
            int_ext = "INT" if random.random() < 0.6 else "EXT"
            estimated_hours = round(random.uniform(2.0, 6.0), 2)
            estimated_cost = round(estimated_hours * 1200 + random.uniform(200, 800), 2)
            crew_count = random.randint(8, 25)
            rows.append(
                {
                    "shoot_day": day,
                    "scene_id": f"SCENE_{day:02d}_{seq:02d}",
                    "location": location,
                    "int_ext": int_ext,
                    "estimated_hours": estimated_hours,
                    "estimated_cost": estimated_cost,
                    "crew_count": crew_count,
                }
            )
    return rows


def generate_daily_actuals(shooting_schedule: list[dict]) -> list[dict]:
    rows = []
    schedule_by_day_scene = {
        (r["shoot_day"], r["scene_id"]): r for r in shooting_schedule
    }

    for day in range(1, 13):
        day_scenes = [
            r for r in shooting_schedule if r["shoot_day"] == day
        ]
        for scene in day_scenes:
            estimated = scene["estimated_hours"]
            roll = random.random()

            if roll < 0.70:
                variance = random.uniform(-0.15, 0.15)
            elif roll < 0.90:
                variance = random.uniform(0.20, 0.40)
            else:
                variance = random.uniform(0.50, 1.00)

            actual_hours = round(estimated * (1 + variance), 2)

            # Engineered variance for Day 12, SCENE_12_03
            if scene["scene_id"] == "SCENE_12_03":
                actual_hours = 9.5

            # Cost calculation
            overtime_penalty = max(0, actual_hours - estimated) * 450
            actual_cost = round(actual_hours * 1200 + overtime_penalty, 2)

            # Crew overtime
            crew_overtime_hours = round(
                max(0, actual_hours - 8) * scene["crew_count"] * 0.3, 2
            )

            # Delay reason
            if actual_hours <= estimated * 1.05:
                delay_reason = None
            else:
                if scene["scene_id"] == "SCENE_12_03":
                    delay_reason = "lighting setup"
                else:
                    delay_reason = random.choice(DELAY_REASONS)

            # Weather impact
            weather_impact = False
            if scene["int_ext"] == "EXT":
                if delay_reason == "weather hold":
                    weather_impact = True
                elif actual_hours > 1.3 * estimated:
                    weather_impact = True
                # Override for engineered variance
                if scene["scene_id"] == "SCENE_12_03":
                    weather_impact = True

            rows.append(
                {
                    "shoot_day": day,
                    "scene_id": scene["scene_id"],
                    "actual_hours": actual_hours,
                    "actual_cost": actual_cost,
                    "crew_overtime_hours": crew_overtime_hours,
                    "delay_reason": delay_reason,
                    "weather_impact": weather_impact,
                }
            )
    return rows


def generate_production_benchmarks() -> list[dict]:
    rows = []
    for scene_type in SCENE_TYPES:
        avg_setup_time = round(random.uniform(1.5, 3.5), 2)
        avg_overtime_pct = round(random.uniform(0.08, 0.25), 2)
        if "int" in scene_type:
            weather_failure_rate = 0.0
        else:
            weather_failure_rate = round(random.uniform(0.15, 0.45), 2)
        rows.append(
            {
                "scene_type": scene_type,
                "avg_setup_time": avg_setup_time,
                "avg_overtime_pct": avg_overtime_pct,
                "weather_failure_rate": weather_failure_rate,
            }
        )
    return rows


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def insert_shooting_schedule(client, rows: list[dict]):
    for row in rows:
        client.command(
            """
            INSERT INTO shooting_schedule (shoot_day, scene_id, location, int_ext, estimated_hours, estimated_cost, crew_count)
            VALUES (%(shoot_day)s, %(scene_id)s, %(location)s, %(int_ext)s, %(estimated_hours)s, %(estimated_cost)s, %(crew_count)s)
            """,
            parameters=row,
        )


def insert_daily_actuals(client, rows: list[dict]):
    for row in rows:
        client.command(
            """
            INSERT INTO daily_actuals (shoot_day, scene_id, actual_hours, actual_cost, crew_overtime_hours, delay_reason, weather_impact)
            VALUES (%(shoot_day)s, %(scene_id)s, %(actual_hours)s, %(actual_cost)s, %(crew_overtime_hours)s, %(delay_reason)s, %(weather_impact)s)
            """,
            parameters=row,
        )


def insert_production_benchmarks(client, rows: list[dict]):
    for row in rows:
        client.command(
            """
            INSERT INTO production_benchmarks (scene_type, avg_setup_time, avg_overtime_pct, weather_failure_rate)
            VALUES (%(scene_type)s, %(avg_setup_time)s, %(avg_overtime_pct)s, %(weather_failure_rate)s)
            """,
            parameters=row,
        )


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic seed data for The Meridian Heist")
    parser.add_argument("--insert", action="store_true", help="Insert data into ClickHouse via clickhouse-connect")
    args = parser.parse_args()

    shooting_schedule = generate_shooting_schedule()
    daily_actuals = generate_daily_actuals(shooting_schedule)
    production_benchmarks = generate_production_benchmarks()

    write_csv(
        SHOOTING_SCHEDULE_CSV,
        shooting_schedule,
        ["shoot_day", "scene_id", "location", "int_ext", "estimated_hours", "estimated_cost", "crew_count"],
    )
    write_csv(
        DAILY_ACTUALS_CSV,
        daily_actuals,
        ["shoot_day", "scene_id", "actual_hours", "actual_cost", "crew_overtime_hours", "delay_reason", "weather_impact"],
    )
    write_csv(
        PRODUCTION_BENCHMARKS_CSV,
        production_benchmarks,
        ["scene_type", "avg_setup_time", "avg_overtime_pct", "weather_failure_rate"],
    )

    print(f"Wrote {len(shooting_schedule)} rows to {SHOOTING_SCHEDULE_CSV}")
    print(f"Wrote {len(daily_actuals)} rows to {DAILY_ACTUALS_CSV}")
    print(f"Wrote {len(production_benchmarks)} rows to {PRODUCTION_BENCHMARKS_CSV}")

    if args.insert:
        client = get_clickhouse_client()
        insert_shooting_schedule(client, shooting_schedule)
        insert_daily_actuals(client, daily_actuals)
        insert_production_benchmarks(client, production_benchmarks)
        print("Data inserted into ClickHouse.")


if __name__ == "__main__":
    main()
</content>
<write_to_file>
<path>src/ingestion/__init__.py</path>
<content></content>
<write_to_file>
<path>src/ingestion/parser.py</path>
<content># Ingestion parser will be implemented in Story 4 (Data Ingestion Pipeline)
</content>
<write_to_file>
<path>src/ingestion/uploader.py</path>
<content># Ingestion uploader will be implemented in Story 4 (Data Ingestion Pipeline)
</content>
<write_to_file>
<path>src/report/__init__.py</path>
<content></content>
<write_to_file>
<path>src/report/generator.py</path>
<content># Report generator will be implemented in Story 6 (Report Generation)
</content>
<write_to_file>
<path>src/report/formatter.py</path>
<content># Report formatter will be implemented in Story 6 (Report Generation)
</content>
<write_to_file>
<path>src/api/__init__.py</path>
<content></content>
<write_to_file>
<path>src/api/main.py</path>
<content># API entrypoint will be implemented in Story 7+ (Frontend / Slack)