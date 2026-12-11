"""Data model and file persistence for Student Grade & GPA Tracker.

Preserves exact compatibility with the existing C-based `student_data.txt` format:
    <Roll>
    <Name>
    <Course Count>
    <Course Name>
    <Grade>
    ...
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import shutil
from typing import List, Tuple

MAX_STUDENTS = 150
MAX_COURSES = 10
MIN_GRADE = 0.00
MAX_GRADE = 4.00

COMMON_COURSES = [
    "Physics-I",
    "Mathematics-II",
    "Programming & Problem Solving",
    "English-II",
]


@dataclass
class Course:
    name: str
    grade: float


@dataclass
class Student:
    roll: int
    name: str
    courses: List[Course] = field(default_factory=list)

    @property
    def course_count(self) -> int:
        return len(self.courses)

    @property
    def total_grade_points(self) -> float:
        return sum(c.grade for c in self.courses)

    @property
    def gpa(self) -> float:
        if not self.courses:
            return 0.00
        return self.total_grade_points / len(self.courses)


class DataManager:
    """Manages loading, validating, querying, and saving student records."""

    def __init__(self, file_path: str | Path = "student_data.txt") -> None:
        self.file_path = Path(file_path)
        self.students: List[Student] = []
        self.activity_log: List[str] = []
        self.last_warnings: List[str] = self.load()

    def set_file(self, new_path: str | Path) -> List[str]:
        """Switch to a different student_data.txt file and reload."""
        self.file_path = Path(new_path)
        self.last_warnings = self.load()
        self._log(f"Loaded file: {self.file_path.name}")
        return self.last_warnings

    def load(self) -> List[str]:
        """Load student records from `student_data.txt`. Returns any parse warnings."""
        self.students.clear()
        warnings: List[str] = []

        if not self.file_path.exists():
            warnings.append(f"File not found: {self.file_path}")
            return warnings

        lines = [line.strip() for line in self.file_path.read_text(encoding="utf-8").splitlines()]
        idx = 0
        n = len(lines)

        while idx < n:
            # Skip blank lines between student blocks
            if not lines[idx]:
                idx += 1
                continue

            if len(self.students) >= MAX_STUDENTS:
                warnings.append(f"Reached maximum limit of {MAX_STUDENTS} students; remaining records skipped.")
                break

            try:
                roll = int(lines[idx])
                idx += 1
                if idx >= n:
                    raise ValueError("Unexpected end of file after roll number.")
                name = lines[idx]
                idx += 1
                if idx >= n:
                    raise ValueError("Unexpected end of file after student name.")
                course_count = int(lines[idx])
                idx += 1

                if course_count < 0 or course_count > MAX_COURSES:
                    raise ValueError(f"Invalid course count {course_count} for roll {roll}.")

                courses: List[Course] = []
                for _ in range(course_count):
                    if idx + 1 >= n:
                        raise ValueError(f"Incomplete course entry for roll {roll}.")
                    c_name = lines[idx]
                    c_grade = float(lines[idx + 1])
                    idx += 2
                    if not (MIN_GRADE <= c_grade <= MAX_GRADE):
                        c_grade = max(MIN_GRADE, min(MAX_GRADE, c_grade))
                    courses.append(Course(name=c_name, grade=round(c_grade, 2)))

                if any(s.roll == roll for s in self.students):
                    warnings.append(f"Duplicate roll {roll} skipped.")
                    continue

                self.students.append(Student(roll=roll, name=name, courses=courses))
            except (ValueError, IndexError) as exc:
                warnings.append(f"Skipped malformed record near line {idx + 1}: {exc}")
                # Advance to next blank line to recover safely
                while idx < n and lines[idx]:
                    idx += 1

        return warnings

    def save(self) -> None:
        """Create a .bak backup and save all student records in the exact C-compatible format."""
        if self.file_path.exists():
            backup_path = self.file_path.with_name(self.file_path.name + ".bak")
            shutil.copy2(self.file_path, backup_path)

        blocks: List[str] = []
        for student in self.students:
            lines = [
                str(student.roll),
                student.name,
                str(len(student.courses)),
            ]
            for course in student.courses:
                lines.append(course.name)
                lines.append(f"{course.grade:.2f}")
            blocks.append("\n".join(lines))

        content = "\n\n".join(blocks) + ("\n" if blocks else "")
        self.file_path.write_text(content, encoding="utf-8")

    # ── Student CRUD ──────────────────────────────────────────────────────────

    def get_student(self, roll: int) -> Student | None:
        for s in self.students:
            if s.roll == roll:
                return s
        return None

    def add_student(self, roll: int, name: str) -> Student:
        if len(self.students) >= MAX_STUDENTS:
            raise ValueError(f"Maximum limit of {MAX_STUDENTS} students reached.")
        name = name.strip()
        if not name:
            raise ValueError("Student name cannot be empty.")
        if roll <= 0:
            raise ValueError("Roll number must be a positive integer.")
        if self.get_student(roll) is not None:
            raise ValueError(f"Roll number {roll} already exists.")

        student = Student(roll=roll, name=name)
        self.students.append(student)
        self.save()
        self._log(f"Added student {name} (Roll {roll})")
        return student

    def update_student(self, old_roll: int, new_roll: int, new_name: str) -> Student:
        student = self.get_student(old_roll)
        if student is None:
            raise ValueError(f"Student with roll {old_roll} not found.")
        new_name = new_name.strip()
        if not new_name:
            raise ValueError("Student name cannot be empty.")
        if new_roll <= 0:
            raise ValueError("Roll number must be a positive integer.")
        if new_roll != old_roll and self.get_student(new_roll) is not None:
            raise ValueError(f"Roll number {new_roll} already exists.")

        student.roll = new_roll
        student.name = new_name
        self.save()
        self._log(f"Updated student {new_name} (Roll {new_roll})")
        return student

    def delete_student(self, roll: int) -> None:
        student = self.get_student(roll)
        if student is None:
            raise ValueError(f"Student with roll {roll} not found.")
        self.students = [s for s in self.students if s.roll != roll]
        self.save()
        self._log(f"Deleted student {student.name} (Roll {roll})")

    # ── Course & Grade CRUD ───────────────────────────────────────────────────

    def add_course(self, roll: int, course_name: str, grade: float) -> Course:
        student = self.get_student(roll)
        if student is None:
            raise ValueError(f"Student with roll {roll} not found.")
        if len(student.courses) >= MAX_COURSES:
            raise ValueError(f"Maximum {MAX_COURSES} courses per student reached.")
        course_name = course_name.strip()
        if not course_name:
            raise ValueError("Course name cannot be empty.")
        if not (MIN_GRADE <= grade <= MAX_GRADE):
            raise ValueError(f"Grade must be between {MIN_GRADE:.2f} and {MAX_GRADE:.2f}.")

        course = Course(name=course_name, grade=round(grade, 2))
        student.courses.append(course)
        self.save()
        self._log(f"Added {course_name} ({course.grade:.2f}) for {student.name}")
        return course

    def update_course(self, roll: int, course_index: int, course_name: str, grade: float) -> Course:
        student = self.get_student(roll)
        if student is None:
            raise ValueError(f"Student with roll {roll} not found.")
        if not (0 <= course_index < len(student.courses)):
            raise ValueError("Selected course not found.")
        course_name = course_name.strip()
        if not course_name:
            raise ValueError("Course name cannot be empty.")
        if not (MIN_GRADE <= grade <= MAX_GRADE):
            raise ValueError(f"Grade must be between {MIN_GRADE:.2f} and {MAX_GRADE:.2f}.")

        student.courses[course_index].name = course_name
        student.courses[course_index].grade = round(grade, 2)
        self.save()
        self._log(f"Updated {course_name} ({grade:.2f}) for {student.name}")
        return student.courses[course_index]

    def delete_course(self, roll: int, course_index: int) -> None:
        student = self.get_student(roll)
        if student is None:
            raise ValueError(f"Student with roll {roll} not found.")
        if not (0 <= course_index < len(student.courses)):
            raise ValueError("Selected course not found.")
        removed = student.courses.pop(course_index)
        self.save()
        self._log(f"Removed {removed.name} from {student.name}")

    # ── Analytics & Ranking ───────────────────────────────────────────────────

    def get_ranked_students(self) -> List[Tuple[int, Student]]:
        """Return students sorted by GPA descending using dense ranking.

        Students without grades appear at the bottom with GPA 0.00.
        Equal GPAs (to 2 decimal places) receive the same rank.
        """
        sorted_students = sorted(
            self.students,
            key=lambda s: (len(s.courses) > 0, round(s.gpa, 2), -s.roll),
            reverse=True,
        )

        ranked: List[Tuple[int, Student]] = []
        current_rank = 0
        last_gpa: float | None = None

        for student in sorted_students:
            gpa_rounded = round(student.gpa, 2)
            if last_gpa is None or gpa_rounded != last_gpa:
                current_rank += 1
                last_gpa = gpa_rounded
            ranked.append((current_rank, student))

        return ranked

    def get_summary_stats(self) -> dict:
        total_students = len(self.students)
        total_courses = sum(s.course_count for s in self.students)
        graded = [s for s in self.students if s.course_count > 0]
        avg_gpa = sum(s.gpa for s in graded) / len(graded) if graded else 0.00
        highest_gpa = max((s.gpa for s in graded), default=0.00)
        return {
            "total_students": total_students,
            "total_courses": total_courses,
            "avg_gpa": avg_gpa,
            "highest_gpa": highest_gpa,
        }

    def _log(self, message: str) -> None:
        self.activity_log.insert(0, message)
        if len(self.activity_log) > 20:
            self.activity_log.pop()
