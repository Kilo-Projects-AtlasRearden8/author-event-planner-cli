"""Command line interface for the book launch event planner."""

from __future__ import annotations

import argparse
import sys
from typing import Optional

from . import storage
from .dates import date_status, format_date, is_future_date, parse_date


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="booklaunch",
        description="Plan book launch and signing events locally (JSON storage, CSV export).",
    )
    parser.add_argument(
        "--data",
        default=storage.DEFAULT_DATA_FILE,
        help="Path to the JSON data file (default: events.json in the current folder).",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    add_p = sub.add_parser("add", help="Add a new event")
    add_p.add_argument("--name", required=True, help="Event name")
    add_p.add_argument("--venue", required=True, help="Venue name")
    add_p.add_argument("--date", required=True, help="Event date (YYYY-MM-DD)")
    add_p.add_argument(
        "--status",
        default="planned",
        choices=["planned", "completed", "cancelled"],
        help="Event status (default: planned)",
    )
    add_p.add_argument(
        "--task",
        action="append",
        default=[],
        help="Task for the event (repeat the flag for multiple tasks)",
    )

    list_p = sub.add_parser("list", help="List all events")

    show_p = sub.add_parser("show", help="Show details for one event")
    show_p.add_argument("--name", required=True, help="Event name")

    update_p = sub.add_parser("update", help="Update an event's status")
    update_p.add_argument("--name", required=True, help="Event name")
    update_p.add_argument(
        "--status",
        required=True,
        choices=["planned", "completed", "cancelled"],
        help="New status",
    )

    task_p = sub.add_parser("task", help="Mark a task done or not done")
    task_p.add_argument("--name", required=True, help="Event name")
    task_p.add_argument("--task", required=True, help="Task name")
    task_p.add_argument(
        "--done",
        action="store_true",
        default=False,
        help="Mark the task as done",
    )
    task_p.add_argument(
        "--not-done",
        action="store_true",
        default=False,
        help="Mark the task as not done",
    )

    export_p = sub.add_parser("export", help="Export events to CSV")
    export_p.add_argument(
        "--file",
        default="events_export.csv",
        help="Output CSV path (default: events_export.csv)",
    )

    rm_p = sub.add_parser("rm", help="Remove an event")
    rm_p.add_argument("--name", required=True, help="Event name")

    return parser


def cmd_add(args: argparse.Namespace) -> int:
    events = storage.load_events(args.data)
    if storage.find_event(events, args.name):
        print(f"Error: event '{args.name}' already exists.", file=sys.stderr)
        return 1
    try:
        event = storage.add_event(
            events, args.name, args.venue, args.date, args.status, args.task
        )
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    storage.save_events(events, args.data)
    print(f"Added event '{event['name']}' on {event['date']} at {event['venue']}")
    print(f"  status: {event['status']}  id: {event['id']}")
    if event["tasks"]:
        print("  tasks:")
        for task in event["tasks"]:
            mark = "[x]" if task["done"] else "[ ]"
            print(f"    {mark} {task['name']}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    events = storage.load_events(args.data)
    if not events:
        print("No events yet. Create one with: booklaunch add --name ... --venue ... --date ...")
        return 0
    for event in events:
        print(
            f"{event['id']}  {event['name']}  {event['date']}  {event['venue']}  [{event['status']}]"
        )
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    events = storage.load_events(args.data)
    event = storage.find_event(events, args.name)
    if event is None:
        print(f"Error: event '{args.name}' not found.", file=sys.stderr)
        return 1
    print(f"Event: {event['name']}")
    print(f"  id:        {event['id']}")
    print(f"  venue:     {event['venue']}")
    print(f"  date:      {event['date']} ({date_status(parse_date(event['date']))})")
    print(f"  status:    {event['status']}")
    print(f"  created:   {event['created_at']}")
    print("  tasks:")
    if event.get("tasks"):
        for task in event["tasks"]:
            mark = "[x]" if task["done"] else "[ ]"
            print(f"    {mark} {task['name']}")
    else:
        print("    (none)")
    return 0


def cmd_update(args: argparse.Namespace) -> int:
    events = storage.load_events(args.data)
    event = storage.update_status(events, args.name, args.status)
    if event is None:
        print(f"Error: event '{args.name}' not found.", file=sys.stderr)
        return 1
    storage.save_events(events, args.data)
    print(f"Updated '{args.name}' status to {args.status}")
    return 0


def cmd_task(args: argparse.Namespace) -> int:
    events = storage.load_events(args.data)
    if args.done and args.not_done:
        print("Error: pass either --done or --not-done, not both.", file=sys.stderr)
        return 1
    done = args.done
    event = storage.set_task_done(events, args.name, args.task, done)
    if event is None:
        print(f"Error: event '{args.name}' or task '{args.task}' not found.", file=sys.stderr)
        return 1
    storage.save_events(events, args.data)
    print(f"Task '{args.task}' on '{args.name}' marked {'done' if done else 'not done'}")
    return 0


def cmd_export(args: argparse.Namespace) -> int:
    events = storage.load_events(args.data)
    path = storage.export_csv(events, args.file)
    print(f"Exported {len(events)} event(s) to {path}")
    return 0


def cmd_rm(args: argparse.Namespace) -> int:
    events = storage.load_events(args.data)
    if not storage.remove_event(events, args.name):
        print(f"Error: event '{args.name}' not found.", file=sys.stderr)
        return 1
    storage.save_events(events, args.data)
    print(f"Removed event '{args.name}'")
    return 0


COMMANDS = {
    "add": cmd_add,
    "list": cmd_list,
    "show": cmd_show,
    "update": cmd_update,
    "task": cmd_task,
    "export": cmd_export,
    "rm": cmd_rm,
}


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return COMMANDS[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
