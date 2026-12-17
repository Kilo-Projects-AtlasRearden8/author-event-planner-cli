"""Date validation and formatting helpers for book launch events."""

from __future__ import annotations

from datetime import date, datetime


def parse_date(value: str) -> date:
    """Parse a YYYY-MM-DD string into a date.

    Raises ValueError with a clear message if the format is wrong or the
    date does not exist (for example 2027-02-30).
    """
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (ValueError, TypeError) as exc:
        raise ValueError(f"Invalid date '{value}': use YYYY-MM-DD") from exc


def format_date(event_date: date) -> str:
    """Format a date as YYYY-MM-DD."""
    return event_date.strftime("%Y-%m-%d")


def is_future_date(event_date: date) -> bool:
    """Return True if the event date is strictly after today."""
    return event_date > date.today()


def is_today(event_date: date) -> bool:
    """Return True if the event date is today."""
    return event_date == date.today()


def is_past_date(event_date: date) -> bool:
    """Return True if the event date is strictly before today."""
    return event_date < date.today()


def date_status(event_date: date) -> str:
    """Return a human-friendly status for an event date."""
    if is_today(event_date):
        return "today"
    if is_future_date(event_date):
        return "upcoming"
    return "past"
