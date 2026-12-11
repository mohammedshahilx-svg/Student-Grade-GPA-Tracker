"""Automated tests for DataManager and C-format compatibility."""

import tempfile
from pathlib import Path
import unittest

from data_manager import MAX_COURSES, DataManager


SAMPLE_DATA = """945
Shahil
4
Physics-I
3.75
Mathematics-II
3.90
Programming & Problem Solving
3.85
English-II
3.70

320
Hamza
4
Physics-I
3.65
Mathematics-II
3.80
Programming & Problem Solving
3.75
English-II
3.60
"""


class TestDataManager(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.data_file = Path(self.tmp.name) / "student_data.txt"
        self.data_file.write_text(SAMPLE_DATA, encoding="utf-8")
        self.dm = DataManager(self.data_file)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_load_existing(self) -> None:
        self.assertEqual(len(self.dm.students), 2)
        shahil = self.dm.get_student(945)
        self.assertIsNotNone(shahil)
        self.assertEqual(shahil.name, "Shahil")
        self.assertEqual(shahil.course_count, 4)
        self.assertAlmostEqual(shahil.gpa, 3.80, places=2)

    def test_add_edit_delete_student_and_duplicate_roll(self) -> None:
        self.dm.add_student(101, "Alice")
        self.assertIsNotNone(self.dm.get_student(101))
        with self.assertRaises(ValueError):
            self.dm.add_student(101, "Duplicate")

        self.dm.update_student(101, 102, "Alice Updated")
        self.assertIsNone(self.dm.get_student(101))
        self.assertEqual(self.dm.get_student(102).name, "Alice Updated")

        self.dm.delete_student(102)
        self.assertIsNone(self.dm.get_student(102))

    def test_courses_and_validation(self) -> None:
        self.dm.add_student(200, "Bob")
        with self.assertRaises(ValueError):
            self.dm.add_course(200, "Math", 4.50)
        with self.assertRaises(ValueError):
            self.dm.add_course(200, "Math", -0.10)

        for i in range(MAX_COURSES):
            self.dm.add_course(200, f"Course-{i+1}", 3.50)
        with self.assertRaises(ValueError):
            self.dm.add_course(200, "Overflow", 3.50)

        self.dm.update_course(200, 0, "Physics-I", 4.00)
        self.assertEqual(self.dm.get_student(200).courses[0].grade, 4.00)

    def test_dense_ranking_and_zero_grade_bottom(self) -> None:
        self.dm.add_student(10, "TieStudent")
        self.dm.add_course(10, "Physics-I", 3.80)
        self.dm.add_student(20, "NoGrades")

        ranked = self.dm.get_ranked_students()
        # Shahil (3.80) and TieStudent (3.80) -> Rank 1
        # Hamza (3.70) -> Rank 2
        # NoGrades (0.00) -> Rank 3 at bottom
        self.assertEqual(ranked[0][0], 1)
        self.assertEqual(ranked[1][0], 1)
        self.assertEqual(ranked[2][0], 2)
        self.assertEqual(ranked[2][1].name, "Hamza")
        self.assertEqual(ranked[3][0], 3)
        self.assertEqual(ranked[3][1].name, "NoGrades")

    def test_persistence_round_trip(self) -> None:
        self.dm.add_student(555, "ReopenTest")
        self.dm.add_course(555, "English-II", 3.95)

        reopened = DataManager(self.data_file)
        s = reopened.get_student(555)
        self.assertIsNotNone(s)
        self.assertEqual(s.name, "ReopenTest")
        self.assertAlmostEqual(s.gpa, 3.95, places=2)


if __name__ == "__main__":
    unittest.main()
