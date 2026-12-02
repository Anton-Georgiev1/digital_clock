"""Alarm time parsing and message formatting utilities for Digital Clock."""

from __future__ import annotations

import datetime


def parse_alarm_time(raw: str) -> tuple[int, int] | None:
    """Parse an HH:MM (24-hour) or HH:MM AM/PM string into (hour, minute)."""
    text = raw.strip().upper()
    if not text:
        return None

    ampm: str | None = None
    if text.endswith("AM") or text.endswith("PM"):
        ampm = text[-2:]
        text = text[:-2].strip()

    parts = text.split(":")
    if len(parts) != 2:
        return None

    try:
        hour = int(parts[0])
        minute = int(parts[1])
    except ValueError:
        return None

    if not (0 <= minute <= 59):
        return None

    if ampm is not None:
        if not (1 <= hour <= 12):
            return None
        if ampm == "AM":
            hour = 0 if hour == 12 else hour
        else:
            hour = 12 if hour == 12 else hour + 12
    else:
        if not (0 <= hour <= 23):
            return None

    return hour, minute


def format_alarm_console_message(
    now: datetime.datetime,
    alarm_hour: int,
    alarm_minute: int,
    label: str,
) -> str:
    """Build the standardized console log message when an alarm triggers."""
    clean_label = label.strip() or "Alarm"
    timestamp = now.strftime("%H:%M:%S")
    return (
        f"[ALARM] {timestamp} — Time matched "
        f"{alarm_hour:02d}:{alarm_minute:02d} ({clean_label})"
    )
