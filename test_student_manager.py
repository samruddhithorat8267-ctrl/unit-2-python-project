import json
import tempfile
import unittest
from pathlib import Path

from student_manager import StudentRecordSystem


class StudentRecordSystemTests(unittest.TestCase):
    def make_system(self) -> StudentRecordSystem:
        return StudentRecordSystem()

    def add_student(
        self,
        system: StudentRecordSystem,
        roll: str = "R001",
        registration: str = "REG001",
        name: str = "Asha Patel",
        department: str = "Science",
        subjects: list[str] | None = None,
        marks: list[float] | None = None,
        attendance: list[float] | None = None,
    ) -> dict:
        subjects = ["Math", "Biology"] if subjects is None else subjects
        marks = [90, 80] if marks is None else marks
        attendance = [95, 88] if attendance is None else attendance
        return system.add_student(
            roll, registration, name, department, (2005, 4, 12),
            subjects, marks, attendance,
        )

    def test_add_and_search_student(self) -> None:
        system = self.make_system()
        student = self.add_student(system)
        self.assertIs(system.find_student(" R001 "), student)
        self.assertEqual(student["identifiers"], ("R001", "REG001"))
        self.assertEqual(student["date_of_birth"], (2005, 4, 12))

    def test_reject_duplicate_roll_and_registration_numbers(self) -> None:
        system = self.make_system()
        self.add_student(system)
        with self.assertRaisesRegex(ValueError, "already exists"):
            self.add_student(system, registration="REG002")
        with self.assertRaisesRegex(ValueError, "already exists"):
            self.add_student(system, roll="R002")

    def test_empty_marks_and_averages_are_handled(self) -> None:
        system = self.make_system()
        self.add_student(system, subjects=[], marks=[], attendance=[])
        self.assertIsNone(system.average_marks("R001"))
        self.assertIsNone(system.highest_scorer())
        self.assertEqual(system.count_students(), 1)

    def test_reject_mismatched_lists_and_out_of_range_marks(self) -> None:
        system = self.make_system()
        with self.assertRaisesRegex(ValueError, "one mark"):
            self.add_student(system, subjects=["Math"], marks=[70, 80], attendance=[90])
        with self.assertRaisesRegex(ValueError, "0 to 100"):
            self.add_student(system, marks=[101, 80])
        with self.assertRaisesRegex(ValueError, "0 to 100"):
            self.add_student(system, attendance=[95, -1])
        self.assertEqual(system.count_students(), 0)

    def test_score_boundaries_and_invalid_birth_date(self) -> None:
        system = self.make_system()
        self.add_student(system, marks=[0, 100], attendance=[0, 100])
        self.assertEqual(system.average_marks("R001"), 50)
        with self.assertRaisesRegex(ValueError, "valid calendar date"):
            system.add_student("R002", "REG002", "Ben Lee", "Science", (2005, 2, 30))

    def test_average_highest_scorer_and_department_filter(self) -> None:
        system = self.make_system()
        self.add_student(system)
        self.add_student(
            system, "R002", "REG002", "Ben Lee", "Science",
            ["Math", "Biology"], [70, 80], [85, 90],
        )
        self.add_student(
            system, "R003", "REG003", "Cleo Ray", "Arts",
            ["History"], [100], [100],
        )
        self.assertEqual(system.average_marks("R001"), 85)
        self.assertEqual(system.highest_scorer()["roll_number"], "R003")
        self.assertEqual(len(system.students_by_department(" science ")), 2)

    def test_update_is_validated_and_keeps_indexes_consistent(self) -> None:
        system = self.make_system()
        self.add_student(system)
        system.update_student("R001", department="Arts", email="new@example.com")
        self.assertEqual(system.departments, {"Arts"})
        self.assertEqual(system.find_student("R001")["contact"]["email"], "new@example.com")
        with self.assertRaisesRegex(ValueError, "Unsupported field"):
            system.update_student("R001", roll_number="R009")

    def test_delete_and_missing_search(self) -> None:
        system = self.make_system()
        self.add_student(system)
        system.delete_student("R001")
        self.assertEqual(system.count_students(), 0)
        self.assertEqual(system.departments, set())
        with self.assertRaisesRegex(ValueError, "No student found"):
            system.find_student("R001")

    def test_json_persistence_restores_collections(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "students.json"
            system = StudentRecordSystem(path)
            self.add_student(system)
            system.update_student("R001", clubs={"Chess", "Robotics"})
            restored = StudentRecordSystem(path)
            student = restored.find_student("R001")
            self.assertEqual(student["identifiers"], ("R001", "REG001"))
            self.assertEqual(student["clubs"], {"Chess", "Robotics"})
            self.assertEqual(restored.subjects, {"Math", "Biology"})

    def test_invalid_json_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "students.json"
            path.write_text(json.dumps({"not": "a list"}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "JSON list"):
                StudentRecordSystem(path)


if __name__ == "__main__":
    unittest.main()
