# Student Record and Academic Management System

A command-line student records application that demonstrates strings, lists,
tuples, sets, and dictionaries. It uses only the Python standard library and
saves its records in `students.json` in the current directory.

## Run

```powershell
python student_manager.py
```

Choose a menu option from 1 to 9, or 0 to exit. The JSON file is created when
the first student is added. To run the automated tests:

```powershell
python -m unittest -v
```

## Problem analysis

The application stores each student's identifiers, name, department, birth
date, subjects, marks, attendance, contact information, and clubs. It accepts
these details through the menu and displays records, calculated averages,
highest scorer, department-filtered records, and total student count.

Roll numbers and registration numbers must be unique. Each subject must have
one mark and one attendance percentage; numeric values must be between 0 and
100. A student may have no subjects yet, in which case no average is reported.

## Data structure selection

| Structure | Use |
| --- | --- |
| Strings | Names, roll and registration numbers, departments, subject names, address, email, and phone |
| Lists | Student records, subjects, marks, and attendance values; aligned academic lists use the same index |
| Tuples | Immutable `(roll number, registration number)` identifiers and `(year, month, day)` date of birth |
| Sets | Clubs on each student and unique departments, subjects, and clubs across the system |
| Dictionaries | Student profiles, fast roll-number lookup, contact details, and menu actions |

## Algorithms

1. **Add:** Read profile details; trim and validate required text, date, and
   matching academic lists; reject duplicate identifiers; create the dictionary
   profile; append it to the record list; rebuild lookup and summary sets; save.
2. **Search:** Trim the roll number; look it up in the roll-number dictionary;
   display the profile or report that it was not found.
3. **Update:** Find the existing profile; accept only editable fields; validate
   the complete resulting profile and registration-number uniqueness; replace
   the profile; rebuild indexes and save.
4. **Delete:** Find the profile; remove it from the list; rebuild indexes and
   summary sets; save.
5. **Display:** If the record list is empty, report that; otherwise display
   each student profile.
6. **Average:** Find a profile; return no average when there are no marks,
   otherwise divide the sum of marks by the number of marks.
7. **Reports:** Find the student with the greatest average among students with
   marks; filter records by department without case sensitivity; count records.

## Pseudocode

```text
ADD_STUDENT(details)
    validate required values, date, score ranges, and aligned list lengths
    if roll number or registration number already exists: report error
    profile <- dictionary(details, immutable identifiers tuple, DOB tuple)
    append profile to student records
    rebuild roll lookup and department/subject/club sets
    save records

SEARCH_STUDENT(roll)
    if roll exists in roll lookup: return its profile
    otherwise report not found

UPDATE_STUDENT(roll, changes)
    profile <- SEARCH_STUDENT(roll)
    create a copy of profile and apply permitted changes
    validate the complete updated profile and unique registration number
    replace profile, rebuild indexes, and save

DELETE_STUDENT(roll)
    profile <- SEARCH_STUDENT(roll)
    remove profile from records
    rebuild indexes and save

AVERAGE_MARKS(roll)
    marks <- SEARCH_STUDENT(roll).marks
    if marks is empty: return no average
    return sum(marks) / count(marks)

GENERATE_REPORTS(department)
    highest <- student with maximum average among students with marks
    matching <- records whose department matches, ignoring case
    return highest, matching, and count(records)
```

## Flowcharts

### Add student

```mermaid
flowchart TD
    A([Start]) --> B[/Enter student details/]
    B --> C{Required fields, date, marks and attendance valid?}
    C -- No --> D[Show validation error] --> Z([End])
    C -- Yes --> E{Roll or registration number exists?}
    E -- Yes --> F[Show duplicate error] --> Z
    E -- No --> G[Create profile and append to records]
    G --> H[Rebuild indexes and collection sets]
    H --> I[Save JSON file] --> Z
```

### Search student

```mermaid
flowchart TD
    A([Start]) --> B[/Enter roll number/]
    B --> C{Roll number in lookup?}
    C -- Yes --> D[Display profile]
    C -- No --> E[Report not found]
    D --> F([End])
    E --> F
```

### Update record

```mermaid
flowchart TD
    A([Start]) --> B[/Enter roll and changed fields/]
    B --> C{Student found?}
    C -- No --> D[Report not found] --> Z([End])
    C -- Yes --> E[Copy profile and apply changes]
    E --> F{Updated profile valid and unique?}
    F -- No --> G[Show validation error] --> Z
    F -- Yes --> H[Replace profile, rebuild indexes, and save] --> Z
```

### Delete record

```mermaid
flowchart TD
    A([Start]) --> B[/Enter roll number/]
    B --> C{Student found?}
    C -- No --> D[Report not found] --> Z([End])
    C -- Yes --> E[Remove student from records]
    E --> F[Rebuild indexes and save] --> Z
```

### Display records

```mermaid
flowchart TD
    A([Start]) --> B{Any student records?}
    B -- No --> C[Display no records]
    B -- Yes --> D[Display each student profile]
    C --> E([End])
    D --> E
```

### Calculate average

```mermaid
flowchart TD
    A([Start]) --> B[/Enter roll number/]
    B --> C{Student found?}
    C -- No --> D[Report not found] --> Z([End])
    C -- Yes --> E{Any marks?}
    E -- No --> F[Report no marks]
    E -- Yes --> G[Calculate sum divided by number of marks]
    F --> Z([End])
    G --> Z
```

### Generate reports

```mermaid
flowchart TD
    A([Start]) --> B{Any students with marks?}
    B -- No --> C[Report no marks available]
    B -- Yes --> D[Find student with greatest average]
    C --> E[/Enter department/]
    D --> E
    E --> F[Filter records by department]
    F --> G[Display highest scorer, matches, and student count]
    G --> H([End])
```

## Testing

Run `python -m unittest -v`. The test suite checks:

| Case | Expected result |
| --- | --- |
| Add and search a valid student | Profile found; tuple fields preserved |
| Duplicate roll or registration number | Clear validation error; no duplicate record |
| Empty academic lists | Record accepted; average and highest scorer are unavailable |
| Subject/mark mismatch or mark outside 0–100 | Rejected without adding a record |
| Average, highest scorer, and department filtering | Correct result; department match ignores case |
| Update department and contact | Profile and summary indexes reflect the update |
| Delete then search | Count and indexes update; search reports not found |
| Save and reload JSON | Records and collection types are restored |
| Malformed JSON data shape | Clear loading error |

### Dry run

Add a student with Math = 90 and Biology = 80. The average calculation is
`(90 + 80) / 2 = 85`. Add another student in the same department with marks 70
and 80; the department report contains both records and the first student is
the highest scorer.

## Observations and limitations

- Records persist in a local JSON file; do not edit the file while the program
  is running.
- Summary sets and the roll-number lookup are rebuilt after a record changes,
  keeping them consistent with the student-record list.
- The menu supports adding, searching, updating basic profile/contact fields,
  deleting, displaying, averaging, highest-scorer reporting, department
  filtering, and counting. The Python API also supports updating academic
  lists, birth dates, and clubs.
- Automated tests are used as repeatable manual-test cases. A terminal
  screenshot can be captured after running the menu; no screenshot is
  embedded because the project is delivered as source and documentation.
