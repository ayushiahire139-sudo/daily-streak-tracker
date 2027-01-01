"""Daily Streak Tracker - a simple CLI app for tracking daily habit streaks."""

import argparse
from datetime import date, timedelta
import json
from pathlib import Path
import sys

DEFAULT_DATA_FILE = Path("streaks.json")


def load_data(data_file: Path) -> dict[str, list[str]]:
    """Load habit check-in data from a JSON file."""
    if not data_file.exists():
        return {}

    try:
        content = json.loads(data_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Could not read '{data_file}': invalid JSON ({exc}).") from exc

    if not isinstance(content, dict):
        raise ValueError(f"Could not read '{data_file}': expected a JSON object.")

    return content


def save_data(data_file: Path, data: dict[str, list[str]]) -> None:
    """Save habit check-in data to a JSON file."""
    data_file.write_text(
        json.dumps(data, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def parse_date(value: str) -> date:
    """Parse a date string in YYYY-MM-DD format."""
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            f"Invalid date '{value}'. Use YYYY-MM-DD format (e.g., 2027-01-01)."
        ) from exc


def normalize_habit(name: str) -> str:
    """Clean and normalize a habit name for consistent lookup."""
    habit = name.strip().lower()
    if not habit:
        raise ValueError("Habit name cannot be empty.")
    return habit


def calculate_streak(check_in_dates: list[str], today: date | None = None) -> int:
    """Calculate the current consecutive-day streak for a habit.

    If you have not checked in today yet, a streak through yesterday still counts
    so your streak stays active until the end of the day.
    """
    if not check_in_dates:
        return 0

    if today is None:
        today = date.today()

    unique_days = {date.fromisoformat(day) for day in check_in_dates}

    if today in unique_days:
        current_day = today
    elif (today - timedelta(days=1)) in unique_days:
        current_day = today - timedelta(days=1)
    else:
        return 0

    streak = 0
    while current_day in unique_days:
        streak += 1
        current_day -= timedelta(days=1)

    return streak


def calculate_longest_streak(check_in_dates: list[str]) -> int:
    """Calculate the longest consecutive-day streak ever recorded for a habit."""
    if not check_in_dates:
        return 0

    sorted_days = sorted({date.fromisoformat(day) for day in check_in_dates})
    longest = 1
    current = 1

    for previous_day, day in zip(sorted_days, sorted_days[1:]):
        if day - previous_day == timedelta(days=1):
            current += 1
            if current > longest:
                longest = current
        else:
            current = 1

    return longest


def format_days(count: int) -> str:
    """Format a day count with singular/plural grammar."""
    return "1 day" if count == 1 else f"{count} days"


def add_checkin(data_file: Path, habit_name: str, check_in_date: date | None = None) -> int:
    """Record a daily check-in for a habit and print updated stats."""
    try:
        habit = normalize_habit(habit_name)
        data = load_data(data_file)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    today = date.today()
    target_date = check_in_date or today
    target_str = target_date.isoformat()

    dates = sorted(set(data.get(habit, [])))
    if target_str in dates:
        print(f"Already checked in for '{habit}' on {target_str}.")
    else:
        dates.append(target_str)
        dates.sort()
        data[habit] = dates
        save_data(data_file, data)
        print(f"Checked in for '{habit}' on {target_str}!")

    streak = calculate_streak(dates, today=today)
    longest_streak = calculate_longest_streak(dates)
    print(
        f"Current streak: {format_days(streak)} | "
        f"Longest streak: {format_days(longest_streak)} | "
        f"Total check-ins: {len(dates)}"
    )
    return 0


def remove_habit(data_file: Path, habit_name: str, check_in_date: date | None = None) -> int:
    """Remove a single check-in date or an entire habit."""
    try:
        habit = normalize_habit(habit_name)
        data = load_data(data_file)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if habit not in data:
        print(f"Error: Habit '{habit}' not found.", file=sys.stderr)
        return 1

    if check_in_date is None:
        del data[habit]
        save_data(data_file, data)
        print(f"Removed habit '{habit}'.")
        return 0

    target_str = check_in_date.isoformat()
    dates = sorted(set(data[habit]))
    if target_str not in dates:
        print(f"Error: No check-in found for '{habit}' on {target_str}.", file=sys.stderr)
        return 1

    dates.remove(target_str)
    if dates:
        data[habit] = dates
    else:
        del data[habit]
    save_data(data_file, data)
    print(f"Removed check-in for '{habit}' on {target_str}.")
    return 0


def show_status(data_file: Path) -> int:
    """Display the current streak, longest streak, and total check-ins for all habits."""
    try:
        data = load_data(data_file)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if not data:
        print("No habits tracked yet.")
        print("Add your first check-in with:")
        print("  python streak_tracker.py checkin reading")
        return 0

    today = date.today()
    rows = []
    for habit in sorted(data):
        dates = sorted(set(data[habit]))
        streak = calculate_streak(dates, today=today)
        longest_streak = calculate_longest_streak(dates)
        last_date = dates[-1] if dates else "-"
        rows.append(
            (habit, format_days(streak), format_days(longest_streak), str(len(dates)), last_date)
        )

    habit_width = max(len("Habit"), *(len(row[0]) for row in rows))
    streak_width = max(len("Current Streak"), *(len(row[1]) for row in rows))
    longest_width = max(len("Longest Streak"), *(len(row[2]) for row in rows))
    total_width = max(len("Total Check-ins"), *(len(row[3]) for row in rows))
    last_width = max(len("Last Check-in"), *(len(row[4]) for row in rows))

    header = (
        f"{'Habit':<{habit_width}}  "
        f"{'Current Streak':<{streak_width}}  "
        f"{'Longest Streak':<{longest_width}}  "
        f"{'Total Check-ins':<{total_width}}  "
        f"{'Last Check-in':<{last_width}}"
    )
    divider = (
        f"{'-' * habit_width}  "
        f"{'-' * streak_width}  "
        f"{'-' * longest_width}  "
        f"{'-' * total_width}  "
        f"{'-' * last_width}"
    )

    print(header)
    print(divider)
    for habit, streak_text, longest_text, total_text, last_date in rows:
        print(
            f"{habit:<{habit_width}}  "
            f"{streak_text:<{streak_width}}  "
            f"{longest_text:<{longest_width}}  "
            f"{total_text:>{total_width}}  "
            f"{last_date:<{last_width}}"
        )

    return 0


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Track daily habits, current streaks, and total check-ins.",
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=DEFAULT_DATA_FILE,
        help=f"Path to the JSON data file (default: {DEFAULT_DATA_FILE})",
    )

    subparsers = parser.add_subparsers(dest="command")

    checkin_parser = subparsers.add_parser(
        "checkin",
        help="Add a daily check-in for a habit.",
    )
    checkin_parser.add_argument(
        "habit",
        help="Name of the habit (e.g., reading, walking).",
    )
    checkin_parser.add_argument(
        "--date",
        type=parse_date,
        default=None,
        help="Optional check-in date in YYYY-MM-DD format (default: today).",
    )

    subparsers.add_parser(
        "status",
        aliases=["list"],
        help="Show each habit's current streak and total check-ins.",
    )

    remove_parser = subparsers.add_parser(
        "remove",
        help="Remove a habit or a single check-in date.",
    )
    remove_parser.add_argument(
        "habit",
        help="Name of the habit to remove.",
    )
    remove_parser.add_argument(
        "--date",
        type=parse_date,
        default=None,
        help="Optional check-in date to remove (YYYY-MM-DD). Omit to remove the entire habit.",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the Daily Streak Tracker CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "checkin":
        return add_checkin(args.data, args.habit, args.date)

    if args.command == "remove":
        return remove_habit(args.data, args.habit, args.date)

    return show_status(args.data)


if __name__ == "__main__":
    raise SystemExit(main())
