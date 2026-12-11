"""Generate Student_Grade_GPA_Tracker_Lab_Report.docx combining Project Brief + Lab Report 2.0 template in black text."""

from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Inches, Pt, RGBColor

BLACK = RGBColor(0, 0, 0)
FONT_NAME = "Times New Roman"


def set_run(run, size_pt: int = 12, bold: bool = False) -> None:
    run.font.name = FONT_NAME
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.italic = False
    run.font.underline = False
    run.font.color.rgb = BLACK


def add_body(doc: Document, text: str, bold: bool = False, space_after: int = 6) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.2
    set_run(p.add_run(text), size_pt=12, bold=bold)


def add_bullet(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.2
    set_run(p.add_run(text), size_pt=12, bold=False)


def add_h1(doc: Document, text: str) -> None:
    p = doc.add_heading(level=1)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    set_run(p.add_run(text), size_pt=14, bold=True)


def add_h2(doc: Document, text: str) -> None:
    p = doc.add_heading(level=2)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    set_run(p.add_run(text), size_pt=12, bold=True)


def set_table_borders(table) -> None:
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:left w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:right w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        "</w:tblBorders>"
    )
    table._tbl.tblPr.append(borders)


def add_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths: list[float] | None = None) -> None:
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)

    for c, h in enumerate(headers):
        cell = table.cell(0, c)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        set_run(p.add_run(h), size_pt=12, bold=True)
        if col_widths:
            cell.width = Inches(col_widths[c])

    for r_idx, row_vals in enumerate(rows, start=1):
        for c_idx, val in enumerate(row_vals):
            cell = table.cell(r_idx, c_idx)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            set_run(p.add_run(val), size_pt=12, bold=False)
            if col_widths:
                cell.width = Inches(col_widths[c_idx])

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)


def setup_footer(section) -> None:
    section.different_first_page_header_footer = True
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_run(p.add_run("Page "), size_pt=10, bold=False)
    r_pg = p.add_run()
    set_run(r_pg, size_pt=10, bold=False)
    r_pg._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w")))
    r_pg._r.append(parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w")))
    r_pg._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w")))
    r_pg._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w")))


def build_report(output_path: Path) -> None:
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        setup_footer(section)

    normal = doc.styles["Normal"]
    normal.font.name = FONT_NAME
    normal.font.size = Pt(12)
    normal.font.color.rgb = BLACK

    # ── COVER PAGE ────────────────────────────────────────────────────────────
    for text, size, bold, space in [
        ("DAFFODIL INTERNATIONAL UNIVERSITY", 16, True, 4),
        ("Dhaka, Bangladesh", 12, True, 8),
        ("December 12th, 2026", 12, False, 24),
        ("Student Grade & GPA Tracker", 18, True, 24),
        ("Submitted By", 14, True, 8),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(space)
        set_run(p.add_run(text), size_pt=size, bold=bold)

    add_table(
        doc,
        ["Student Name", "ID"],
        [
            ["Md. Shahil Abrar", "262-15-945"],
            ["Rohan Ahammed", "262-15-598"],
            ["Md. Saimon Bin Saleh", "262-15-385"],
            ["Md. Muntasir Mahmud", "262-15-277"],
            ["Rimon", "262-15-854"],
        ],
        [3.2, 2.2],
    )

    p_f = doc.add_paragraph()
    p_f.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_f.paragraph_format.space_before = Pt(36)
    set_run(p_f.add_run("MINI LAB PROJECT REPORT\n"), size_pt=12, bold=True)
    set_run(
        p_f.add_run(
            "This Report Presented in Partial Fulfillment of the course CSE114: "
            "Programming and Problem Solving and Lab in the Computer Science and Engineering Department"
        ),
        size_pt=12,
        bold=False,
    )
    doc.add_page_break()

    # ── DECLARATION & COURSE OUTCOME ──────────────────────────────────────────
    p_dec = doc.add_paragraph()
    p_dec.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run(p_dec.add_run("DECLARATION"), size_pt=14, bold=True)
    add_body(
        doc,
        "We hereby declare that this lab project has been done by us under the supervision of "
        "S.M. Fasial, Lecturer, Department of Computer Science and Engineering, Daffodil "
        "International University. We also declare that neither this project nor any part of "
        "this project has been submitted elsewhere as lab projects.",
    )
    add_body(
        doc,
        "Submitted To:\n________________________________\nS.M. Fasial\nLecturer\n"
        "Department of Computer Science and Engineering, Daffodil International University",
        space_after=14,
    )

    p_co = doc.add_paragraph()
    p_co.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run(p_co.add_run("COURSE & PROGRAM OUTCOME"), size_pt=14, bold=True)
    add_body(doc, "Table 1: Course Outcome Statements", bold=True)
    add_table(
        doc,
        ["CO's", "Statements"],
        [
            ["CO1", "Able to solve computing problems, Expression Evaluation using programming concepts and learn the basic concept of ACM Problem solving techniques"],
            ["CO2", "Able to apply fundamental programming elements including: variable, use of data types and data structures, decision structures, loop structures, pointer, string, console, file IO, and functions"],
            ["CO3", "Able to specify the problem requirements, analyze the problem, design the algorithm to solve the problem and implement with the help of programming language."],
            ["CO4", "Able to apply the knowledge of programming and problem solving in real life problems"],
        ],
        [1.0, 5.5],
    )
    add_body(doc, "Table 2: Mapping of CO, PO, Blooms, KP and CEP", bold=True)
    add_table(
        doc,
        ["CO", "PO", "Blooms", "KP", "CEP"],
        [
            ["CO1", "PO1", "C1, C2", "KP3", "EP1, EP3"],
            ["CO2", "PO2", "C2", "KP3", "EP1, EP3"],
            ["CO3", "PO3", "C4, A1", "KP3", "EP1, EP2"],
            ["CO4", "PO3", "C3, C6, A3, P3", "KP4", "EP1, EP3"],
        ],
    )
    doc.add_page_break()

    # ── PROJECT BRIEF CONTENT ─────────────────────────────────────────────────
    add_h1(doc, "1. Project Overview")
    add_body(
        doc,
        "The Student Grade & GPA Tracker is a console-based application developed using the C "
        "programming language. Its primary purpose is to manage student academic records, store "
        "course information, enter grades, calculate GPA, generate class rankings, and display "
        "student transcripts. The system uses basic C programming concepts such as structures, "
        "arrays, functions, loops, conditional statements, and file handling. It stores student "
        "information in a text file named student_data.txt, allowing previously saved records to "
        "be loaded when the program starts. The system is designed to manage a maximum of 150 "
        "students, with each student allowed to register for a maximum of 10 courses.",
    )

    add_h1(doc, "2. Technologies and Programming Concepts")
    add_table(
        doc,
        ["Component", "Purpose"],
        [
            ["C Programming", "Main programming language."],
            ["Structures", "Organize student information into records."],
            ["Arrays", "Store multiple student records and course information."],
            ["Functions", "Divide the program into manageable operations."],
            ["If-else statements", "Handle decisions and conditions."],
            ["Loops", "Repeat operations and process records."],
            ["File Handling", "Save and retrieve student information."],
            ["Standard Input/Output", "Receive user input and display results."],
        ],
        [2.2, 4.3],
    )

    add_h1(doc, "3. Student Data Structure")
    add_body(
        doc,
        "The program uses a structure named Student to organize individual student records. "
        "An array of 150 Student structures is used to manage multiple student records.",
    )
    add_table(
        doc,
        ["Variable", "Data Type", "Purpose"],
        [
            ["student_roll", "unsigned int", "Stores the student's unique roll number."],
            ["name[50]", "char array", "Stores the student's name."],
            ["grades[10]", "float array", "Stores course grades."],
            ["course_count", "unsigned char", "Tracks the number of registered courses."],
            ["courses[10][50]", "2D char array", "Stores course names."],
        ],
    )

    add_h1(doc, "4. Main Features and How They Work")
    add_h2(doc, "4.1 Student Enrollment")
    for item in [
        "Checks whether the maximum student limit has been reached.",
        "Requests the student's roll number.",
        "Checks whether the roll number already exists.",
        "Takes the student's name.",
        "Initializes the course count to zero.",
        "Adds the student to the student records and saves to student_data.txt.",
    ]:
        add_bullet(doc, item)

    add_h2(doc, "4.2 Add Grade")
    for item in [
        "Requests the student's roll number and searches existing records.",
        "Checks whether the student has reached the maximum course limit (10).",
        "Requests the course name and corresponding grade.",
        "Validates that the grade is between 0.0 and 4.0.",
        "Updates the student's course and grade information and saves to student_data.txt.",
    ]:
        add_bullet(doc, item)

    add_h2(doc, "4.3 GPA Calculation")
    add_body(doc, "GPA = Sum of All Grade Points / Number of Courses")
    add_table(
        doc,
        ["Course", "Grade"],
        [
            ["Physics-I", "3.50"],
            ["Mathematics-II", "4.00"],
            ["Programming & Problem Solving", "3.75"],
            ["English-II", "3.75"],
        ],
        [3.5, 2.0],
    )
    add_body(doc, "GPA = (3.50 + 4.00 + 3.75 + 3.75) / 4 = 3.75")

    add_h2(doc, "4.4 Class Ranking")
    add_body(
        doc,
        "The system uses dense ranking. Students with identical GPAs receive the same rank, "
        "and the next different GPA receives the next consecutive rank.",
    )
    add_table(
        doc,
        ["Student", "GPA", "Rank"],
        [
            ["Student A", "3.90", "1"],
            ["Student B", "3.75", "2"],
            ["Student C", "3.75", "2"],
            ["Student D", "3.50", "3"],
        ],
    )

    add_h2(doc, "4.5 Export Transcript")
    add_body(
        doc,
        "Displays a student's academic transcript in the console (student roll number, student "
        "name, registered courses, individual course grades, and calculated GPA). It does not "
        "create a separate transcript file.",
    )

    add_h1(doc, "5. File Management System")
    add_body(
        doc,
        "The project uses student_data.txt to maintain student records sequentially "
        "(Student Roll, Student Name, Course Count, followed by Course Name and Grade pairs). "
        "Records are loaded on startup in read mode and rewritten on updates in write mode.",
    )

    add_h1(doc, "6. Program Menu and Navigation")
    add_table(
        doc,
        ["Option", "Function"],
        [
            ["1", "Enroll Student"],
            ["2", "Add Grade"],
            ["3", "Calculate GPA"],
            ["4", "Class Ranking"],
            ["5", "Export Transcript"],
            ["6", "Exit"],
        ],
        [1.5, 4.0],
    )

    add_h1(doc, "7. Overall Working Process")
    for step in [
        "1. Start Program",
        "2. Load Student Records from student_data.txt",
        "3. Display Administrator Menu",
        "4. Select an operation (Enroll, Add Grade, Calculate GPA, Class Ranking, Display Transcript, or Exit)",
        "5. Return to the menu after an operation, or terminate when Exit is selected.",
    ]:
        add_body(doc, step, space_after=4)

    add_h1(doc, "8. Course Outcome Mapping")
    add_table(
        doc,
        ["Course Outcome", "How the Project Demonstrates It"],
        [
            ["CO1", "Uses programming concepts, arithmetic expressions, and logical problem-solving to calculate GPA and organize student rankings."],
            ["CO2", "Applies variables, data types, structures, arrays, decision structures, loops, functions, and file I/O."],
            ["CO3", "Identifies the requirements of student record management, develops the program structure, and implements solutions using C."],
            ["CO4", "Applies programming and problem-solving techniques to an academic record-management problem."],
        ],
        [1.5, 5.0],
    )

    add_h1(doc, "9. Conclusion")
    add_body(
        doc,
        "The Student Grade & GPA Tracker demonstrates the practical application of fundamental C "
        "programming concepts in developing a student academic record-management system. Through "
        "this project, student information can be organized, stored, retrieved, and processed "
        "efficiently using structures, arrays, functions, conditional statements, loops, and "
        "file handling.",
    )

    add_h1(doc, "10. Important Implementation Details")
    for item in [
        "The project is written in C, not C++ or Python.",
        "It is a console-based application, not a GUI application.",
        "It supports up to 150 students and 10 courses per student.",
        "GPA is calculated using a simple arithmetic average.",
        "Class ranking uses descending GPA order and dense ranking.",
        "Student records are stored in student_data.txt.",
        "The transcript is displayed in the console, not exported as a separate file.",
        "There is no login or authentication system.",
    ]:
        add_bullet(doc, item)

    doc.save(output_path)
    print(f"Generated: {output_path}")


if __name__ == "__main__":
    build_report(Path(__file__).parent / "Student_Grade_GPA_Tracker_Lab_Report.docx")
