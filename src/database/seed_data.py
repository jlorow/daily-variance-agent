import argparse
import csv
import os
import random
from pathlib import Path

try:
    from .client import get_clickhouse_client
except ImportError:
    from client import get_clickhouse_client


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
            scene_id = f"SCENE_{day:02d}_{seq:02d}"
            if scene_id == "SCENE_12_03":
                # Engineered scene for demo variance story
                location = "Downtown Rooftop"
                int_ext = "EXT"
                estimated_hours = 4.0
                estimated_cost = round(estimated_hours * 1200 + random.uniform(200, 800), 2)
                crew_count = random.randint(8, 25)
            else:
                location = random.choice(LOCATIONS)
                int_ext = "INT" if random.random() < 0.6 else "EXT"
                estimated_hours = round(random.uniform(2.0, 6.0), 2)
                estimated_cost = round(estimated_hours * 1200 + random.uniform(200, 800), 2)
                crew_count = random.randint(8, 25)
            rows.append(
                {
                    "shoot_day": day,
                    "scene_id": scene_id,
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


def generate_all_data(insert: bool = False) -> tuple[list[dict], list[dict], list[dict]]:
    """
    Generate all seed data and optionally insert into ClickHouse.
    Returns tuple of (shooting_schedule, daily_actuals, production_benchmarks).
    """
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

    if insert:
        client = get_clickhouse_client()
        insert_shooting_schedule(client, shooting_schedule)
        insert_daily_actuals(client, daily_actuals)
        insert_production_benchmarks(client, production_benchmarks)

    return shooting_schedule, daily_actuals, production_benchmarks


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic seed data for The Meridian Heist")
    parser.add_argument("--insert", action="store_true", help="Insert data into ClickHouse via clickhouse-connect")
    args = parser.parse_args()

    generate_all_data(insert=args.insert)

    print("Seed data generation complete.")


if __name__ == "__main__":
    generate_all_data(insert=True)
