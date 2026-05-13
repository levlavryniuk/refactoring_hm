"""
Student data models.

Provides the :class:`Student` dataclass representing a single student
and all of their academic attributes.
"""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field
from typing import Any, List, Optional


@dataclass
class Student:
    """A student enrolled in the university system."""

    # ── Required fields ──────────────────────────────────────────────
    name: str
    student_id: int
    email: str
    grades: List[int]
    attendance_count: int
    year: int
    major: str
    phone: str
    address: str
    emergency_contact: str
    enrollment_date: str
    is_international: bool

    # ── Fields with defaults ─────────────────────────────────────────
    final_grade: Optional[str] = None
    gpa: Optional[float] = None
    warning: bool = False
    status: str = "active"
    notes: List[str] = field(default_factory=list)
    scholarship_eligible: bool = False

    # ── Display ──────────────────────────────────────────────────────

    def __str__(self) -> str:
        """Return a human-readable short summary of the student."""
        return f"{self.name} ({self.student_id})"

    def __repr__(self) -> str:
        """Return an unambiguous developer representation."""
        fields = ", ".join(
            f"{f.name}={getattr(self, f.name)!r}"
            for f in dataclasses.fields(self)
        )
        return f"Student({fields})"

    # ── Equality ─────────────────────────────────────────────────────

    def __eq__(self, other: object) -> bool:
        """Two students are considered equal if they share the same ID."""
        if not isinstance(other, Student):
            return NotImplemented
        return self.student_id == other.student_id

    def __hash__(self) -> int:
        """Hash based on the unique student ID."""
        return hash(self.student_id)

    # ── Serialisation helpers (backward compatible) ──────────────────

    def to_string(self) -> str:
        """Deprecated — use :func:`str` instead."""
        return str(self)

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the student."""
        return dataclasses.asdict(self)

    def is_equal(self, other: object) -> bool:
        """Deprecated — use :func:`==` instead."""
        if other is None:
            return False
        return self.__eq__(other)

    def get_full_info(self) -> str:
        """Return a multi-line string with all core contact fields."""
        return (
            f"Student: {self.name}\n"
            f"ID: {self.student_id}\n"
            f"Email: {self.email}\n"
            f"Year: {self.year}\n"
            f"Major: {self.major}\n"
            f"Phone: {self.phone}\n"
            f"Address: {self.address}\n"
            f"Emergency: {self.emergency_contact}\n"
        )
