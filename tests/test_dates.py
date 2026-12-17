"""Tests for the date logic helpers used by the book launch planner."""

from datetime import date, timedelta

import pytest

from booklaunch.dates import (
    date_status,
    format_date,
    is_future_date,
    is_past_date,
    is_today,
    parse_date,
)


class TestParseDate:
    def test_valid_iso_date(self):
        assert parse_date("2027-03-15") == date(2027, 3, 15)

    def test_leading_zeros(self):
        assert parse_date("2027-01-05") == date(2027, 1, 5)

    def test_invalid_format_raises(self):
        with pytest.raises(ValueError):
            parse_date("03-15-2027")

    def test_invalid_date_raises(self):
        with pytest.raises(ValueError):
            parse_date("2027-02-30")

    def test_empty_string_raises(self):
        with pytest.raises(ValueError):
            parse_date("")


class TestFormatDate:
    def test_round_trip(self):
        assert format_date(date(2027, 3, 15)) == "2027-03-15"


class TestRelativeDateChecks:
    def test_is_future_date(self):
        assert is_future_date(date(2030, 1, 1)) is True
        assert is_future_date(date.today()) is False
        assert is_future_date(date.today() - timedelta(days=1)) is False

    def test_is_today(self):
        assert is_today(date.today()) is True
        assert is_today(date.today() + timedelta(days=1)) is False

    def test_is_past_date(self):
        assert is_past_date(date(2000, 1, 1)) is True
        assert is_past_date(date.today()) is False


class TestDateStatus:
    def test_upcoming(self):
        assert date_status(date(2030, 1, 1)) == "upcoming"

    def test_today(self):
        assert date_status(date.today()) == "today"

    def test_past(self):
        assert date_status(date(2000, 1, 1)) == "past"
