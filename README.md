# booklaunch

Local-first command line planner for indie authors organizing book launches and signing events. Track events, venues, dates, tasks, and status in a JSON file on your own machine, and export everything to CSV. No account, no API keys, no network required.

Built by **Asdale Dynamics, LLC** — beginner-friendly AI education, books, and practical tools for indie authors and small businesses.

## Who this is for

Indie authors and self-publishers (for example KDP authors) running their own book launches, bookstore signings, podcast tours, and launch-week task lists. If you are currently juggling dates, venues, and to-dos in spreadsheets, notebooks, or memory, this is a small replacement that stays on your computer.

## Features

- Add events with name, venue, date (YYYY-MM-DD), and status
- Add one or more tasks per event and mark them done/not done
- List all events, show details for one event, update status, remove events
- Dates are validated (no fake dates like 2027-02-30)
- Local JSON storage — your data never leaves your machine
- CSV export to share with a virtual assistant or print for event day
- Tested with pytest; runs offline

## Installation

From this folder:

```bash
python3 -m pip install .
```

Or run without installing:

```bash
python3 -m booklaunch --help
```

## Usage

Create an event for a bookstore signing:

```bash
python3 -m booklaunch add --name "Main Street Books signing" --venue "Main Street Books" --date 2027-04-10 --status planned --task "order author copies" --task "print flyers" --task "confirm event time with store"
```

List all planned events:

```bash
python3 -m booklaunch list
```

Show full details for one event:

```bash
python3 -m booklaunch show --name "Main Street Books signing"
```

Mark a launch task done:

```bash
python3 -m booklaunch task --name "Main Street Books signing" --task "order author copies" --done
```

Change an event's status:

```bash
python3 -m booklaunch update --name "Main Street Books signing" --status completed
```

Export every event and task to CSV:

```bash
python3 -m booklaunch export --file launch_events.csv
```

Remove an event:

```bash
python3 -m booklaunch rm --name "Main Street Books signing"
```

Use a different data file:

```bash
python3 -m booklaunch --data my_launch.json add --name "Library talk" --venue "Central Library" --date 2027-05-01
```

## Commands

| Command | Purpose |
|---------|---------|
| `add` | Add a new event with venue, date, status, and tasks |
| `list` | List every event |
| `show` | Show full details (date status, tasks) for one event |
| `update` | Change an event's status (planned/completed/cancelled) |
| `task` | Mark a task done (`--done`) or not done (`--not-done`) |
| `export` | Write all events and tasks to a CSV file |
| `rm` | Remove an event |

## Storage

Events are stored in `events.json` in the current folder by default. Use `--data <path>` with any command to pick another file. The file is plain JSON you can open, back up, or edit by hand.

## Testing

Run the test suite offline with pytest:

```bash
python3 -m pytest
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

## Credit

Created by Asdale Dynamics, LLC (Indiana, formed Oct 2026) — beginner-friendly AI education, books, guides, and practical tools that the LLC publishes and sells.
