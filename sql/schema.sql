create table if not exists fact_events (
  event_id text primary key, event_time_utc timestamptz not null,
  event_date date, event_hour int, day_of_week text,
  magnitude double precision, magnitude_category text,
  depth_km double precision, depth_category text,
  latitude double precision, longitude double precision,
  place text, region text, tsunami int, alert text, significance int, event_type text);
create table if not exists pipeline_runs (
  run_id uuid primary key, window_start_utc timestamptz, window_end_utc timestamptz,
  raw_count int, clean_count int, rejected_count int,
  execution_duration_sec double precision, status text, run_at timestamptz default now());
create table if not exists summary_magnitude (magnitude_category text primary key, total bigint);
create table if not exists summary_depth (depth_category text primary key, total bigint);
create table if not exists summary_hourly (event_date date, event_hour int, total bigint, primary key (event_date, event_hour));
create table if not exists summary_region (region text primary key, total bigint);
