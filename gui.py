import os
import tempfile
import tkinter as tk
from tkinter import ttk, filedialog

import config
import generator
import docx_writer

ORAL_PRESETS = {
    "easy": {
        "add_min": 1, "add_max": 10, "add_carry": False,
        "sub_min": 1, "sub_max": 10, "sub_borrow": False,
        "mul_a_min": 1, "mul_a_max": 5, "mul_b_min": 1, "mul_b_max": 5,
        "total_count": 100,
    },
    "medium": {
        "add_min": 1, "add_max": 20, "add_carry": True,
        "sub_min": 1, "sub_max": 20, "sub_borrow": True,
        "mul_a_min": 1, "mul_a_max": 9, "mul_b_min": 1, "mul_b_max": 9,
        "total_count": 100,
    },
}

VERTICAL_PRESETS = {
    "digits2": {"min_digits": 2, "max_digits": 2, "add_carry": False, "sub_borrow": False, "total_count": 32},
    "digits3": {"min_digits": 3, "max_digits": 3, "add_carry": True, "sub_borrow": True, "total_count": 32},
    "digits4": {"min_digits": 4, "max_digits": 4, "add_carry": True, "sub_borrow": True, "total_count": 32},
}


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("口算练习生成器")
        self.root.geometry("540x680")
        self.root.resizable(True, True)

        self._updating = False
        self.count = config.get_count()
        self.output_dir = tk.StringVar(value=config.get_output_dir())

        # ── Build Notebook ──
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.oral_tab = ttk.Frame(self.notebook)
        self.vertical_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.oral_tab, text="口算练习")
        self.notebook.add(self.vertical_tab, text="笔算练习")

        self._build_oral_tab()
        self._build_vertical_tab()

        # Restore last mode
        last_mode = config.get_last_mode()
        if last_mode == "vertical":
            self.notebook.select(self.vertical_tab)
        else:
            self.notebook.select(self.oral_tab)

        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_change)
        self._on_tab_change()

    # ══════════════════════════════════════════════════════════
    #  Oral Tab
    # ══════════════════════════════════════════════════════════

    def _build_oral_tab(self):
        main = ttk.Frame(self.oral_tab, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        # Load params
        p = config.load_oral_params()

        # -- Vars --
        self.oral_diff = tk.StringVar(value=p.get("difficulty", "medium"))
        self.oral_add_en = tk.BooleanVar(value=p.get("add_enabled", True))
        self.oral_sub_en = tk.BooleanVar(value=p.get("sub_enabled", True))
        self.oral_mul_en = tk.BooleanVar(value=p.get("mul_enabled", False))
        self.oral_add_min = tk.IntVar(value=p.get("add_min", 1))
        self.oral_add_max = tk.IntVar(value=p.get("add_max", 20))
        self.oral_add_carry = tk.BooleanVar(value=p.get("add_carry", True))
        self.oral_sub_min = tk.IntVar(value=p.get("sub_min", 1))
        self.oral_sub_max = tk.IntVar(value=p.get("sub_max", 20))
        self.oral_sub_borrow = tk.BooleanVar(value=p.get("sub_borrow", True))
        self.oral_mul_a_min = tk.IntVar(value=p.get("mul_a_min", 1))
        self.oral_mul_a_max = tk.IntVar(value=p.get("mul_a_max", 9))
        self.oral_mul_b_min = tk.IntVar(value=p.get("mul_b_min", 1))
        self.oral_mul_b_max = tk.IntVar(value=p.get("mul_b_max", 9))
        self.oral_total = tk.IntVar(value=p.get("total_count", 100))
        self.oral_preview = [tk.StringVar() for _ in range(10)]

        # -- Difficulty --
        pf = ttk.LabelFrame(main, text="难度预设", padding=8)
        pf.pack(fill=tk.X, pady=(0, 8))
        ttk.Radiobutton(pf, text="简单 (10以内)", variable=self.oral_diff, value="easy", command=self._on_oral_diff).pack(anchor=tk.W)
        ttk.Radiobutton(pf, text="中等 (20以内)", variable=self.oral_diff, value="medium", command=self._on_oral_diff).pack(anchor=tk.W)
        ttk.Radiobutton(pf, text="自定义", variable=self.oral_diff, value="custom", command=self._on_oral_diff).pack(anchor=tk.W)

        # -- Types --
        tf = ttk.LabelFrame(main, text="题型选择", padding=8)
        tf.pack(fill=tk.X, pady=(0, 8))
        ttk.Checkbutton(tf, text="加法", variable=self.oral_add_en).pack(side=tk.LEFT, padx=(0, 20))
        ttk.Checkbutton(tf, text="减法", variable=self.oral_sub_en).pack(side=tk.LEFT, padx=(0, 20))
        ttk.Checkbutton(tf, text="乘法", variable=self.oral_mul_en).pack(side=tk.LEFT)

        # -- Custom params --
        cf = ttk.LabelFrame(main, text="自定义参数", padding=8)
        cf.pack(fill=tk.X, pady=(0, 8))

        r1 = ttk.Frame(cf)
        r1.pack(fill=tk.X, pady=2)
        ttk.Label(r1, text="加法范围:", width=10).pack(side=tk.LEFT)
        self.oral_cw = []
        w = ttk.Spinbox(r1, textvariable=self.oral_add_min, from_=1, to=999, width=5)
        w.pack(side=tk.LEFT); self.oral_cw.append(w)
        ttk.Label(r1, text=" ~ ").pack(side=tk.LEFT)
        w = ttk.Spinbox(r1, textvariable=self.oral_add_max, from_=1, to=999, width=5)
        w.pack(side=tk.LEFT); self.oral_cw.append(w)
        w = ttk.Checkbutton(r1, text="允许进位", variable=self.oral_add_carry)
        w.pack(side=tk.LEFT, padx=(15, 0)); self.oral_cw.append(w)

        r2 = ttk.Frame(cf)
        r2.pack(fill=tk.X, pady=2)
        ttk.Label(r2, text="减法范围:", width=10).pack(side=tk.LEFT)
        w = ttk.Spinbox(r2, textvariable=self.oral_sub_min, from_=1, to=999, width=5)
        w.pack(side=tk.LEFT); self.oral_cw.append(w)
        ttk.Label(r2, text=" ~ ").pack(side=tk.LEFT)
        w = ttk.Spinbox(r2, textvariable=self.oral_sub_max, from_=1, to=999, width=5)
        w.pack(side=tk.LEFT); self.oral_cw.append(w)
        w = ttk.Checkbutton(r2, text="允许退位", variable=self.oral_sub_borrow)
        w.pack(side=tk.LEFT, padx=(15, 0)); self.oral_cw.append(w)

        r3 = ttk.Frame(cf)
        r3.pack(fill=tk.X, pady=2)
        ttk.Label(r3, text="乘法口诀:", width=10).pack(side=tk.LEFT)
        w = ttk.Spinbox(r3, textvariable=self.oral_mul_a_min, from_=1, to=9, width=4)
        w.pack(side=tk.LEFT); self.oral_cw.append(w)
        ttk.Label(r3, text=" ~ ").pack(side=tk.LEFT)
        w = ttk.Spinbox(r3, textvariable=self.oral_mul_a_max, from_=1, to=9, width=4)
        w.pack(side=tk.LEFT); self.oral_cw.append(w)
        ttk.Label(r3, text=" × ").pack(side=tk.LEFT)
        w = ttk.Spinbox(r3, textvariable=self.oral_mul_b_min, from_=1, to=9, width=4)
        w.pack(side=tk.LEFT); self.oral_cw.append(w)
        ttk.Label(r3, text=" ~ ").pack(side=tk.LEFT)
        w = ttk.Spinbox(r3, textvariable=self.oral_mul_b_max, from_=1, to=9, width=4)
        w.pack(side=tk.LEFT); self.oral_cw.append(w)

        # -- Output --
        of = ttk.LabelFrame(main, text="输出设置", padding=8)
        of.pack(fill=tk.X, pady=(0, 8))
        or1 = ttk.Frame(of)
        or1.pack(fill=tk.X, pady=2)
        ttk.Label(or1, text="当前次数:").pack(side=tk.LEFT)
        self.oral_count_lbl = ttk.Label(or1, text=f"第 {self.count} 次", font=("", 10, "bold"))
        self.oral_count_lbl.pack(side=tk.LEFT, padx=(5, 20))
        ttk.Label(or1, text="总题数:").pack(side=tk.LEFT)
        ttk.Spinbox(or1, textvariable=self.oral_total, from_=5, to=500, increment=5, width=6).pack(side=tk.LEFT)

        or2 = ttk.Frame(of)
        or2.pack(fill=tk.X, pady=2)
        ttk.Label(or2, text="保存到:").pack(side=tk.LEFT)
        ttk.Entry(or2, textvariable=self.output_dir).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Button(or2, text="浏览...", command=self._browse_dir).pack(side=tk.RIGHT)

        # -- Preview --
        pvf = ttk.LabelFrame(main, text="预览（前10题）", padding=8)
        pvf.pack(fill=tk.X, pady=(0, 10))
        grid = ttk.Frame(pvf)
        grid.pack()
        for i in range(2):
            row = ttk.Frame(grid)
            row.pack(fill=tk.X, pady=1)
            for j in range(5):
                idx = i * 5 + j
                ttk.Label(row, textvariable=self.oral_preview[idx], width=10, anchor=tk.CENTER, relief=tk.GROOVE).pack(side=tk.LEFT, padx=1)

        # -- Buttons --
        bf = ttk.Frame(main)
        bf.pack(pady=5)
        ttk.Button(bf, text="刷新预览", command=self._refresh_preview).pack(side=tk.LEFT, padx=5)
        ttk.Button(bf, text="生成 Word 文档", command=self._generate).pack(side=tk.LEFT, padx=5)
        ttk.Button(bf, text="打印", command=self._print).pack(side=tk.LEFT, padx=5)

        # Traces & init
        self._setup_oral_traces()
        self._on_oral_diff()

    def _setup_oral_traces(self):
        vars_ = [
            self.oral_diff, self.oral_add_en, self.oral_sub_en, self.oral_mul_en,
            self.oral_add_min, self.oral_add_max, self.oral_add_carry,
            self.oral_sub_min, self.oral_sub_max, self.oral_sub_borrow,
            self.oral_mul_a_min, self.oral_mul_a_max, self.oral_mul_b_min, self.oral_mul_b_max,
            self.oral_total,
        ]
        for v in vars_:
            v.trace_add("write", lambda *_: self._on_oral_param())

    def _on_oral_param(self):
        if self._updating:
            return
        self._refresh_preview()

    def _on_oral_diff(self):
        self._updating = True
        d = self.oral_diff.get()
        if d in ORAL_PRESETS:
            p = ORAL_PRESETS[d]
            self.oral_add_min.set(p["add_min"]); self.oral_add_max.set(p["add_max"])
            self.oral_add_carry.set(p["add_carry"])
            self.oral_sub_min.set(p["sub_min"]); self.oral_sub_max.set(p["sub_max"])
            self.oral_sub_borrow.set(p["sub_borrow"])
            self.oral_mul_a_min.set(p["mul_a_min"]); self.oral_mul_a_max.set(p["mul_a_max"])
            self.oral_mul_b_min.set(p["mul_b_min"]); self.oral_mul_b_max.set(p["mul_b_max"])
            self.oral_total.set(p["total_count"])
            state = "disabled"
        else:
            state = "normal"
        for w in self.oral_cw:
            w.configure(state=state)
        self._updating = False
        self._refresh_preview()

    # ══════════════════════════════════════════════════════════
    #  Vertical Tab
    # ══════════════════════════════════════════════════════════

    def _build_vertical_tab(self):
        main = ttk.Frame(self.vertical_tab, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        p = config.load_vertical_params()

        # -- Vars --
        self.vert_diff = tk.StringVar(value=p.get("difficulty", "digits3"))
        self.vert_add_en = tk.BooleanVar(value=p.get("add_enabled", True))
        self.vert_sub_en = tk.BooleanVar(value=p.get("sub_enabled", True))
        self.vert_min_digits = tk.IntVar(value=p.get("min_digits", 3))
        self.vert_max_digits = tk.IntVar(value=p.get("max_digits", 3))
        self.vert_add_carry = tk.BooleanVar(value=p.get("add_carry", True))
        self.vert_sub_borrow = tk.BooleanVar(value=p.get("sub_borrow", True))
        self.vert_total = tk.IntVar(value=p.get("total_count", 32))
        self.vert_preview = [tk.StringVar() for _ in range(4)]

        # -- Difficulty --
        pf = ttk.LabelFrame(main, text="难度预设", padding=8)
        pf.pack(fill=tk.X, pady=(0, 8))
        ttk.Radiobutton(pf, text="2位数", variable=self.vert_diff, value="digits2", command=self._on_vert_diff).pack(anchor=tk.W)
        ttk.Radiobutton(pf, text="3位数", variable=self.vert_diff, value="digits3", command=self._on_vert_diff).pack(anchor=tk.W)
        ttk.Radiobutton(pf, text="4位数", variable=self.vert_diff, value="digits4", command=self._on_vert_diff).pack(anchor=tk.W)
        ttk.Radiobutton(pf, text="自定义", variable=self.vert_diff, value="custom", command=self._on_vert_diff).pack(anchor=tk.W)

        # -- Types --
        tf = ttk.LabelFrame(main, text="题型选择", padding=8)
        tf.pack(fill=tk.X, pady=(0, 8))
        ttk.Checkbutton(tf, text="加法", variable=self.vert_add_en).pack(side=tk.LEFT, padx=(0, 20))
        ttk.Checkbutton(tf, text="减法", variable=self.vert_sub_en).pack(side=tk.LEFT)

        # -- Custom params --
        cf = ttk.LabelFrame(main, text="自定义参数", padding=8)
        cf.pack(fill=tk.X, pady=(0, 8))

        r1 = ttk.Frame(cf)
        r1.pack(fill=tk.X, pady=2)
        ttk.Label(r1, text="位数范围:", width=10).pack(side=tk.LEFT)
        self.vert_cw = []
        w = ttk.Spinbox(r1, textvariable=self.vert_min_digits, from_=2, to=4, width=4)
        w.pack(side=tk.LEFT); self.vert_cw.append(w)
        ttk.Label(r1, text=" ~ ").pack(side=tk.LEFT)
        w = ttk.Spinbox(r1, textvariable=self.vert_max_digits, from_=2, to=4, width=4)
        w.pack(side=tk.LEFT); self.vert_cw.append(w)
        w = ttk.Checkbutton(r1, text="加法允许进位", variable=self.vert_add_carry)
        w.pack(side=tk.LEFT, padx=(15, 0)); self.vert_cw.append(w)

        r2 = ttk.Frame(cf)
        r2.pack(fill=tk.X, pady=2)
        ttk.Label(r2, text="").pack(side=tk.LEFT)  # spacer
        w = ttk.Checkbutton(r2, text="减法允许退位", variable=self.vert_sub_borrow)
        w.pack(side=tk.LEFT, padx=(55, 0)); self.vert_cw.append(w)

        # -- Output --
        of = ttk.LabelFrame(main, text="输出设置", padding=8)
        of.pack(fill=tk.X, pady=(0, 8))
        or1 = ttk.Frame(of)
        or1.pack(fill=tk.X, pady=2)
        ttk.Label(or1, text="当前次数:").pack(side=tk.LEFT)
        self.vert_count_lbl = ttk.Label(or1, text=f"第 {self.count} 次", font=("", 10, "bold"))
        self.vert_count_lbl.pack(side=tk.LEFT, padx=(5, 20))
        ttk.Label(or1, text="总题数:").pack(side=tk.LEFT)
        ttk.Spinbox(or1, textvariable=self.vert_total, from_=4, to=200, increment=4, width=6).pack(side=tk.LEFT)

        or2 = ttk.Frame(of)
        or2.pack(fill=tk.X, pady=2)
        ttk.Label(or2, text="保存到:").pack(side=tk.LEFT)
        ttk.Entry(or2, textvariable=self.output_dir).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Button(or2, text="浏览...", command=self._browse_dir).pack(side=tk.RIGHT)

        # -- Preview --
        pvf = ttk.LabelFrame(main, text="预览", padding=8)
        pvf.pack(fill=tk.X, pady=(0, 10))
        prev_row = ttk.Frame(pvf)
        prev_row.pack()
        for i in range(4):
            ttk.Label(prev_row, textvariable=self.vert_preview[i], width=20, anchor=tk.CENTER, relief=tk.GROOVE).pack(side=tk.LEFT, padx=2)

        # -- Buttons --
        bf = ttk.Frame(main)
        bf.pack(pady=5)
        ttk.Button(bf, text="刷新预览", command=self._refresh_preview).pack(side=tk.LEFT, padx=5)
        ttk.Button(bf, text="生成 Word 文档", command=self._generate).pack(side=tk.LEFT, padx=5)
        ttk.Button(bf, text="打印", command=self._print).pack(side=tk.LEFT, padx=5)

        # Traces & init
        self._setup_vert_traces()
        self._on_vert_diff()

    def _setup_vert_traces(self):
        vars_ = [
            self.vert_diff, self.vert_add_en, self.vert_sub_en,
            self.vert_min_digits, self.vert_max_digits,
            self.vert_add_carry, self.vert_sub_borrow,
            self.vert_total,
        ]
        for v in vars_:
            v.trace_add("write", lambda *_: self._on_vert_param())

    def _on_vert_param(self):
        if self._updating:
            return
        self._refresh_preview()

    def _on_vert_diff(self):
        self._updating = True
        d = self.vert_diff.get()
        if d in VERTICAL_PRESETS:
            p = VERTICAL_PRESETS[d]
            self.vert_min_digits.set(p["min_digits"]); self.vert_max_digits.set(p["max_digits"])
            self.vert_add_carry.set(p["add_carry"]); self.vert_sub_borrow.set(p["sub_borrow"])
            self.vert_total.set(p["total_count"])
            state = "disabled"
        else:
            state = "normal"
        for w in self.vert_cw:
            w.configure(state=state)
        self._updating = False
        self._refresh_preview()

    # ══════════════════════════════════════════════════════════
    #  Tab switching
    # ══════════════════════════════════════════════════════════

    def _on_tab_change(self, event=None):
        tab = self.notebook.index(self.notebook.select())
        if tab == 0:
            self.root.title("口算练习生成器 - 口算")
            config.save_last_mode("oral")
        else:
            self.root.title("口算练习生成器 - 笔算")
            config.save_last_mode("vertical")
        self._update_count_labels()
        self._refresh_preview()

    def _update_count_labels(self):
        self.count = config.get_count()
        if hasattr(self, 'oral_count_lbl'):
            self.oral_count_lbl.configure(text=f"第 {self.count} 次")
        if hasattr(self, 'vert_count_lbl'):
            self.vert_count_lbl.configure(text=f"第 {self.count} 次")

    # ══════════════════════════════════════════════════════════
    #  Shared: Params, Preview, Generate, Print
    # ══════════════════════════════════════════════════════════

    def _is_vertical(self):
        return self.notebook.index(self.notebook.select()) == 1

    def _get_params(self):
        if self._is_vertical():
            total = self.vert_total.get()
            total = (total // 4) * 4
            if total < 4:
                total = 4
            self.vert_total.set(total)
            return {
                "add_enabled": self.vert_add_en.get(),
                "sub_enabled": self.vert_sub_en.get(),
                "min_digits": self.vert_min_digits.get(),
                "max_digits": self.vert_max_digits.get(),
                "add_carry": self.vert_add_carry.get(),
                "sub_borrow": self.vert_sub_borrow.get(),
                "total_count": total,
            }
        else:
            total = self.oral_total.get()
            total = (total // 5) * 5
            if total < 5:
                total = 5
            self.oral_total.set(total)
            return {
                "add_enabled": self.oral_add_en.get(),
                "sub_enabled": self.oral_sub_en.get(),
                "mul_enabled": self.oral_mul_en.get(),
                "add_min": self.oral_add_min.get(),
                "add_max": self.oral_add_max.get(),
                "add_carry": self.oral_add_carry.get(),
                "sub_min": self.oral_sub_min.get(),
                "sub_max": self.oral_sub_max.get(),
                "sub_borrow": self.oral_sub_borrow.get(),
                "mul_a_min": self.oral_mul_a_min.get(),
                "mul_a_max": self.oral_mul_a_max.get(),
                "mul_b_min": self.oral_mul_b_min.get(),
                "mul_b_max": self.oral_mul_b_max.get(),
                "total_count": total,
            }

    def _refresh_preview(self):
        params = self._get_params()
        is_vert = self._is_vertical()
        preview_n = 4 if is_vert else 10
        preview_vars = self.vert_preview if is_vert else self.oral_preview

        preview_params = dict(params)
        preview_params["total_count"] = preview_n

        if is_vert:
            problems = generator.generate_vertical_problems(preview_params)
        else:
            problems = generator.generate_problems(preview_params)

        for i in range(preview_n):
            if i < len(problems):
                p = problems[i]
                preview_vars[i].set(f"{p['a']} {p['op']} {p['b']} =")
            else:
                preview_vars[i].set("")

    # ── Toast ──

    def _show_toast(self, title, message, is_error=False):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        win.update_idletasks()
        pw, ph = self.root.winfo_width(), self.root.winfo_height()
        px, py = self.root.winfo_x(), self.root.winfo_y()
        ww, wh = 320, 100
        x = px + (pw - ww) // 2
        y = py + (ph - wh) // 2
        win.geometry(f"{ww}x{wh}+{x}+{y}")
        fg = "#c00" if is_error else "#333"
        ttk.Label(win, text=message, wraplength=280, foreground=fg).pack(expand=True)
        win.after(2000, win.destroy)

    # ── Browse ──

    def _browse_dir(self):
        path = filedialog.askdirectory(initialdir=self.output_dir.get())
        if path:
            self.output_dir.set(path)
            config.save_output_dir(path)

    # ── Generate ──

    def _generate(self):
        params = self._get_params()
        is_vert = self._is_vertical()

        if is_vert:
            problems = generator.generate_vertical_problems(params)
        else:
            problems = generator.generate_problems(params)

        if not problems:
            self._show_toast("提示", "请至少选择一种题型。", is_error=True)
            return

        output_path = self.output_dir.get()
        if not os.path.isdir(output_path):
            self._show_toast("错误", "输出目录不存在", is_error=True)
            return

        new_count = config.increment_count()
        self.count = new_count
        self._update_count_labels()

        save_params = dict(params)
        save_params["difficulty"] = self.vert_diff.get() if is_vert else self.oral_diff.get()
        if is_vert:
            config.save_vertical_params(save_params)
        else:
            config.save_oral_params(save_params)
        config.save_output_dir(output_path)

        try:
            if is_vert:
                full_path = docx_writer.write_vertical_docx(problems, output_path, new_count)
            else:
                full_path = docx_writer.write_docx(problems, output_path, new_count)
            self._show_toast("生成成功", "文件已保存")
        except Exception as e:
            self._show_toast("生成失败", str(e), is_error=True)

    # ── Print ──

    def _print(self):
        params = self._get_params()
        is_vert = self._is_vertical()

        if is_vert:
            problems = generator.generate_vertical_problems(params)
        else:
            problems = generator.generate_problems(params)

        if not problems:
            self._show_toast("提示", "请至少选择一种题型。", is_error=True)
            return

        new_count = config.increment_count()
        self.count = new_count
        self._update_count_labels()

        save_params = dict(params)
        save_params["difficulty"] = self.vert_diff.get() if is_vert else self.oral_diff.get()
        if is_vert:
            config.save_vertical_params(save_params)
        else:
            config.save_oral_params(save_params)

        output_path = self.output_dir.get()
        if not os.path.isdir(output_path):
            output_path = tempfile.gettempdir()

        try:
            if is_vert:
                full_path = docx_writer.write_vertical_docx(problems, output_path, new_count)
            else:
                full_path = docx_writer.write_docx(problems, output_path, new_count)
            config.save_output_dir(output_path)
            os.startfile(full_path, "print")
            self._show_toast("打印", "已发送到打印机")
        except Exception as e:
            self._show_toast("打印失败", str(e), is_error=True)
