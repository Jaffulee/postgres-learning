-- Run once, through live-lab init. No superuser features required.
CREATE SCHEMA IF NOT EXISTS course;
CREATE TABLE IF NOT EXISTS course.events (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source text NOT NULL,
    event_key text NOT NULL,
    entity_id text NOT NULL,
    version bigint NOT NULL CHECK (version > 0),
    occurred_at timestamptz NOT NULL,
    received_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    payload jsonb NOT NULL CHECK (jsonb_typeof(payload) = 'object'),
    UNIQUE (source, event_key)
);
CREATE TABLE IF NOT EXISTS course.current_state (
    source text NOT NULL,
    entity_id text NOT NULL,
    version bigint NOT NULL,
    event_id bigint NOT NULL REFERENCES course.events(id),
    payload jsonb NOT NULL,
    PRIMARY KEY (source, entity_id)
);
CREATE TABLE IF NOT EXISTS course.outbox (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    event_id bigint NOT NULL UNIQUE REFERENCES course.events(id),
    status text NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'delivered', 'dead')),
    attempts integer NOT NULL DEFAULT 0 CHECK (attempts >= 0),
    available_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    lease_token uuid,
    lease_until timestamptz,
    last_error text,
    delivered_at timestamptz
);
CREATE INDEX IF NOT EXISTS outbox_ready ON course.outbox (available_at, id)
    WHERE status = 'pending';
CREATE INDEX IF NOT EXISTS events_entity ON course.events
    (source, entity_id, received_at DESC, id DESC);
-- Durable receiver deduplication: receiver side effects and receipt commit together.
CREATE TABLE IF NOT EXISTS course.receipts (
    delivery_key text PRIMARY KEY,
    payload jsonb NOT NULL,
    received_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
