import customtkinter as ctk
from tkinter import messagebox
import database as db

APP_NAME = "FastMoon"
APP_VERSION = "DEV-0.1.0"

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")


class FastMoonApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("1000x720")
        self.title(f"{APP_NAME} - Exam Builder  ({APP_VERSION})")
        self.current_exam_id = None
        self.build_ui()

    # ================= UI =================
    def build_ui(self):
        # هدر
        header = ctk.CTkFrame(self, corner_radius=0)
        header.pack(fill="x")
        ctk.CTkLabel(header, text=f"Welcome to {APP_NAME}",
                     font=("Arial", 22, "bold")).pack(side="left", padx=20, pady=10)
        ctk.CTkLabel(header, text="Build & Manage Exams",
                     font=("Arial", 12)).pack(side="left")

        # بدنه اصلی: چپ (لیست امتحان‌ها) + راست (ویرایشگر)
        body = ctk.CTkFrame(self)
        body.pack(fill="both", expand=True, padx=10, pady=10)

        # -------- سمت چپ: لیست امتحانات --------
        left = ctk.CTkFrame(body, width=300)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)

        ctk.CTkLabel(left, text="📚 Exams", font=("Arial", 16, "bold")).pack(pady=8)
        ctk.CTkButton(left, text="➕ New Exam", command=self.open_new_exam_dialog).pack(fill="x", padx=10, pady=4)

        self.exam_listbox = ctk.CTkScrollableFrame(left, label_text="")
        self.exam_listbox.pack(fill="both", expand=True, padx=10, pady=10)

        # -------- سمت راست: ویرایشگر امتحان --------
        right = ctk.CTkFrame(body)
        right.pack(side="left", fill="both", expand=True)

        self.exam_title_label = ctk.CTkLabel(
            right, text="No exam selected", font=("Arial", 18, "bold"))
        self.exam_title_label.pack(anchor="w", padx=10, pady=(10, 0))

        self.exam_desc_label = ctk.CTkLabel(right, text="", text_color="gray")
        self.exam_desc_label.pack(anchor="w", padx=10)

        ctk.CTkButton(right, text="🗑 Delete this exam",
                      fg_color="firebrick", hover_color="darkred",
                      command=self.delete_current_exam).pack(anchor="e", padx=10, pady=4)

        # فرم افزودن سوال
        form = ctk.CTkFrame(right)
        form.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(form, text="Add Question", font=("Arial", 14, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", padx=10, pady=(6, 4))

        self.q_text = ctk.CTkEntry(form, placeholder_text="Question text", width=500)
        self.q_text.grid(row=1, column=0, columnspan=4, sticky="ew", padx=10, pady=4)

        self.q_a = ctk.CTkEntry(form, placeholder_text="Option A")
        self.q_b = ctk.CTkEntry(form, placeholder_text="Option B")
        self.q_c = ctk.CTkEntry(form, placeholder_text="Option C")
        self.q_d = ctk.CTkEntry(form, placeholder_text="Option D")
        for i, e in enumerate([self.q_a, self.q_b, self.q_c, self.q_d]):
            e.grid(row=2 + i // 2, column=(i % 2) * 2, columnspan=2,
                   sticky="ew", padx=10, pady=4)

        ctk.CTkLabel(form, text="Correct:").grid(row=4, column=0, sticky="w", padx=10)
        self.correct_var = ctk.StringVar(value="A")
        ctk.CTkOptionMenu(form, values=["A", "B", "C", "D"],
                          variable=self.correct_var, width=80).grid(
            row=4, column=1, sticky="w", padx=10)

        ctk.CTkButton(form, text="➕ Add Question",
                      command=self.add_question).grid(
            row=4, column=3, sticky="e", padx=10, pady=6)

        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(2, weight=1)

        # لیست سوالات
        ctk.CTkLabel(right, text="Questions", font=("Arial", 14, "bold")).pack(
            anchor="w", padx=10)
        self.q_frame = ctk.CTkScrollableFrame(right)
        self.q_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.refresh_exam_list()

    # ================= Actions =================
    def refresh_exam_list(self):
        for w in self.exam_listbox.winfo_children():
            w.destroy()
        for eid, title, desc, dur, created in db.list_exams():
            btn = ctk.CTkButton(
                self.exam_listbox,
                text=f"#{eid}  {title}",
                anchor="w",
                command=lambda i=eid: self.select_exam(i),
            )
            btn.pack(fill="x", pady=2)

    def open_new_exam_dialog(self):
        dlg = ctk.CTkToplevel(self)
        dlg.title("New Exam")
        dlg.geometry("400x300")
        dlg.grab_set()

        ctk.CTkLabel(dlg, text="Title").pack(anchor="w", padx=10, pady=(10, 0))
        title_e = ctk.CTkEntry(dlg)
        title_e.pack(fill="x", padx=10)

        ctk.CTkLabel(dlg, text="Description").pack(anchor="w", padx=10, pady=(10, 0))
        desc_e = ctk.CTkEntry(dlg)
        desc_e.pack(fill="x", padx=10)

        ctk.CTkLabel(dlg, text="Duration (minutes)").pack(anchor="w", padx=10, pady=(10, 0))
        dur_e = ctk.CTkEntry(dlg)
        dur_e.insert(0, "60")
        dur_e.pack(fill="x", padx=10)

        def save():
            title = title_e.get().strip()
            if not title:
                messagebox.showerror("Error", "Title is required")
                return
            try:
                duration = int(dur_e.get())
            except ValueError:
                messagebox.showerror("Error", "Duration must be a number")
                return
            new_id = db.create_exam(title, desc_e.get().strip(), duration)
            dlg.destroy()
            self.refresh_exam_list()
            self.select_exam(new_id)

        ctk.CTkButton(dlg, text="Create", command=save).pack(pady=20)

    def select_exam(self, exam_id):
        self.current_exam_id = exam_id
        rows = [r for r in db.list_exams() if r[0] == exam_id]
        if not rows:
            return
        _, title, desc, dur, _ = rows[0]
        self.exam_title_label.configure(text=f"#{exam_id}  {title}")
        self.exam_desc_label.configure(text=f"{desc or '—'}   |   ⏱ {dur} min")
        self.refresh_questions()

    def delete_current_exam(self):
        if not self.current_exam_id:
            return
        if messagebox.askyesno("Confirm", "Delete this exam and all its questions?"):
            db.delete_exam(self.current_exam_id)
            self.current_exam_id = None
            self.exam_title_label.configure(text="No exam selected")
            self.exam_desc_label.configure(text="")
            for w in self.q_frame.winfo_children():
                w.destroy()
            self.refresh_exam_list()

    def add_question(self):
        if not self.current_exam_id:
            messagebox.showwarning("Warning", "Select or create an exam first")
            return
        text = self.q_text.get().strip()
        a, b, c, d = (self.q_a.get().strip(), self.q_b.get().strip(),
                      self.q_c.get().strip(), self.q_d.get().strip())
        if not all([text, a, b, c, d]):
            messagebox.showerror("Error", "All fields are required")
            return
        db.add_question(self.current_exam_id, text, a, b, c, d,
                        self.correct_var.get())
        for e in (self.q_text, self.q_a, self.q_b, self.q_c, self.q_d):
            e.delete(0, "end")
        self.refresh_questions()

    def refresh_questions(self):
        for w in self.q_frame.winfo_children():
            w.destroy()
        if not self.current_exam_id:
            return
        for qid, text, a, b, c, d, correct in db.list_questions(self.current_exam_id):
            card = ctk.CTkFrame(self.q_frame)
            card.pack(fill="x", pady=4, padx=2)

            ctk.CTkLabel(card, text=f"Q{qid}: {text}",
                         font=("Arial", 13, "bold"), wraplength=600,
                         justify="left").pack(anchor="w", padx=10, pady=(6, 2))

            for letter, opt in [("A", a), ("B", b), ("C", c), ("D", d)]:
                mark = "✅" if letter == correct else "  "
                ctk.CTkLabel(card, text=f"{mark} {letter}) {opt}",
                             anchor="w").pack(anchor="w", padx=20)

            ctk.CTkButton(card, text="🗑", width=40, fg_color="firebrick",
                          hover_color="darkred",
                          command=lambda i=qid: self._del_q(i)).pack(
                anchor="e", padx=6, pady=4)

    def _del_q(self, qid):
        db.delete_question(qid)
        self.refresh_questions()


if __name__ == "__main__":
    db.init_db()
    FastMoonApp().mainloop()