# Student Grade & GPA Tracker

A **Student Grade & GPA Tracker** available in both a **C console application** (developed for **CSE114: Programming & Problem Solving Lab** at **Daffodil International University**) and a **modern Python desktop GUI** built with CustomTkinter. Both versions read and write the same `student_data.txt` format.

## Features

- **Student Enrollment:** Register up to 150 students with unique roll numbers (prevents duplicate rolls).
- **Grade Entry & Validation:** Record up to 10 courses per student with automatic grade bounds checking (`0.0` – `4.0`).
- **GPA Calculation:** Computes each student's GPA as the arithmetic average of their recorded course grades.
- **Dense Class Ranking:** Sorts students from highest to lowest GPA, assigning equal ranks to tied GPAs without skipping rank numbers.
- **Transcript Generation:** Displays a formatted academic transcript with student details, courses, grades, and overall GPA.
- **Persistent Storage:** Automatically loads existing records from `student_data.txt` at startup and saves updates after enrollment or grade entry.
- **Python Desktop GUI (`python/app.py`):** Adds a dark-themed CustomTkinter dashboard, charts (Matplotlib), and automated unit tests (`python/test_data_manager.py`).

## Project Structure

```text
student-grade-gpa-tracker/
├── src/
│   └── main.c                                  # C console application
├── python/
│   ├── app.py                                  # CustomTkinter desktop GUI
│   ├── data_manager.py                         # Shared data model & file persistence
│   ├── theme.py                                # UI color/font theme
│   ├── test_data_manager.py                    # Unit tests for DataManager
│   └── requirements.txt                        # Python dependencies
├── docs/
│   ├── flowchart.png                           # Program flowchart
│   └── Student_Grade_GPA_Tracker_Lab_Report.docx
├── scripts/
│   └── generate_lab_report.py                  # Script to generate the lab report DOCX
├── student_data.txt                            # Shared sample dataset (50 students)
├── .gitignore
└── README.md
```

## Getting Started

Run all commands from the **root** of the repository so both versions locate `student_data.txt` automatically.

### Option 1: C Console Application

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

### Option 2: Python Desktop GUI

#### Install dependencies & run
```bash
pip install -r python/requirements.txt
python python/app.py
```

#### Run Python unit tests
```bash
python python/test_data_manager.py
```

## Flowchart

![Program Flowchart](docs/flowchart.png)

## Limitations & Future Improvements

- **Current Limitations (C Console):** Console-only interface, arithmetic-average GPA (not credit-weighted), plain-text storage (`student_data.txt`), and fixed array capacity (150 students, 10 courses each).
- **Planned Improvements:** Credit-hour weighted GPA/CGPA, SQLite/database backend, and role-based login.

## Team

- **Md. Shahil Abrar**
- **Rohan Ahammed**
- **Md. Saimon Bin Saleh**
- **Md. Muntasir Mahmud**
- **Rimon**

*Supervised by S.M. Faisal, Lecturer, Department of Computer Science and Engineering, Daffodil International University.*
