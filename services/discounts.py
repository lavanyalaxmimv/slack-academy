
import json
import os
from datetime import UTC, datetime

STORE_FILE = os.path.join("data", "discounts.json")

# Redis is configured by app.py on Vercel.
redis_client = None


def configure_redis(client) -> None:
    """Configure persistent discount storage."""
    global redis_client
    redis_client = client


def _requests_key(team_id: str) -> str:
    return f"slack-academy:discounts:{team_id}:requests"


def _counter_key(team_id: str) -> str:
    return f"slack-academy:discounts:{team_id}:next_id"


def _load() -> list[dict]:
    """Load local records. Used only without Redis."""
    try:
        with open(STORE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _save(items: list[dict]) -> None:
    os.makedirs("data", exist_ok=True)
    with open(STORE_FILE, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2, ensure_ascii=False)


def _redis_records(team_id: str) -> list[dict]:
    records = redis_client.hgetall(_requests_key(team_id)) or {}

    result = []
    for value in records.values():
        if isinstance(value, bytes):
            value = value.decode("utf-8")
        if isinstance(value, str):
            result.append(json.loads(value))
        else:
            result.append(value)

    return result


def all_requests(team_id: str) -> list[dict]:
    if redis_client is not None:
        return sorted(
            _redis_records(team_id),
            key=lambda record: record["id"],
        )

    return [r for r in _load() if r.get("team_id") == team_id]


def add_request(
    team_id: str,
    requester: str,
    account: str,
    value: float,
    discount: float,
    reason: str,
    status: str,
) -> dict:
    if redis_client is not None:
        request_id = redis_client.incr(_counter_key(team_id))
    else:
        items = _load()
        workspace_items = [
            r for r in items if r.get("team_id") == team_id
        ]
        request_id = max(
            (r["id"] for r in workspace_items),
            default=0,
        ) + 1

    record = {
        "id": int(request_id),
        "team_id": team_id,
        "requester": requester,
        "account": account,
        "value": value,
        "discount": discount,
        "reason": reason,
        "status": status,
        "decided_by": None,
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
    }

    if redis_client is not None:
        redis_client.hset(
            _requests_key(team_id),
            str(record["id"]),
            json.dumps(record, ensure_ascii=False),
        )
    else:
        items.append(record)
        _save(items)

    return record


def get_request(team_id: str, request_id: int) -> dict | None:
    if redis_client is not None:
        raw = redis_client.hget(
            _requests_key(team_id),
            str(request_id),
        )
        if not raw:
            return None
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8")
        return json.loads(raw) if isinstance(raw, str) else raw

    return next(
        (
            r for r in _load()
            if r.get("team_id") == team_id and r["id"] == request_id
        ),
        None,
    )


def set_status(
    team_id: str,
    request_id: int,
    status: str,
    decided_by: str,
) -> dict | None:
    record = get_request(team_id, request_id)

    if record is None:
        return None

    record["status"] = status
    record["decided_by"] = decided_by

    if redis_client is not None:
        redis_client.hset(
            _requests_key(team_id),
            str(request_id),
            json.dumps(record, ensure_ascii=False),
        )
        return record

    items = _load()
    for index, item in enumerate(items):
        if item.get("team_id") == team_id and item["id"] == request_id:
            items[index] = record
            _save(items)
            return record

    return None
