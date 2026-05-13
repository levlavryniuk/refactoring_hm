"""
Main business logic for the Student Grade Management System.

Provides the :class:`StudentManager` which orchestrates grade
processing, attendance tracking, status updates, report generation,
data export, and statistics.
"""
from __future__ import annotations

import datetime
import json
import os
from typing import Any, Dict, List, Optional

from models import Student
from utils import (
    format_name_for_report,
    get_letter_grade,
    log_action,
    validate_email,
)

# ── Constants ─────────────────────────────────────────────────────
TOTAL_CLASSES: int = 40
"""Number of class sessions in a semester."""

SCHOLARSHIP_GPA_THRESHOLD: float = 85.0
"""Minimum average grade (out of 100) to qualify for scholarship."""

SCHOLARSHIP_ATTENDANCE_THRESHOLD: int = 35
"""Minimum attendance count to qualify for scholarship."""

GPA_SCALE_DIVISOR: float = 25.0
"""Divisor used to convert a 0-100 average to the 4.0 GPA scale."""


class StudentManager:
    """Orchestrates all student management operations."""

    # ── Initialisation ──────────────────────────────────────────

    def __init__(self) -> None:
        self.students: List[Student] = []
        self.processed_count: int = 0
        self.error_log: List[Dict[str, Any]] = []
        self.notification_log: List[Dict[str, Any]] = []

    # ── Student access ──────────────────────────────────────────

    def add_student(self, student: Student) -> None:
        """Register a new student."""
        self.students.append(student)

    def get_students(self) -> List[Student]:
        """Return the internal list of students (defensive copy)."""
        return list(self.students)

    # ── Notifications ───────────────────────────────────────────

    def _send_notification(
        self,
        email: str,
        message: str,
        notif_type: str,
        log_message: Optional[str] = None,
    ) -> None:
        """Log a notification (does not actually send an email)."""
        if not validate_email(email):
            return
        self.notification_log.append({
            "to": email,
            "message": message,
            "sent_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "type": notif_type,
        })
        log_msg = log_message or f"{notif_type.capitalize()} notification sent to {email}"
        log_action("NOTIFICATION", log_msg)

    # ── Per-student processing helpers ──────────────────────────

    def _process_grades_for_student(
        self,
        student: Student,
        send_notifications: bool,
        notification_prefix: str,
    ) -> None:
        """Compute final grade, GPA, and scholarship eligibility for one student."""
        total = 0
        count = 0
        for g in student.grades:
            total += g
            count += 1
        avg = total / count if count > 0 else 0.0

        student.final_grade = get_letter_grade(avg)
        student.gpa = avg / GPA_SCALE_DIVISOR

        # Scholarship eligibility
        if avg >= SCHOLARSHIP_GPA_THRESHOLD and student.attendance_count >= SCHOLARSHIP_ATTENDANCE_THRESHOLD:
            student.scholarship_eligible = True

        self.processed_count += 1

        if send_notifications:
            gpa_str = str(round(student.gpa, 2))  # preserve original formatting
            msg = (
                f"{notification_prefix} {student.name}, "
                f"your grade is {student.final_grade} "
                f"(GPA: {gpa_str})"
            )
            self._send_notification(
                    student.email, msg, "grade",
                    log_message=f"Grade notification sent to {student.email}",
                )

    def _process_attendance_for_student(
        self,
        student: Student,
        min_attendance_pct: float,
        send_notifications: bool,
        notification_prefix: str,
        include_warnings: bool,
    ) -> None:
        """Check attendance and set warning flag for one student."""
        attended = student.attendance_count
        rate = attended / TOTAL_CLASSES * 100.0

        if rate < min_attendance_pct:
            student.warning = True
            if include_warnings:
                student.notes.append(
                    f"Low attendance warning: {rate:.1f}%"
                )

            if send_notifications:
                msg = (
                    f"{notification_prefix} {student.name}, "
                    f"attendance warning: {rate:.1f}%"
                )
                self._send_notification(
                        student.email, msg, "attendance",
                        log_message=f"Attendance warning sent to {student.email}",
                    )

        self.processed_count += 1

    def _update_status_for_student(self, student: Student) -> None:
        """Set the student's academic status based on grades/warnings."""
        if student.final_grade == "F":
            student.status = "probation"
        elif student.warning:
            student.status = "warning"
        else:
            student.status = "good_standing"
        self.processed_count += 1

    # ── Bulk processing (public API) ────────────────────────────

    def process_grades(
        self,
        send_notifications: bool = False,
        notification_prefix: str = "",
    ) -> List[Student]:
        """Compute final grades, GPA, and scholarship eligibility for all students."""
        for s in self.students:
            self._process_grades_for_student(
                s,
                send_notifications=send_notifications,
                notification_prefix=notification_prefix,
            )
        return list(self.students)

    def process_attendance(
        self,
        min_attendance_pct: float = 75.0,
        send_notifications: bool = False,
        notification_prefix: str = "",
        include_warnings: bool = True,
    ) -> List[Student]:
        """Check attendance and issue warnings for all students."""
        for s in self.students:
            self._process_attendance_for_student(
                s,
                min_attendance_pct=min_attendance_pct,
                send_notifications=send_notifications,
                notification_prefix=notification_prefix,
                include_warnings=include_warnings,
            )
        return list(self.students)

    def update_statuses(self) -> List[Student]:
        """Update academic status for all students based on their grades/warnings."""
        for s in self.students:
            self._update_status_for_student(s)
        return list(self.students)

    # ── Backward-compatible process_students ────────────────────

    def process_students(
        self,
        mode: str,
        output_dir: str = ".",
        send_notifications: bool = False,
        notification_prefix: str = "",
        min_attendance_pct: float = 75.0,
        include_warnings: bool = True,
        export_format: str = "json",
    ) -> List[Student]:
        """Process students in a given *mode*.

        .. deprecated::
            Use :meth:`process_grades`, :meth:`process_attendance`, or
            :meth:`update_statuses` instead.
        """
        # output_dir and export_format are accepted for backward compatibility
        # but are not used internally.
        if mode == "grade":
            return self.process_grades(
                send_notifications=send_notifications,
                notification_prefix=notification_prefix,
            )
        if mode == "attendance":
            return self.process_attendance(
                min_attendance_pct=min_attendance_pct,
                send_notifications=send_notifications,
                notification_prefix=notification_prefix,
                include_warnings=include_warnings,
            )
        if mode == "status":
            return self.update_statuses()
        raise ValueError(f"Unknown mode: {mode!r}")

    # ── Report helpers ──────────────────────────────────────────

    @staticmethod
    def _report_header(title: str) -> List[str]:
        """Return a list of lines forming a standard report header."""
        return [
            "=" * 60,
            title.upper(),
            f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "=" * 60,
            "",
        ]

    # ── Reports (public API) ────────────────────────────────────

    def generate_grade_report(
        self,
        students: List[Student],
        sort_by: str = "grade",
        include_header: bool = True,
        include_summary: bool = True,
        output_file: Optional[str] = None,
    ) -> str:
        """Generate a formatted grade report."""
        lines: List[str] = []

        if include_header:
            lines.extend(self._report_header("STUDENT GRADES REPORT"))

        # Sort
        if sort_by == "name":
            sorted_students = sorted(students, key=lambda x: x.name)
        elif sort_by == "grade":
            sorted_students = sorted(
                students, key=lambda x: x.gpa if x.gpa is not None else 0, reverse=True
            )
        elif sort_by == "id":
            sorted_students = sorted(students, key=lambda x: x.student_id)
        else:
            sorted_students = list(students)

        for s in sorted_students:
            formatted = format_name_for_report(s.name)
            line = (
                f"  {formatted:<30} | Grade: {s.final_grade or 'N/A':<3} "
                f"| GPA: {s.gpa or 0:.2f}"
            )
            if s.scholarship_eligible:
                line += " | ★ SCHOLARSHIP"
            lines.append(line)

        if include_summary:
            lines.extend(self._build_grade_summary(students))

        report = "\n".join(lines)
        self._write_report(output_file, report)
        return report

    def generate_attendance_report(
        self,
        students: List[Student],
        sort_by: str = "attendance",
        include_header: bool = True,
        include_summary: bool = True,
        output_file: Optional[str] = None,
    ) -> str:
        """Generate a formatted attendance report."""
        lines: List[str] = []

        if include_header:
            lines.extend(self._report_header("STUDENT ATTENDANCE REPORT"))

        # Sort
        if sort_by == "name":
            sorted_students = sorted(students, key=lambda x: x.name)
        elif sort_by == "attendance":
            sorted_students = sorted(
                students, key=lambda x: x.attendance_count, reverse=True
            )
        elif sort_by == "id":
            sorted_students = sorted(students, key=lambda x: x.student_id)
        else:
            sorted_students = list(students)

        for s in sorted_students:
            formatted = format_name_for_report(s.name)
            rate = s.attendance_count / TOTAL_CLASSES * 100
            status_mark = "⚠️" if s.warning else "✓"
            line = (
                f"  {formatted:<30} | Attended: {s.attendance_count}/{TOTAL_CLASSES} "
                f"({rate:.0f}%) {status_mark}"
            )
            lines.append(line)

        if include_summary:
            lines.extend(self._build_attendance_summary(students))

        report = "\n".join(lines)
        self._write_report(output_file, report)
        return report

    def generate_full_report(
        self,
        students: List[Student],
        include_header: bool = True,
        output_file: Optional[str] = None,
    ) -> str:
        """Generate a full detailed report for each student."""
        lines: List[str] = []

        if include_header:
            lines.extend(self._report_header("FULL STUDENT REPORT"))

        for s in students:
            formatted = format_name_for_report(s.name)
            rate = s.attendance_count / TOTAL_CLASSES * 100
            lines.append(f"  {formatted}")
            lines.append(
                f"    ID: {s.student_id} | Year: {s.year} | Major: {s.major}"
            )
            lines.append(
                f"    Grade: {s.final_grade or 'N/A'} | GPA: {s.gpa or 0:.2f}"
            )
            lines.append(
                f"    Attendance: {s.attendance_count}/{TOTAL_CLASSES} ({rate:.0f}%)"
            )
            lines.append(f"    Status: {s.status}")
            if s.notes:
                lines.append(f"    Notes: {'; '.join(s.notes)}")
            lines.append("")

        report = "\n".join(lines)
        self._write_report(output_file, report)
        return report

    # ── Backward-compatible generate_report ─────────────────────

    def generate_report(
        self,
        students: List[Student],
        report_type: str = "grades",
        include_header: bool = True,
        include_summary: bool = True,
        sort_by: str = "grade",
        output_file: Optional[str] = None,
    ) -> str:
        """Generate a report for the given students.

        .. deprecated::
            Use :meth:`generate_grade_report`, :meth:`generate_attendance_report`,
            or :meth:`generate_full_report` instead.
        """
        if report_type == "grades":
            return self.generate_grade_report(
                students,
                sort_by=sort_by,
                include_header=include_header,
                include_summary=include_summary,
                output_file=output_file,
            )
        if report_type == "attendance":
            return self.generate_attendance_report(
                students,
                sort_by=sort_by,
                include_header=include_header,
                include_summary=include_summary,
                output_file=output_file,
            )
        if report_type == "full":
            return self.generate_full_report(
                students,
                include_header=include_header,
                output_file=output_file,
            )
        raise ValueError(f"Unknown report_type: {report_type!r}")

    # ── Report internals ────────────────────────────────────────

    @staticmethod
    def _build_grade_summary(students: List[Student]) -> List[str]:
        """Return lines for the grade report summary section."""
        lines = ["", "-" * 60]
        total_gpa = 0.0
        count = 0
        grade_counts: Dict[str, int] = {"A": 0, "B": 0, "C": 0, "D": 0, "F": 0}

        for s in students:
            if s.gpa is not None:
                total_gpa += s.gpa
                count += 1
            if s.final_grade in grade_counts:
                grade_counts[s.final_grade] += 1

        avg_gpa = total_gpa / count if count > 0 else 0.0
        scholarship_count = sum(1 for s in students if s.scholarship_eligible)

        lines.append(f"  Total Students: {len(students)}")
        lines.append(f"  Average GPA: {avg_gpa:.2f}")
        dist = (
            f"A={grade_counts['A']}, B={grade_counts['B']}, "
            f"C={grade_counts['C']}, D={grade_counts['D']}, F={grade_counts['F']}"
        )
        lines.append(f"  Grade Distribution: {dist}")
        lines.append(f"  Scholarship Eligible: {scholarship_count}")
        return lines

    @staticmethod
    def _build_attendance_summary(students: List[Student]) -> List[str]:
        """Return lines for the attendance report summary section."""
        lines = ["", "-" * 60]
        total_att = sum(s.attendance_count for s in students)
        warning_count = sum(1 for s in students if s.warning)
        avg_att = total_att / len(students) if students else 0.0

        lines.append(f"  Total Students: {len(students)}")
        lines.append(
            f"  Average Attendance: {avg_att:.1f}/{TOTAL_CLASSES} "
            f"({avg_att / TOTAL_CLASSES * 100:.0f}%)"
        )
        lines.append(f"  Students with Warnings: {warning_count}")
        return lines

    @staticmethod
    def _write_report(output_file: Optional[str], content: str) -> None:
        """Write *content* to *output_file* if given."""
        if output_file:
            dirpath = os.path.dirname(output_file)
            if dirpath:
                os.makedirs(dirpath, exist_ok=True)
            with open(output_file, "w") as f:
                f.write(content)
            log_action("REPORT", f"Report saved to {output_file}")

    # ── Data export ─────────────────────────────────────────────

    def export_data(
        self,
        students: List[Student],
        fmt: str,
        filepath: Optional[str] = None,
    ) -> str:
        """Export student data in the requested format.

        Supported formats: ``json``, ``csv``, ``pipe``.
        """
        fmt = fmt.lower()
        if fmt == "json":
            result = self._export_json(students)
        elif fmt == "csv":
            result = self._export_csv(students)
        else:
            result = self._export_pipe(students)

        if filepath:
            dirpath = os.path.dirname(filepath)
            if dirpath:
                os.makedirs(dirpath, exist_ok=True)
            with open(filepath, "w") as f:
                f.write(result)
        return result

    @staticmethod
    def _export_json(students: List[Student]) -> str:
        """Export students as a JSON array of objects."""
        data = [
            {
                "name": s.name,
                "student_id": s.student_id,
                "email": s.email,
                "final_grade": s.final_grade,
                "gpa": s.gpa,
                "attendance_count": s.attendance_count,
                "warning": s.warning,
                "status": s.status,
                "scholarship_eligible": s.scholarship_eligible,
            }
            for s in students
        ]
        return json.dumps(data, indent=2)

    @staticmethod
    def _export_csv(students: List[Student]) -> str:
        """Export students as CSV (header row + data rows)."""
        lines = ["name,student_id,email,final_grade,gpa,attendance,warning,status"]
        for s in students:
            lines.append(
                f"{s.name},{s.student_id},{s.email},{s.final_grade},"
                f"{s.gpa},{s.attendance_count},{s.warning},{s.status}"
            )
        return "\n".join(lines)

    @staticmethod
    def _export_pipe(students: List[Student]) -> str:
        """Export students as pipe-delimited text."""
        return "\n".join(
            f"{s.name}|{s.student_id}|{s.final_grade}" for s in students
        )

    # ── Statistics ──────────────────────────────────────────────

    def get_statistics(self, students: List[Student]) -> Dict[str, Any]:
        """Compute aggregate statistics for the given students."""
        if not students:
            return {}

        gpas = [s.gpa for s in students if s.gpa is not None]
        avg_gpa = sum(gpas) / len(gpas) if gpas else 0.0

        # Grade distribution
        grade_counts = {
            grade: sum(1 for s in students if s.final_grade == grade)
            for grade in ("A", "B", "C", "D", "F")
        }

        warning_count = sum(1 for s in students if s.warning)
        scholarship_count = sum(1 for s in students if s.scholarship_eligible)
        passing = grade_counts["A"] + grade_counts["B"] + grade_counts["C"] + grade_counts["D"]
        pass_rate = round(passing / len(students) * 100, 1) if students else 0.0

        return {
            "total": len(students),
            "avg_gpa": round(avg_gpa, 2),
            "highest_gpa": round(max(gpas), 2) if gpas else 0.0,
            "lowest_gpa": round(min(gpas), 2) if gpas else 0.0,
            "grade_a": grade_counts["A"],
            "grade_b": grade_counts["B"],
            "grade_c": grade_counts["C"],
            "grade_d": grade_counts["D"],
            "grade_f": grade_counts["F"],
            "warnings": warning_count,
            "scholarship_eligible": scholarship_count,
            "pass_rate": pass_rate,
        }

    # ── Search ──────────────────────────────────────────────────

    def search_students(
        self, query: str, field: str
    ) -> List[Student]:
        """Search students by *field* (``name``, ``major``, or ``id``)."""
        results = []
        for s in self.students:
            if field == "name":
                if query.lower() in s.name.lower():
                    results.append(s)
            elif field == "major":
                if query.lower() in s.major.lower():
                    results.append(s)
            elif field == "id":
                if str(query) == str(s.student_id):
                    results.append(s)
        return results
