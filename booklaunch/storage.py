"""Local JSON storage for book launch events."""

from __future__ import annotations

import csv
import json
import os
import uuid
from datetime import datetime, timezone
from typing import Any

DEFAULT_DATA_FILE = "events.json"


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _new_event_id() -> str:
    return f"evt_{uuid.uuid4().hex[:12]}"


def load_events(path: str = DEFAULT_DATA_FILE) -> list[dict[str, Any]]:
    """Load events from the JSON data file.

    Returns an empty list when the file does not exist or is empty so a
    first run never crashes.
    """
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (json.JSONDecodeError, OSError):
        return []
    if not isinstance(data, list):
        return []
    return data


def save_events(events: list[dict[str, Any]], path: str = DEFAULT_DATA_FILE) -> None:
    """Persist the full event list to the JSON data file."""
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(events, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def find_event(events: list[dict[str, Any]], name: str) -> dict[str, Any] | None:
    """Return the event matching name (case-insensitive), or None."""
    for event in events:
        if str(event.get("name", "")).lower() == name.lower():
            return event
    return None


def add_event(
    events: list[dict[str, Any]],
    name: str,
    venue: str,
    event_date: str,
    status: str,
    tasks: list[str],
) -> dict[str, Any]:
    """Append a validated event to the list and return it."""
    from .dates import parse_date  # imported locally to avoid a cycle at module load

    parse_date(event_date)  # raises ValueError for bad dates

    event: dict[str, Any] = {
        "id": _new_event_id(),
        "name": name,
        "venue": venue,
        "date": event_date,
        "status": status,
        "tasks": [{"name": t, "done": False} for t in tasks],
        "created_at": _now_iso(),
    }
    events.append(event)
    return event


def update_status(
    events: list[dict[str, Any]], name: str, status: str
) -> dict[str, Any] | None:
    """Set the status of the named event. Returns the event or None."""
    event = find_event(events, name)
    if event is None:
        return None
    event["status"] = status
    return event


def set_task_done(
    events: list[dict[str, Any]], name: str, task_name: str, done: bool
) -> dict[str, Any] | None:
    """Mark a task on the named event done or not done. Returns the event."""
    event = find_event(events, name)
    if event is None:
        return None
    for task in event.get("tasks", []):
        if str(task.get("name", "")).lower() == task_name.lower():
            task["done"] = bool(done)
            return event
    return None


def remove_event(events: list[dict[str, Any]], name: str) -> bool:
    """Remove the named event. Returns True if something was removed."""
    for index, event in enumerate(events):
        if str(event.get("name", "")).lower() == name.lower():
            events.pop(index)
            return True
    return False


def export_csv(
    events: list[dict[str, Any]], path: str = "events_export.csv"
) -> str:
    """Export all events and their tasks to CSV. Returns the file path."""
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            ["id", "name", "venue", "date", "status", "task", "task_done", "created_at"]
        )
        for event in events:
            tasks = event.get("tasks", []) or []
            if not tasks:
                writer.writerow(
                    [
                        event.get("id", ""),
                        event.get("name", ""),
                        event.get("venue", ""),
                        event.get("date", ""),
                        event.get("status", ""),
                        "",
                        "",
                        event.get("created_at", ""),
                    ]
                )
            else:
                for task in tasks:
                    writer.writerow(
                        [
                            event.get("id", ""),
                            event.get("name", ""),
                            event.get("venue", ""),
                            event.get("date", ""),
                            event.get("status", ""),
                            task.get("name", ""),
                            "1" if task.get("done") else "0",
                            event.get("created_at", ""),
                        ]
                    )
    return path
