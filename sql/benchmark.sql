ANALYZE course.measurements;
EXPLAIN (ANALYZE, BUFFERS) SELECT id,received_at,payload FROM course.measurements
WHERE entity_id=42 ORDER BY received_at DESC,id DESC LIMIT 50;
CREATE INDEX IF NOT EXISTS measurements_feed ON course.measurements
    (entity_id,received_at DESC,id DESC);
EXPLAIN (ANALYZE, BUFFERS) SELECT id,received_at,payload FROM course.measurements
WHERE entity_id=42 ORDER BY received_at DESC,id DESC LIMIT 50;
CREATE INDEX IF NOT EXISTS measurements_time_brin ON course.measurements USING brin (received_at);
EXPLAIN (ANALYZE, BUFFERS) SELECT count(*) FROM course.measurements
WHERE received_at > statement_timestamp()-interval '10 seconds';
SELECT indexrelname,pg_size_pretty(pg_relation_size(indexrelid)) FROM pg_stat_user_indexes
WHERE relname='measurements';
