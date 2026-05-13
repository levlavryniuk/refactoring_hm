#!/usr/bin/env python3
"""
Student Grade Management System
================================
A system for processing student grades, attendance, and generating reports.

Run: python3 main.py
"""
from __future__ import annotations

from typing import Any, Dict, List

from models import Student
from student_manager import StudentManager
from utils import get_current_semester, log_action


# ── Sample data ──────────────────────────────────────────────────

_STUDENT_DATA: List[Dict[str, Any]] = [
    {
        "name": "Alice Johnson",
        "student_id": 1001,
        "email": "alice@university.edu",
        "grades": [92, 88, 95, 91, 87],
        "attendance_count": 38,
        "year": 3,
        "major": "Computer Science",
        "phone": "555-0101",
        "address": "123 Campus Dr",
        "emergency_contact": "Bob Johnson (555-0102)",
        "enrollment_date": "2022-09-01",
        "is_international": False,
    },
    {
        "name": "Bob Smith",
        "student_id": 1002,
        "email": "bob@university.edu",
        "grades": [75, 82, 68, 71, 79],
        "attendance_count": 32,
        "year": 2,
        "major": "Mathematics",
        "phone": "555-0201",
        "address": "456 College Ave",
        "emergency_contact": "Mary Smith (555-0202)",
        "enrollment_date": "2023-09-01",
        "is_international": False,
    },
    {
        "name": "Carol Williams",
        "student_id": 1003,
        "email": "carol@university.edu",
        "grades": [95, 98, 92, 97, 94],
        "attendance_count": 40,
        "year": 4,
        "major": "Computer Science",
        "phone": "555-0301",
        "address": "789 University Blvd",
        "emergency_contact": "Dan Williams (555-0302)",
        "enrollment_date": "2021-09-01",
        "is_international": True,
    },
    {
        "name": "David Brown",
        "student_id": 1004,
        "email": "david@university.edu",
        "grades": [55, 62, 48, 59, 51],
        "attendance_count": 18,
        "year": 1,
        "major": "Business",
        "phone": "555-0401",
        "address": "321 Dorm Rd",
        "emergency_contact": "Lisa Brown (555-0402)",
        "enrollment_date": "2024-09-01",
        "is_international": False,
    },
    {
        "name": "Eva Martinez",
        "student_id": 1005,
        "email": "eva@university.edu",
        "grades": [88, 85, 90, 82, 86],
        "attendance_count": 36,
        "year": 3,
        "major": "Engineering",
        "phone": "555-0501",
        "address": "654 Tech Park",
        "emergency_contact": "Carlos Martinez (555-0502)",
        "enrollment_date": "2022-09-01",
        "is_international": True,
    },
    {
        "name": "Frank Lee",
        "student_id": 1006,
        "email": "frank@university.edu",
        "grades": [72, 68, 74, 65, 70],
        "attendance_count": 25,
        "year": 2,
        "major": "Physics",
        "phone": "555-0601",
        "address": "987 Science Dr",
        "emergency_contact": "Grace Lee (555-0602)",
        "enrollment_date": "2023-09-01",
        "is_international": False,
    },
    {
        "name": "Grace Kim",
        "student_id": 1007,
        "email": "grace@university.edu",
        "grades": [98, 96, 99, 95, 97],
        "attendance_count": 39,
        "year": 4,
        "major": "Computer Science",
        "phone": "555-0701",
        "address": "147 Grad Hall",
        "emergency_contact": "James Kim (555-0702)",
        "enrollment_date": "2021-09-01",
        "is_international": False,
    },
    {
        "name": "Henry Davis",
        "student_id": 1008,
        "email": "henry@university.edu",
        "grades": [61, 58, 65, 55, 63],
        "attendance_count": 28,
        "year": 1,
        "major": "Art",
        "phone": "555-0801",
        "address": "258 Creative Ave",
        "emergency_contact": "Sara Davis (555-0802)",
        "enrollment_date": "2024-09-01",
        "is_international": False,
    },
]


def create_sample_students() -> List[Student]:
    """Create sample student data for demonstration."""
    return [Student(**data) for data in _STUDENT_DATA]


# ── Main ─────────────────────────────────────────────────────────


def main() -> None:
    print("=" * 60)
    print("  STUDENT GRADE MANAGEMENT SYSTEM")
    print(f"  Semester: {get_current_semester()} 2026")
    print("=" * 60)
    print()

    # Initialise the manager
    manager = StudentManager()

    # Load students
    students = create_sample_students()
    for s in students:
        manager.add_student(s)

    log_action("SYSTEM", f"Loaded {len(students)} students")

    all_students = manager.get_students()

    # Step 1: Process grades
    print(">>> Processing Grades...")
    graded = manager.process_grades(
        send_notifications=True,
        notification_prefix="Dear",
    )
    print(f"    Processed {len(graded)} students for grading.\n")

    # Step 2: Process attendance
    print(">>> Processing Attendance...")
    attended = manager.process_attendance(
        min_attendance_pct=75.0,
        send_notifications=True,
        notification_prefix="Important:",
        include_warnings=True,
    )
    print(f"    Processed {len(attended)} students for attendance.\n")

    # Step 3: Update statuses
    print(">>> Updating Student Statuses...")
    manager.update_statuses()
    print("    Statuses updated.\n")

    # Step 4: Generate grade report
    print(">>> Generating Grade Report...")
    grade_report = manager.generate_grade_report(
        students=all_students,
        sort_by="grade",
        include_header=True,
        include_summary=True,
        output_file=None,
    )
    print(grade_report)
    print()

    # Step 5: Generate attendance report
    print(">>> Generating Attendance Report...")
    attendance_report = manager.generate_attendance_report(
        students=all_students,
        sort_by="attendance",
        include_header=True,
        include_summary=True,
        output_file=None,
    )
    print(attendance_report)
    print()

    # Step 6: Show statistics
    print(">>> Statistics Summary...")
    stats = manager.get_statistics(all_students)
    print(f"    Total Students:        {stats['total']}")
    print(f"    Average GPA:           {stats['avg_gpa']}")
    print(f"    Highest GPA:           {stats['highest_gpa']}")
    print(f"    Lowest GPA:            {stats['lowest_gpa']}")
    print(f"    Pass Rate:             {stats['pass_rate']}%")
    print(f"    Scholarship Eligible:  {stats['scholarship_eligible']}")
    print(f"    Attendance Warnings:   {stats['warnings']}")
    print(f"    Grade Distribution:    A={stats['grade_a']} B={stats['grade_b']} C={stats['grade_c']} D={stats['grade_d']} F={stats['grade_f']}")
    print()

    # Step 7: Show notifications sent
    print(">>> Notifications Log...")
    for n in manager.notification_log:
        print(f"    [{n['sent_at']}] To: {n['to']} | Type: {n['type']}")
        print(f"      Message: {n['message']}")
    print()

    print("=" * 60)
    print("  Processing Complete.")
    print(f"  Total operations: {manager.processed_count}")
    print("=" * 60)


if __name__ == "__main__":
    main()
