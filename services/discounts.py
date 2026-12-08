
import json
import os
from datetime import datetime, timezone

STORE_FILE = os.path.join("data", "discounts.json")


def _load() -> list[dict]:
    try:
        with open(STORE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _save(items: list[dict]) -> None:
    os.makedirs("data", exist_ok=True)
    with open(STORE_FILE, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2, ensure_ascii=False)


def all_requests(team_id: str) -> list[dict]:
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
    items = _load()
    workspace_items = [r for r in items if r.get("team_id") == team_id]

    record = {
        "id": max((r["id"] for r in workspace_items), default=0) + 1,
        "team_id": team_id,
        "requester": requester,
        "account": account,
        "value": value,
        "discount": discount,
        "reason": reason,
        "status": status,
        "decided_by": None,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }

    items.append(record)
    _save(items)
    return record


def get_request(team_id: str, request_id: int) -> dict | None:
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
    items = _load()

    for record in items:
        if record.get("team_id") == team_id and record["id"] == request_id:
            record["status"] = status
            record["decided_by"] = decided_by
            _save(items)
            return record

    return None
