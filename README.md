# Student Grade & GPA Tracker

A console-based C application for student enrollment, grade validation, GPA calculation, dense class ranking, and transcript generation. Developed as a lab project for **CSE114: Programming & Problem Solving Lab** at **Daffodil International University**.

## Features

- **Student Enrollment:** Register up to 150 students with unique roll numbers (prevents duplicate rolls).
- **Grade Entry & Validation:** Record up to 10 courses per student with automatic grade bounds checking (`0.0` – `4.0`).
- **GPA Calculation:** Computes each student's GPA as the arithmetic average of their recorded course grades.
- **Dense Class Ranking:** Sorts students from highest to lowest GPA, assigning equal ranks to tied GPAs without skipping rank numbers.
- **Transcript Generation:** Displays a formatted academic transcript with student details, courses, grades, and overall GPA.
- **Persistent Storage:** Automatically loads existing records from `student_data.txt` at startup and saves updates after enrollment or grade entry.

## Project Structure

```text
student-grade-gpa-tracker/
├── src/
│   └── main.c             # C source code
├── docs/
│   └── flowchart.png      # Program flowchart
├── student_data.txt       # Preloaded sample dataset (50 students)
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- A C compiler such as **GCC** (MinGW on Windows, or `gcc` on Linux/macOS)

### Compile & Run

Run these commands from the **root** of the repository so the program can locate `student_data.txt`:

#### Windows (PowerShell / CMD)
```powershell
gcc src/main.c -o gpa_tracker.exe
.\gpa_tracker.exe
```

#### Linux / macOS
```bash
gcc src/main.c -o gpa_tracker
./gpa_tracker
```

## Usage

Once running, choose an option from the menu:

```text
===== STUDENT GRADE & GPA TRACKER =====
1. Enroll Student
2. Add Grade
3. Calculate GPA
4. Class Ranking
5. Export Transcript
6. Exit

Enter your choice:
```

## Flowchart

![Program Flowchart](docs/flowchart.png)

## Limitations & Future Improvements

- **Current Limitations:** Console-only interface, arithmetic-average GPA (not credit-weighted), plain-text storage (`student_data.txt`), and fixed array capacity (150 students, 10 courses each).
- **Planned Improvements:** Credit-hour weighted GPA/CGPA, SQLite/database backend, record update/delete/search, and a graphical user interface (GUI).

## Team

- **Md. Shahil Abrar**
- **Rohan Ahammed**
- **Md. Saimon Bin Saleh**
- **Md. Muntasir Mahmud**
- **Rimon**

*Supervised by S.M. Faisal, Lecturer, Department of Computer Science and Engineering, Daffodil International University.*
