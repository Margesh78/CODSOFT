import tkinter as tk
from tkinter import messagebox, simpledialog
import json
import os
from datetime import datetime, timedelta

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "todo_data.json")

PALETTE = {
    "bg":        "#121214",
    "surface":   "#1A1A1E",
    "surface2":  "#26262B",
    "accent":    "#6366F1",
    "accent2":   "#F43F5E",
    "done_line": "#4B5563",
    "text":      "#F3F4F6",
    "muted":     "#9CA3AF",
    "success":   "#10B981",
    "border":    "#2A2A30",
    "warn":      "#F59E0B",
    "overdue":   "#EF4444",
}

FONT_TITLE  = ("Helvetica Neue", 22, "bold")
FONT_LABEL  = ("Helvetica Neue", 11)
FONT_SMALL  = ("Helvetica Neue", 9)
FONT_BADGE  = ("Helvetica Neue", 8, "bold")
FONT_ENTRY  = ("Helvetica Neue", 12)
FONT_TASK   = ("Helvetica Neue", 12)


def load_tasks():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    return []


def save_tasks(tasks):
    try:
        with open(DATA_FILE, "w") as f:
            json.dump(tasks, f, indent=2)
    except IOError:
        pass


class DateTimePickerDialog(tk.Toplevel):

    def __init__(self, parent, initial_dt=None):
        super().__init__(parent)
        self.title("Set Due Date & Time")
        self.configure(bg=PALETTE["bg"])
        self.resizable(False, False)
        self.grab_set()
        self.result = None

        now = initial_dt if initial_dt else datetime.now()

        self.transient(parent)
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - 380) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - 420) // 2
        self.geometry(f"380x460+{x}+{y}")

        self._build(now)
        self.wait_window()

    def _lbl(self, parent, text, **kw):
        return tk.Label(parent, text=text, bg=PALETTE["bg"],
                        fg=PALETTE["muted"], font=FONT_SMALL, **kw)

    def _section(self, text):
        f = tk.Frame(self, bg=PALETTE["bg"])
        f.pack(fill="x", padx=28, pady=(14, 4))
        tk.Label(f, text=text, bg=PALETTE["bg"],
                 fg=PALETTE["accent"], font=("Helvetica Neue", 9, "bold")).pack(anchor="w")
        return f

    def _build(self, now):
        tk.Label(self, text="Due Date & Time", font=("Helvetica Neue", 15, "bold"),
                 bg=PALETTE["bg"], fg=PALETTE["text"]).pack(pady=(22, 0))
        tk.Label(self, text="When should this task be done?",
                 font=FONT_SMALL, bg=PALETTE["bg"], fg=PALETTE["muted"]).pack(pady=(2, 6))

        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x", padx=28, pady=(4, 0))

        self._section("DATE")
        date_row = tk.Frame(self, bg=PALETTE["bg"])
        date_row.pack(fill="x", padx=28, pady=(0, 4))

        df = tk.Frame(date_row, bg=PALETTE["bg"])
        df.pack(side="left", padx=(0, 8))
        self._lbl(df, "Day").pack()
        self.day_var = tk.StringVar(value=str(now.day))
        self._spin(df, self.day_var, 1, 31).pack()

        mf = tk.Frame(date_row, bg=PALETTE["bg"])
        mf.pack(side="left", padx=(0, 8))
        self._lbl(mf, "Month").pack()
        self.month_var = tk.StringVar(value=str(now.month))
        self._spin(mf, self.month_var, 1, 12).pack()

        yf = tk.Frame(date_row, bg=PALETTE["bg"])
        yf.pack(side="left")
        self._lbl(yf, "Year").pack()
        self.year_var = tk.StringVar(value=str(now.year))
        self._spin(yf, self.year_var, now.year, now.year + 10).pack()

        quick_frame = tk.Frame(self, bg=PALETTE["bg"])
        quick_frame.pack(fill="x", padx=28, pady=(6, 0))
        today = datetime.now()
        
        for label, delta in [("Today", 0), ("Tomorrow", 1), ("+3 Days", 3), ("+1 Week", 7)]:
            dt = today + timedelta(days=delta)
            tk.Button(quick_frame, text=label,
                      font=FONT_SMALL, bg=PALETTE["surface2"],
                      fg=PALETTE["text"], relief="flat", bd=0,
                      padx=8, pady=4, cursor="hand2",
                      activebackground=PALETTE["accent"],
                      activeforeground="#fff",
                      command=lambda d=dt: self._set_date(d)
                      ).pack(side="left", padx=(0, 4))

        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x", padx=28, pady=(14, 0))

        self._section("TIME")
        time_row = tk.Frame(self, bg=PALETTE["bg"])
        time_row.pack(fill="x", padx=28, pady=(0, 4))

        hf = tk.Frame(time_row, bg=PALETTE["bg"])
        hf.pack(side="left", padx=(0, 4))
        self._lbl(hf, "Hour").pack()
        self.hour_var = tk.StringVar(value=str(now.hour))
        self._spin(hf, self.hour_var, 0, 23).pack()

        tk.Label(time_row, text=":", font=("Helvetica Neue", 18, "bold"),
                 bg=PALETTE["bg"], fg=PALETTE["muted"]).pack(side="left", pady=(16, 0))

        mif = tk.Frame(time_row, bg=PALETTE["bg"])
        mif.pack(side="left", padx=(4, 0))
        self._lbl(mif, "Minute").pack()
        self.min_var = tk.StringVar(value=f"{now.minute:02d}")
        self._spin(mif, self.min_var, 0, 59).pack()

        tq = tk.Frame(self, bg=PALETTE["bg"])
        tq.pack(fill="x", padx=28, pady=(6, 0))
        for label, h, m in [("Morning 9am", 9, 0), ("Noon 12pm", 12, 0),
                             ("Evening 6pm", 18, 0), ("Night 9pm", 21, 0)]:
            tk.Button(tq, text=label, font=FONT_SMALL,
                      bg=PALETTE["surface2"], fg=PALETTE["text"],
                      relief="flat", bd=0, padx=6, pady=4, cursor="hand2",
                      activebackground=PALETTE["accent"],
                      activeforeground="#fff",
                      command=lambda hh=h, mm=m: self._set_time(hh, mm)
                      ).pack(side="left", padx=(0, 4))

        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x", padx=28, pady=(14, 0))
        btn_row = tk.Frame(self, bg=PALETTE["bg"])
        btn_row.pack(fill="x", padx=28, pady=14)

        tk.Button(btn_row, text="Clear Due Date",
                  font=FONT_SMALL, bg=PALETTE["bg"],
                  fg=PALETTE["muted"], relief="flat", bd=0,
                  cursor="hand2",
                  activeforeground=PALETTE["accent2"],
                  command=self._clear).pack(side="left")

        tk.Button(btn_row, text="Set Due Date",
                  font=FONT_BADGE, bg=PALETTE["accent"],
                  fg="#fff", relief="flat", bd=0,
                  padx=16, pady=8, cursor="hand2",
                  activebackground="#8B85FF",
                  command=self._ok).pack(side="right")

        tk.Button(btn_row, text="Cancel",
                  font=FONT_SMALL, bg=PALETTE["surface2"],
                  fg=PALETTE["muted"], relief="flat", bd=0,
                  padx=12, pady=8, cursor="hand2",
                  command=self.destroy).pack(side="right", padx=(0, 8))

    def _spin(self, parent, var, from_, to):
        return tk.Spinbox(parent, textvariable=var,
                          from_=from_, to=to, width=5,
                          font=FONT_ENTRY,
                          bg=PALETTE["surface2"], fg=PALETTE["text"],
                          buttonbackground=PALETTE["surface2"],
                          relief="flat", bd=4,
                          highlightthickness=1,
                          highlightbackground=PALETTE["border"],
                          insertbackground=PALETTE["accent"],
                          justify="center")

    def _set_date(self, dt):
        self.day_var.set(str(dt.day))
        self.month_var.set(str(dt.month))
        self.year_var.set(str(dt.year))

    def _set_time(self, h, m):
        self.hour_var.set(str(h))
        self.min_var.set(f"{m:02d}")

    def _ok(self):
        try:
            day    = int(self.day_var.get())
            month  = int(self.month_var.get())
            year   = int(self.year_var.get())
            hour   = int(self.hour_var.get())
            minute = int(self.min_var.get())
            dt = datetime(year, month, day, hour, minute)
            self.result = dt.strftime("%Y-%m-%d %H:%M")
            self.destroy()
        except ValueError as e:
            messagebox.showerror("Invalid Date/Time",
                                 f"Please check values:\n{e}", parent=self)

    def _clear(self):
        self.result = ""
        self.destroy()


class TodoApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Focus — To-Do")
        self.geometry("580x740")
        self.minsize(480, 580)
        self.configure(bg=PALETTE["bg"])
        self.resizable(True, True)

        self.tasks = load_tasks()
        self.filter_mode = tk.StringVar(value="all")
        self._ph_active = False
        self._ph_text = ""

        self._build_ui()
        self._refresh()
        self._check_overdue()

    def _build_ui(self):
        header = tk.Frame(self, bg=PALETTE["bg"], pady=22)
        header.pack(fill="x", padx=28)
        tk.Label(header, text="Focus", font=FONT_TITLE,
                 bg=PALETTE["bg"], fg=PALETTE["text"]).pack(anchor="w")
        self.subtitle_lbl = tk.Label(header, text="",
                                     font=FONT_SMALL,
                                     bg=PALETTE["bg"], fg=PALETTE["muted"])
        self.subtitle_lbl.pack(anchor="w", pady=(2, 0))

        input_frame = tk.Frame(self, bg=PALETTE["surface2"],
                               highlightbackground=PALETTE["border"],
                               highlightthickness=1, bd=0)
        input_frame.pack(fill="x", padx=28, pady=(0, 4))

        self.entry = tk.Entry(input_frame, font=FONT_ENTRY,
                              bg=PALETTE["surface2"], fg=PALETTE["text"],
                              insertbackground=PALETTE["accent"],
                              relief="flat", bd=10, highlightthickness=0)
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda e: self._add_task())
        self._placeholder("What needs to be done?")

        self.due_display = tk.StringVar(value="📅 Due date")
        self._pending_due = None

        due_btn = tk.Button(input_frame, textvariable=self.due_display,
                            font=FONT_SMALL, bg=PALETTE["surface2"],
                            fg=PALETTE["muted"], relief="flat", bd=0,
                            padx=8, pady=10, cursor="hand2",
                            activebackground=PALETTE["surface"],
                            activeforeground=PALETTE["accent"],
                            command=self._pick_due_for_new)
        due_btn.pack(side="right", padx=(0, 4))

        tk.Button(input_frame, text=" + Add ",
                  font=FONT_BADGE, bg=PALETTE["accent"],
                  fg="#FFF", relief="flat", bd=0,
                  padx=14, pady=10, cursor="hand2",
                  activebackground="#8B85FF",
                  command=self._add_task).pack(side="right")

        tabs = tk.Frame(self, bg=PALETTE["bg"])
        tabs.pack(fill="x", padx=28, pady=(8, 0))
        for label, val in [("All", "all"), ("Active", "active"),
                           ("Due Soon", "soon"), ("Done", "done")]:
            tk.Radiobutton(tabs, text=label,
                           variable=self.filter_mode, value=val,
                           command=self._refresh,
                           font=FONT_SMALL,
                           bg=PALETTE["bg"], fg=PALETTE["muted"],
                           selectcolor=PALETTE["bg"],
                           activebackground=PALETTE["bg"],
                           activeforeground=PALETTE["accent"],
                           indicatoron=False, relief="flat",
                           padx=12, pady=5, cursor="hand2", bd=0
                           ).pack(side="left", padx=(0, 4))

        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x", padx=28, pady=(8, 0))

        wrapper = tk.Frame(self, bg=PALETTE["bg"])
        wrapper.pack(fill="both", expand=True, padx=28, pady=(6, 0))

        self._canvas = tk.Canvas(wrapper, bg=PALETTE["bg"],
                                 highlightthickness=0, bd=0)
        sb = tk.Scrollbar(wrapper, orient="vertical",
                          command=self._canvas.yview,
                          bg=PALETTE["bg"],
                          troughcolor=PALETTE["bg"], width=6)
        self.task_frame = tk.Frame(self._canvas, bg=PALETTE["bg"])
        self.task_frame.bind("<Configure>",
                             lambda e: self._canvas.configure(
                                 scrollregion=self._canvas.bbox("all")))
        cwin = self._canvas.create_window((0, 0),
                                          window=self.task_frame, anchor="nw")
        self._canvas.bind("<Configure>",
                          lambda e: self._canvas.itemconfig(cwin, width=e.width))
        self._canvas.configure(yscrollcommand=sb.set)
        self._canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self._canvas.bind_all(seq, self._on_scroll)

        footer = tk.Frame(self, bg=PALETTE["bg"], pady=10)
        footer.pack(fill="x", padx=28)
        self.footer_lbl = tk.Label(footer, text="",
                                   font=FONT_SMALL,
                                   bg=PALETTE["bg"], fg=PALETTE["muted"])
        self.footer_lbl.pack(side="left")
        tk.Button(footer, text="Clear Completed",
                  font=FONT_SMALL, bg=PALETTE["bg"],
                  fg=PALETTE["muted"], relief="flat", bd=0,
                  cursor="hand2",
                  activeforeground=PALETTE["accent2"],
                  command=self._clear_done).pack(side="right")

    def _on_scroll(self, e):
        if e.num == 4:
            self._canvas.yview_scroll(-1, "units")
        elif e.num == 5:
            self._canvas.yview_scroll(1, "units")
        else:
            self._canvas.yview_scroll(-1 * (e.delta // 120), "units")

    def _placeholder(self, text):
        self._ph_text = text
        self._ph_active = True
        self.entry.insert(0, text)
        self.entry.config(fg=PALETTE["muted"])
        self.entry.bind("<FocusIn>",  self._clear_ph)
        self.entry.bind("<FocusOut>", self._restore_ph)

    def _clear_ph(self, _=None):
        if self._ph_active:
            self.entry.delete(0, "end")
            self.entry.config(fg=PALETTE["text"])
            self._ph_active = False

    def _restore_ph(self, _=None):
        if not self.entry.get():
            self.entry.insert(0, self._ph_text)
            self.entry.config(fg=PALETTE["muted"])
            self._ph_active = True

    def _pick_due_for_new(self):
        dlg = DateTimePickerDialog(self)
        if dlg.result is None:
            return
        if dlg.result == "":
            self._pending_due = None
            self.due_display.set("📅 Due date")
        else:
            self._pending_due = dlg.result
            dt = datetime.strptime(dlg.result, "%Y-%m-%d %H:%M")
            self.due_display.set(f"📅 {dt.strftime('%d %b %H:%M')}")

    def _add_task(self):
        text = self.entry.get().strip()
        if not text or text == self._ph_text:
            self.entry.focus_set()
            return
        self.tasks.append({
            "id":      id(object()),
            "text":    text,
            "done":    False,
            "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "due":     self._pending_due or "",
        })
        save_tasks(self.tasks)
        self.entry.delete(0, "end")
        self._restore_ph()
        self._pending_due = None
        self.due_display.set("📅 Due date")
        self.filter_mode.set("all")
        self._refresh()

    def _toggle_done(self, idx):
        self.tasks[idx]["done"] = not self.tasks[idx]["done"]
        save_tasks(self.tasks)
        self._refresh()

    def _delete_task(self, idx):
        self.tasks.pop(idx)
        save_tasks(self.tasks)
        self._refresh()

    def _edit_task(self, idx):
        new = simpledialog.askstring(
            "Edit Task", "Update task:",
            initialvalue=self.tasks[idx]["text"], parent=self)
        if new and new.strip():
            self.tasks[idx]["text"] = new.strip()
            save_tasks(self.tasks)
            self._refresh()

    def _edit_due(self, idx):
        current = self.tasks[idx].get("due", "")
        initial = None
        if current:
            try:
                initial = datetime.strptime(current, "%Y-%m-%d %H:%M")
            except ValueError:
                pass
        dlg = DateTimePickerDialog(self, initial_dt=initial)
        if dlg.result is None:
            return
        self.tasks[idx]["due"] = dlg.result
        save_tasks(self.tasks)
        self._refresh()

    def _clear_done(self):
        n = sum(1 for t in self.tasks if t["done"])
        if n == 0:
            messagebox.showinfo("Nothing to clear", "No completed tasks.")
            return
        if messagebox.askyesno("Clear Completed", f"Remove {n} completed task(s)?"):
            self.tasks = [t for t in self.tasks if not t["done"]]
            save_tasks(self.tasks)
            self._refresh()

    def _check_overdue(self):
        self._refresh()
        self.after(60_000, self._check_overdue)

    @staticmethod
    def _due_status(due_str):
        if not due_str:
            return None, ""
        try:
            due = datetime.strptime(due_str, "%Y-%m-%d %H:%M")
        except ValueError:
            return None, ""
        now = datetime.now()
        diff = (due - now).total_seconds()
        label = due.strftime("%d %b, %H:%M")
        if diff < 0:
            return "overdue", f"⚠ Overdue · {label}"
        elif diff < 3600 * 24:
            return "soon", f"⏰ Due soon · {label}"
        else:
            return "ok", f"📅 {label}"

    def _refresh(self):
        for w in self.task_frame.winfo_children():
            w.destroy()

        mode = self.filter_mode.get()
        now  = datetime.now()
        shown = []
        
        for i, t in enumerate(self.tasks):
            if mode == "active" and t["done"]:  continue
            if mode == "done"   and not t["done"]: continue
            if mode == "soon":
                if t["done"]: continue
                due = t.get("due", "")
                if not due: continue
                try:
                    d = datetime.strptime(due, "%Y-%m-%d %H:%M")
                    if (d - now).total_seconds() > 3600 * 24: continue
                except ValueError:
                    continue
            shown.append((i, t))

        active = sum(1 for t in self.tasks if not t["done"])
        total  = len(self.tasks)
        
        overdue_n = sum(
            1 for t in self.tasks 
            if not t["done"] and t.get("due") and datetime.strptime(t["due"], "%Y-%m-%d %H:%M") < now
        )
        
        subtitle = f"{active} remaining · {total} total"
        if overdue_n:
            subtitle += f"  ·  {overdue_n} overdue"
            
        self.subtitle_lbl.config(text=subtitle)
        self.footer_lbl.config(text=f"{total - active} completed")

        if not shown:
            msg = {"all":    "No tasks yet — add one above ↑",
                   "active": "All caught up! Nothing active.",
                   "done":   "No completed tasks yet.",
                   "soon":   "Nothing due in the next 24 hours."}[mode]
            tk.Label(self.task_frame, text=msg, font=FONT_LABEL,
                     bg=PALETTE["bg"], fg=PALETTE["muted"], pady=40).pack()
            return

        for i, task in shown:
            self._render_row(i, task)

    def _render_row(self, idx, task):
        is_done = task["done"]
        due_status, due_label = self._due_status(task.get("due", ""))

        row = tk.Frame(self.task_frame,
                       bg=PALETTE["surface"],
                       highlightbackground=PALETTE["border"],
                       highlightthickness=1, bd=0)
        row.pack(fill="x", pady=4)

        tk.Button(row, text="✓" if is_done else "○",
                  font=("Helvetica Neue", 14),
                  bg=PALETTE["surface"],
                  fg=PALETTE["success"] if is_done else PALETTE["muted"],
                  relief="flat", bd=0, padx=10, pady=10,
                  cursor="hand2",
                  activebackground=PALETTE["surface2"],
                  activeforeground=PALETTE["success"],
                  command=lambda i=idx: self._toggle_done(i)
                  ).pack(side="left")

        mid = tk.Frame(row, bg=PALETTE["surface"])
        mid.pack(side="left", fill="x", expand=True, pady=8)

        tk.Label(mid, text=task["text"],
                 font=FONT_TASK,
                 bg=PALETTE["surface"],
                 fg=PALETTE["done_line"] if is_done else PALETTE["text"],
                 anchor="w", justify="left", wraplength=270
                 ).pack(anchor="w")

        if due_label:
            badge_color = {
                "overdue": PALETTE["overdue"],
                "soon":    PALETTE["warn"],
                "ok":      PALETTE["muted"],
            }.get(due_status, PALETTE["muted"])

            due_row = tk.Frame(mid, bg=PALETTE["surface"])
            due_row.pack(anchor="w", pady=(2, 0))

            tk.Label(due_row, text=due_label,
                     font=FONT_SMALL,
                     bg=PALETTE["surface"],
                     fg=badge_color).pack(side="left")

            tk.Button(due_row, text="✎",
                      font=("Helvetica Neue", 8),
                      bg=PALETTE["surface"], fg=PALETTE["muted"],
                      relief="flat", bd=0, padx=4, cursor="hand2",
                      activeforeground=PALETTE["accent"],
                      command=lambda i=idx: self._edit_due(i)
                      ).pack(side="left")
        else:
            tk.Button(mid, text="+ set due date",
                      font=FONT_SMALL,
                      bg=PALETTE["surface"], fg=PALETTE["muted"],
                      relief="flat", bd=0, cursor="hand2",
                      activeforeground=PALETTE["accent"],
                      command=lambda i=idx: self._edit_due(i)
                      ).pack(anchor="w", pady=(2, 0))

        btn_cfg = dict(bg=PALETTE["surface"], relief="flat", bd=0,
                       padx=8, pady=10, cursor="hand2",
                       activebackground=PALETTE["surface2"])

        tk.Button(row, text="✎", font=("Helvetica Neue", 13),
                  fg=PALETTE["muted"],
                  activeforeground=PALETTE["accent"],
                  command=lambda i=idx: self._edit_task(i),
                  **btn_cfg).pack(side="right")

        tk.Button(row, text="✕", font=("Helvetica Neue", 12),
                  fg=PALETTE["muted"],
                  activeforeground=PALETTE["accent2"],
                  command=lambda i=idx: self._delete_task(i),
                  **btn_cfg).pack(side="right")

        all_widgets = [row] + list(row.winfo_children()) + list(mid.winfo_children())
        
        def on_enter(_):
            row.config(bg=PALETTE["surface2"])
            mid.config(bg=PALETTE["surface2"])
            for c in row.winfo_children(): 
                try: c.config(bg=PALETTE["surface2"])
                except: pass
            for c in mid.winfo_children():
                try: c.config(bg=PALETTE["surface2"])
                except: pass
                
        def on_leave(_):
            row.config(bg=PALETTE["surface"])
            mid.config(bg=PALETTE["surface"])
            for c in row.winfo_children():
                try: c.config(bg=PALETTE["surface"])
                except: pass
            for c in mid.winfo_children():
                try: c.config(bg=PALETTE["surface"])
                except: pass
                
        for w in all_widgets:
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)


if __name__ == "__main__":
    app = TodoApp()
    app.mainloop()