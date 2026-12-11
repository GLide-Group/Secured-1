import os
import sys
import random
import customtkinter as ctk
from tkinter import messagebox, simpledialog, filedialog

# Pillow برای لود آیکون
try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

import database as db
import share

APP_NAME = "FastMoon"
APP_VERSION = "DEV-0.3.0"


# ============================================================
# مسیر منابع (هم برای اجرای معمولی هم exe)
# ============================================================
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS  # داخل exe PyInstaller
    except AttributeError:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


# ============================================================
# تنظیمات اولیه CustomTkinter
# ============================================================
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")


# ============================================================
# کلاس اصلی برنامه
# ============================================================
class FastMoonApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("1150x780")
        self.title(f"{APP_NAME} - Exam Builder  ({APP_VERSION})")
        self.current_exam_id = None
        self.dark_mode = False
        self._icon_ref = None

        # --- اعمال آیکون پنجره ---
        self._set_icon()

        # ===== هدر =====
        header = ctk.CTkFrame(self, corner_radius=0)
        header.pack(fill="x")

        # لوگوی کوچک در هدر (اختیاری)
        if HAS_PIL:
            logo_path = resource_path("fastmoon.png")
            if os.path.exists(logo_path):
                try:
                    pil_img = Image.open(logo_path).resize((28, 28))
                    self._logo_img = ctk.CTkImage(
                        light_image=pil_img, dark_image=pil_img, size=(28, 28))
                    ctk.CTkLabel(header, image=self._logo_img, text="").pack(
                        side="left", padx=(16, 4), pady=10)
                except Exception as e:
                    print("Logo load failed:", e)

        ctk.CTkLabel(header, text=f"{APP_NAME}",
                     font=("Arial", 22, "bold")).pack(side="left", padx=(0, 20), pady=10)

        ctk.CTkButton(header, text="📥 Import", width=100,
                      command=self.open_import_dialog).pack(side="right", padx=6, pady=10)
        ctk.CTkButton(header, text="🏆 Leaderboard", width=130,
                      command=self.open_leaderboard).pack(side="right", padx=6, pady=10)
        ctk.CTkButton(header, text="🌓 Theme", width=90,
                      command=self.toggle_theme).pack(side="right", padx=6, pady=10)

        # ===== بدنه =====
        body = ctk.CTkFrame(self)
        body.pack(fill="both", expand=True, padx=10, pady=10)

        # --- چپ: لیست آزمون‌ها ---
        left = ctk.CTkFrame(body, width=320)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)

        ctk.CTkLabel(left, text="📚 Exams",
                     font=("Arial", 16, "bold")).pack(pady=(10, 4))

        self.search_var = ctk.StringVar()
        self.search_var.trace("w", lambda *_: self.refresh_exam_list())
        ctk.CTkEntry(left, placeholder_text="🔍 Search exams...",
                     textvariable=self.search_var).pack(fill="x", padx=10, pady=4)

        ctk.CTkButton(left, text="➕ New Exam",
                      command=self.open_new_exam_dialog).pack(fill="x", padx=10, pady=4)

        self.exam_listbox = ctk.CTkScrollableFrame(left)
        self.exam_listbox.pack(fill="both", expand=True, padx=10, pady=10)

        # --- راست: ویرایشگر ---
        right = ctk.CTkFrame(body)
        right.pack(side="left", fill="both", expand=True)

        self.exam_title_label = ctk.CTkLabel(
            right, text="No exam selected", font=("Arial", 18, "bold"))
        self.exam_title_label.pack(anchor="w", padx=10, pady=(10, 0))

        self.exam_desc_label = ctk.CTkLabel(right, text="", text_color="gray")
        self.exam_desc_label.pack(anchor="w", padx=10)

        self.stats_label = ctk.CTkLabel(right, text="", text_color="#1f6aa5")
        self.stats_label.pack(anchor="w", padx=10, pady=(4, 0))

        rowbtns = ctk.CTkFrame(right)
        rowbtns.pack(fill="x", padx=10, pady=6)
        ctk.CTkButton(rowbtns, text="🔗 Share",
                      command=self.export_exam).pack(side="left", padx=2)
        ctk.CTkButton(rowbtns, text="🎓 Take Exam",
                      fg_color="#1f6aa5", hover_color="#155a8a",
                      command=self.take_exam).pack(side="left", padx=2)
        ctk.CTkButton(rowbtns, text="👁 Preview",
                      fg_color="#6a1f8a", hover_color="#4a1560",
                      command=self.preview_exam).pack(side="left", padx=2)
        ctk.CTkButton(rowbtns, text="📤 Export CSV",
                      command=self.export_csv).pack(side="left", padx=2)
        ctk.CTkButton(rowbtns, text="🗑 Delete",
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

    # =================== Icon ===================
    def _set_icon(self):
        icon_png = resource_path("fastmoon.png")
        icon_ico = resource_path("fastmoon.ico")
        try:
            if HAS_PIL and os.path.exists(icon_png):
                img = ImageTk.PhotoImage(Image.open(icon_png).resize((64, 64)))
                self.iconphoto(True, img)
                self._icon_ref = img
            elif os.path.exists(icon_ico):
                self.iconbitmap(icon_ico)
        except Exception as e:
            print("Icon set failed:", e)

    # =================== Theme ===================
    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        ctk.set_appearance_mode("dark" if self.dark_mode else "light")

    # =================== Exams ===================
    def refresh_exam_list(self):
        for w in self.exam_listbox.winfo_children():
            w.destroy()
        query = self.search_var.get().lower().strip()
        for eid, title, desc, dur, owner, imported, _ in db.list_exams():
            if query and query not in title.lower() and query not in (owner or "").lower():
                continue
            tag = "📥 " if imported else "📝 "
            who = f"  @{owner}" if owner else ""
            ctk.CTkButton(self.exam_listbox,
                          text=f"{tag}#{eid}  {title}{who}",
                          anchor="w",
                          command=lambda i=eid: self.select_exam(i)
                          ).pack(fill="x", pady=2)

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
        if not row: return
        _, title, desc, dur, owner, imported = row
        who = f"  · by @{owner}" if owner else ""
        self.exam_title_label.configure(text=f"#{exam_id}  {title}")
        self.exam_desc_label.configure(text=f"{desc or '—'}   |   ⏱ {dur} min{who}")
        stats = db.get_exam_stats(exam_id)
        self.stats_label.configure(
            text=f"📊 {stats['questions']} questions  ·  "
                 f"{stats['attempts']} attempts  ·  "
                 f"avg {stats['avg_score']}%  ·  best {stats['best_score']}%")
        self.refresh_questions()

    def delete_current_exam(self):
        if not self.current_exam_id: return
        if messagebox.askyesno("Confirm", "Delete this exam?"):
            db.delete_exam(self.current_exam_id)
            self.current_exam_id = None
            self.exam_title_label.configure(text="No exam selected")
            self.exam_desc_label.configure(text="")
            self.stats_label.configure(text="")
            for w in self.q_frame.winfo_children(): w.destroy()
            self.refresh_exam_list()

    def preview_exam(self):
        if not self.current_exam_id:
            messagebox.showwarning("Warning", "Select an exam first"); return
        row = db.get_exam(self.current_exam_id)
        qs = db.list_questions(self.current_exam_id)
        _, title, desc, dur, owner, _ = row
        msg = (f"📝 {title}\n\n"
               f"📄 {desc or '—'}\n"
               f"⏱ Duration: {dur} min\n"
               f"❓ Questions: {len(qs)}\n"
               f"👤 Owner: {('@' + owner) if owner else '—'}\n\n"
               f"Questions:\n")
        for i, (_, t, *_rest, correct) in enumerate(qs[:5], 1):
            msg += f"  {i}. {t}  ✅{correct}\n"
        if len(qs) > 5:
            msg += f"  ... and {len(qs) - 5} more"
        messagebox.showinfo("Preview", msg)

    # =================== Questions ===================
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
                                                 self.refresh_questions())
                          ).pack(anchor="e", padx=6, pady=4)

    # =================== Share ===================
    def export_exam(self):
        if not self.current_exam_id:
            messagebox.showwarning("Warning", "Select an exam first"); return
        row = db.get_exam(self.current_exam_id)
        qs = db.list_questions(self.current_exam_id)
        if not qs:
            messagebox.showwarning("Warning", "Exam has no questions"); return
        _, title, desc, dur, _, _ = row
        payload_qs = [{"text": t, "a": a, "b": b, "c": c, "d": d, "correct": k}
                      for _, t, a, b, c, d, k in qs]

        enc = messagebox.askyesno(
            "Encrypt?", "Encrypt correct answers in the shared code?\n"
                       "(Recommended for real exams)")

        code = share.encode_exam(title, desc or "", dur, payload_qs, encrypt=enc)

        dlg = ctk.CTkToplevel(self)
        dlg.title("Share Exam"); dlg.geometry("750x420"); dlg.grab_set()
        ctk.CTkLabel(dlg, text=f"Share code (v2, encrypt={enc}):",
                     font=("Arial", 13, "bold")).pack(anchor="w", padx=10, pady=8)
        txt = ctk.CTkTextbox(dlg)
        txt.pack(fill="both", expand=True, padx=10)
        txt.insert("1.0", code)
        txt.configure(state="disabled")

        def copy():
            self.clipboard_clear(); self.clipboard_append(code)
            messagebox.showinfo("Copied", "Code copied to clipboard")

        ctk.CTkButton(dlg, text="📋 Copy", command=copy).pack(pady=8)

    # =================== Import ===================
    def open_import_dialog(self):
        dlg = ctk.CTkToplevel(self)
        dlg.title("Import Exam"); dlg.geometry("720x500"); dlg.grab_set()
        ctk.CTkLabel(dlg, text="Your Username").pack(anchor="w", padx=10, pady=(10, 0))
        user_e = ctk.CTkEntry(dlg, placeholder_text="e.g. ali_1990")
        user_e.pack(fill="x", padx=10)
        ctk.CTkLabel(dlg, text="Exam Share Code").pack(anchor="w", padx=10, pady=(10, 0))
        code_t = ctk.CTkTextbox(dlg, height=280)
        code_t.pack(fill="both", expand=True, padx=10, pady=6)

        def do_import():
            user = user_e.get().strip()
            code = code_t.get("1.0", "end").strip()
            if not user:
                messagebox.showerror("Error", "Username required"); return
            if not code:
                messagebox.showerror("Error", "Code required"); return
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

    # =================== Take Exam ===================
    def take_exam(self):
        if not self.current_exam_id:
            messagebox.showwarning("Warning", "Select an exam first"); return
        qs = db.list_questions(self.current_exam_id)
        if not qs:
            messagebox.showwarning("Warning", "This exam has no questions"); return

        dlg = ctk.CTkToplevel(self)
        dlg.title("Start Exam"); dlg.geometry("380x280"); dlg.grab_set()

        ctk.CTkLabel(dlg, text="Your username:").pack(anchor="w", padx=10, pady=(12, 0))
        user_e = ctk.CTkEntry(dlg); user_e.pack(fill="x", padx=10)

        shuffle_q = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(dlg, text="🔀 Shuffle questions",
                        variable=shuffle_q).pack(anchor="w", padx=10, pady=8)

        shuffle_o = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(dlg, text="🎲 Shuffle options",
                        variable=shuffle_o).pack(anchor="w", padx=10, pady=4)

        def start():
            u = user_e.get().strip()
            if not u:
                messagebox.showerror("Error", "Username required"); return
            dlg.destroy()
            ExamRunner(self, self.current_exam_id, qs, u,
                       shuffle_q.get(), shuffle_o.get())

        ctk.CTkButton(dlg, text="🚀 Start", fg_color="#2e7d32",
                      command=start).pack(pady=14)

    # =================== Leaderboard ===================
    def open_leaderboard(self):
        dlg = ctk.CTkToplevel(self)
        dlg.title("🏆 Leaderboard"); dlg.geometry("700x500"); dlg.grab_set()

        ctk.CTkLabel(dlg, text="🏆 Leaderboard",
                     font=("Arial", 20, "bold")).pack(pady=10)

        scope = ctk.CTkSegmentedButton(dlg, values=["All Exams", "This Exam"])
        scope.pack(pady=6)

        listbox = ctk.CTkScrollableFrame(dlg)
        listbox.pack(fill="both", expand=True, padx=10, pady=10)

        def render(which="All Exams"):
            for w in listbox.winfo_children(): w.destroy()
            eid = self.current_exam_id if which == "This Exam" else None
            if which == "This Exam" and not eid:
                ctk.CTkLabel(listbox, text="Select an exam first").pack(pady=20)
                return
            rows = db.get_leaderboard(eid, limit=100)
            if not rows:
                ctk.CTkLabel(listbox, text="No attempts yet").pack(pady=20)
                return
            for i, (user, score, total, pct, when) in enumerate(rows, 1):
                medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, f"#{i}")
                row = ctk.CTkFrame(listbox)
                row.pack(fill="x", pady=2)
                ctk.CTkLabel(row, text=f"{medal}  @{user}",
                             font=("Arial", 13, "bold"), width=200,
                             anchor="w").pack(side="left", padx=6)
                ctk.CTkLabel(row, text=f"{score}/{total}  ({pct}%)",
                             font=("Arial", 13), width=140).pack(side="left")
                ctk.CTkLabel(row, text=when[:16], text_color="gray",
                             width=150).pack(side="right", padx=6)

        scope.configure(command=render)
        render()

    # =================== CSV Export ===================
    def export_csv(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="fastmoon_attempts.csv")
        if not path:
            return
        try:
            n = db.export_attempts_csv(path)
            messagebox.showinfo("Exported", f"{n} attempts exported to:\n{path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))


# ============================================================
# ExamRunner با تایمر، شفل و ذخیره خودکار
# ============================================================
class ExamRunner(ctk.CTkToplevel):
    def __init__(self, master, exam_id, questions, username,
                 shuffle_q=True, shuffle_options=False):
        super().__init__(master)
        self.geometry("900x650")
        self.title(f"Taking Exam #{exam_id} as @{username}")
        self.grab_set()
        self.exam_id = exam_id
        self.username = username

        self.questions = list(questions)
        if shuffle_q:
            random.shuffle(self.questions)
        self.shuffle_options = shuffle_options

        self.answers = {}
        self.index = 0
        self.finished = False

        _, title, _, dur, *_ = db.get_exam(exam_id)
        self.duration_sec = int(dur) * 60
        self.remaining = self.duration_sec

        ctk.CTkLabel(self, text=f"📝 {title}",
                     font=("Arial", 20, "bold")).pack(pady=(12, 2))

        top_bar = ctk.CTkFrame(self)
        top_bar.pack(fill="x", padx=20)
        self.progress = ctk.CTkLabel(top_bar, text="", text_color="gray")
        self.progress.pack(side="left")
        self.timer_label = ctk.CTkLabel(top_bar, text="",
                                        font=("Arial", 14, "bold"),
                                        text_color="#c0392b")
        self.timer_label.pack(side="right")

        self.card = ctk.CTkFrame(self)
        self.card.pack(fill="both", expand=True, padx=20, pady=15)

        self.q_label = ctk.CTkLabel(self.card, text="",
                                    font=("Arial", 15, "bold"),
                                    wraplength=800, justify="left")
        self.q_label.pack(anchor="w", padx=10, pady=(10, 12))

        self.var = ctk.StringVar(value="")
        self.radio_btns = []
        for letter in ("A", "B", "C", "D"):
            rb = ctk.CTkRadioButton(self.card, text="",
                                    variable=self.var, value=letter)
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

        self.option_order = []
        if shuffle_options:
            for q in self.questions:
                letters = ["A", "B", "C", "D"]
                random.shuffle(letters)
                self.option_order.append(letters)
        else:
            self.option_order = [["A", "B", "C", "D"] for _ in self.questions]

        self.render()
        self._tick()

    def _tick(self):
        if self.finished:
            return
        if self.remaining <= 0:
            self.auto_finish()
            return
        m, s = divmod(self.remaining, 60)
        self.timer_label.configure(text=f"⏱ {m:02d}:{s:02d}")
        if self.remaining <= 60:
            self.timer_label.configure(text_color="#e74c3c")
        self.remaining -= 1
        self.after(1000, self._tick)

    def auto_finish(self):
        if self.finished:
            return
        messagebox.showwarning("Time's up!", "Time is over. Exam will be submitted.")
        self.finish()

    def render(self):
        if not self.questions:
            return
        self.index = max(0, min(self.index, len(self.questions) - 1))

        qid, text, a, b, c, d, correct = self.questions[self.index]
        self.q_label.configure(text=f"Q{self.index + 1}. {text}")

        opts = {"A": a, "B": b, "C": c, "D": d}
        order = self.option_order[self.index]
        for rb, letter in zip(self.radio_btns, order):
            rb.configure(text=f"{letter}) {opts[letter]}")

        self.var.set(self.answers.get(qid, ""))
        self.progress.configure(
            text=f"Question {self.index + 1} / {len(self.questions)}")
        self.btn_prev.configure(state="normal" if self.index > 0 else "disabled")
        self.btn_next.configure(
            state="normal" if self.index < len(self.questions) - 1 else "disabled")

    def _save_current(self):
        if not (0 <= self.index < len(self.questions)):
            return
        qid = self.questions[self.index][0]
        val = self.var.get()
        if val:
            self.answers[qid] = val
        else:
            self.answers.pop(qid, None)

    def prev_q(self):
        self._save_current()
        if self.index > 0:
            self.index -= 1
            self.render()

    def next_q(self):
        self._save_current()
        if self.index < len(self.questions) - 1:
            self.index += 1
            self.render()

    def finish(self):
        if self.finished:
            return
        self._save_current()
        self.finished = True

        score = 0
        for q in self.questions:
            qid = q[0]
            correct = q[-1]
            if self.answers.get(qid) == correct:
                score += 1
        total = len(self.questions)
        db.save_attempt(self.exam_id, self.username, score, total)

        pct = round(score / total * 100, 1) if total else 0
        rows = db.get_leaderboard(self.exam_id, limit=1000)
        rank = next((i for i, r in enumerate(rows, 1)
                     if r[0] == self.username and r[1] == score), None)

        msg = (f"👤 {self.username}\n"
               f"Score: {score} / {total}  ({pct}%)\n")
        if rank:
            msg += f"🏆 Your rank: #{rank}\n"
        msg += "\nSaved to attempts history."
        messagebox.showinfo("Result", msg)
        self.destroy()


if __name__ == "__main__":
    db.init_db()
    FastMoonApp().mainloop()