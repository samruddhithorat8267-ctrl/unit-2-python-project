"""Student records and academic management using Python collections."""

from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path
from typing import Any


Student = dict[str, Any]


class StudentRecordSystem:
    """Manage student profiles and optionally persist them as JSON."""

    def __init__(self, data_file: str | Path | None = None) -> None:
        self.data_file = Path(data_file) if data_file is not None else None
        self.student_records: list[Student] = []
        self._by_roll_number: dict[str, Student] = {}
        self.departments: set[str] = set()
        self.subjects: set[str] = set()
        self.clubs: set[str] = set()
        if self.data_file is not None and self.data_file.exists():
            self._load()

    @staticmethod
    def _clean_text(value: str, field: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError(f"{field} cannot be empty.")
        return cleaned

    @staticmethod
    def _validate_date_of_birth(value: tuple[int, int, int]) -> tuple[int, int, int]:
        if len(value) != 3:
            raise ValueError("Date of birth must contain year, month, and day.")
        try:
            date(*value)
        except (TypeError, ValueError) as error:
            raise ValueError("Date of birth must be a valid calendar date.") from error
        return value

    @staticmethod
    def _validate_scores(
        subjects: list[str], marks: list[float], attendance: list[float]
    ) -> tuple[list[str], list[float], list[float]]:
        cleaned_subjects = [subject.strip() for subject in subjects]
        if any(not subject for subject in cleaned_subjects):
            raise ValueError("Subject names cannot be empty.")
        if len(set(cleaned_subjects)) != len(cleaned_subjects):
            raise ValueError("A student cannot have duplicate subjects.")
        if len(marks) != len(cleaned_subjects):
            raise ValueError("Enter exactly one mark for each subject.")
        if len(attendance) != len(cleaned_subjects):
            raise ValueError("Enter exactly one attendance percentage for each subject.")
        for mark in marks:
            if not isinstance(mark, (int, float)) or isinstance(mark, bool) or not 0 <= mark <= 100:
                raise ValueError("Marks must be numbers from 0 to 100.")
        for percentage in attendance:
            if (
                not isinstance(percentage, (int, float))
                or isinstance(percentage, bool)
                or not 0 <= percentage <= 100
            ):
                raise ValueError("Attendance must be numbers from 0 to 100.")
        return cleaned_subjects, list(marks), list(attendance)

    def _rebuild_indexes(self) -> None:
        self._by_roll_number = {}
        self.departments = set()
        self.subjects = set()
        self.clubs = set()
        for student in self.student_records:
            roll_number = student["roll_number"]
            if roll_number in self._by_roll_number:
                raise ValueError(f"Duplicate roll number in data: {roll_number}")
            self._by_roll_number[roll_number] = student
            self.departments.add(student["department"])
            self.subjects.update(student["subjects"])
            self.clubs.update(student["clubs"])

    def _save(self) -> None:
        if self.data_file is None:
            return
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        temporary_file = self.data_file.with_name(self.data_file.name + ".tmp")
        try:
            with temporary_file.open("w", encoding="utf-8") as file:
                serializable_records = [
                    {**student, "clubs": sorted(student["clubs"])}
                    for student in self.student_records
                ]
                json.dump(serializable_records, file, indent=2)
                file.write("\n")
            os.replace(temporary_file, self.data_file)
        finally:
            if temporary_file.exists():
                temporary_file.unlink()

    def _load(self) -> None:
        try:
            with self.data_file.open("r", encoding="utf-8") as file:
                records = json.load(file)
            if not isinstance(records, list):
                raise ValueError("Student data must be a JSON list.")
            for student in records:
                if not isinstance(student, dict):
                    raise ValueError("Each student record must be a JSON object.")
                student["identifiers"] = tuple(student["identifiers"])
                student["date_of_birth"] = tuple(student["date_of_birth"])
                student["clubs"] = set(student["clubs"])
                self._validate_date_of_birth(student["date_of_birth"])
                self._validate_scores(
                    student["subjects"], student["marks"], student["attendance"]
                )
            self.student_records = records
            self._rebuild_indexes()
        except (OSError, json.JSONDecodeError, KeyError, TypeError) as error:
            raise ValueError(f"Could not load student data: {error}") from error

    def add_student(
        self,
        roll_number: str,
        registration_number: str,
        name: str,
        department: str,
        date_of_birth: tuple[int, int, int],
        subjects: list[str] | None = None,
        marks: list[float] | None = None,
        attendance: list[float] | None = None,
        address: str = "",
        email: str = "",
        phone: str = "",
        clubs: set[str] | None = None,
    ) -> Student:
        roll_number = self._clean_text(roll_number, "Roll number")
        registration_number = self._clean_text(registration_number, "Registration number")
        name = self._clean_text(name, "Name")
        department = self._clean_text(department, "Department")
        if roll_number in self._by_roll_number:
            raise ValueError(f"Roll number '{roll_number}' already exists.")
        if any(
            student["registration_number"] == registration_number
            for student in self.student_records
        ):
            raise ValueError(f"Registration number '{registration_number}' already exists.")
        date_of_birth = self._validate_date_of_birth(date_of_birth)
        subject_list, mark_list, attendance_list = self._validate_scores(
            subjects or [], marks or [], attendance or []
        )
        club_set = {club.strip() for club in (clubs or set())}
        if "" in club_set:
            raise ValueError("Club names cannot be empty.")
        student = {
            "roll_number": roll_number,
            "registration_number": registration_number,
            "name": name,
            "department": department,
            "identifiers": (roll_number, registration_number),
            "date_of_birth": date_of_birth,
            "subjects": subject_list,
            "marks": mark_list,
            "attendance": attendance_list,
            "contact": {"address": address.strip(), "email": email.strip(), "phone": phone.strip()},
            "clubs": club_set,
        }
        self.student_records.append(student)
        self._rebuild_indexes()
        self._save()
        return student

    def find_student(self, roll_number: str) -> Student:
        try:
            return self._by_roll_number[roll_number.strip()]
        except KeyError as error:
            raise ValueError(f"No student found with roll number '{roll_number}'.") from error

    def update_student(self, lookup_roll_number: str, **changes: Any) -> Student:
        student = self.find_student(lookup_roll_number)
        allowed_fields = {
            "name", "department", "registration_number", "date_of_birth", "subjects",
            "marks", "attendance", "address", "email", "phone", "clubs",
        }
        unknown = set(changes) - allowed_fields
        if unknown:
            raise ValueError(f"Unsupported field(s): {', '.join(sorted(unknown))}.")

        updated = {
            **student,
            "contact": dict(student["contact"]),
            "clubs": set(student["clubs"]),
        }
        for field in ("name", "department", "registration_number"):
            if field in changes:
                updated[field] = self._clean_text(changes[field], field.replace("_", " ").title())
        if "date_of_birth" in changes:
            updated["date_of_birth"] = self._validate_date_of_birth(changes["date_of_birth"])
        for field in ("subjects", "marks", "attendance"):
            if field in changes:
                updated[field] = list(changes[field])
        if any(field in changes for field in ("subjects", "marks", "attendance")):
            updated["subjects"], updated["marks"], updated["attendance"] = self._validate_scores(
                updated["subjects"], updated["marks"], updated["attendance"]
            )
        for field in ("address", "email", "phone"):
            if field in changes:
                updated["contact"][field] = changes[field].strip()
        if "clubs" in changes:
            updated["clubs"] = {club.strip() for club in changes["clubs"]}
            if "" in updated["clubs"]:
                raise ValueError("Club names cannot be empty.")
        if any(
            other is not student
            and other["registration_number"] == updated["registration_number"]
            for other in self.student_records
        ):
            raise ValueError(
                f"Registration number '{updated['registration_number']}' already exists."
            )
        updated["identifiers"] = (
            updated["roll_number"],
            updated["registration_number"],
        )
        index = self.student_records.index(student)
        self.student_records[index] = updated
        self._rebuild_indexes()
        self._save()
        return updated

    def delete_student(self, roll_number: str) -> Student:
        student = self.find_student(roll_number)
        self.student_records.remove(student)
        self._rebuild_indexes()
        self._save()
        return student

    def average_marks(self, roll_number: str) -> float | None:
        marks = self.find_student(roll_number)["marks"]
        return sum(marks) / len(marks) if marks else None

    def highest_scorer(self) -> Student | None:
        students_with_marks = [
            student for student in self.student_records if student["marks"]
        ]
        if not students_with_marks:
            return None
        return max(
            students_with_marks,
            key=lambda student: sum(student["marks"]) / len(student["marks"]),
        )

    def students_by_department(self, department: str) -> list[Student]:
        return [
            student for student in self.student_records
            if student["department"].casefold() == department.strip().casefold()
        ]

    def count_students(self) -> int:
        return len(self.student_records)


def _read_number_list(prompt: str) -> list[float]:
    raw = input(prompt).strip()
    if not raw:
        return []
    try:
        return [float(item.strip()) for item in raw.split(",")]
    except ValueError as error:
        raise ValueError("Enter comma-separated numbers.") from error


def _read_text_list(prompt: str) -> list[str]:
    raw = input(prompt).strip()
    return [item.strip() for item in raw.split(",") if item.strip()] if raw else []


def _print_student(student: Student) -> None:
    print(f"\nRoll: {student['roll_number']} | Registration: {student['registration_number']}")
    print(f"Name: {student['name']} | Department: {student['department']}")
    year, month, day = student["date_of_birth"]
    print(f"Date of birth: {year:04d}-{month:02d}-{day:02d}")
    contact = student["contact"]
    print(f"Contact: {contact['email']} | {contact['phone']} | {contact['address']}")
    print(f"Subjects: {student['subjects']}")
    print(f"Marks: {student['marks']} | Attendance: {student['attendance']}")
    print(f"Clubs: {', '.join(sorted(student['clubs'])) or 'None'}")


def run_cli() -> None:
    system = StudentRecordSystem("students.json")
    actions = {
        "1": "Add student",
        "2": "Search student",
        "3": "Update student",
        "4": "Delete student",
        "5": "Display all students",
        "6": "Calculate average marks",
        "7": "Show highest scorer",
        "8": "List students by department",
        "9": "Count students",
    }
    while True:
        print("\nStudent Record and Academic Management System")
        for key, label in actions.items():
            print(f"{key}. {label}")
        print("0. Exit")
        choice = input("Choose an option: ").strip()
        try:
            if choice == "0":
                print("Goodbye.")
                return
            if choice == "1":
                date_parts = input("Date of birth (YYYY-MM-DD): ").strip().split("-")
                if len(date_parts) != 3:
                    raise ValueError("Enter date of birth as YYYY-MM-DD.")
                student = system.add_student(
                    input("Roll number: "),
                    input("Registration number: "),
                    input("Name: "),
                    input("Department: "),
                    tuple(int(part) for part in date_parts),
                    _read_text_list("Subjects (comma-separated, blank for none): "),
                    _read_number_list("Marks (comma-separated, blank for none): "),
                    _read_number_list("Attendance percentages (comma-separated): "),
                    input("Address: "),
                    input("Email: "),
                    input("Phone: "),
                    set(_read_text_list("Clubs (comma-separated): ")),
                )
                print(f"Added {student['name']}.")
            elif choice == "2":
                _print_student(system.find_student(input("Roll number: ")))
            elif choice == "3":
                roll = input("Roll number to update: ")
                student = system.find_student(roll)
                print("Leave a field blank to keep its current value.")
                changes: dict[str, Any] = {}
                for field in ("name", "department", "registration_number"):
                    value = input(f"{field.replace('_', ' ').title()} [{student[field]}]: ").strip()
                    if value:
                        changes[field] = value
                for field in ("address", "email", "phone"):
                    value = input(f"{field.title()} [{student['contact'][field]}]: ").strip()
                    if value:
                        changes[field] = value
                system.update_student(roll, **changes)
                print("Record updated.")
            elif choice == "4":
                system.delete_student(input("Roll number to delete: "))
                print("Record deleted.")
            elif choice == "5":
                if not system.student_records:
                    print("No student records.")
                for student in system.student_records:
                    _print_student(student)
            elif choice == "6":
                average = system.average_marks(input("Roll number: "))
                print("No marks recorded." if average is None else f"Average: {average:.2f}")
            elif choice == "7":
                student = system.highest_scorer()
                if student is None:
                    print("No marks are available.")
                else:
                    _print_student(student)
                    print(f"Average: {system.average_marks(student['roll_number']):.2f}")
            elif choice == "8":
                department = input("Department: ")
                students = system.students_by_department(department)
                if not students:
                    print("No students found for that department.")
                for student in students:
                    _print_student(student)
            elif choice == "9":
                print(f"Student count: {system.count_students()}")
            else:
                print("Invalid option. Choose a number from 0 to 9.")
        except (ValueError, OSError) as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    run_cli()
