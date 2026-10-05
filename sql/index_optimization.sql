-- Repeatable read optimisation lab; temporary objects live only in this connection.
CREATE TEMP TABLE index_lab_events (
    id bigint NOT NULL,
    entity_id integer NOT NULL,
    received_at timestamptz NOT NULL,
    payload jsonb NOT NULL
);
INSERT INTO index_lab_events (id,entity_id,received_at,payload)
SELECT n, ((n-1)%1000)+1,
       timestamptz '2026-01-01 00:00:00+00' + n * interval '1 second',
       jsonb_build_object('value',n%100,'source','synthetic')
FROM generate_series(1,100000) AS series(n);
ANALYZE index_lab_events;
SELECT count(*) AS total_rows,
       count(*) FILTER (WHERE entity_id=42) AS matching_rows
FROM index_lab_events;
SELECT 'BEFORE: no supporting index' AS stage;
EXPLAIN (ANALYZE, BUFFERS)
SELECT id,received_at,payload FROM index_lab_events
WHERE entity_id=42 ORDER BY received_at DESC,id DESC LIMIT 50;
CREATE INDEX index_lab_feed ON index_lab_events
    (entity_id,received_at DESC,id DESC);
SELECT 'AFTER: equality plus ordered LIMIT index' AS stage;
EXPLAIN (ANALYZE, BUFFERS)
SELECT id,received_at,payload FROM index_lab_events
WHERE entity_id=42 ORDER BY received_at DESC,id DESC LIMIT 50;
SELECT pg_size_pretty(pg_relation_size('pg_temp.index_lab_feed'::regclass)) AS index_size;
-- EXPLAIN ANALYZE executes the query but displays its plan; show results as well.
SELECT id,received_at,payload FROM index_lab_events
WHERE entity_id=42 ORDER BY received_at DESC,id DESC LIMIT 50;
