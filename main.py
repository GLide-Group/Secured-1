import customtkinter as ctk
from tkinter import messagebox, simpledialog
import database as db
import share

APP_NAME = "FastMoon"
APP_VERSION = "DEV-0.2.0"
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")


class FastMoonApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("1050x740")
        self.title(f"{APP_NAME} - Exam Builder  ({APP_VERSION})")
        self.current_exam_id = None

        # هدر
        header = ctk.CTkFrame(self, corner_radius=0)
        header.pack(fill="x")
        ctk.CTkLabel(header, text=f"Welcome to {APP_NAME}",
                     font=("Arial", 22, "bold")).pack(side="left", padx=20, pady=10)

        # دکمه Import در هدر
        ctk.CTkButton(header, text="📥 Import Exam", width=140,
                      command=self.open_import_dialog).pack(side="right", padx=10, pady=10)

        body = ctk.CTkFrame(self)
        body.pack(fill="both", expand=True, padx=10, pady=10)

        # ===== چپ: لیست =====
        left = ctk.CTkFrame(body, width=300)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)

        ctk.CTkLabel(left, text="📚 Exams", font=("Arial", 16, "bold")).pack(pady=8)
        ctk.CTkButton(left, text="➕ New Exam",
                      command=self.open_new_exam_dialog).pack(fill="x", padx=10, pady=4)

        self.exam_listbox = ctk.CTkScrollableFrame(left)
        self.exam_listbox.pack(fill="both", expand=True, padx=10, pady=10)

        # ===== راست: ویرایشگر =====
        right = ctk.CTkFrame(body)
        right.pack(side="left", fill="both", expand=True)

        self.exam_title_label = ctk.CTkLabel(
            right, text="No exam selected", font=("Arial", 18, "bold"))
        self.exam_title_label.pack(anchor="w", padx=10, pady=(10, 0))
        self.exam_desc_label = ctk.CTkLabel(right, text="", text_color="gray")
        self.exam_desc_label.pack(anchor="w", padx=10)

        # دکمه‌های اکشن
        rowbtns = ctk.CTkFrame(right)
        rowbtns.pack(fill="x", padx=10, pady=6)
        ctk.CTkButton(rowbtns, text="🔗 Share Exam",
                      command=self.export_exam).pack(side="left", padx=2)
        ctk.CTkButton(rowbtns, text="✏️ Take Exam",
                      fg_color="#1f6aa5", hover_color="#155a8a",
                      command=self.take_exam).pack(side="left", padx=2)
        ctk.CTkButton(rowbtns, text="🗑 Delete Exam",
                      fg_color="firebrick", hover_color="darkred",
                      command=self.delete_current_exam).pack(side="right", padx=2)

        # فرم سوال
        form = ctk.CTkFrame(right)
        form.pack(fill="x", padx=10, pady=10)
        ctk.CTkLabel(form, text="Add Question",
                     font=("Arial", 14, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", padx=10, pady=(6, 4))

        self.q_text = ctk.CTkEntry(form, placeholder_text="Question text")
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

        ctk.CTkLabel(right, text="Questions",
                     font=("Arial", 14, "bold")).pack(anchor="w", padx=10)
        self.q_frame = ctk.CTkScrollableFrame(right)
        self.q_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.refresh_exam_list()

    # ================== Exams ==================
    def refresh_exam_list(self):
        for w in self.exam_listbox.winfo_children():
            w.destroy()
        for eid, title, desc, dur, owner, imported, _ in db.list_exams():
            tag = "📥 " if imported else "📝 "
            who = f"  [{owner}]" if owner else ""
            ctk.CTkButton(self.exam_listbox, text=f"{tag}#{eid}  {title}{who}",
                          anchor="w",
                          command=lambda i=eid: self.select_exam(i)).pack(
                fill="x", pady=2)

    def open_new_exam_dialog(self):
        dlg = ctk.CTkToplevel(self)
        dlg.title("New Exam"); dlg.geometry("420x320"); dlg.grab_set()

        ctk.CTkLabel(dlg, text="Title").pack(anchor="w", padx=10, pady=(10, 0))
        title_e = ctk.CTkEntry(dlg); title_e.pack(fill="x", padx=10)

        ctk.CTkLabel(dlg, text="Description").pack(anchor="w", padx=10, pady=(10, 0))
        desc_e = ctk.CTkEntry(dlg); desc_e.pack(fill="x", padx=10)

        ctk.CTkLabel(dlg, text="Duration (minutes)").pack(anchor="w", padx=10, pady=(10, 0))
        dur_e = ctk.CTkEntry(dlg); dur_e.insert(0, "60"); dur_e.pack(fill="x", padx=10)

        def save():
            title = title_e.get().strip()
            if not title:
                messagebox.showerror("Error", "Title required"); return
            try:
                dur = int(dur_e.get())
            except ValueError:
                messagebox.showerror("Error", "Duration must be a number"); return
            nid = db.create_exam(title, desc_e.get().strip(), dur)
            dlg.destroy(); self.refresh_exam_list(); self.select_exam(nid)

        ctk.CTkButton(dlg, text="Create", command=save).pack(pady=20)

    def select_exam(self, exam_id):
        self.current_exam_id = exam_id
        row = db.get_exam(exam_id)
        if not row:
            return
        _, title, desc, dur, owner, imported = row
        who = f"  · by @{owner}" if owner else ""
        self.exam_title_label.configure(text=f"#{exam_id}  {title}")
        self.exam_desc_label.configure(
            text=f"{desc or '—'}   |   ⏱ {dur} min{who}")
        self.refresh_questions()

    def delete_current_exam(self):
        if not self.current_exam_id: return
        if messagebox.askyesno("Confirm", "Delete this exam?"):
            db.delete_exam(self.current_exam_id)
            self.current_exam_id = None
            self.exam_title_label.configure(text="No exam selected")
            self.exam_desc_label.configure(text="")
            for w in self.q_frame.winfo_children(): w.destroy()
            self.refresh_exam_list()

    # ================== Questions ==================
    def add_question(self):
        if not self.current_exam_id:
            messagebox.showwarning("Warning", "Select or create exam first"); return
        vals = [w.get().strip() for w in
                (self.q_text, self.q_a, self.q_b, self.q_c, self.q_d)]
        if not all(vals):
            messagebox.showerror("Error", "All fields are required"); return
        db.add_question(self.current_exam_id, *vals, self.correct_var.get())
        for w in (self.q_text, self.q_a, self.q_b, self.q_c, self.q_d):
            w.delete(0, "end")
        self.refresh_questions()

    def refresh_questions(self):
        for w in self.q_frame.winfo_children(): w.destroy()
        if not self.current_exam_id: return
        for qid, text, a, b, c, d, correct in db.list_questions(self.current_exam_id):
            card = ctk.CTkFrame(self.q_frame)
            card.pack(fill="x", pady=4, padx=2)
            ctk.CTkLabel(card, text=f"Q{qid}: {text}",
                         font=("Arial", 13, "bold"), wraplength=620,
                         justify="left").pack(anchor="w", padx=10, pady=(6, 2))
            for letter, opt in [("A", a), ("B", b), ("C", c), ("D", d)]:
                mark = "✅" if letter == correct else "  "
                ctk.CTkLabel(card, text=f"{mark} {letter}) {opt}",
                             anchor="w").pack(anchor="w", padx=20)
            ctk.CTkButton(card, text="🗑", width=40,
                          fg_color="firebrick", hover_color="darkred",
                          command=lambda i=qid: (db.delete_question(i),
                                                 self.refresh_questions())).pack(
                anchor="e", padx=6, pady=4)

    # ================== Share / Export ==================
    def export_exam(self):
        if not self.current_exam_id:
            messagebox.showwarning("Warning", "Select an exam first"); return
        row = db.get_exam(self.current_exam_id)
        _, title, desc, dur, owner, imported = row
        qs = db.list_questions(self.current_exam_id)
        if not qs:
            messagebox.showwarning("Warning", "Exam has no questions"); return
        payload_qs = [{"text": t, "a": a, "b": b, "c": c, "d": d, "correct": k}
                      for _, t, a, b, c, d, k in qs]
        code = share.encode_exam(title, desc or "", dur, payload_qs)

        dlg = ctk.CTkToplevel(self)
        dlg.title("Share Exam"); dlg.geometry("700x400"); dlg.grab_set()
        ctk.CTkLabel(dlg, text="Share code (send this to others):",
                     font=("Arial", 13, "bold")).pack(anchor="w", padx=10, pady=8)
        txt = ctk.CTkTextbox(dlg)
        txt.pack(fill="both", expand=True, padx=10)
        txt.insert("1.0", code)
        txt.configure(state="disabled")

        def copy():
            self.clipboard_clear(); self.clipboard_append(code)
            messagebox.showinfo("Copied", "Code copied to clipboard")

        ctk.CTkButton(dlg, text="📋 Copy", command=copy).pack(pady=8)

    # ================== Import ==================
    def open_import_dialog(self):
        dlg = ctk.CTkToplevel(self)
        dlg.title("Import Exam"); dlg.geometry("720x480"); dlg.grab_set()

        ctk.CTkLabel(dlg, text="Your Username").pack(anchor="w", padx=10, pady=(10, 0))
        user_e = ctk.CTkEntry(dlg, placeholder_text="e.g. ali_1990")
        user_e.pack(fill="x", padx=10)

        ctk.CTkLabel(dlg, text="Exam Share Code").pack(anchor="w", padx=10, pady=(10, 0))
        code_t = ctk.CTkTextbox(dlg, height=250)
        code_t.pack(fill="both", expand=True, padx=10, pady=6)

        def do_import():
            user = user_e.get().strip()
            code = code_t.get("1.0", "end").strip()
            if not user:
                messagebox.showerror("Error", "Username is required"); return
            if not code:
                messagebox.showerror("Error", "Exam code is required"); return
            try:
                payload = share.decode_exam(code)
            except ValueError as e:
                messagebox.showerror("Invalid Code", str(e)); return
            eid = db.import_exam(payload, user)
            messagebox.showinfo(
                "Imported",
                f"Exam '{payload['title']}' imported as #{eid}\n"
                f"Owner: @{user}\nQuestions: {len(payload['qs'])}")
            dlg.destroy()
            self.refresh_exam_list()
            self.select_exam(eid)

        ctk.CTkButton(dlg, text="📥 Import", command=do_import).pack(pady=10)

    # ================== Take Exam ==================
    def take_exam(self):
        if not self.current_exam_id:
            messagebox.showwarning("Warning", "Select an exam first"); return
        qs = db.list_questions(self.current_exam_id)
        if not qs:
            messagebox.showwarning("Warning", "This exam has no questions"); return

        user = simpledialog.askstring("Take Exam", "Your username:",
                                      parent=self)
        if not user or not user.strip():
            return
        ExamRunner(self, self.current_exam_id, qs, user.strip())


class ExamRunner(ctk.CTkToplevel):
    """پنجره‌ی آزمون‌دهی با نمره نهایی"""

    def __init__(self, master, exam_id, questions, username):
        super().__init__(master)
        self.geometry("800x600")
        self.title(f"Taking Exam #{exam_id} as @{username}")
        self.grab_set()
        self.exam_id = exam_id
        self.username = username
        self.questions = questions
        self.answers = {}
        self.index = 0

        _, title, *_ = db.get_exam(exam_id)
        ctk.CTkLabel(self, text=f"📝 {title}",
                     font=("Arial", 20, "bold")).pack(pady=(15, 4))
        self.progress = ctk.CTkLabel(self, text="", text_color="gray")
        self.progress.pack()

        self.card = ctk.CTkFrame(self)
        self.card.pack(fill="both", expand=True, padx=20, pady=15)

        self.q_label = ctk.CTkLabel(self.card, text="",
                                    font=("Arial", 15, "bold"),
                                    wraplength=700, justify="left")
        self.q_label.pack(anchor="w", padx=10, pady=(10, 12))

        self.var = ctk.StringVar(value="")
        self.radio_btns = []
        for _ in range(4):
            rb = ctk.CTkRadioButton(self.card, text="", variable=self.var, value="")
            rb.pack(anchor="w", padx=20, pady=4)
            self.radio_btns.append(rb)

        nav = ctk.CTkFrame(self)
        nav.pack(fill="x", padx=20, pady=10)
        self.btn_prev = ctk.CTkButton(nav, text="◀ Prev", command=self.prev_q)
        self.btn_prev.pack(side="left")
        self.btn_next = ctk.CTkButton(nav, text="Next ▶", command=self.next_q)
        self.btn_next.pack(side="left", padx=6)
        ctk.CTkButton(nav, text="✅ Finish", fg_color="#2e7d32",
                      hover_color="#1b5e20",
                      command=self.finish).pack(side="right")

        self.render()

    def render(self):
        qid, text, a, b, c, d, correct = self.questions[self.index]
        self.q_label.configure(text=f"Q{self.index + 1}. {text}")
        opts = [("A", a), ("B", b), ("C", c), ("D", d)]
        for rb, (letter, opt) in zip(self.radio_btns, opts):
            rb.configure(text=f"{letter}) {opt}", value=letter)
        # بازیابی پاسخ قبلی
        self.var.set(self.answers.get(qid, ""))
        self.progress.configure(
            text=f"Question {self.index + 1} / {len(self.questions)}")
        self.btn_prev.configure(state="normal" if self.index > 0 else "disabled")
        self.btn_next.configure(
            state="normal" if self.index < len(self.questions) - 1 else "disabled")

    def _save_current(self):
        qid = self.questions[self.index][0]
        if self.var.get():
            self.answers[qid] = self.var.get()

    def prev_q(self):
        self._save_current(); self.index -= 1; self.render()

    def next_q(self):
        self._save_current(); self.index += 1; self.render()

    def finish(self):
        self._save_current()
        score = sum(1 for qid, *_rest, correct in
                    [(q[0], q[-1]) for q in self.questions]
                    if self.answers.get(qid) == correct)
        total = len(self.questions)
        db.save_attempt(self.exam_id, self.username, score, total)
        pct = round(score / total * 100, 1)
        messagebox.showinfo(
            "Result",
            f"👤 {self.username}\nScore: {score} / {total}  ({pct}%)\n\n"
            "Saved to attempts history.")
        self.destroy()


if __name__ == "__main__":
    db.init_db()
    FastMoonApp().mainloop()