# -*- coding: utf-8 -*-
import ctypes
import json
import os
import queue
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

from main import AutoFisher, enable_dpi_awareness

CONFIG_FILE = "config.json"


enable_dpi_awareness()


def get_screen_center():
    user32 = ctypes.windll.user32
    return user32.GetSystemMetrics(0) // 2, user32.GetSystemMetrics(1) // 2


class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


def get_cursor_position():
    point = POINT()
    ctypes.windll.user32.GetCursorPos(ctypes.byref(point))
    return point.x, point.y


def load_config():
    with open(CONFIG_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_config(config):
    with open(CONFIG_FILE, "w", encoding="utf-8") as file:
        json.dump(config, file, ensure_ascii=False, indent=2)


TEXTS = {
    "zh": {
        "title": "暗黑4 自动钓鱼配置",
        "drag_hint": "拖拽鼠标框定检测范围，松开完成，Esc 取消",
        "preview_pos": "位置预览",
        "config_title": "自动钓鱼可视化配置",
        "config_desc": "配置、启动、停止都在这个窗口里完成；检测范围支持全屏蒙层拖拽框选。",
        "exit_hotkey": "退出热键",
        "reel_key": "收杆按键",
        "cast_wait": "抛竿等待时间",
        "catch_wait": "收杆后等待时间",
        "cast_x": "抛线按钮偏移 X",
        "cast_y": "抛线按钮偏移 Y",
        "threshold": "识别阈值",
        "region_x": "检测区域偏移 X",
        "region_y": "检测区域偏移 Y",
        "region_w": "检测区域宽度",
        "region_h": "检测区域高度",
        "show_debug": "显示识别调试窗口",
        "save_cfg": "保存配置",
        "reload_cfg": "重新加载",
        "sel_region": "框选检测范围",
        "cap_cast": "记录当前鼠标为抛线点",
        "prev_cast": "预览抛线点",
        "prev_region": "预览检测框",
        "cur_summary": "当前说明",
        "dpi_hint": "如果 Windows 缩放不是 100%，程序会先启用 DPI 感知，确保记录坐标、点击坐标和检测区域使用同一套屏幕像素。可以先用“预览抛线点”和“预览检测框”核对位置。",
        "runtime_ctrl": "运行控制",
        "cur_status": "当前状态",
        "status_idle": "未启动",
        "status_starting": "启动中",
        "status_running": "运行中",
        "status_stopped": "已停止",
        "status_failed": "运行失败",
        "start": "启动钓鱼",
        "stop": "停止钓鱼",
        "clear_logs": "清空日志",
        "open_cfg": "打开 config.json",
        "switch_lang": "English",
        "err_save": "保存失败",
        "err_save_msg": "有数值字段格式不正确，请检查后再保存。",
        "succ_save": "保存成功",
        "succ_save_msg": "配置已写入 config.json",
        "err_sel": "无法框选",
        "err_sel_msg": "请先修正界面里的数值字段。",
        "cap_msg_title": "记录鼠标位置",
        "cap_msg": "点击“是”后有 3 秒准备时间。请切回游戏，打开轮盘，并把鼠标停在“投掷钓线”按钮中心。",
        "err_prev": "无法预览",
        "prev_cast_msg": "抛线点击位置预览，2.5 秒后自动关闭",
        "prev_region_msg": "检测区域预览，2.5 秒后自动关闭",
        "run_already": "正在运行",
        "run_already_msg": "钓鱼程序已经在运行中。",
        "log_stop_req": "已请求停止钓鱼程序。",
    },
    "en": {
        "title": "Diablo IV Auto Fishing Config",
        "drag_hint": "Drag to select detection area, release to confirm, Esc to cancel",
        "preview_pos": "Position Preview",
        "config_title": "Visual Auto Fishing Config",
        "config_desc": "Configure, start and stop from this window. Drag over the screen to select regions.",
        "exit_hotkey": "Exit Hotkey",
        "reel_key": "Reel-in Key",
        "cast_wait": "Cast Wait",
        "catch_wait": "Catch Wait",
        "cast_x": "Cast Offset X",
        "cast_y": "Cast Offset Y",
        "threshold": "Threshold",
        "region_x": "Region Offset X",
        "region_y": "Region Offset Y",
        "region_w": "Region Width",
        "region_h": "Region Height",
        "show_debug": "Show Debug Window",
        "save_cfg": "Save",
        "reload_cfg": "Reload",
        "sel_region": "Select Region",
        "cap_cast": "Capture Cast Point",
        "prev_cast": "Preview Cast Point",
        "prev_region": "Preview Region",
        "cur_summary": "Current Summary",
        "dpi_hint": "If Windows scaling isn't 100%, DPI awareness enables to align detection and click coordinates. Use Previews to verify.",
        "runtime_ctrl": "Runtime Control",
        "cur_status": "Status",
        "status_idle": "Idle",
        "status_starting": "Starting",
        "status_running": "Running",
        "status_stopped": "Stopped",
        "status_failed": "Failed",
        "start": "Start",
        "stop": "Stop",
        "clear_logs": "Clear Logs",
        "open_cfg": "Open config.json",
        "switch_lang": "中文",
        "err_save": "Save Failed",
        "err_save_msg": "Some numeric fields are invalid.",
        "succ_save": "Saved",
        "succ_save_msg": "Config saved to config.json",
        "err_sel": "Cannot Select",
        "err_sel_msg": "Fix invalid numeric fields first.",
        "cap_msg_title": "Capture Mouse Pos",
        "cap_msg": "After clicking Yes, you have 3s to switch to the game, open the wheel, and place cursor on Cast button center.",
        "err_prev": "Cannot Preview",
        "prev_cast_msg": "Cast preview auto closes in 2.5s",
        "prev_region_msg": "Region preview auto closes in 2.5s",
        "run_already": "Already Running",
        "run_already_msg": "Fishing bot is already running.",
        "log_stop_req": "Stop requested.",
    }
}


class RegionSelector:
    def __init__(self, app, initial_rect, on_selected, lang="zh"):
        self.app = app
        self.on_selected = on_selected
        self.start_x = None
        self.start_y = None
        self.rect_id = None
        t = TEXTS[lang]

        self.window = tk.Toplevel(app)
        self.window.attributes("-fullscreen", True)
        self.window.attributes("-topmost", True)
        self.window.attributes("-alpha", 0.35)
        self.window.overrideredirect(True)
        self.window.configure(bg="#101010")

        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        self.canvas = tk.Canvas(
            self.window,
            width=screen_width,
            height=screen_height,
            highlightthickness=0,
            bg="#101010",
            cursor="crosshair",
        )
        self.canvas.pack(fill="both", expand=True)
        self.canvas.create_rectangle(0, 0, screen_width, 48, fill="#111111", outline="")
        self.canvas.create_text(
            18,
            24,
            anchor="w",
            fill="#ffffff",
            text=t["drag_hint"],
            font=("Microsoft YaHei UI", 14, "bold"),
        )

        if initial_rect is not None:
            left, top, right, bottom = initial_rect
            self.rect_id = self.canvas.create_rectangle(
                left,
                top,
                right,
                bottom,
                outline="#00ff88",
                width=3,
                dash=(8, 6),
            )

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.window.bind("<Escape>", self.on_cancel)

    def on_press(self, event):
        self.start_x = event.x
        self.start_y = event.y
        if self.rect_id is not None:
            self.canvas.delete(self.rect_id)
        self.rect_id = self.canvas.create_rectangle(event.x, event.y, event.x, event.y, outline="#ff4d4f", width=3)

    def on_drag(self, event):
        if self.rect_id is None:
            return
        self.canvas.coords(self.rect_id, self.start_x, self.start_y, event.x, event.y)

    def on_release(self, event):
        left = min(self.start_x, event.x)
        top = min(self.start_y, event.y)
        right = max(self.start_x, event.x)
        bottom = max(self.start_y, event.y)
        width = right - left
        height = bottom - top

        self.window.destroy()
        self.app.deiconify()
        self.app.lift()

        if width < 10 or height < 10:
            return

        self.on_selected(left, top, width, height)

    def on_cancel(self, _event):
        self.window.destroy()
        self.app.deiconify()
        self.app.lift()


class PreviewOverlay:
    def __init__(self, app, rect=None, point=None, label_text="", duration_ms=2500):
        self.app = app
        self.window = tk.Toplevel(app)
        self.window.attributes("-fullscreen", True)
        self.window.attributes("-topmost", True)
        self.window.attributes("-alpha", 0.35)
        self.window.overrideredirect(True)
        self.window.configure(bg="#101010")

        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        canvas = tk.Canvas(
            self.window,
            width=screen_width,
            height=screen_height,
            highlightthickness=0,
            bg="#101010",
        )
        canvas.pack(fill="both", expand=True)
        canvas.create_rectangle(0, 0, screen_width, 48, fill="#111111", outline="")
        canvas.create_text(
            18,
            24,
            anchor="w",
            fill="#ffffff",
            text=label_text,
            font=("Microsoft YaHei UI", 14, "bold"),
        )

        if rect is not None:
            left, top, right, bottom = rect
            canvas.create_rectangle(left, top, right, bottom, outline="#00ff88", width=4, dash=(10, 6))
            canvas.create_text(left + 8, max(60, top - 18), anchor="w", fill="#00ff88", text=f"({left}, {top}) -> ({right}, {bottom})")

        if point is not None:
            x_pos, y_pos = point
            size = 14
            canvas.create_oval(x_pos - size, y_pos - size, x_pos + size, y_pos + size, outline="#ff4d4f", width=4)
            canvas.create_line(x_pos - 24, y_pos, x_pos + 24, y_pos, fill="#ff4d4f", width=3)
            canvas.create_line(x_pos, y_pos - 24, x_pos, y_pos + 24, fill="#ff4d4f", width=3)
            canvas.create_text(x_pos + 20, y_pos - 20, anchor="w", fill="#ff4d4f", text=f"({x_pos}, {y_pos})")

        self.window.after(duration_ms, self.window.destroy)
        self.window.bind("<Escape>", lambda _event: self.window.destroy())


class ConfigApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.geometry("900x860")
        self.minsize(760, 620)

        self.config_data = load_config()
        self.lang = self.config_data.get("language", "zh")
        self.center_x, self.center_y = get_screen_center()
        self.runner = None
        self.runner_thread = None
        self.log_queue = queue.Queue()

        self.exit_var = tk.StringVar()
        self.reel_in_var = tk.StringVar()
        self.cast_wait_var = tk.StringVar()
        self.catch_wait_var = tk.StringVar()
        self.cast_offset_x_var = tk.StringVar()
        self.cast_offset_y_var = tk.StringVar()
        self.threshold_var = tk.StringVar()
        self.region_offset_x_var = tk.StringVar()
        self.region_offset_y_var = tk.StringVar()
        self.region_width_var = tk.StringVar()
        self.region_height_var = tk.StringVar()
        self.show_debug_var = tk.BooleanVar()
        self.region_summary_var = tk.StringVar()
        self.cast_summary_var = tk.StringVar()
        self.status_var = tk.StringVar()

        self.outer_frame = None
        self.rebuild_ui()
        
        self.after(100, self.process_log_queue)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def toggle_lang(self):
        self.lang = "en" if self.lang == "zh" else "zh"
        self.config_data["language"] = self.lang
        save_config(self.config_data)
        self.rebuild_ui()

    def rebuild_ui(self):
        if self.outer_frame:
            self.outer_frame.destroy()
            
        t = TEXTS[self.lang]
        self.title(t["title"])
        self.status_var.set(t["status_idle"])

        self.outer_frame = ttk.Frame(self)
        self.outer_frame.pack(fill="both", expand=True)
        self.outer_frame.columnconfigure(0, weight=1)
        self.outer_frame.rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(self.outer_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.outer_frame, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        container = ttk.Frame(self.canvas, padding=16)
        self.canvas_window = self.canvas.create_window((0, 0), window=container, anchor="nw")
        container.bind("<Configure>", self.on_container_configure)
        self.canvas.bind("<Configure>", self.on_canvas_configure)
        self.bind_all("<MouseWheel>", self.on_mousewheel)

        container.columnconfigure(1, weight=1)

        top_bar = ttk.Frame(container)
        top_bar.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 12))
        top_bar.columnconfigure(0, weight=1)
        
        title_lbl = ttk.Label(top_bar, text=t["config_title"], font=("Microsoft YaHei UI", 18, "bold"))
        title_lbl.grid(row=0, column=0, sticky="w")
        
        lang_btn = ttk.Button(top_bar, text=t["switch_lang"], command=self.toggle_lang)
        lang_btn.grid(row=0, column=1, sticky="e")

        hint = ttk.Label(container, text=t["config_desc"])
        hint.grid(row=1, column=0, columnspan=3, sticky="w", pady=(0, 16))

        row = 2
        row = self.add_entry(container, row, t["exit_hotkey"], self.exit_var)
        row = self.add_entry(container, row, t["reel_key"], self.reel_in_var)
        row = self.add_entry(container, row, t["cast_wait"], self.cast_wait_var)
        row = self.add_entry(container, row, t["catch_wait"], self.catch_wait_var)
        row = self.add_entry(container, row, t["cast_x"], self.cast_offset_x_var)
        row = self.add_entry(container, row, t["cast_y"], self.cast_offset_y_var)
        row = self.add_entry(container, row, t["threshold"], self.threshold_var)
        row = self.add_entry(container, row, t["region_x"], self.region_offset_x_var)
        row = self.add_entry(container, row, t["region_y"], self.region_offset_y_var)
        row = self.add_entry(container, row, t["region_w"], self.region_width_var)
        row = self.add_entry(container, row, t["region_h"], self.region_height_var)

        ttk.Checkbutton(container, text=t["show_debug"], variable=self.show_debug_var).grid(
            row=row,
            column=0,
            columnspan=3,
            sticky="w",
            pady=(8, 12),
        )
        row += 1

        actions = ttk.Frame(container)
        actions.grid(row=row, column=0, columnspan=3, sticky="ew", pady=(4, 12))
        actions.columnconfigure((0, 1, 2), weight=1)

        ttk.Button(actions, text=t["save_cfg"], command=self.save_from_form).grid(row=0, column=0, padx=(0, 8), sticky="ew")
        ttk.Button(actions, text=t["reload_cfg"], command=self.reload_form).grid(row=0, column=1, padx=8, sticky="ew")
        ttk.Button(actions, text=t["sel_region"], command=self.select_region).grid(row=0, column=2, padx=8, sticky="ew")
        ttk.Button(actions, text=t["cap_cast"], command=self.capture_cast_point).grid(row=1, column=0, padx=(0, 8), pady=(8, 0), sticky="ew")
        ttk.Button(actions, text=t["prev_cast"], command=self.preview_cast_point).grid(row=1, column=1, padx=8, pady=(8, 0), sticky="ew")
        ttk.Button(actions, text=t["prev_region"], command=self.preview_detection_region).grid(row=1, column=2, padx=(8, 0), pady=(8, 0), sticky="ew")

        row += 1

        summaries = ttk.LabelFrame(container, text=t["cur_summary"], padding=12)
        summaries.grid(row=row, column=0, columnspan=3, sticky="nsew")
        summaries.columnconfigure(0, weight=1)

        ttk.Label(summaries, textvariable=self.region_summary_var, justify="left", wraplength=680).grid(
            row=0,
            column=0,
            sticky="w",
            pady=(0, 10),
        )
        ttk.Label(summaries, textvariable=self.cast_summary_var, justify="left", wraplength=680).grid(
            row=1,
            column=0,
            sticky="w",
            pady=(0, 10),
        )
        ttk.Label(
            summaries,
            text=t["dpi_hint"],
            wraplength=680,
            justify="left",
        ).grid(row=2, column=0, sticky="w")

        row += 1

        runtime = ttk.LabelFrame(container, text=t["runtime_ctrl"], padding=12)
        runtime.grid(row=row, column=0, columnspan=3, sticky="nsew", pady=(16, 0))
        runtime.columnconfigure(1, weight=1)
        container.rowconfigure(row, weight=1)

        ttk.Label(runtime, text=t["cur_status"]).grid(row=0, column=0, sticky="w")
        ttk.Label(runtime, textvariable=self.status_var).grid(row=0, column=1, sticky="w")

        runtime_actions = ttk.Frame(runtime)
        runtime_actions.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(12, 12))
        runtime_actions.columnconfigure((0, 1, 2), weight=1)
        ttk.Button(runtime_actions, text=t["save_cfg"], command=self.save_from_form).grid(row=0, column=0, padx=(0, 8), sticky="ew")
        ttk.Button(runtime_actions, text=t["start"], command=self.start_fishing).grid(row=0, column=1, padx=8, sticky="ew")
        ttk.Button(runtime_actions, text=t["stop"], command=self.stop_fishing).grid(row=0, column=2, padx=(8, 0), sticky="ew")

        self.log_text = scrolledtext.ScrolledText(runtime, height=16, state="disabled", font=("Consolas", 10))
        self.log_text.grid(row=2, column=0, columnspan=2, sticky="nsew")
        runtime.rowconfigure(2, weight=1)

        row += 1

        footer = ttk.Frame(container)
        footer.grid(row=row, column=0, columnspan=3, sticky="ew", pady=(16, 0))
        footer.columnconfigure((0, 1), weight=1)
        ttk.Button(footer, text=t["clear_logs"], command=self.clear_logs).grid(row=0, column=0, padx=(0, 8), sticky="ew")
        ttk.Button(footer, text=t["open_cfg"], command=self.open_config_file).grid(row=0, column=1, padx=(8, 0), sticky="ew")

        self.load_into_form()

    def on_container_configure(self, _event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def on_canvas_configure(self, event):
        self.canvas.itemconfigure(self.canvas_window, width=event.width)

    def on_mousewheel(self, event):
        if self.canvas.winfo_exists():
            self.canvas.yview_scroll(int(-event.delta / 120), "units")

    def add_entry(self, parent, row, label, variable):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=4)
        ttk.Entry(parent, textvariable=variable).grid(row=row, column=1, columnspan=2, sticky="ew", pady=4)
        return row + 1

    def load_into_form(self):
        config = self.config_data
        self.exit_var.set(config["hotkeys"]["exit"])
        self.reel_in_var.set(config["hotkeys"]["reel_in"])
        self.cast_wait_var.set(str(config["delays"]["cast_wait_time"]))
        self.catch_wait_var.set(str(config["delays"]["catch_wait_time"]))
        self.cast_offset_x_var.set(str(config["cast_button"]["offset_x"]))
        self.cast_offset_y_var.set(str(config["cast_button"]["offset_y"]))
        self.threshold_var.set(str(config["detection"]["threshold"]))
        self.region_offset_x_var.set(str(config["detection"]["region_offset_x"]))
        self.region_offset_y_var.set(str(config["detection"]["region_offset_y"]))
        self.region_width_var.set(str(config["detection"]["region_width"]))
        self.region_height_var.set(str(config["detection"]["region_height"]))
        self.show_debug_var.set(bool(config["detection"]["show_debug_window"]))
        self.refresh_summaries()

    def refresh_summaries(self):
        offset_x = int(self.region_offset_x_var.get())
        offset_y = int(self.region_offset_y_var.get())
        width = int(self.region_width_var.get())
        height = int(self.region_height_var.get())
        left = self.center_x + offset_x
        top = self.center_y + offset_y
        right = left + width
        bottom = top + height

        cast_x = self.center_x + int(self.cast_offset_x_var.get())
        cast_y = self.center_y + int(self.cast_offset_y_var.get())

        if self.lang == "en":
            self.region_summary_var.set(
                f"Region Absolute: Top-Left ({left}, {top})  Bottom-Right ({right}, {bottom})\n"
                f"Center Offset: ({offset_x}, {offset_y}), Size: {width} x {height}"
            )
            self.cast_summary_var.set(
                f"Cast Absolute Coordinates: ({cast_x}, {cast_y})\n"
                f"Center Offset: ({self.cast_offset_x_var.get()}, {self.cast_offset_y_var.get()})"
            )
        else:
            self.region_summary_var.set(
                f"检测范围绝对坐标: 左上 ({left}, {top})  右下 ({right}, {bottom})\n"
                f"相对屏幕中心偏移: ({offset_x}, {offset_y})，尺寸: {width} x {height}"
            )
            self.cast_summary_var.set(
                f"抛线点击绝对坐标: ({cast_x}, {cast_y})\n"
                f"相对屏幕中心偏移: ({self.cast_offset_x_var.get()}, {self.cast_offset_y_var.get()})"
            )

    def build_config_from_form(self):
        return {
            "language": self.lang,
            "hotkeys": {
                "exit": self.exit_var.get().strip(),
                "reel_in": self.reel_in_var.get().strip(),
            },
            "delays": {
                "cast_wait_time": float(self.cast_wait_var.get().strip()),
                "catch_wait_time": float(self.catch_wait_var.get().strip()),
            },
            "cast_button": {
                "offset_x": int(self.cast_offset_x_var.get().strip()),
                "offset_y": int(self.cast_offset_y_var.get().strip()),
            },
            "detection": {
                "threshold": float(self.threshold_var.get().strip()),
                "region_offset_x": int(self.region_offset_x_var.get().strip()),
                "region_offset_y": int(self.region_offset_y_var.get().strip()),
                "region_width": int(self.region_width_var.get().strip()),
                "region_height": int(self.region_height_var.get().strip()),
                "show_debug_window": self.show_debug_var.get(),
            },
        }

    def save_from_form(self):
        t = TEXTS[self.lang]
        try:
            self.config_data = self.build_config_from_form()
            save_config(self.config_data)
            self.refresh_summaries()
        except ValueError:
            messagebox.showerror(t["err_save"], t["err_save_msg"])
            return

        messagebox.showinfo(t["succ_save"], t["succ_save_msg"])

    def reload_form(self):
        self.config_data = load_config()
        self.lang = self.config_data.get("language", "zh")
        self.rebuild_ui()

    def select_region(self):
        t = TEXTS[self.lang]
        try:
            self.save_without_message()
        except ValueError:
            messagebox.showerror(t["err_sel"], t["err_sel_msg"])
            return

        initial_rect = self.get_absolute_region_rect()
        self.withdraw()
        self.update()
        RegionSelector(self, initial_rect, self.apply_selected_region, self.lang)

    def apply_selected_region(self, left, top, width, height):
        self.region_offset_x_var.set(str(left - self.center_x))
        self.region_offset_y_var.set(str(top - self.center_y))
        self.region_width_var.set(str(width))
        self.region_height_var.set(str(height))
        self.refresh_summaries()
        self.save_from_form()

    def capture_cast_point(self):
        t = TEXTS[self.lang]
        if not messagebox.askyesno(t["cap_msg_title"], t["cap_msg"]):
            return
        self.withdraw()
        self.after(3000, self.finish_capture_cast_point)

    def finish_capture_cast_point(self):
        x_pos, y_pos = get_cursor_position()
        self.deiconify()
        self.lift()
        self.cast_offset_x_var.set(str(x_pos - self.center_x))
        self.cast_offset_y_var.set(str(y_pos - self.center_y))
        self.refresh_summaries()
        self.save_from_form()

    def get_absolute_region_rect(self):
        left = self.center_x + int(self.region_offset_x_var.get())
        top = self.center_y + int(self.region_offset_y_var.get())
        right = left + int(self.region_width_var.get())
        bottom = top + int(self.region_height_var.get())
        return left, top, right, bottom

    def get_absolute_cast_point(self):
        x_pos = self.center_x + int(self.cast_offset_x_var.get())
        y_pos = self.center_y + int(self.cast_offset_y_var.get())
        return x_pos, y_pos

    def preview_cast_point(self):
        t = TEXTS[self.lang]
        try:
            self.save_without_message()
            point = self.get_absolute_cast_point()
        except ValueError:
            messagebox.showerror(t["err_prev"], t["err_sel_msg"])
            return

        self.withdraw()
        self.update()
        overlay = PreviewOverlay(self, point=point, label_text=t["prev_cast_msg"])
        overlay.window.wait_window()
        self.deiconify()
        self.lift()

    def preview_detection_region(self):
        t = TEXTS[self.lang]
        try:
            self.save_without_message()
            rect = self.get_absolute_region_rect()
        except ValueError:
            messagebox.showerror(t["err_prev"], t["err_sel_msg"])
            return

        self.withdraw()
        self.update()
        overlay = PreviewOverlay(self, rect=rect, label_text=t["prev_region_msg"])
        overlay.window.wait_window()
        self.deiconify()
        self.lift()

    def save_without_message(self):
        self.config_data = self.build_config_from_form()
        save_config(self.config_data)
        self.refresh_summaries()

    def log_message(self, message):
        self.log_queue.put(("log", message))

    def update_status(self, message):
        self.log_queue.put(("status", message))

    def process_log_queue(self):
        while True:
            try:
                kind, payload = self.log_queue.get_nowait()
            except queue.Empty:
                break

            if kind == "log":
                self.log_text.configure(state="normal")
                self.log_text.insert("end", payload + "\n")
                self.log_text.see("end")
                self.log_text.configure(state="disabled")
            elif kind == "status":
                self.status_var.set(payload)

        self.after(100, self.process_log_queue)

    def clear_logs(self):
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

    def start_fishing(self):
        t = TEXTS[self.lang]
        try:
            self.save_without_message()
        except ValueError:
            messagebox.showerror(t["err_sel"], t["err_sel_msg"])
            return

        if self.runner_thread is not None and self.runner_thread.is_alive():
            messagebox.showinfo(t["run_already"], t["run_already_msg"])
            return

        self.clear_logs()
        self.status_var.set(t["status_starting"])
        self.runner = AutoFisher(config=self.config_data, log_callback=self.log_message, status_callback=self.update_status)
        self.runner.lang = self.lang
        self.runner_thread = threading.Thread(target=self.run_fisher_thread, daemon=True)
        self.runner_thread.start()

    def run_fisher_thread(self):
        t = TEXTS[self.lang]
        try:
            self.runner.run()
        except Exception as exc:
            self.log_message(f"Run failed: {exc}")
            self.update_status(t["status_failed"])

    def stop_fishing(self):
        t = TEXTS[self.lang]
        if self.runner is None or not self.runner.running:
            self.status_var.set(t["status_idle"])
            return

        self.runner.stop()
        self.log_message(t["log_stop_req"])

    def on_close(self):
        self.unbind_all("<MouseWheel>")
        if self.runner is not None and self.runner.running:
            self.runner.stop()
        self.destroy()

    def open_config_file(self):
        os.startfile(os.path.abspath(CONFIG_FILE))


if __name__ == "__main__":
    app = ConfigApp()
    app.mainloop()
