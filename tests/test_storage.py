"""Tests for the local JSON storage layer."""

import os
import tempfile

import pytest

from booklaunch import storage


@pytest.fixture
def tmp_path():
    with tempfile.TemporaryDirectory() as dirpath:
        yield os.path.join(dirpath, "events.json")


class TestLoadSaveRoundTrip:
    def test_missing_file_returns_empty(self, tmp_path):
        assert storage.load_events(tmp_path) == []

    def test_save_and_load(self, tmp_path):
        events = [
            {
                "id": "evt_1",
                "name": "Signing",
                "venue": "Shop",
                "date": "2027-04-10",
                "status": "planned",
                "tasks": [{"name": "flyers", "done": False}],
                "created_at": "2026-12-17T00:00:00Z",
            }
        ]
        storage.save_events(events, tmp_path)
        loaded = storage.load_events(tmp_path)
        assert loaded == events

    def test_corrupt_file_returns_empty(self, tmp_path):
        with open(tmp_path, "w", encoding="utf-8") as handle:
            handle.write("{not valid json")
        assert storage.load_events(tmp_path) == []

    def test_non_list_json_returns_empty(self, tmp_path):
        with open(tmp_path, "w", encoding="utf-8") as handle:
            handle.write('{"not": "a list"}')
        assert storage.load_events(tmp_path) == []


class TestAddEvent:
    def test_add_event(self, tmp_path):
        events = storage.load_events(tmp_path)
        event = storage.add_event(
            events, "Signing", "Shop", "2027-04-10", "planned", ["flyers"]
        )
        assert event["name"] == "Signing"
        assert event["venue"] == "Shop"
        assert event["date"] == "2027-04-10"
        assert event["status"] == "planned"
        assert event["tasks"] == [{"name": "flyers", "done": False}]
        assert event["id"].startswith("evt_")
        assert "created_at" in event
        assert len(events) == 1

    def test_add_event_no_tasks(self, tmp_path):
        events = storage.load_events(tmp_path)
        event = storage.add_event(events, "Signing", "Shop", "2027-04-10", "planned", [])
        assert event["tasks"] == []

    def test_add_event_invalid_date_raises(self, tmp_path):
        events = storage.load_events(tmp_path)
        with pytest.raises(ValueError):
            storage.add_event(events, "Signing", "Shop", "2027-02-30", "planned", [])


class TestFindUpdateRemove:
    def setup_method(self):
        self.events = storage.load_events(":memory:")
        self.events.clear()
        storage.add_event(self.events, "Signing", "Shop", "2027-04-10", "planned", ["flyers"])
        storage.add_event(self.events, "Talk", "Library", "2027-05-01", "planned", [])

    def test_find_event_case_insensitive(self):
        assert storage.find_event(self.events, "signing") is not None
        assert storage.find_event(self.events, "SIGNING") is not None
        assert storage.find_event(self.events, "Missing") is None

    def test_update_status(self):
        event = storage.update_status(self.events, "Signing", "completed")
        assert event["status"] == "completed"
        assert storage.update_status(self.events, "Missing", "planned") is None

    def test_set_task_done(self):
        event = storage.set_task_done(self.events, "Signing", "flyers", True)
        assert event["tasks"][0]["done"] is True
        event = storage.set_task_done(self.events, "Signing", "flyers", False)
        assert event["tasks"][0]["done"] is False
        assert storage.set_task_done(self.events, "Missing", "flyers", True) is None
        assert storage.set_task_done(self.events, "Signing", "nope", True) is None

    def test_remove_event(self):
        assert storage.remove_event(self.events, "Talk") is True
        assert len(self.events) == 1
        assert storage.remove_event(self.events, "Missing") is False


class TestExportCsv:
    def test_export_creates_file_with_header(self, tmp_path):
        events = storage.load_events(tmp_path)
        storage.add_event(events, "Signing", "Shop", "2027-04-10", "planned", ["flyers"])
        path = storage.export_csv(events, tmp_path.replace(".json", ".csv"))
        assert os.path.exists(path)
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().splitlines()
        assert lines[0] == "id,name,venue,date,status,task,task_done,created_at"
        assert any("flyers" in line and "1" in line for line in lines[1:])
