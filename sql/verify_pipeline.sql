-- Exact counts for the newest simulator run, independent of earlier lab data.
-- Stop other simulators while checking; rerun after the queue drains.
WITH latest_run AS (
    SELECT split_part(event_key,'-',1) AS run_id
    FROM course.events WHERE source='simulator'
    ORDER BY received_at DESC,id DESC LIMIT 1
)
SELECT 'latest simulator run' AS scope, latest_run.run_id,
       count(e.id) AS events, count(o.id) AS outbox_rows,
       count(o.id) FILTER (WHERE o.status='delivered') AS delivered,
       count(r.delivery_key) AS receipts
FROM latest_run
JOIN course.events e ON e.source='simulator'
    AND split_part(e.event_key,'-',1)=latest_run.run_id
LEFT JOIN course.outbox o ON o.event_id=e.id
LEFT JOIN course.receipts r ON r.delivery_key='event-'||e.id
GROUP BY latest_run.run_id;
