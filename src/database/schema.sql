-- Planned shooting schedule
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