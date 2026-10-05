from datetime import datetime, timezone

import pytest

from live_lab.events import validate


def event():
    return {"source": "unit", "event_key": "key", "entity_id": "entity", "version": 1,
            "occurred_at": datetime.now(timezone.utc).isoformat(), "payload": {}}


@pytest.mark.parametrize("field,value", [("version", True), ("version", 0),
    ("version", 2**63), ("payload", []), ("source", ""),
    ("occurred_at", "2026-10-05T12:00:00"), ("occurred_at", 12)])
def test_invalid_contract(field, value):
    with pytest.raises(ValueError):
        validate({**event(), field: value})


def test_valid_timestamp_is_aware():
    assert validate(event()).tzinfo is not None


@pytest.mark.parametrize("payload", [{"value": float("nan")},
    {"value": float("inf")}, {"nested": ["\x00"]}, {"value": "\ud800"},
    {1: "non-string key"}])
def test_unrepresentable_json(payload):
    with pytest.raises(ValueError):
        validate({**event(), "payload": payload})


def test_nul_identifier():
    with pytest.raises(ValueError):
        validate({**event(), "source": "bad\x00source"})
