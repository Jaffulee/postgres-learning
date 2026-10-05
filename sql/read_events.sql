-- Application feed: tie-break equal timestamps; cursor consists of timestamp + id.
SELECT id,source,entity_id,version,received_at,payload FROM course.events
WHERE source='simulator' AND entity_id=(
    SELECT entity_id FROM course.events WHERE source='simulator' ORDER BY id DESC LIMIT 1)
ORDER BY received_at DESC,id DESC LIMIT 20;
SELECT source,entity_id,version,payload FROM course.current_state LIMIT 20;
