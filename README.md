# Daily Streak Tracker

A simple, beginner-friendly command-line app for tracking daily habits like reading or walking. It uses **only Python's standard library** and saves your check-ins locally in a JSON file.

## Features

- Add a daily check-in for any habit (with optional custom dates).
- View each habit's current streak, longest streak, total check-ins, and last check-in date.
- Remove a habit or undo a single check-in date without manually editing JSON.
- Automatically prevents duplicate check-ins for the same habit on the same day.
- Stores all data locally in `streaks.json` with zero external dependencies.

## Requirements

- Python 3.10 or newer

## Setup

1. Clone this repository:

   ```bash
   git clone https://github.com/ayushiahire139-sudo/daily-streak-tracker.git
   cd daily-streak-tracker
   ```

2. Verify Python is installed:

   ```bash
   python --version
   ```

No package installation is required!

## Usage

### Add a daily check-in

Log today's check-in for a habit:

```bash
python streak_tracker.py checkin reading
python streak_tracker.py checkin walking
```

Habit names are case-insensitive (`Reading` and `reading` count as the same habit). For multi-word habits, wrap the name in quotes:

```bash
python streak_tracker.py checkin "morning walk"
```

### Backfill a previous day

You can record a check-in for a specific date using `--date YYYY-MM-DD`:

```bash
python streak_tracker.py checkin reading --date 2026-12-31
```

### View your streaks and totals

Run `status` (or `list`, or run the script with no arguments):

```bash
python streak_tracker.py status
```

Example output:

```text
Habit    Current Streak  Longest Streak  Total Check-ins  Last Check-in
-------  --------------  --------------  ---------------  -------------
reading  2 days          2 days                        2  2027-01-01
walking  1 day           1 day                         1  2027-01-01
```

### Remove a habit or undo a check-in

Remove a single check-in date:

```bash
python streak_tracker.py remove reading --date 2026-12-31
```

Or remove a habit completely (including its history):

```bash
python streak_tracker.py remove reading
```

### Use a custom JSON data file

By default, check-ins are saved to `streaks.json` in the current directory. Pass `--data` before the command to use a different file:

```bash
python streak_tracker.py --data my_habits.json status
```

### Show help

```bash
python streak_tracker.py --help
python streak_tracker.py checkin --help
```

## How Streaks Work

- Your **current streak** counts consecutive days ending **today**.
- If you haven't checked in today yet, a streak ending **yesterday** still counts as active so you don't lose it before the day is over.
- If you missed yesterday and haven't checked in today, your current streak resets to `0 days`.
- **Longest streak** tracks the highest number of consecutive days ever logged for that habit.
- **Total check-ins** always counts all unique days logged for that habit.

## Data Format

Your data is stored locally in `streaks.json` (ignored by Git via `.gitignore`):

```json
{
  "reading": [
    "2026-12-31",
    "2027-01-01"
  ],
  "walking": [
    "2027-01-01"
  ]
}
```

## Project Structure

```text
daily-streak-tracker/
├── streak_tracker.py   # Main CLI application
├── README.md           # Setup and usage guide
├── LICENSE             # MIT License
└── .gitignore          # Ignores cache files and local streaks.json
```

## License

This project is licensed under the [MIT License](LICENSE).
