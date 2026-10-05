SELECT status,count(*),min(available_at) AS oldest_due FROM course.outbox GROUP BY status;
SELECT count(*) AS due, clock_timestamp()-min(available_at) AS oldest_due_age
FROM course.outbox WHERE status='pending' AND available_at<=clock_timestamp();
SELECT pid,application_name,state,wait_event_type,wait_event,
       clock_timestamp()-xact_start AS transaction_age,pg_blocking_pids(pid)
FROM pg_stat_activity WHERE datname=current_database();
SELECT relname,n_live_tup,n_dead_tup,last_autovacuum,last_analyze
FROM pg_stat_user_tables WHERE schemaname='course';
SELECT relname,pg_size_pretty(pg_total_relation_size(relid)) AS total_size
FROM pg_stat_user_tables WHERE schemaname='course';
