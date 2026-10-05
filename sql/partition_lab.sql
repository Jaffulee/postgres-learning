-- Disposable, separate lab. Fixed dates keep the boundary experiment reproducible.
CREATE TABLE IF NOT EXISTS course.partition_events (
    id bigint GENERATED ALWAYS AS IDENTITY,
    received_at timestamptz NOT NULL,
    event_key text NOT NULL,
    payload jsonb NOT NULL,
    PRIMARY KEY (received_at,id)
) PARTITION BY RANGE (received_at);
CREATE TABLE IF NOT EXISTS course.partition_events_oct PARTITION OF course.partition_events
FOR VALUES FROM ('2026-10-01 00:00:00+00') TO ('2026-11-01 00:00:00+00');
CREATE TABLE IF NOT EXISTS course.partition_events_nov PARTITION OF course.partition_events
FOR VALUES FROM ('2026-11-01 00:00:00+00') TO ('2026-12-01 00:00:00+00');
INSERT INTO course.partition_events(received_at,event_key,payload)
SELECT '2026-10-01 00:00:00+00'::timestamptz + g * interval '1 minute',
       'partition-'||g,'{}'::jsonb FROM generate_series(1,10000) g;
ANALYZE course.partition_events;
EXPLAIN (ANALYZE,BUFFERS) SELECT count(*) FROM course.partition_events
WHERE received_at >= '2026-10-01 00:00:00+00' AND received_at < '2026-11-01 00:00:00+00';
