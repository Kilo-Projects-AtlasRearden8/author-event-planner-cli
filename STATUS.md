# STATUS

## What was built

`booklaunch` — a local-first Python CLI for indie authors planning book launches and signing events. It tracks events, venues, dates, tasks, and status in a JSON file on the author's machine and exports everything to CSV.

Files in this folder:

- `idea.md` — problem statement, audience, current pain points, alternatives, verdict (BUILD)
- `booklaunch/__init__.py` — package marker and version
- `booklaunch/__main__.py` — enables `python3 -m booklaunch`
- `booklaunch/cli.py` — argparse CLI: add, list, show, update, task, export, rm
- `booklaunch/dates.py` — date parsing, validation, and relative status (upcoming/today/past)
- `booklaunch/storage.py` — JSON load/save, event CRUD, task done toggling, CSV export
- `tests/test_dates.py` — pytest suite for the date logic
- `tests/test_storage.py` — pytest suite for the storage layer (CRUD, export, invalid dates)
- `pyproject.toml` — package metadata with `booklaunch` console script entry point
- `README.md` — usage with copy-paste commands, credits Asdale Dynamics, LLC
- `LICENSE` — MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- `STATUS.md` — this file
- `.gitignore` — excludes caches, build artifacts, venv

## How to run it

Install from this folder:

```bash
python3 -m pip install .
```

Or run without installing:

```bash
python3 -m booklaunch --help
```

Example workflow:

```bash
python3 -m booklaunch add --name "Main Street signing" --venue "Main Street Books" --date 2027-04-10 --status planned --task "order author copies" --task "print flyers"
python3 -m booklaunch list
python3 -m booklaunch show --name "Main Street signing"
python3 -m booklaunch task --name "Main Street signing" --task "order author copies" --done
python3 -m booklaunch update --name "Main Street signing" --status completed
python3 -m booklaunch export --file launch_events.csv
```

Data is stored in `events.json` in the current folder by default; use `--data <path>` for another file.

## Verification results

- `python3 -m pytest` — 24 passed (12 date-logic tests + 12 storage-layer tests)
- `python3 -m py_compile` — all modules compile cleanly
- CLI smoke test — add, list, show, task done (default done when no flag passed), update status, CSV export, remove, and invalid-date rejection (`2027-02-30`) all behave correctly
- `pip install` into a clean venv succeeds and the `booklaunch` console script works
- Runs offline; no API keys, secrets, or personal data in any file

## Known gaps

- No editing of an event's name, venue, or date after creation (remove and re-add instead)
- No recurring events, reminders, or notifications
- No search or filter on the list command
- Single flat JSON file; no file locking for concurrent writers
- Tasks are simple name/done items; no due dates or priorities per task
