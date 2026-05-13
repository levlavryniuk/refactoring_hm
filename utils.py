"""
Helper utilities for the Student Grade Management System.

Provides name formatting, email validation, letter-grade computation,
semester detection, and action logging.
"""
from __future__ import annotations

import datetime
import re
from typing import List, Optional

# ── Name formatting ──────────────────────────────────────────────


def _split_name(name: str) -> tuple[List[str], int]:
    """Split a full name into whitespace-separated parts.

    Returns:
        A tuple ``(parts, num_parts)``.
    """
    parts = name.strip().split()
    return parts, len(parts)


def format_name(name: str) -> str:
    """Format a name as ``Last, First`` (or ``Last, First Middle``)."""
    parts, n = _split_name(name)
    if n == 2:
        return f"{parts[1]}, {parts[0]}"
    if n == 3:
        return f"{parts[2]}, {parts[0]} {parts[1]}"
    return name


def format_name_for_report(name: str) -> str:
    """Format a name with the last name uppercased for reports.

    Examples:
        ``"Alice Johnson"`` → ``"JOHNSON, Alice"``
        ``"John Paul Smith"`` → ``"SMITH, John Paul"``
    """
    parts, n = _split_name(name)
    if n == 2:
        return f"{parts[1].upper()}, {parts[0]}"
    if n == 3:
        return f"{parts[2].upper()}, {parts[0]} {parts[1]}"
    return name


def format_name_for_email(name: str) -> str:
    """Format a name as ``First L.`` for an email salutation."""
    parts, n = _split_name(name)
    if n >= 2:
        return f"{parts[0]} {parts[-1][0]}."
    return name


# ── Validation ───────────────────────────────────────────────────


# Common regex for validating email addresses (RFC 5322 simplified).
_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+"
    r"@[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
    r"(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$"
)


def validate_email(email: Optional[str]) -> bool:
    """Check whether *email* looks like a valid email address.

    Returns ``False`` for ``None``, empty strings, or clearly invalid
    addresses.  Uses a simplified RFC 5322 regex.
    """
    if not email:
        return False
    return bool(_EMAIL_RE.match(email))


# ── Academic helpers ─────────────────────────────────────────────


def get_letter_grade(avg: float) -> str:
    """Convert a numeric average (0-100) to a letter grade.

    Thresholds:
        A ≥ 90, B ≥ 80, C ≥ 70, D ≥ 60, F < 60.
    """
    if avg >= 90:
        return "A"
    if avg >= 80:
        return "B"
    if avg >= 70:
        return "C"
    if avg >= 60:
        return "D"
    return "F"


# ── Semester / logging utilities ─────────────────────────────────


def get_current_semester() -> str:
    """Return the current academic semester name (Spring / Summer / Fall)."""
    month = datetime.datetime.now().month
    if month <= 5:
        return "Spring"
    if month <= 8:
        return "Summer"
    return "Fall"


def log_action(action: str, details: str) -> None:
    """Print a timestamped log message to stdout."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {action}: {details}")
