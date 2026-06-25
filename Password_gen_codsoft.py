import math
import random
import string
import tkinter as tk
from tkinter import ttk

COLOR_BG = "#111215"
COLOR_CARD = "#17191e"
COLOR_MUTED = "#2c313c"
COLOR_TEXT = "#e2e8f0"
COLOR_DIM = "#626d7f"
COLOR_ACCENT = "#ff6600"
COLOR_ACCENT_HOVER = "#ff8533"

CLR_LOW = "#ff3333"
CLR_MID = "#ffcc00"
CLR_HIGH = "#39ff14"
COLOR_MAX = "#cc33ff"

FONT_P_DISPLAY = ("Courier", 20, "bold")
FONT_UI = ("Helvetica", 10, "bold")
FONT_HEADER = ("Helvetica", 22, "bold")
FONT_SUB = ("Helvetica", 11)
FONT_METER = ("Courier", 10, "bold")


def check_strength(p_str):
    val = 0
    if len(p_str) >= 8: val += 15
    if len(p_str) >= 12: val += 15
    if len(p_str) >= 16: val += 10
    if len(p_str) >= 20: val += 10
    if any(c.isupper() for c in p_str): val += 10
    if any(c.islower() for c in p_str): val += 10
    if any(c.isdigit() for c in p_str): val += 10
    if any(c in string.punctuation for c in p_str): val += 20
    
    val = min(val, 100)
    if val < 30: return val, "CRITICAL", CLR_LOW
    if val < 55: return val, "WARNING", CLR_MID
    if val < 75: return val, "SECURE", CLR_HIGH
    return val, "ENCRYPTED", COLOR_MAX


def get_character_pool(u, l, d, s):
    pool = ""
    if u: pool += string.ascii_uppercase
    if l: pool += string.ascii_lowercase
    if d: pool += string.digits
    if s: pool += "!@#$%^&*()-_=+[]{}|;:,.<>?"
    return pool if pool else string.ascii_letters + string.digits


class VaultApp:
    def __init__(self, master):
        self.master = master
        master.title("VAULT")
        master.configure(bg=COLOR_BG)
        master.resizable(False, False)

        self.current_password = ""
        self.anim_loop = None
        self.target_text = ""
        self.step_idx = 0
        self.scan_pos = 0

        self.setup_interface()
        self.render_wave(0, COLOR_MUTED)
        self.run_scanner()

    def setup_interface(self):
        w_width = 500
        
        head_box = tk.Frame(self.master, bg=COLOR_BG)
        head_box.pack(fill="x", padx=30, pady=(25, 0))

        tk.Label(head_box, text="VAULT", font=FONT_HEADER, bg=COLOR_BG, fg=COLOR_ACCENT).pack(side="left")
        tk.Label(head_box, text=" // SECURE GENERATOR", font=FONT_SUB, bg=COLOR_BG, fg=COLOR_DIM).pack(side="left", anchor="s", pady=(0, 4))

        tk.Frame(self.master, bg=COLOR_MUTED, height=1).pack(fill="x", padx=30, pady=(8, 0))

        display_card = tk.Frame(self.master, bg=COLOR_CARD, bd=0)
        display_card.pack(fill="x", padx=30, pady=(20, 0))

        inner_card = tk.Frame(display_card, bg=COLOR_CARD)
        inner_card.pack(fill="x", padx=15, pady=15)

        self.text_var = tk.StringVar(value="")
        self.entry_field = tk.Entry(
            inner_card, textvariable=self.text_var, font=FONT_P_DISPLAY,
            bg=COLOR_CARD, fg=COLOR_TEXT, insertbackground=COLOR_ACCENT,
            relief="flat", bd=0, highlightthickness=0, state="readonly",
            readonlybackground=COLOR_CARD, width=22
        )
        self.entry_field.pack(side="left", fill="x", expand=True)

        self.btn_copy = tk.Button(
            inner_card, text="COPY", font=FONT_UI, bg=COLOR_MUTED, fg=COLOR_ACCENT,
            activebackground=COLOR_ACCENT, activeforeground=COLOR_BG,
            relief="flat", bd=0, cursor="hand2", command=self.handle_copy
        )
        self.btn_copy.pack(side="right")
        self.btn_copy.bind("<Enter>", lambda e: self.btn_copy.config(bg=COLOR_ACCENT_HOVER, fg=COLOR_BG))
        self.btn_copy.bind("<Leave>", lambda e: self.btn_copy.config(bg=COLOR_MUTED, fg=COLOR_ACCENT))

        info_row = tk.Frame(self.master, bg=COLOR_BG)
        info_row.pack(fill="x", padx=30, pady=(12, 0))

        self.lbl_status_tier = tk.Label(info_row, text="", font=FONT_METER, bg=COLOR_BG, fg=COLOR_DIM, width=15, anchor="w")
        self.lbl_status_tier.pack(side="left")

        self.lbl_status_num = tk.Label(info_row, text="", font=FONT_METER, bg=COLOR_BG, fg=COLOR_DIM)
        self.lbl_status_num.pack(side="right")

        self.wave_space = tk.Canvas(self.master, width=w_width - 60, height=30, bg=COLOR_BG, highlightthickness=0)
        self.wave_space.pack(padx=30, pady=(2, 0))

        tk.Frame(self.master, bg=COLOR_MUTED, height=1).pack(fill="x", padx=30, pady=(10, 0))

        slider_box = tk.Frame(self.master, bg=COLOR_BG)
        slider_box.pack(fill="x", padx=30, pady=(15, 0))

        tk.Label(slider_box, text="LENGTH", font=FONT_UI, bg=COLOR_BG, fg=COLOR_DIM).pack(side="left")
        self.lbl_len_num = tk.Label(slider_box, text="16", font=("Courier", 14, "bold"), bg=COLOR_BG, fg=COLOR_ACCENT)
        self.lbl_len_num.pack(side="right")

        self.len_var = tk.IntVar(value=16)
        slider_control = tk.Scale(
            self.master, from_=4, to=64, orient="horizontal", variable=self.len_var,
            bg=COLOR_BG, fg=COLOR_TEXT, troughcolor=COLOR_MUTED, highlightthickness=0,
            sliderrelief="flat", activebackground=COLOR_ACCENT, relief="flat", bd=0,
            sliderlength=20, showvalue=False, command=self.handle_slider
        )
        slider_control.pack(fill="x", padx=30)

        tick_box = tk.Frame(self.master, bg=COLOR_BG)
        tick_box.pack(fill="x", padx=30)
        for t in [4, 16, 32, 48, 64]:
            tk.Label(tick_box, text=str(t), font=("Helvetica", 8), bg=COLOR_BG, fg=COLOR_DIM).pack(side="left", expand=True)

        tk.Frame(self.master, bg=COLOR_MUTED, height=1).pack(fill="x", padx=30, pady=(15, 0))
        tk.Label(self.master, text="PARAMETERS", font=FONT_UI, bg=COLOR_BG, fg=COLOR_DIM).pack(anchor="w", padx=30, pady=(10, 5))

        self.opt_upper = tk.BooleanVar(value=True)
        self.opt_lower = tk.BooleanVar(value=True)
        self.opt_digits = tk.BooleanVar(value=True)
        self.opt_symbols = tk.BooleanVar(value=True)

        grid_box = tk.Frame(self.master, bg=COLOR_BG)
        grid_box.pack(fill="x", padx=30)

        f1 = tk.Frame(grid_box, bg=COLOR_BG)
        f1.grid(row=0, column=0, padx=(0, 30), pady=5, sticky="w")
        self.create_switch(f1, "A-Z Caps", self.opt_upper)

        f2 = tk.Frame(grid_box, bg=COLOR_BG)
        f2.grid(row=0, column=1, padx=(0, 30), pady=5, sticky="w")
        self.create_switch(f2, "a-z Small", self.opt_lower)

        f3 = tk.Frame(grid_box, bg=COLOR_BG)
        f3.grid(row=1, column=0, padx=(0, 30), pady=5, sticky="w")
        self.create_switch(f3, "0-9 Digits", self.opt_digits)

        f4 = tk.Frame(grid_box, bg=COLOR_BG)
        f4.grid(row=1, column=1, padx=(0, 30), pady=5, sticky="w")
        self.create_switch(f4, "Special Chars", self.opt_symbols)

        tk.Frame(self.master, bg=COLOR_MUTED, height=1).pack(fill="x", padx=30, pady=(15, 0))

        self.btn_trigger = tk.Button(
            self.master, text="GENERATE SIGNALS", font=("Helvetica", 12, "bold"),
            bg=COLOR_ACCENT, fg=COLOR_BG, activebackground=COLOR_MAX, activeforeground=COLOR_BG,
            relief="flat", bd=0, cursor="hand2", padx=20, pady=12, command=self.handle_generation
        )
        self.btn_trigger.pack(pady=15)
        self.btn_trigger.bind("<Enter>", lambda e: self.btn_trigger.config(bg=COLOR_MAX))
        self.btn_trigger.bind("<Leave>", lambda e: self.btn_trigger.config(bg=COLOR_ACCENT))

        self.msg_var = tk.StringVar(value="System initialized. Ready.")
        tk.Label(self.master, textvariable=self.msg_var, font=("Helvetica", 9), bg=COLOR_BG, fg=COLOR_DIM).pack(pady=(0, 15))

    def create_switch(self, parent, text, variable):
        cnv = tk.Canvas(parent, width=44, height=22, bg=COLOR_BG, highlightthickness=0, cursor="hand2")
        cnv.pack(side="left")
        
        lbl = tk.Label(parent, text=f" {text}", font=("Helvetica", 10), bg=COLOR_BG, fg=COLOR_TEXT, cursor="hand2")
        lbl.pack(side="left")

        def redraw():
            cnv.delete("all")
            state = variable.get()
            fill_clr = COLOR_ACCENT if state else COLOR_MUTED
            cnv.create_oval(2, 2, 20, 20, fill=fill_clr, outline="")
            cnv.create_oval(24, 2, 42, 20, fill=fill_clr, outline="")
            cnv.create_rectangle(11, 2, 33, 20, fill=fill_clr, outline="")
            
            pos_x = 33 if state else 11
            cnv.create_oval(pos_x - 8, 11 - 8, pos_x + 8, 11 + 8, fill=COLOR_BG if state else COLOR_CARD, outline="")

        def trigger_click(_e=None):
            variable.set(not variable.get())
            redraw()

        redraw()
        cnv.bind("<Button-1>", trigger_click)
        lbl.bind("<Button-1>", trigger_click)

    def handle_slider(self, _v=None):
        self.lbl_len_num.config(text=str(self.len_var.get()))

    def handle_generation(self):
        pool = get_character_pool(
            self.opt_upper.get(), self.opt_lower.get(),
            self.opt_digits.get(), self.opt_symbols.get()
        )
        total_len = self.len_var.get()
        items = []
        
        if self.opt_upper.get():  items.append(random.choice(string.ascii_uppercase))
        if self.opt_lower.get():  items.append(random.choice(string.ascii_lowercase))
        if self.opt_digits.get(): items.append(random.choice(string.digits))
        if self.opt_symbols.get(): items.append(random.choice("!@#$%^&*()-_=+[]{}|;:,.<>?"))

        leftover = [random.choice(pool) for _ in range(max(0, total_len - len(items)))]
        complete = items + leftover
        random.shuffle(complete)
        
        self.target_text = "".join(complete)
        self.step_idx = 0
        
        if self.anim_loop:
            self.master.after_cancel(self.anim_loop)
        self.process_animation()

    def process_animation(self):
        txt = self.target_text
        idx = self.step_idx
        if idx <= len(txt):
            visible = txt[:idx]
            scramble = "".join(random.choice(string.ascii_letters + string.digits) for _ in range(len(txt) - idx))
            self.text_var.set(visible + scramble)

            if idx < len(txt):
                self.step_idx += 1
                t_delay = max(15, 80 - len(txt))
                self.anim_loop = self.master.after(t_delay, self.process_animation)
            else:
                self.current_password = txt
                self.text_var.set(txt)
                points, label, clr = check_strength(txt)
                self.lbl_status_tier.config(text=label, fg=clr)
                self.lbl_status_num.config(text=f"{points}/100", fg=clr)
                self.render_wave(points, clr)
                self.msg_var.set(f"Generated string sequence: {len(txt)} chars")

    def render_wave(self, score, color):
        w = self.wave_space
        w.delete("all")
        width_val = int(w["width"])
        height_val = int(w["height"])
        center_y = height_val // 2

        w.create_line(0, center_y, width_val, center_y, fill=COLOR_MUTED, width=1)
        if score == 0:
            return

        end_x = int(width_val * score / 100)
        coords = [0, center_y]
        curr_x = 0
        peak = (height_val // 2 - 2) * (score / 100)
        frequency = 0.2 + score * 0.002
        
        while curr_x <= end_x:
            curr_y = center_y - peak * math.sin(frequency * curr_x + 0.5) * math.cos(0.05 * curr_x)
            coords += [curr_x, curr_y]
            curr_x += 2
        coords += [end_x, center_y]

        w.create_line(coords, fill=self.blend_color(color, 0.25), width=4, smooth=True)
        w.create_line(coords, fill=color, width=2, smooth=True)
        w.create_oval(end_x - 3, center_y - 3, end_x + 3, center_y + 3, fill=color, outline="")

    def run_scanner(self):
        w_max = int(self.wave_space["width"])
        self.scan_pos = (self.scan_pos + 4) % (w_max + 30)
        self.wave_space.delete("scanline")
        
        if self.scan_pos < w_max:
            self.wave_space.create_line(
                self.scan_pos, 0, self.scan_pos, int(self.wave_space["height"]),
                fill=self.blend_color(COLOR_ACCENT, 0.15), width=2, tags="scanline"
            )
        self.master.after(35, self.run_scanner)

    def handle_copy(self):
        p_str = self.current_password
        if not p_str:
            self.msg_var.set("No content available to copy.")
            return
        self.master.clipboard_clear()
        self.master.clipboard_append(p_str)
        self.master.update()
        
        previous_msg = self.msg_var.get()
        self.msg_var.set("Copied payload successfully!")
        self.btn_copy.config(bg=CLR_HIGH, fg=COLOR_BG)
        self.master.after(1500, lambda: (
            self.msg_var.set(previous_msg),
            self.btn_copy.config(bg=COLOR_MUTED, fg=COLOR_ACCENT)
        ))

    def blend_color(self, target_hex, factor):
        hx_val = target_hex.lstrip("#")
        r_t, g_t, b_t = int(hx_val[0:2], 16), int(hx_val[2:4], 16), int(hx_val[4:6], 16)
        r = int(17 + (r_t - 17) * factor)
        g = int(18 + (g_t - 18) * factor)
        b = int(21 + (b_t - 21) * factor)
        return f"#{r:02x}{g:02x}{b:02x}"


if __name__ == "__main__":
    tk_engine = tk.Tk()
    application = VaultApp(tk_engine)
    tk_engine.mainloop()