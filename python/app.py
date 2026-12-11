"""Student Grade & GPA Tracker – Modern Python Desktop GUI (CustomTkinter).

Reads and writes `student_data.txt` in the exact format used by the C program.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
from typing import Callable, Dict, Optional

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from data_manager import (
    COMMON_COURSES,
    MAX_COURSES,
    MAX_GRADE,
    MAX_STUDENTS,
    MIN_GRADE,
    DataManager,
    Student,
)
import theme as T


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class StudentGPATrackerApp(ctk.CTk):
    """Main application window with sidebar navigation and 6 feature pages."""

    def __init__(self, data_file: str | Path = "student_data.txt") -> None:
        super().__init__()
        self.title("Student Grade & GPA Tracker")
        self.geometry("1240x760")
        self.minsize(1020, 660)
        self.configure(fg_color=T.BG_MAIN)

        self.dm = DataManager(data_file)
        self.active_page: str = "dashboard"
        self.nav_buttons: Dict[str, ctk.CTkButton] = {}
        self.pages: Dict[str, ctk.CTkFrame] = {}

        self._build_layout()
        self.show_page("dashboard")
        if self.dm.last_warnings:
            self.after(200, lambda: messagebox.showwarning("Data Load Warning", "\n".join(self.dm.last_warnings), parent=self))

    # ── Layout & Sidebar ──────────────────────────────────────────────────────

    def _build_layout(self) -> None:
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(
            self, width=240, corner_radius=0, fg_color=T.BG_SIDEBAR, border_width=0
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        brand_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand_frame.pack(fill="x", padx=20, pady=(24, 20))

        ctk.CTkLabel(
            brand_frame,
            text="🎓  GPA Tracker",
            font=(T.FONT_FAMILY, 20, "bold"),
            text_color=T.TEXT_PRIMARY,
            anchor="w",
        ).pack(fill="x")
        ctk.CTkLabel(
            brand_frame,
            text="Academic Management",
            font=T.FONT_SMALL,
            text_color=T.TEXT_SECONDARY,
            anchor="w",
        ).pack(fill="x", pady=(2, 0))

        nav_items = [
            ("dashboard", "🏠   Dashboard"),
            ("students", "👥   Students"),
            ("grades", "📝   Grades"),
            ("calculator", "🧮   GPA Calculator"),
            ("ranking", "🏆   Class Ranking"),
            ("transcript", "📄   Transcript"),
        ]

        for key, label in nav_items:
            btn = ctk.CTkButton(
                self.sidebar,
                text=label,
                anchor="w",
                height=42,
                corner_radius=10,
                font=T.FONT_BODY_BOLD,
                fg_color="transparent",
                text_color=T.TEXT_SECONDARY,
                hover_color=T.BG_CARD_ALT,
                command=lambda k=key: self.show_page(k),
            )
            btn.pack(fill="x", padx=14, pady=4)
            self.nav_buttons[key] = btn

        # Footer info & file controls in sidebar
        footer = ctk.CTkFrame(self.sidebar, fg_color=T.BG_CARD, corner_radius=10)
        footer.pack(side="bottom", fill="x", padx=14, pady=18)

        self.sidebar_path_lbl = ctk.CTkLabel(
            footer,
            text=str(self.dm.file_path),
            font=(T.FONT_FAMILY, 10),
            text_color=T.TEXT_SECONDARY,
            wraplength=188,
            justify="left",
            anchor="w",
        )
        self.sidebar_path_lbl.pack(padx=12, pady=(10, 4), anchor="w", fill="x")

        self.sidebar_count_lbl = ctk.CTkLabel(
            footer,
            text=f"0 / {MAX_STUDENTS} Students",
            font=(T.FONT_FAMILY, 12, "bold"),
            text_color=T.ACCENT_BLUE,
        )
        self.sidebar_count_lbl.pack(padx=12, pady=(0, 8), anchor="w")

        ctk.CTkButton(
            footer,
            text="🔄  Refresh Data",
            height=32,
            corner_radius=8,
            fg_color=T.ACCENT_BLUE,
            hover_color=T.ACCENT_BLUE_HOVER,
            font=T.FONT_SMALL,
            command=self._refresh_from_file,
        ).pack(fill="x", padx=10, pady=(0, 6))

        ctk.CTkButton(
            footer,
            text="📂  Select TXT File",
            height=32,
            corner_radius=8,
            fg_color=T.BG_CARD_ALT,
            hover_color=T.BORDER_SUBTLE,
            font=T.FONT_SMALL,
            command=self._choose_data_file,
        ).pack(fill="x", padx=10, pady=(0, 10))

        # Main content container
        self.content = ctk.CTkFrame(self, corner_radius=0, fg_color=T.BG_MAIN)
        self.content.grid(row=0, column=1, sticky="nsew", padx=24, pady=20)
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        # Create page frames
        for key in self.nav_buttons:
            frame = ctk.CTkFrame(self.content, fg_color="transparent")
            frame.grid(row=0, column=0, sticky="nsew")
            self.pages[key] = frame

        self._build_dashboard_page()
        self._build_students_page()
        self._build_grades_page()
        self._build_calculator_page()
        self._build_ranking_page()
        self._build_transcript_page()

    def show_page(self, key: str) -> None:
        self.active_page = key
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.configure(fg_color=T.ACCENT_BLUE, text_color=T.TEXT_PRIMARY)
            else:
                btn.configure(fg_color="transparent", text_color=T.TEXT_SECONDARY)

        self.pages[key].tkraise()
        self.refresh_all()

    def _refresh_from_file(self) -> None:
        warnings = self.dm.load()
        self.dm._log(f"Refreshed from {self.dm.file_path.name}")
        self.refresh_all()
        if warnings:
            messagebox.showwarning("Refresh Warning", "\n".join(warnings), parent=self)

    def _choose_data_file(self) -> None:
        selected = filedialog.askopenfilename(
            title="Select student_data.txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            parent=self,
        )
        if not selected:
            return
        warnings = self.dm.set_file(selected)
        self.refresh_all()
        if warnings:
            messagebox.showwarning("Data Load Warning", "\n".join(warnings), parent=self)

    def refresh_all(self) -> None:
        self.sidebar_path_lbl.configure(text=str(self.dm.file_path))
        self.sidebar_count_lbl.configure(text=f"{len(self.dm.students)} / {MAX_STUDENTS} Students")
        self._refresh_dashboard()
        self._refresh_students_table()
        self._refresh_grades_page()
        self._refresh_calculator_page()
        self._refresh_ranking_page()
        self._refresh_transcript_page()

    # ── 1. Dashboard Page ─────────────────────────────────────────────────────

    def _build_dashboard_page(self) -> None:
        page = self.pages["dashboard"]
        page.grid_columnconfigure(0, weight=3)
        page.grid_columnconfigure(1, weight=2)
        page.grid_rowconfigure(2, weight=1)

        # Header
        header = ctk.CTkFrame(page, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 16))
        ctk.CTkLabel(header, text="Dashboard Overview", font=T.FONT_TITLE, text_color=T.TEXT_PRIMARY).pack(anchor="w")
        ctk.CTkLabel(
            header,
            text="Real-time academic performance and student records summary",
            font=T.FONT_SUBTITLE,
            text_color=T.TEXT_SECONDARY,
        ).pack(anchor="w")

        # KPI Cards Row
        kpi_row = ctk.CTkFrame(page, fg_color="transparent")
        kpi_row.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 16))
        for i in range(4):
            kpi_row.grid_columnconfigure(i, weight=1)

        self.kpi_labels: Dict[str, ctk.CTkLabel] = {}
        kpi_defs = [
            ("total_students", "Total Students", T.ACCENT_BLUE),
            ("total_courses", "Course Records", T.ACCENT_PURPLE),
            ("avg_gpa", "Class Average GPA", T.ACCENT_CYAN),
            ("highest_gpa", "Highest GPA", T.ACCENT_GREEN),
        ]
        for idx, (key, title, color) in enumerate(kpi_defs):
            card = ctk.CTkFrame(kpi_row, fg_color=T.BG_CARD, corner_radius=14, border_width=1, border_color=T.BORDER_SUBTLE)
            card.grid(row=0, column=idx, sticky="ew", padx=(0 if idx == 0 else 8, 0 if idx == 3 else 8))
            ctk.CTkLabel(card, text=title, font=T.FONT_KPI_LABEL, text_color=T.TEXT_SECONDARY).pack(
                anchor="w", padx=18, pady=(14, 2)
            )
            val_lbl = ctk.CTkLabel(card, text="0", font=T.FONT_KPI_VALUE, text_color=color)
            val_lbl.pack(anchor="w", padx=18, pady=(0, 14))
            self.kpi_labels[key] = val_lbl

        # Left: Performance Chart Card
        chart_card = ctk.CTkFrame(page, fg_color=T.BG_CARD, corner_radius=14, border_width=1, border_color=T.BORDER_SUBTLE)
        chart_card.grid(row=2, column=0, sticky="nsew", padx=(0, 10))
        ctk.CTkLabel(
            chart_card, text="Student GPA Performance", font=T.FONT_SECTION, text_color=T.TEXT_PRIMARY
        ).pack(anchor="w", padx=18, pady=(14, 6))

        self.fig = Figure(figsize=(5.5, 3.6), dpi=100, facecolor=T.BG_CARD)
        self.ax = self.fig.add_subplot(111)
        self.chart_canvas = FigureCanvasTkAgg(self.fig, master=chart_card)
        self.chart_canvas.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # Right: Quick Actions + Recent Activity
        right_col = ctk.CTkFrame(page, fg_color="transparent")
        right_col.grid(row=2, column=1, sticky="nsew", padx=(10, 0))
        right_col.grid_rowconfigure(1, weight=1)
        right_col.grid_columnconfigure(0, weight=1)

        actions_card = ctk.CTkFrame(right_col, fg_color=T.BG_CARD, corner_radius=14, border_width=1, border_color=T.BORDER_SUBTLE)
        actions_card.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        ctk.CTkLabel(actions_card, text="Quick Actions", font=T.FONT_SECTION, text_color=T.TEXT_PRIMARY).pack(
            anchor="w", padx=18, pady=(14, 10)
        )

        btn_grid = ctk.CTkFrame(actions_card, fg_color="transparent")
        btn_grid.pack(fill="x", padx=18, pady=(0, 16))
        btn_grid.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            btn_grid,
            text="+ Add Student",
            fg_color=T.ACCENT_BLUE,
            hover_color=T.ACCENT_BLUE_HOVER,
            corner_radius=8,
            height=36,
            command=lambda: [self.show_page("students"), self._open_student_modal()],
        ).grid(row=0, column=0, sticky="ew", padx=(0, 6), pady=4)

        ctk.CTkButton(
            btn_grid,
            text="📝 Manage Grades",
            fg_color=T.ACCENT_PURPLE,
            hover_color=T.ACCENT_PURPLE_HOVER,
            corner_radius=8,
            height=36,
            command=lambda: self.show_page("grades"),
        ).grid(row=0, column=1, sticky="ew", padx=(6, 0), pady=4)

        ctk.CTkButton(
            btn_grid,
            text="🏆 Class Ranking",
            fg_color=T.BG_CARD_ALT,
            hover_color=T.BORDER_SUBTLE,
            corner_radius=8,
            height=36,
            command=lambda: self.show_page("ranking"),
        ).grid(row=1, column=0, sticky="ew", padx=(0, 6), pady=4)

        ctk.CTkButton(
            btn_grid,
            text="📄 View Transcript",
            fg_color=T.BG_CARD_ALT,
            hover_color=T.BORDER_SUBTLE,
            corner_radius=8,
            height=36,
            command=lambda: self.show_page("transcript"),
        ).grid(row=1, column=1, sticky="ew", padx=(6, 0), pady=4)

        activity_card = ctk.CTkFrame(right_col, fg_color=T.BG_CARD, corner_radius=14, border_width=1, border_color=T.BORDER_SUBTLE)
        activity_card.grid(row=1, column=0, sticky="nsew")
        ctk.CTkLabel(activity_card, text="Recent Activity", font=T.FONT_SECTION, text_color=T.TEXT_PRIMARY).pack(
            anchor="w", padx=18, pady=(14, 8)
        )
        self.activity_list = ctk.CTkScrollableFrame(activity_card, fg_color="transparent")
        self.activity_list.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def _refresh_dashboard(self) -> None:
        stats = self.dm.get_summary_stats()
        self.kpi_labels["total_students"].configure(text=str(stats["total_students"]))
        self.kpi_labels["total_courses"].configure(text=str(stats["total_courses"]))
        self.kpi_labels["avg_gpa"].configure(text=f"{stats['avg_gpa']:.2f}")
        self.kpi_labels["highest_gpa"].configure(text=f"{stats['highest_gpa']:.2f}")

        # Update chart
        self.ax.clear()
        self.ax.set_facecolor(T.BG_CARD)
        ranked = self.dm.get_ranked_students()[:10]
        if ranked:
            names = [f"{s.name[:10]} ({s.roll})" for _, s in ranked]
            gpas = [s.gpa for _, s in ranked]
            colors = [T.ACCENT_BLUE if i % 2 == 0 else T.ACCENT_PURPLE for i in range(len(names))]
            bars = self.ax.bar(names, gpas, color=colors, width=0.55, edgecolor="none")
            self.ax.set_ylim(0, 4.35)
            self.ax.set_ylabel("GPA", color=T.TEXT_SECONDARY, fontsize=10)
            self.ax.tick_params(axis="x", colors=T.TEXT_SECONDARY, labelsize=8, rotation=22)
            self.ax.tick_params(axis="y", colors=T.TEXT_SECONDARY, labelsize=9)
            self.ax.grid(axis="y", color=T.BORDER_SUBTLE, linestyle="--", alpha=0.5)
            for bar, gpa in zip(bars, gpas):
                self.ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 0.08,
                    f"{gpa:.2f}",
                    ha="center",
                    va="bottom",
                    color=T.TEXT_PRIMARY,
                    fontsize=8,
                )
        else:
            self.ax.text(
                0.5, 0.5, "No student data yet", ha="center", va="center", color=T.TEXT_MUTED, fontsize=12
            )
            self.ax.set_xticks([])
            self.ax.set_yticks([])

        for spine in ("top", "right"):
            self.ax.spines[spine].set_visible(False)
        for spine in ("bottom", "left"):
            self.ax.spines[spine].set_color(T.BORDER_SUBTLE)

        self.fig.tight_layout()
        self.chart_canvas.draw_idle()

        # Update activity feed
        for w in self.activity_list.winfo_children():
            w.destroy()

        if self.dm.activity_log:
            for item in self.dm.activity_log[:10]:
                ctk.CTkLabel(
                    self.activity_list,
                    text=f"•  {item}",
                    font=T.FONT_SMALL,
                    text_color=T.TEXT_SECONDARY,
                    anchor="w",
                    wraplength=320,
                    justify="left",
                ).pack(fill="x", padx=6, pady=4)
        else:
            ctk.CTkLabel(
                self.activity_list,
                text="Loaded records from student_data.txt.\nAdd or edit records to see live activity.",
                font=T.FONT_SMALL,
                text_color=T.TEXT_MUTED,
                anchor="w",
                justify="left",
            ).pack(fill="x", padx=6, pady=8)

    # ── 2. Student Management Page ────────────────────────────────────────────

    def _build_students_page(self) -> None:
        page = self.pages["students"]
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(page, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        ctk.CTkLabel(header, text="Student Management", font=T.FONT_TITLE, text_color=T.TEXT_PRIMARY).pack(
            side="left"
        )
        ctk.CTkButton(
            header,
            text="+ Add Student",
            fg_color=T.ACCENT_BLUE,
            hover_color=T.ACCENT_BLUE_HOVER,
            corner_radius=8,
            height=38,
            command=lambda: self._open_student_modal(),
        ).pack(side="right")

        # Search bar
        search_bar = ctk.CTkFrame(page, fg_color=T.BG_CARD, corner_radius=12, border_width=1, border_color=T.BORDER_SUBTLE)
        search_bar.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        self.student_search_var = tk.StringVar()
        self.student_search_var.trace_add("write", lambda *_: self._refresh_students_table())
        ctk.CTkEntry(
            search_bar,
            placeholder_text="Search by student name or roll number...",
            textvariable=self.student_search_var,
            fg_color=T.BG_INPUT,
            border_color=T.BORDER_SUBTLE,
            height=38,
        ).pack(fill="x", padx=14, pady=10)

        # Table container
        table_card = ctk.CTkFrame(page, fg_color=T.BG_CARD, corner_radius=14, border_width=1, border_color=T.BORDER_SUBTLE)
        table_card.grid(row=2, column=0, sticky="nsew")
        table_card.grid_columnconfigure(0, weight=1)
        table_card.grid_rowconfigure(1, weight=1)

        hdr = ctk.CTkFrame(table_card, fg_color=T.BG_CARD_ALT, corner_radius=10)
        hdr.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 4))
        for col, (text, w) in enumerate([("Roll", 90), ("Student Name", 240), ("Courses", 90), ("GPA", 90), ("Actions", 240)]):
            ctk.CTkLabel(hdr, text=text, width=w, anchor="w", font=T.FONT_BODY_BOLD, text_color=T.TEXT_SECONDARY).grid(
                row=0, column=col, padx=10, pady=8, sticky="w"
            )

        self.students_scroll = ctk.CTkScrollableFrame(table_card, fg_color="transparent")
        self.students_scroll.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 10))

    def _refresh_students_table(self) -> None:
        for w in self.students_scroll.winfo_children():
            w.destroy()

        query = self.student_search_var.get().strip().lower()
        filtered = [
            s
            for s in self.dm.students
            if not query or query in s.name.lower() or query in str(s.roll)
        ]

        if not filtered:
            ctk.CTkLabel(
                self.students_scroll,
                text="No matching students found.",
                font=T.FONT_BODY,
                text_color=T.TEXT_MUTED,
            ).pack(pady=30)
            return

        for idx, student in enumerate(filtered):
            row_bg = T.BG_CARD_ALT if idx % 2 == 1 else "transparent"
            row = ctk.CTkFrame(self.students_scroll, fg_color=row_bg, corner_radius=8)
            row.pack(fill="x", pady=2, padx=4)

            ctk.CTkLabel(row, text=str(student.roll), width=90, anchor="w", font=T.FONT_BODY_BOLD, text_color=T.ACCENT_BLUE).grid(
                row=0, column=0, padx=10, pady=8
            )
            ctk.CTkLabel(row, text=student.name, width=240, anchor="w", font=T.FONT_BODY, text_color=T.TEXT_PRIMARY).grid(
                row=0, column=1, padx=10, pady=8
            )
            ctk.CTkLabel(row, text=f"{student.course_count}/{MAX_COURSES}", width=90, anchor="w", font=T.FONT_BODY, text_color=T.TEXT_SECONDARY).grid(
                row=0, column=2, padx=10, pady=8
            )
            ctk.CTkLabel(row, text=f"{student.gpa:.2f}", width=90, anchor="w", font=T.FONT_BODY_BOLD, text_color=T.ACCENT_GREEN).grid(
                row=0, column=3, padx=10, pady=8
            )

            act = ctk.CTkFrame(row, fg_color="transparent")
            act.grid(row=0, column=4, padx=10, pady=6, sticky="w")
            ctk.CTkButton(
                act, text="View", width=62, height=28, fg_color=T.BG_INPUT, hover_color=T.BORDER_SUBTLE,
                command=lambda s=student: self._view_student_details(s),
            ).pack(side="left", padx=3)
            ctk.CTkButton(
                act, text="Edit", width=62, height=28, fg_color=T.ACCENT_PURPLE, hover_color=T.ACCENT_PURPLE_HOVER,
                command=lambda s=student: self._open_student_modal(s),
            ).pack(side="left", padx=3)
            ctk.CTkButton(
                act, text="Delete", width=66, height=28, fg_color=T.ACCENT_RED, hover_color=T.ACCENT_RED_HOVER,
                command=lambda s=student: self._delete_student_confirm(s),
            ).pack(side="left", padx=3)

    def _open_student_modal(self, student: Optional[Student] = None) -> None:
        modal = ctk.CTkToplevel(self)
        modal.title("Edit Student" if student else "Add New Student")
        modal.geometry("400x260")
        modal.configure(fg_color=T.BG_CARD)
        modal.transient(self)
        modal.grab_set()

        ctk.CTkLabel(
            modal,
            text="Edit Student Information" if student else "Add New Student",
            font=T.FONT_SECTION,
            text_color=T.TEXT_PRIMARY,
        ).pack(anchor="w", padx=24, pady=(20, 12))

        ctk.CTkLabel(modal, text="Roll Number", font=T.FONT_SMALL, text_color=T.TEXT_SECONDARY).pack(anchor="w", padx=24)
        roll_entry = ctk.CTkEntry(modal, fg_color=T.BG_INPUT, border_color=T.BORDER_SUBTLE, height=36)
        roll_entry.pack(fill="x", padx=24, pady=(4, 12))

        ctk.CTkLabel(modal, text="Student Name", font=T.FONT_SMALL, text_color=T.TEXT_SECONDARY).pack(anchor="w", padx=24)
        name_entry = ctk.CTkEntry(modal, fg_color=T.BG_INPUT, border_color=T.BORDER_SUBTLE, height=36)
        name_entry.pack(fill="x", padx=24, pady=(4, 18))

        if student:
            roll_entry.insert(0, str(student.roll))
            name_entry.insert(0, student.name)

        def save_action() -> None:
            try:
                roll = int(roll_entry.get().strip())
                name = name_entry.get().strip()
                if student:
                    self.dm.update_student(student.roll, roll, name)
                else:
                    self.dm.add_student(roll, name)
                modal.destroy()
                self.refresh_all()
            except ValueError as exc:
                messagebox.showerror("Validation Error", str(exc), parent=modal)

        ctk.CTkButton(
            modal, text="Save Student", fg_color=T.ACCENT_BLUE, hover_color=T.ACCENT_BLUE_HOVER, height=38, command=save_action
        ).pack(fill="x", padx=24)

    def _view_student_details(self, student: Student) -> None:
        courses_text = "\n".join(f"• {c.name}: {c.grade:.2f}" for c in student.courses) or "No courses enrolled."
        messagebox.showinfo(
            f"Student Details — {student.name}",
            f"Roll Number: {student.roll}\n"
            f"Name: {student.name}\n"
            f"Courses: {student.course_count}/{MAX_COURSES}\n"
            f"GPA: {student.gpa:.2f} / 4.00\n\n"
            f"Enrolled Courses:\n{courses_text}",
            parent=self,
        )

    def _delete_student_confirm(self, student: Student) -> None:
        if messagebox.askyesno(
            "Confirm Delete",
            f"Delete student '{student.name}' (Roll {student.roll}) and all their course records?",
            parent=self,
        ):
            self.dm.delete_student(student.roll)
            self.refresh_all()

    # ── Helpers for Student Selector ──────────────────────────────────────────

    def _student_options(self) -> list[str]:
        return [f"{s.roll} - {s.name}" for s in self.dm.students]

    def _parse_selected_roll(self, value: str) -> Optional[int]:
        if not value or " - " not in value:
            return None
        try:
            return int(value.split(" - ", 1)[0])
        except ValueError:
            return None

    # ── 3. Grade Management Page ──────────────────────────────────────────────

    def _build_grades_page(self) -> None:
        page = self.pages["grades"]
        page.grid_columnconfigure(0, weight=3)
        page.grid_columnconfigure(1, weight=2)
        page.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(page, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        ctk.CTkLabel(header, text="Grade Management", font=T.FONT_TITLE, text_color=T.TEXT_PRIMARY).pack(anchor="w")

        selector_card = ctk.CTkFrame(page, fg_color=T.BG_CARD, corner_radius=12, border_width=1, border_color=T.BORDER_SUBTLE)
        selector_card.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        ctk.CTkLabel(selector_card, text="Select Student:", font=T.FONT_BODY_BOLD, text_color=T.TEXT_SECONDARY).pack(
            side="left", padx=(16, 10), pady=12
        )
        self.grade_student_menu = ctk.CTkOptionMenu(
            selector_card,
            values=["No students"],
            width=280,
            fg_color=T.BG_INPUT,
            button_color=T.ACCENT_BLUE,
            command=lambda _: self._refresh_grades_list(),
        )
        self.grade_student_menu.pack(side="left", pady=12)

        # Left: Enrolled courses
        courses_card = ctk.CTkFrame(page, fg_color=T.BG_CARD, corner_radius=14, border_width=1, border_color=T.BORDER_SUBTLE)
        courses_card.grid(row=2, column=0, sticky="nsew", padx=(0, 10))
        ctk.CTkLabel(courses_card, text="Enrolled Courses", font=T.FONT_SECTION, text_color=T.TEXT_PRIMARY).pack(
            anchor="w", padx=18, pady=(14, 8)
        )
        self.grades_scroll = ctk.CTkScrollableFrame(courses_card, fg_color="transparent")
        self.grades_scroll.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # Right: Add / Edit Course Form
        form_card = ctk.CTkFrame(page, fg_color=T.BG_CARD, corner_radius=14, border_width=1, border_color=T.BORDER_SUBTLE)
        form_card.grid(row=2, column=1, sticky="nsew", padx=(10, 0))
        ctk.CTkLabel(form_card, text="Add Course & Grade", font=T.FONT_SECTION, text_color=T.TEXT_PRIMARY).pack(
            anchor="w", padx=18, pady=(14, 10)
        )

        ctk.CTkLabel(form_card, text="Quick Select Common Course", font=T.FONT_SMALL, text_color=T.TEXT_SECONDARY).pack(
            anchor="w", padx=18
        )
        self.common_course_menu = ctk.CTkOptionMenu(
            form_card,
            values=["Custom Course..."] + COMMON_COURSES,
            fg_color=T.BG_INPUT,
            button_color=T.ACCENT_PURPLE,
            command=self._on_common_course_pick,
        )
        self.common_course_menu.pack(fill="x", padx=18, pady=(4, 12))

        ctk.CTkLabel(form_card, text="Course Name", font=T.FONT_SMALL, text_color=T.TEXT_SECONDARY).pack(anchor="w", padx=18)
        self.course_name_entry = ctk.CTkEntry(form_card, fg_color=T.BG_INPUT, border_color=T.BORDER_SUBTLE, height=36)
        self.course_name_entry.pack(fill="x", padx=18, pady=(4, 12))

        ctk.CTkLabel(
            form_card, text=f"Grade Point ({MIN_GRADE:.2f} – {MAX_GRADE:.2f})", font=T.FONT_SMALL, text_color=T.TEXT_SECONDARY
        ).pack(anchor="w", padx=18)
        self.course_grade_entry = ctk.CTkEntry(form_card, fg_color=T.BG_INPUT, border_color=T.BORDER_SUBTLE, height=36)
        self.course_grade_entry.pack(fill="x", padx=18, pady=(4, 18))

        ctk.CTkButton(
            form_card,
            text="+ Add Course",
            fg_color=T.ACCENT_BLUE,
            hover_color=T.ACCENT_BLUE_HOVER,
            height=38,
            command=self._add_course_action,
        ).pack(fill="x", padx=18)

    def _on_common_course_pick(self, choice: str) -> None:
        if choice != "Custom Course...":
            self.course_name_entry.delete(0, tk.END)
            self.course_name_entry.insert(0, choice)

    def _refresh_grades_page(self) -> None:
        opts = self._student_options()
        if opts:
            current = self.grade_student_menu.get()
            self.grade_student_menu.configure(values=opts)
            if current not in opts:
                self.grade_student_menu.set(opts[0])
        else:
            self.grade_student_menu.configure(values=["No students"])
            self.grade_student_menu.set("No students")
        self._refresh_grades_list()

    def _refresh_grades_list(self) -> None:
        for w in self.grades_scroll.winfo_children():
            w.destroy()

        roll = self._parse_selected_roll(self.grade_student_menu.get())
        student = self.dm.get_student(roll) if roll is not None else None
        if not student:
            ctk.CTkLabel(self.grades_scroll, text="Select a student to manage grades.", text_color=T.TEXT_MUTED).pack(
                pady=30
            )
            return

        if not student.courses:
            ctk.CTkLabel(self.grades_scroll, text="No courses enrolled yet.", text_color=T.TEXT_MUTED).pack(pady=30)
            return

        for idx, course in enumerate(student.courses):
            row = ctk.CTkFrame(self.grades_scroll, fg_color=T.BG_CARD_ALT, corner_radius=8)
            row.pack(fill="x", pady=4, padx=4)
            ctk.CTkLabel(row, text=course.name, font=T.FONT_BODY, text_color=T.TEXT_PRIMARY, anchor="w").pack(
                side="left", padx=12, pady=10
            )
            ctk.CTkButton(
                row,
                text="Delete",
                width=64,
                height=28,
                fg_color=T.ACCENT_RED,
                hover_color=T.ACCENT_RED_HOVER,
                command=lambda i=idx: [self.dm.delete_course(student.roll, i), self.refresh_all()],
            ).pack(side="right", padx=(4, 10), pady=8)
            ctk.CTkButton(
                row,
                text="Edit",
                width=58,
                height=28,
                fg_color=T.ACCENT_PURPLE,
                hover_color=T.ACCENT_PURPLE_HOVER,
                command=lambda i=idx, c=course: self._edit_course_modal(student.roll, i, c.name, c.grade),
            ).pack(side="right", padx=4, pady=8)
            ctk.CTkLabel(row, text=f"{course.grade:.2f}", font=T.FONT_BODY_BOLD, text_color=T.ACCENT_GREEN).pack(
                side="right", padx=12
            )

    def _add_course_action(self) -> None:
        roll = self._parse_selected_roll(self.grade_student_menu.get())
        if roll is None:
            messagebox.showerror("Error", "Please select a student first.", parent=self)
            return
        try:
            name = self.course_name_entry.get().strip()
            grade = float(self.course_grade_entry.get().strip())
            self.dm.add_course(roll, name, grade)
            self.course_name_entry.delete(0, tk.END)
            self.course_grade_entry.delete(0, tk.END)
            self.refresh_all()
        except ValueError as exc:
            messagebox.showerror("Validation Error", str(exc), parent=self)

    def _edit_course_modal(self, roll: int, index: int, old_name: str, old_grade: float) -> None:
        modal = ctk.CTkToplevel(self)
        modal.title("Edit Course Grade")
        modal.geometry("380x240")
        modal.configure(fg_color=T.BG_CARD)
        modal.transient(self)
        modal.grab_set()

        ctk.CTkLabel(modal, text="Course Name", font=T.FONT_SMALL, text_color=T.TEXT_SECONDARY).pack(
            anchor="w", padx=24, pady=(20, 4)
        )
        name_e = ctk.CTkEntry(modal, fg_color=T.BG_INPUT, border_color=T.BORDER_SUBTLE, height=36)
        name_e.pack(fill="x", padx=24, pady=(0, 12))
        name_e.insert(0, old_name)

        ctk.CTkLabel(modal, text="Grade (0.00 – 4.00)", font=T.FONT_SMALL, text_color=T.TEXT_SECONDARY).pack(
            anchor="w", padx=24, pady=(0, 4)
        )
        grade_e = ctk.CTkEntry(modal, fg_color=T.BG_INPUT, border_color=T.BORDER_SUBTLE, height=36)
        grade_e.pack(fill="x", padx=24, pady=(0, 18))
        grade_e.insert(0, f"{old_grade:.2f}")

        def save() -> None:
            try:
                self.dm.update_course(roll, index, name_e.get().strip(), float(grade_e.get().strip()))
                modal.destroy()
                self.refresh_all()
            except ValueError as exc:
                messagebox.showerror("Validation Error", str(exc), parent=modal)

        ctk.CTkButton(modal, text="Update Grade", fg_color=T.ACCENT_BLUE, height=38, command=save).pack(
            fill="x", padx=24
        )

    # ── 4. GPA Calculator Page ────────────────────────────────────────────────

    def _build_calculator_page(self) -> None:
        page = self.pages["calculator"]
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(page, text="GPA Calculator", font=T.FONT_TITLE, text_color=T.TEXT_PRIMARY).grid(
            row=0, column=0, sticky="w", pady=(0, 14)
        )

        sel = ctk.CTkFrame(page, fg_color=T.BG_CARD, corner_radius=12, border_width=1, border_color=T.BORDER_SUBTLE)
        sel.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        ctk.CTkLabel(sel, text="Select Student:", font=T.FONT_BODY_BOLD, text_color=T.TEXT_SECONDARY).pack(
            side="left", padx=(16, 10), pady=12
        )
        self.calc_student_menu = ctk.CTkOptionMenu(
            sel, values=["No students"], width=280, fg_color=T.BG_INPUT, button_color=T.ACCENT_BLUE,
            command=lambda _: self._refresh_calculator_details(),
        )
        self.calc_student_menu.pack(side="left", pady=12)

        self.calc_card = ctk.CTkFrame(page, fg_color=T.BG_CARD, corner_radius=14, border_width=1, border_color=T.BORDER_SUBTLE)
        self.calc_card.grid(row=2, column=0, sticky="nsew")

    def _refresh_calculator_page(self) -> None:
        opts = self._student_options()
        if opts:
            current = self.calc_student_menu.get()
            self.calc_student_menu.configure(values=opts)
            if current not in opts:
                self.calc_student_menu.set(opts[0])
        else:
            self.calc_student_menu.configure(values=["No students"])
            self.calc_student_menu.set("No students")
        self._refresh_calculator_details()

    def _refresh_calculator_details(self) -> None:
        for w in self.calc_card.winfo_children():
            w.destroy()

        roll = self._parse_selected_roll(self.calc_student_menu.get())
        student = self.dm.get_student(roll) if roll is not None else None
        if not student:
            ctk.CTkLabel(self.calc_card, text="No student selected.", text_color=T.TEXT_MUTED).pack(pady=40)
            return

        info = ctk.CTkFrame(self.calc_card, fg_color="transparent")
        info.pack(fill="x", padx=24, pady=(20, 10))
        ctk.CTkLabel(info, text=f"{student.name}  (Roll: {student.roll})", font=T.FONT_SECTION, text_color=T.TEXT_PRIMARY).pack(
            side="left"
        )
        ctk.CTkLabel(
            info,
            text=f"Final GPA: {student.gpa:.2f} / 4.00",
            font=(T.FONT_FAMILY, 18, "bold"),
            text_color=T.ACCENT_GREEN,
        ).pack(side="right")

        scroll = ctk.CTkScrollableFrame(self.calc_card, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=20, pady=8)

        for c in student.courses:
            r = ctk.CTkFrame(scroll, fg_color=T.BG_CARD_ALT, corner_radius=8)
            r.pack(fill="x", pady=3)
            ctk.CTkLabel(r, text=c.name, font=T.FONT_BODY, text_color=T.TEXT_PRIMARY).pack(side="left", padx=14, pady=8)
            ctk.CTkLabel(r, text=f"{c.grade:.2f}", font=T.FONT_BODY_BOLD, text_color=T.ACCENT_CYAN).pack(
                side="right", padx=14, pady=8
            )

        summary = ctk.CTkFrame(self.calc_card, fg_color=T.BG_CARD_ALT, corner_radius=10)
        summary.pack(fill="x", padx=24, pady=(8, 20))
        ctk.CTkLabel(
            summary,
            text=f"Total Courses: {student.course_count}    |    Total Grade Points: {student.total_grade_points:.2f}    |    Average GPA: {student.gpa:.2f}",
            font=T.FONT_BODY_BOLD,
            text_color=T.TEXT_PRIMARY,
        ).pack(pady=12)

    # ── 5. Class Ranking Page ─────────────────────────────────────────────────

    def _build_ranking_page(self) -> None:
        page = self.pages["ranking"]
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(page, text="Class Ranking (Dense Ranking)", font=T.FONT_TITLE, text_color=T.TEXT_PRIMARY).grid(
            row=0, column=0, sticky="w", pady=(0, 14)
        )

        card = ctk.CTkFrame(page, fg_color=T.BG_CARD, corner_radius=14, border_width=1, border_color=T.BORDER_SUBTLE)
        card.grid(row=1, column=0, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)

        hdr = ctk.CTkFrame(card, fg_color=T.BG_CARD_ALT, corner_radius=10)
        hdr.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 4))
        for col, (text, w) in enumerate([("Rank", 100), ("Roll", 110), ("Student Name", 280), ("Courses", 100), ("GPA", 110)]):
            ctk.CTkLabel(hdr, text=text, width=w, anchor="w", font=T.FONT_BODY_BOLD, text_color=T.TEXT_SECONDARY).grid(
                row=0, column=col, padx=12, pady=8
            )

        self.ranking_scroll = ctk.CTkScrollableFrame(card, fg_color="transparent")
        self.ranking_scroll.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 10))

    def _refresh_ranking_page(self) -> None:
        for w in self.ranking_scroll.winfo_children():
            w.destroy()

        ranked = self.dm.get_ranked_students()
        if not ranked:
            ctk.CTkLabel(self.ranking_scroll, text="No students to rank.", text_color=T.TEXT_MUTED).pack(pady=30)
            return

        for idx, (rank, student) in enumerate(ranked):
            bg = T.BG_CARD_ALT if idx % 2 == 1 else "transparent"
            row = ctk.CTkFrame(self.ranking_scroll, fg_color=bg, corner_radius=8)
            row.pack(fill="x", pady=2, padx=4)

            rank_color = T.ACCENT_AMBER if rank == 1 else (T.ACCENT_CYAN if rank == 2 else (T.ACCENT_PURPLE if rank == 3 else T.TEXT_SECONDARY))
            ctk.CTkLabel(row, text=f"Rank {rank}", width=100, anchor="w", font=T.FONT_BODY_BOLD, text_color=rank_color).grid(
                row=0, column=0, padx=12, pady=8
            )
            ctk.CTkLabel(row, text=str(student.roll), width=110, anchor="w", font=T.FONT_BODY, text_color=T.TEXT_SECONDARY).grid(
                row=0, column=1, padx=12, pady=8
            )
            ctk.CTkLabel(row, text=student.name, width=280, anchor="w", font=T.FONT_BODY_BOLD, text_color=T.TEXT_PRIMARY).grid(
                row=0, column=2, padx=12, pady=8
            )
            ctk.CTkLabel(row, text=str(student.course_count), width=100, anchor="w", font=T.FONT_BODY, text_color=T.TEXT_SECONDARY).grid(
                row=0, column=3, padx=12, pady=8
            )
            ctk.CTkLabel(row, text=f"{student.gpa:.2f}", width=110, anchor="w", font=T.FONT_BODY_BOLD, text_color=T.ACCENT_GREEN).grid(
                row=0, column=4, padx=12, pady=8
            )

    # ── 6. Student Transcript Page ────────────────────────────────────────────

    def _build_transcript_page(self) -> None:
        page = self.pages["transcript"]
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(page, text="Official Student Transcript", font=T.FONT_TITLE, text_color=T.TEXT_PRIMARY).grid(
            row=0, column=0, sticky="w", pady=(0, 14)
        )

        sel = ctk.CTkFrame(page, fg_color=T.BG_CARD, corner_radius=12, border_width=1, border_color=T.BORDER_SUBTLE)
        sel.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        ctk.CTkLabel(sel, text="Select Student:", font=T.FONT_BODY_BOLD, text_color=T.TEXT_SECONDARY).pack(
            side="left", padx=(16, 10), pady=12
        )
        self.trans_student_menu = ctk.CTkOptionMenu(
            sel, values=["No students"], width=280, fg_color=T.BG_INPUT, button_color=T.ACCENT_BLUE,
            command=lambda _: self._refresh_transcript_card(),
        )
        self.trans_student_menu.pack(side="left", pady=12)

        self.trans_card = ctk.CTkFrame(page, fg_color=T.BG_CARD, corner_radius=14, border_width=1, border_color=T.BORDER_SUBTLE)
        self.trans_card.grid(row=2, column=0, sticky="nsew")

    def _refresh_transcript_page(self) -> None:
        opts = self._student_options()
        if opts:
            current = self.trans_student_menu.get()
            self.trans_student_menu.configure(values=opts)
            if current not in opts:
                self.trans_student_menu.set(opts[0])
        else:
            self.trans_student_menu.configure(values=["No students"])
            self.trans_student_menu.set("No students")
        self._refresh_transcript_card()

    def _refresh_transcript_card(self) -> None:
        for w in self.trans_card.winfo_children():
            w.destroy()

        roll = self._parse_selected_roll(self.trans_student_menu.get())
        student = self.dm.get_student(roll) if roll is not None else None
        if not student:
            ctk.CTkLabel(self.trans_card, text="Select a student to view transcript.", text_color=T.TEXT_MUTED).pack(
                pady=40
            )
            return

        banner = ctk.CTkFrame(self.trans_card, fg_color=T.BG_CARD_ALT, corner_radius=10)
        banner.pack(fill="x", padx=24, pady=(20, 14))
        ctk.CTkLabel(
            banner, text="ACADEMIC TRANSCRIPT", font=(T.FONT_FAMILY, 16, "bold"), text_color=T.ACCENT_BLUE
        ).pack(pady=(12, 4))
        ctk.CTkLabel(
            banner,
            text=f"Student Name: {student.name}    |    Roll Number: {student.roll}",
            font=T.FONT_BODY_BOLD,
            text_color=T.TEXT_PRIMARY,
        ).pack(pady=(0, 12))

        scroll = ctk.CTkScrollableFrame(self.trans_card, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=24, pady=4)

        if student.courses:
            for c in student.courses:
                r = ctk.CTkFrame(scroll, fg_color=T.BG_INPUT, corner_radius=8)
                r.pack(fill="x", pady=3)
                ctk.CTkLabel(r, text=c.name, font=T.FONT_BODY, text_color=T.TEXT_PRIMARY).pack(
                    side="left", padx=14, pady=8
                )
                ctk.CTkLabel(r, text=f"{c.grade:.2f}", font=T.FONT_BODY_BOLD, text_color=T.ACCENT_GREEN).pack(
                    side="right", padx=14, pady=8
                )
        else:
            ctk.CTkLabel(scroll, text="No courses recorded.", text_color=T.TEXT_MUTED).pack(pady=20)

        footer = ctk.CTkFrame(self.trans_card, fg_color=T.BG_CARD_ALT, corner_radius=10)
        footer.pack(fill="x", padx=24, pady=(10, 20))
        ctk.CTkLabel(
            footer,
            text=f"Final GPA: {student.gpa:.2f} / 4.00",
            font=(T.FONT_FAMILY, 16, "bold"),
            text_color=T.ACCENT_GREEN,
        ).pack(side="left", padx=18, pady=12)
        ctk.CTkLabel(
            footer,
            text=f"Courses Completed: {student.course_count}",
            font=T.FONT_BODY,
            text_color=T.TEXT_SECONDARY,
        ).pack(side="right", padx=18, pady=12)


if __name__ == "__main__":
    external_path = Path(r"C:\Users\FC-PC\Desktop\VS Code\C\student_data.txt")
    data_path = external_path if external_path.exists() else (Path(__file__).parent / "student_data.txt")
    app = StudentGPATrackerApp(data_file=data_path)
    app.mainloop()
