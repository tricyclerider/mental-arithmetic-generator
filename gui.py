import os
import tempfile
import tkinter as tk
from tkinter import ttk, filedialog

import config
import generator
import docx_writer

# Preset definitions
PRESETS = {
    "easy": {
        "add_min": 1,
        "add_max": 10,
        "add_carry": False,
        "sub_min": 1,
        "sub_max": 10,
        "sub_borrow": False,
        "mul_a_min": 1,
        "mul_a_max": 5,
        "mul_b_min": 1,
        "mul_b_max": 5,
        "total_count": 100,
    },
    "medium": {
        "add_min": 1,
        "add_max": 20,
        "add_carry": True,
        "sub_min": 1,
        "sub_max": 20,
        "sub_borrow": True,
        "mul_a_min": 1,
        "mul_a_max": 9,
        "mul_b_min": 1,
        "mul_b_max": 9,
        "total_count": 100,
    },
}


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("口算练习生成器")
        self.root.geometry("540x680")
        self.root.resizable(True, True)

        # Load saved params
        self.last_params = config.load_last_params()
        self.count = config.get_count()
        self.output_dir = tk.StringVar(value=config.get_output_dir())

        # --- Variables ---
        self.difficulty = tk.StringVar(value=self.last_params.get("difficulty", "medium"))
        self.add_enabled = tk.BooleanVar(value=self.last_params.get("add_enabled", True))
        self.sub_enabled = tk.BooleanVar(value=self.last_params.get("sub_enabled", True))
        self.mul_enabled = tk.BooleanVar(value=self.last_params.get("mul_enabled", False))
        self.add_min = tk.IntVar(value=self.last_params.get("add_min", 1))
        self.add_max = tk.IntVar(value=self.last_params.get("add_max", 20))
        self.add_carry = tk.BooleanVar(value=self.last_params.get("add_carry", True))
        self.sub_min = tk.IntVar(value=self.last_params.get("sub_min", 1))
        self.sub_max = tk.IntVar(value=self.last_params.get("sub_max", 20))
        self.sub_borrow = tk.BooleanVar(value=self.last_params.get("sub_borrow", True))
        self.mul_a_min = tk.IntVar(value=self.last_params.get("mul_a_min", 1))
        self.mul_a_max = tk.IntVar(value=self.last_params.get("mul_a_max", 9))
        self.mul_b_min = tk.IntVar(value=self.last_params.get("mul_b_min", 1))
        self.mul_b_max = tk.IntVar(value=self.last_params.get("mul_b_max", 9))
        self.total_count = tk.IntVar(value=self.last_params.get("total_count", 100))
        self.preview_vars = [tk.StringVar() for _ in range(10)]

        # Track whether we're programmatically updating (to avoid recursion in traces)
        self._updating = False

        self._build_ui()

        # Apply initial preset state
        self._on_difficulty_change()

        # Set up traces for auto-preview
        self._setup_traces()
        self._refresh_preview()

    # ── Build UI ──────────────────────────────────────────

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        # -- Difficulty Preset --
        preset_frame = ttk.LabelFrame(main, text="难度预设", padding=8)
        preset_frame.pack(fill=tk.X, pady=(0, 8))
        ttk.Radiobutton(preset_frame, text="简单 (10以内)", variable=self.difficulty, value="easy", command=self._on_difficulty_change).pack(anchor=tk.W)
        ttk.Radiobutton(preset_frame, text="中等 (20以内)", variable=self.difficulty, value="medium", command=self._on_difficulty_change).pack(anchor=tk.W)
        ttk.Radiobutton(preset_frame, text="自定义", variable=self.difficulty, value="custom", command=self._on_difficulty_change).pack(anchor=tk.W)

        # -- Problem Types --
        type_frame = ttk.LabelFrame(main, text="题型选择", padding=8)
        type_frame.pack(fill=tk.X, pady=(0, 8))
        ttk.Checkbutton(type_frame, text="加法", variable=self.add_enabled).pack(side=tk.LEFT, padx=(0, 20))
        ttk.Checkbutton(type_frame, text="减法", variable=self.sub_enabled).pack(side=tk.LEFT, padx=(0, 20))
        ttk.Checkbutton(type_frame, text="乘法", variable=self.mul_enabled).pack(side=tk.LEFT)

        # -- Custom Params --
        self.custom_frame = ttk.LabelFrame(main, text="自定义参数", padding=8)
        self.custom_frame.pack(fill=tk.X, pady=(0, 8))

        # Addition row
        add_row = ttk.Frame(self.custom_frame)
        add_row.pack(fill=tk.X, pady=2)
        ttk.Label(add_row, text="加法范围:", width=10).pack(side=tk.LEFT)
        self.add_min_spin = ttk.Spinbox(add_row, textvariable=self.add_min, from_=1, to=999, width=5)
        self.add_min_spin.pack(side=tk.LEFT)
        ttk.Label(add_row, text=" ~ ").pack(side=tk.LEFT)
        self.add_max_spin = ttk.Spinbox(add_row, textvariable=self.add_max, from_=1, to=999, width=5)
        self.add_max_spin.pack(side=tk.LEFT)
        self.add_carry_cb = ttk.Checkbutton(add_row, text="允许进位", variable=self.add_carry)
        self.add_carry_cb.pack(side=tk.LEFT, padx=(15, 0))

        # Subtraction row
        sub_row = ttk.Frame(self.custom_frame)
        sub_row.pack(fill=tk.X, pady=2)
        ttk.Label(sub_row, text="减法范围:", width=10).pack(side=tk.LEFT)
        self.sub_min_spin = ttk.Spinbox(sub_row, textvariable=self.sub_min, from_=1, to=999, width=5)
        self.sub_min_spin.pack(side=tk.LEFT)
        ttk.Label(sub_row, text=" ~ ").pack(side=tk.LEFT)
        self.sub_max_spin = ttk.Spinbox(sub_row, textvariable=self.sub_max, from_=1, to=999, width=5)
        self.sub_max_spin.pack(side=tk.LEFT)
        self.sub_borrow_cb = ttk.Checkbutton(sub_row, text="允许退位", variable=self.sub_borrow)
        self.sub_borrow_cb.pack(side=tk.LEFT, padx=(15, 0))

        # Multiplication row
        mul_row = ttk.Frame(self.custom_frame)
        mul_row.pack(fill=tk.X, pady=2)
        ttk.Label(mul_row, text="乘法口诀:", width=10).pack(side=tk.LEFT)
        self.mul_a_min_spin = ttk.Spinbox(mul_row, textvariable=self.mul_a_min, from_=1, to=9, width=4)
        self.mul_a_min_spin.pack(side=tk.LEFT)
        ttk.Label(mul_row, text=" ~ ").pack(side=tk.LEFT)
        self.mul_a_max_spin = ttk.Spinbox(mul_row, textvariable=self.mul_a_max, from_=1, to=9, width=4)
        self.mul_a_max_spin.pack(side=tk.LEFT)
        ttk.Label(mul_row, text=" × ").pack(side=tk.LEFT)
        self.mul_b_min_spin = ttk.Spinbox(mul_row, textvariable=self.mul_b_min, from_=1, to=9, width=4)
        self.mul_b_min_spin.pack(side=tk.LEFT)
        ttk.Label(mul_row, text=" ~ ").pack(side=tk.LEFT)
        self.mul_b_max_spin = ttk.Spinbox(mul_row, textvariable=self.mul_b_max, from_=1, to=9, width=4)
        self.mul_b_max_spin.pack(side=tk.LEFT)

        # Store custom param widgets for enable/disable
        self._custom_widgets = [
            self.add_min_spin, self.add_max_spin, self.add_carry_cb,
            self.sub_min_spin, self.sub_max_spin, self.sub_borrow_cb,
            self.mul_a_min_spin, self.mul_a_max_spin, self.mul_b_min_spin, self.mul_b_max_spin,
        ]

        # -- Output Settings --
        out_frame = ttk.LabelFrame(main, text="输出设置", padding=8)
        out_frame.pack(fill=tk.X, pady=(0, 8))

        out_row1 = ttk.Frame(out_frame)
        out_row1.pack(fill=tk.X, pady=2)
        ttk.Label(out_row1, text="当前次数:").pack(side=tk.LEFT)
        self.count_label = ttk.Label(out_row1, text=f"第 {self.count} 次", font=("", 10, "bold"))
        self.count_label.pack(side=tk.LEFT, padx=(5, 20))
        ttk.Label(out_row1, text="总题数:").pack(side=tk.LEFT)
        self.total_spin = ttk.Spinbox(out_row1, textvariable=self.total_count, from_=5, to=500, increment=5, width=6)
        self.total_spin.pack(side=tk.LEFT)

        out_row2 = ttk.Frame(out_frame)
        out_row2.pack(fill=tk.X, pady=2)
        ttk.Label(out_row2, text="保存到:").pack(side=tk.LEFT)
        ttk.Entry(out_row2, textvariable=self.output_dir).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Button(out_row2, text="浏览...", command=self._browse_dir).pack(side=tk.RIGHT)

        # -- Preview --
        preview_frame = ttk.LabelFrame(main, text="预览（前10题）", padding=8)
        preview_frame.pack(fill=tk.X, pady=(0, 10))

        self.preview_grid = ttk.Frame(preview_frame)
        self.preview_grid.pack()
        for i in range(2):
            row = ttk.Frame(self.preview_grid)
            row.pack(fill=tk.X, pady=1)
            for j in range(5):
                idx = i * 5 + j
                lbl = ttk.Label(row, textvariable=self.preview_vars[idx], width=10, anchor=tk.CENTER, relief=tk.GROOVE)
                lbl.pack(side=tk.LEFT, padx=1)

        # -- Buttons --
        btn_frame = ttk.Frame(main)
        btn_frame.pack(pady=5)
        ttk.Button(btn_frame, text="刷新预览", command=self._refresh_preview).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="生成 Word 文档", command=self._generate).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="打印", command=self._print).pack(side=tk.LEFT, padx=5)

    # ── Traces ────────────────────────────────────────────

    def _setup_traces(self):
        """Set up variable traces so any change refreshes preview."""
        vars_to_trace = [
            self.difficulty, self.add_enabled, self.sub_enabled, self.mul_enabled,
            self.add_min, self.add_max, self.add_carry,
            self.sub_min, self.sub_max, self.sub_borrow,
            self.mul_a_min, self.mul_a_max, self.mul_b_min, self.mul_b_max,
            self.total_count,
        ]
        for var in vars_to_trace:
            var.trace_add("write", lambda *_: self._on_param_changed())

    def _on_param_changed(self):
        if self._updating:
            return
        self._refresh_preview()

    # ── Difficulty Change ─────────────────────────────────

    def _on_difficulty_change(self):
        self._updating = True
        diff = self.difficulty.get()

        if diff in PRESETS:
            p = PRESETS[diff]
            self.add_min.set(p["add_min"])
            self.add_max.set(p["add_max"])
            self.add_carry.set(p["add_carry"])
            self.sub_min.set(p["sub_min"])
            self.sub_max.set(p["sub_max"])
            self.sub_borrow.set(p["sub_borrow"])
            self.mul_a_min.set(p["mul_a_min"])
            self.mul_a_max.set(p["mul_a_max"])
            self.mul_b_min.set(p["mul_b_min"])
            self.mul_b_max.set(p["mul_b_max"])
            self.total_count.set(p["total_count"])
            self._set_custom_enabled(False)
        else:
            self._set_custom_enabled(True)

        self._updating = False
        self._refresh_preview()

    def _set_custom_enabled(self, enabled):
        state = "normal" if enabled else "disabled"
        # Spinboxes in ttk don't fully respect state, so use state+readonly
        for w in self._custom_widgets:
            if isinstance(w, ttk.Spinbox):
                w.configure(state=state)
            else:
                w.configure(state=state if enabled else "disabled")

    # ── Browse ─────────────────────────────────────────────

    def _browse_dir(self):
        path = filedialog.askdirectory(initialdir=self.output_dir.get())
        if path:
            self.output_dir.set(path)
            config.save_output_dir(path)

    # ── Preview ────────────────────────────────────────────

    def _get_params(self):
        total = self.total_count.get()
        # Round down to multiple of 5
        total = (total // 5) * 5
        if total < 5:
            total = 5
        self.total_count.set(total)

        return {
            "add_enabled": self.add_enabled.get(),
            "sub_enabled": self.sub_enabled.get(),
            "mul_enabled": self.mul_enabled.get(),
            "add_min": self.add_min.get(),
            "add_max": self.add_max.get(),
            "add_carry": self.add_carry.get(),
            "sub_min": self.sub_min.get(),
            "sub_max": self.sub_max.get(),
            "sub_borrow": self.sub_borrow.get(),
            "mul_a_min": self.mul_a_min.get(),
            "mul_a_max": self.mul_a_max.get(),
            "mul_b_min": self.mul_b_min.get(),
            "mul_b_max": self.mul_b_max.get(),
            "total_count": total,
        }

    def _refresh_preview(self):
        params = self._get_params()
        # Generate a small batch for preview
        preview_params = dict(params)
        preview_params["total_count"] = 10
        problems = generator.generate_problems(preview_params)

        for i in range(10):
            if i < len(problems):
                p = problems[i]
                self.preview_vars[i].set(f"{p['a']} {p['op']} {p['b']} =")
            else:
                self.preview_vars[i].set("")

    # ── Generate ───────────────────────────────────────────

    def _show_toast(self, title, message, is_error=False):
        """Show a popup that auto-closes after 2 seconds."""
        win = tk.Toplevel(self.root)
        win.title(title)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        # Position in center of parent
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

    def _generate(self):
        params = self._get_params()
        problems = generator.generate_problems(params)

        if not problems:
            self._show_toast("提示", "请至少选择一种题型。", is_error=True)
            return

        output_path = self.output_dir.get()
        if not os.path.isdir(output_path):
            self._show_toast("错误", f"输出目录不存在:\n{output_path}", is_error=True)
            return

        # Increment count
        new_count = config.increment_count()
        self.count = new_count
        self.count_label.configure(text=f"第 {new_count} 次")

        # Save params
        save_params = dict(params)
        save_params["difficulty"] = self.difficulty.get()
        config.save_last_params(save_params)
        config.save_output_dir(output_path)

        # Write docx
        try:
            full_path = docx_writer.write_docx(problems, output_path, new_count)
            self._show_toast("生成成功", "文件已保存")
        except Exception as e:
            self._show_toast("生成失败", str(e), is_error=True)

    def _print(self):
        params = self._get_params()
        problems = generator.generate_problems(params)

        if not problems:
            self._show_toast("提示", "请至少选择一种题型。", is_error=True)
            return

        # Increment count
        new_count = config.increment_count()
        self.count = new_count
        self.count_label.configure(text=f"第 {new_count} 次")

        # Save params
        save_params = dict(params)
        save_params["difficulty"] = self.difficulty.get()
        config.save_last_params(save_params)

        # Save to output dir and print
        output_path = self.output_dir.get()
        if not os.path.isdir(output_path):
            output_path = tempfile.gettempdir()

        try:
            full_path = docx_writer.write_docx(problems, output_path, new_count)
            config.save_output_dir(output_path)
            os.startfile(full_path, "print")
            self._show_toast("打印", "已发送到打印机")
        except Exception as e:
            self._show_toast("打印失败", str(e), is_error=True)
