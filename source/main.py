import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import json
import os
from datetime import datetime, timedelta, date
import threading
import time

class ModernButton(tk.Canvas):
    def __init__(self, parent, text, command=None, width=100, height=30,
                 bg="#4a5568", fg="white", hover_bg="#2d3748", **kwargs):
        super().__init__(parent, width=width, height=height,
                        highlightthickness=0, **kwargs)
        self.command = command
        self.bg = bg
        self.fg = fg
        self.hover_bg = hover_bg
        self.rect = self.create_rectangle(0, 0, width, height,
                                        fill=bg, outline="")
        self.text = self.create_text(width//2, height//2, text=text,
                                   fill=fg, font=('Segoe UI', 10))
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Button-1>", self.on_click)

    def on_enter(self, e):
        self.itemconfig(self.rect, fill=self.hover_bg)

    def on_leave(self, e):
        self.itemconfig(self.rect, fill=self.bg)

    def on_click(self, e):
        if self.command:
            self.command()

    def config(self, **kwargs):
        if 'text' in kwargs:
            self.itemconfig(self.text, text=kwargs['text'])
        if 'bg' in kwargs:
            self.bg = kwargs['bg']
            self.itemconfig(self.rect, fill=self.bg)
        if 'fg' in kwargs:
            self.fg = kwargs['fg']
            self.itemconfig(self.text, fill=self.fg)
        if 'hover_bg' in kwargs:
            self.hover_bg = kwargs['hover_bg']

class ModernEntry(tk.Frame):
    def __init__(self, parent, placeholder="", width=200, height=30, **kwargs):
        super().__init__(parent, width=width, height=height, **kwargs)
        self.placeholder = placeholder
        self.placeholder_active = True
        self.canvas = tk.Canvas(self, width=width, height=height,
                               highlightthickness=0, bg="#f8f9fa")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.border = self.canvas.create_rectangle(1, 1, width-1, height-1,
                                                 outline="#e2e8f0", width=1)
        self.text = self.canvas.create_text(10, height//2, text=placeholder,
                                          anchor="w", fill="#a0aec0",
                                          font=('Segoe UI', 10))
        self.entry = tk.Entry(self, border=0, font=('Segoe UI', 10),
                             bg="#f8f9fa", fg="#2d3748")
        self.entry.place(x=8, y=height//2-10, width=width-16, height=20)
        self.entry.bind("<FocusIn>", self.on_focus_in)
        self.entry.bind("<FocusOut>", self.on_focus_out)
        self.entry.bind("<KeyRelease>", self.on_key_release)

    def on_focus_in(self, e):
        if self.placeholder_active:
            self.entry.delete(0, tk.END)
            self.canvas.itemconfig(self.text, text="", fill="#2d3748")
            self.placeholder_active = False
        else:
            self.entry.select_range(0, tk.END)

    def on_focus_out(self, e):
        if not self.entry.get():
            self.canvas.itemconfig(self.text, text=self.placeholder, fill="#a0aec0")
            self.placeholder_active = True

    def on_key_release(self, e):
        if self.entry.get():
            self.canvas.itemconfig(self.text, text="", fill="#2d3748")

    def get(self):
        return self.entry.get()

    def delete(self, start, end):
        self.entry.delete(start, end)

    def insert(self, index, text):
        self.entry.insert(index, text)
        self.on_key_release(None)
        self.placeholder_active = False

    def bind(self, sequence, func):
        self.entry.bind(sequence, func)

class ModernComboBox(tk.Frame):
    def __init__(self, parent, values, width=200, height=30, **kwargs):
        super().__init__(parent, width=width, height=height, **kwargs)
        self.values = values
        self.selected = tk.StringVar(value=values[0] if values else "")
        self.canvas = tk.Canvas(self, width=width, height=height,
                               highlightthickness=0, bg="#f8f9fa")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.border = self.canvas.create_rectangle(1, 1, width-1, height-1,
                                                 outline="#e2e8f0", width=1)
        self.text = self.canvas.create_text(10, height//2, text=values[0] if values else "",
                                          anchor="w", fill="#2d3748",
                                          font=('Segoe UI', 10))
        self.arrow = self.canvas.create_polygon(
            width-15, height//2-3, width-5, height//2-3, width-10, height//2+3,
            fill="#a0aec0"
        )
        self.canvas.bind("<Button-1>", self.toggle_menu)
        self.canvas.bind("<Enter>", self.on_enter)
        self.canvas.bind("<Leave>", self.on_leave)
        self.menu_window = None

    def on_enter(self, e):
        self.canvas.config(cursor="hand2")

    def on_leave(self, e):
        self.canvas.config(cursor="")

    def toggle_menu(self, e):
        if self.menu_window:
            self.hide_menu()
        else:
            self.show_menu()

    def show_menu(self):
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height()
        self.menu_window = tk.Toplevel(self)
        self.menu_window.overrideredirect(True)
        self.menu_window.geometry(f"{self.winfo_width()}x{len(self.values)*30}+{x}+{y}")
        self.menu_window.attributes('-topmost', True)
        self.menu_window.configure(bg="#f8f9fa")
        for i, value in enumerate(self.values):
            item_frame = tk.Frame(self.menu_window, bg="#f8f9fa", height=30)
            item_frame.pack(fill=tk.X, pady=0)
            item_label = tk.Label(
                item_frame,
                text=value,
                font=('Segoe UI', 10),
                bg="#f8f9fa",
                fg="#2d3748",
                anchor="w",
                padx=10
            )
            item_label.pack(fill=tk.X, expand=True)
            item_label.bind("<Enter>", lambda e, f=item_frame: f.config(bg="#e2e8f0"))
            item_label.bind("<Leave>", lambda e, f=item_frame: f.config(bg="#f8f9fa"))
            item_label.bind("<Button-1>", lambda e, v=value: self.select_value(v))
        self.menu_window.bind("<FocusOut>", lambda e: self.hide_menu())
        self.menu_window.focus_set()

    def hide_menu(self):
        if self.menu_window:
            self.menu_window.destroy()
            self.menu_window = None

    def select_value(self, value):
        self.selected.set(value)
        self.canvas.itemconfig(self.text, text=value)
        self.hide_menu()

    def get(self):
        return self.selected.get()

class DatebaseManager:
    def __init__(self):
        self.data_file = "datebase_data.json"
        self.config_file = "config.json"
        self.schemes_file = "color_schemes.json"
        self.config = self.load_config()
        self.data = self.load_data()
        self.color_schemes = self.load_color_schemes()
        self.is_dark_mode = self.config.get("dark_mode", True)
        self.language_mode = self.config.get("language", 0)
        self.current_scheme_index = self.config.get("scheme_index", 0)
        self.window_size = self.config.get("window_size", (800, 500))
        self.window_position = self.config.get("window_position", None)
        self.fullscreen = self.config.get("fullscreen", False)
        self.pre_fullscreen_geometry = self.config.get("pre_fullscreen_geometry", f"{self.window_size[0]}x{self.window_size[1]}")
        self.privacy_mode = self.config.get("privacy_mode", False)
        self.root = tk.Tk()
        self.root.title("Datebase")
        self.apply_theme_and_scheme()
        self.root.configure(bg=self.colors["bg"])
        self.root.geometry(f"{self.window_size[0]}x{self.window_size[1]}")
        self.root.minsize(800, 600)
        self.root.overrideredirect(True)
        try:
            self.root.iconbitmap("datebase_icon.ico")
        except:
            pass
        self.root.bind('<F4>', self.emergency_close)
        self.root.bind('<F11>', self.toggle_fullscreen)
        self.root.bind('<Control-h>', self.show_help)
        self.root.bind('<Control-H>', self.show_help)
        self.root.bind('<Control-n>', self.add_from_simple_mode)
        self.root.bind('<Control-N>', self.add_from_simple_mode)
        self.root.bind('<Control-r>', self.toggle_theme)
        self.root.bind('<Control-R>', self.toggle_theme)
        self.root.bind('<Control-l>', self.toggle_language)
        self.root.bind('<Control-L>', self.toggle_language)
        self.root.bind('<Delete>', self.delete_selected_item)
        self.root.bind('<Control-d>', self.delete_selected_item)
        self.root.bind('<Control-D>', self.delete_selected_item)
        self.root.bind('<Control-u>', self.edit_selected_item)
        self.root.bind('<Control-U>', self.edit_selected_item)
        self.root.bind('<Control-p>', self.toggle_privacy_mode)
        self.root.bind('<Control-P>', self.toggle_privacy_mode)
        self.current_index = 0
        self.item_height = 100
        self.item_padding = 10
        self.top_boundary = None
        self.bottom_boundary = None
        self.help_window = None
        self.selected_item = None
        self.selected_item_name = None
        self.context_menu = None
        self.delete_pending = False
        self.delete_warning_label = None
        self.view_window = None
        self.create_main_interface()
        if self.fullscreen:
            self.root.after(100, self.toggle_fullscreen)

    def load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"加载配置时出错: {e}")
                return {}
        return {}

    def save_config(self):
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump({
                    "dark_mode": self.is_dark_mode,
                    "language": self.language_mode,
                    "scheme_index": self.current_scheme_index,
                    "window_size": (max(800, self.root.winfo_width()), max(600, self.root.winfo_height())),
                    "window_position": (self.root.winfo_x(), self.root.winfo_y()),
                    "fullscreen": self.fullscreen,
                    "pre_fullscreen_geometry": self.pre_fullscreen_geometry,
                    "privacy_mode": self.privacy_mode
                }, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置时出错: {e}")

    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"加载数据时出错: {e}")
                return {}
        return {}

    def save_data(self):
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存数据时出错: {e}")

    def load_color_schemes(self):
        default_schemes = {
            "蓝色(Blue)": {
                "light": {
                    "bg": "#ffffff", "fg": "#2d3748", "title_fg": "#2d3748",
                    "border": "#e2e8f0", "highlight": "#5e72e4", "button_hover": "#e2e8f0",
                    "today_bg": "#fee2e2", "today_fg": "#dc2626", "today_border": "#fecaca",
                    "tomorrow_bg": "#fed7aa", "tomorrow_fg": "#ea580c", "tomorrow_border": "#fdba74",
                    "week_bg": "#bbf7d0", "week_fg": "#16a34a", "week_border": "#86efac",
                    "future_bg": "#e0e7ff", "future_fg": "#3730a3", "future_border": "#c7d2fe"
                },
                "dark": {
                    "bg": "#1a202c", "fg": "#e2e8f0", "title_fg": "#f7fafc",
                    "border": "#4a5568", "highlight": "#818cf8", "button_hover": "#2d3748",
                    "today_bg": "#7f1d1d", "today_fg": "#fca5a5", "today_border": "#ef4444",
                    "tomorrow_bg": "#9a3412", "tomorrow_fg": "#fdba74", "tomorrow_border": "#f97316",
                    "week_bg": "#166534", "week_fg": "#4ade80", "week_border": "#22c55e",
                    "future_bg": "#312e81", "future_fg": "#818cf8", "future_border": "#6366f1"
                }
            },
            "绿色(Green)": {
                "light": {
                    "bg": "#f0fdf4", "fg": "#14532d", "title_fg": "#052e16",
                    "border": "#bbf7d0", "highlight": "#16a34a", "button_hover": "#dcfce7",
                    "today_bg": "#fee2e2", "today_fg": "#dc2626", "today_border": "#ef4444",
                    "tomorrow_bg": "#fed7aa", "tomorrow_fg": "#ea580c", "tomorrow_border": "#f97316",
                    "week_bg": "#bbf7d0", "week_fg": "#15803d", "week_border": "#22c55e",
                    "future_bg": "#dbeafe", "future_fg": "#1d4ed8", "future_border": "#3b82f6"
                },
                "dark": {
                    "bg": "#14532d", "fg": "#dcfce7", "title_fg": "#f0fdf4",
                    "border": "#052e16", "highlight": "#4ade80", "button_hover": "#14532d",
                    "today_bg": "#7f1d1d", "today_fg": "#fecaca", "today_border": "#ef4444",
                    "tomorrow_bg": "#9a3412", "tomorrow_fg": "#fdba74", "tomorrow_border": "#f97316",
                    "week_bg": "#166534", "week_fg": "#86efac", "week_border": "#22c55e",
                    "future_bg": "#1e3a8a", "future_fg": "#818cf8", "future_border": "#6366f1"
                }
            },
            "橙色(Orange)": {
                "light": {
                    "bg": "#fff7ed", "fg": "#9a3412", "title_fg": "#7c2d12",
                    "border": "#fed7aa", "highlight": "#f97316", "button_hover": "#fed7aa",
                    "today_bg": "#fee2e2", "today_fg": "#dc2626", "today_border": "#ef4444",
                    "tomorrow_bg": "#fed7aa", "tomorrow_fg": "#ea580c", "tomorrow_border": "#f97316",
                    "week_bg": "#fef3c7", "week_fg": "#ca8a04", "week_border": "#facc15",
                    "future_bg": "#ffe4e6", "future_fg": "#e11d48", "future_border": "#fb7185"
                },
                "dark": {
                    "bg": "#7c2d12", "fg": "#fed7aa", "title_fg": "#fff7ed",
                    "border": "#9a3412", "highlight": "#fdba74", "button_hover": "#7c2d12",
                    "today_bg": "#7f1d1d", "today_fg": "#fecaca", "today_border": "#ef4444",
                    "tomorrow_bg": "#9a3412", "tomorrow_fg": "#fdba74", "tomorrow_border": "#f97316",
                    "week_bg": "#854d0e", "week_fg": "#fde047", "week_border": "#facc15",
                    "future_bg": "#831843", "future_fg": "#f9a8d4", "future_border": "#f472b6"
                }
            },
            "紫色(Purple)": {
                "light": {
                    "bg": "#faf5ff", "fg": "#5b21b6", "title_fg": "#4c1d95",
                    "border": "#ddd6fe", "highlight": "#8b5cf6", "button_hover": "#e9d5ff",
                    "today_bg": "#fee2e2", "today_fg": "#dc2626", "today_border": "#ef4444",
                    "tomorrow_bg": "#e9d5ff", "tomorrow_fg": "#9333ea", "tomorrow_border": "#a855f7",
                    "week_bg": "#c7d2fe", "week_fg": "#3730a3", "week_border": "#818cf8",
                    "future_bg": "#ddd6fe", "future_fg": "#6d28d9", "future_border": "#a78bfa"
                },
                "dark": {
                    "bg": "#1e1b4b", "fg": "#ddd6fe", "title_fg": "#faf5ff",
                    "border": "#312e81", "highlight": "#a78bfa", "button_hover": "#1e1b4b",
                    "today_bg": "#7f1d1d", "today_fg": "#fecaca", "today_border": "#ef4444",
                    "tomorrow_bg": "#701a75", "tomorrow_fg": "#f0abfc", "tomorrow_border": "#d946ef",
                    "week_bg": "#1e3a8a", "week_fg": "#93c5fd", "week_border": "#3b82f6",
                    "future_bg": "#4c1d95", "future_fg": "#a78bfa", "future_border": "#8b5cf6"
                }
            }
        }
        if os.path.exists(self.schemes_file):
            try:
                with open(self.schemes_file, 'r', encoding='utf-8') as f:
                    loaded_schemes = json.load(f)
                    default_schemes.update(loaded_schemes)
            except Exception as e:
                print(f"加载颜色方案时出错: {e}")
        return default_schemes

    def save_color_schemes(self):
        try:
            with open(self.schemes_file, 'w', encoding='utf-8') as f:
                json.dump(self.color_schemes, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存颜色方案时出错: {e}")

    def apply_theme_and_scheme(self):
        scheme_name = list(self.color_schemes.keys())[self.current_scheme_index]
        scheme = self.color_schemes[scheme_name]
        if self.is_dark_mode:
            self.colors = scheme["dark"]
        else:
            self.colors = scheme["light"]

    def toggle_theme(self, event=None):
        self.is_dark_mode = not self.is_dark_mode
        self.apply_theme_and_scheme()
        self.animate_theme_change()
        self.save_config()

    def animate_theme_change(self):
        def animate():
            steps = 20
            delay = 0.01
            current_colors = self.get_current_colors()
            target_colors = self.colors
            color_deltas = {}
            for key in current_colors:
                if key in target_colors:
                    current_rgb = self.hex_to_rgb(current_colors[key])
                    target_rgb = self.hex_to_rgb(target_colors[key])
                    delta = tuple((t - c) / steps for c, t in zip(current_rgb, target_rgb))
                    color_deltas[key] = delta
                else:
                    color_deltas[key] = (0, 0, 0)
            for step in range(steps):
                time.sleep(delay)
                intermediate_colors = {}
                for key in current_colors:
                    if key in target_colors:
                        current_rgb = self.hex_to_rgb(current_colors[key])
                        delta = color_deltas[key]
                        new_rgb = tuple(int(c + d * (step + 1)) for c, d in zip(current_rgb, delta))
                        intermediate_colors[key] = self.rgb_to_hex(new_rgb)
                    else:
                        intermediate_colors[key] = current_colors[key]
                self.root.after(0, self.update_colors, intermediate_colors)
            self.root.after(0, self.update_colors, target_colors)
            self.root.after(0, self.refresh_ui_components)
        threading.Thread(target=animate, daemon=True).start()

    def get_current_colors(self):
        return self.colors.copy()

    def hex_to_rgb(self, hex_color):
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    def rgb_to_hex(self, rgb_color):
        return '#{:02x}{:02x}{:02x}'.format(rgb_color[0], rgb_color[1], rgb_color[2])

    def update_colors(self, colors):
        self.root.configure(bg=colors["bg"])
        if hasattr(self, 'main_frame') and self.main_frame.winfo_exists():
            self.main_frame.configure(bg=colors["bg"], highlightbackground=colors["border"])
        if hasattr(self, 'title_bar_widgets'):
             for widget in self.title_bar_widgets:
                 if isinstance(widget, (tk.Label, tk.Button)) and widget.winfo_exists():
                     widget.configure(bg=colors["bg"], fg=colors["title_fg"] if isinstance(widget, tk.Label) and widget.cget("text") == "📅 Datebase" else colors["fg"])
                 elif widget.winfo_exists():
                     widget.configure(bg=colors["bg"])
        if hasattr(self, 'canvas') and self.canvas.winfo_exists():
            self.canvas.configure(bg=colors["bg"])
        if hasattr(self, 'scrollable_frame') and self.scrollable_frame.winfo_exists():
            self.scrollable_frame.configure(bg=colors["bg"])
        if hasattr(self, 'top_boundary') and self.top_boundary.winfo_exists():
            self.top_boundary.configure(bg=self.darken_color(colors["bg"], 20))
        if hasattr(self, 'bottom_boundary') and self.bottom_boundary.winfo_exists():
            self.bottom_boundary.configure(bg=self.darken_color(colors["bg"], 20))

    def refresh_ui_components(self):
        self.update_colors(self.colors)
        self.refresh_upcoming_dates()

    def toggle_language(self, event=None):
        self.language_mode = 1 - self.language_mode
        self.save_config()
        self.refresh_ui_components()

    def cycle_scheme(self, event=None):
        self.current_scheme_index = (self.current_scheme_index + 1) % len(self.color_schemes)
        self.apply_theme_and_scheme()
        self.refresh_ui_components()
        self.save_config()

    def refresh_ui(self):
        self.create_main_interface()

    def save_data_and_refresh(self):
        self.save_data()
        self.refresh_upcoming_dates()

    def toggle_privacy_mode(self, event=None):
        self.privacy_mode = not self.privacy_mode
        self.save_config()
        self.refresh_upcoming_dates()
        if hasattr(self, 'privacy_btn'):
            self.privacy_btn.config(text="👁")

    def mask_text(self, text):
        if len(text) <= 1:
            return text
        return text[0] + '*' * (len(text) - 1)

    def create_main_interface(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        self.apply_theme_and_scheme()
        self.main_frame = tk.Frame(
            self.root,
            bg=self.colors["bg"],
            highlightthickness=1,
            highlightbackground=self.colors["border"]
        )
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.create_title_bar()
        content_frame = tk.Frame(self.main_frame, bg=self.colors["bg"])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=10)
        self.top_boundary = tk.Frame(
            content_frame,
            height=3,
            bg=self.darken_color(self.colors["bg"], 20)
        )
        self.top_boundary.pack(side=tk.TOP, fill=tk.X)
        self.canvas = tk.Canvas(
            content_frame,
            bg=self.colors["bg"],
            highlightthickness=0
        )
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.bottom_boundary = tk.Frame(
            content_frame,
            height=3,
            bg=self.darken_color(self.colors["bg"], 20)
        )
        self.bottom_boundary.pack(side=tk.BOTTOM, fill=tk.X)
        self.scrollable_frame = tk.Frame(self.canvas, bg=self.colors["bg"])
        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw"
        )
        self.canvas.bind("<Configure>", self.on_canvas_configure)
        self.scrollable_frame.bind("<Configure>", self.on_frame_configure)
        self.canvas.bind_all("<MouseWheel>", self.on_mousewheel)
        self.canvas.bind("<Button-4>", self.on_mousewheel)
        self.canvas.bind("<Button-5>", self.on_mousewheel)
        self.refresh_upcoming_dates()
        if self.window_position and not self.fullscreen:
            self.root.geometry(f"{self.window_size[0]}x{self.window_size[1]}+{self.window_position[0]}+{self.window_position[1]}")
        else:
            self.root.update_idletasks()
            width = max(800, self.root.winfo_width())
            height = max(600, self.root.winfo_height())
            x = (self.root.winfo_screenwidth() // 2) - (width // 2)
            y = (self.root.winfo_screenheight() // 2) - (height // 2)
            self.root.geometry(f"{width}x{height}+{x}+{y}")
            self.window_position = (x, y)
            self.window_size = (width, height)
            self.save_config()
        self.create_context_menu()

    def create_title_bar(self):
        self.title_bar_widgets = []
        title_bar = tk.Frame(
            self.main_frame,
            bg=self.colors["bg"],
            height=30,
            highlightthickness=0,
            highlightbackground=self.colors["border"]
        )
        title_bar.pack(fill=tk.X, padx=0, pady=(0, 10))
        title_bar.pack_propagate(False)
        self.title_bar_widgets.append(title_bar)
        title_label = tk.Label(
            title_bar,
            text="📅 Datebase",
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["title_fg"]
        )
        title_label.pack(side=tk.LEFT, padx=10)
        self.title_bar_widgets.append(title_label)
        control_frame = tk.Frame(title_bar, bg=self.colors["bg"])
        control_frame.pack(side=tk.RIGHT, padx=5)
        self.title_bar_widgets.append(control_frame)
        self.privacy_btn = tk.Label(
            control_frame,
            text="👁",
            font=('Segoe UI Symbol', 12),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            cursor="hand2",
            padx=5
        )
        self.privacy_btn.pack(side=tk.LEFT)
        self.privacy_btn.bind("<Button-1>", self.toggle_privacy_mode)
        self.privacy_btn.bind("<Enter>", lambda e: self.privacy_btn.configure(bg=self.colors["button_hover"]))
        self.privacy_btn.bind("<Leave>", lambda e: self.privacy_btn.configure(bg=self.colors["bg"]))
        self.title_bar_widgets.append(self.privacy_btn)
        theme_btn = tk.Label(
            control_frame,
            text="🌓",
            font=('Segoe UI Symbol', 12),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            cursor="hand2",
            padx=5
        )
        theme_btn.pack(side=tk.LEFT)
        theme_btn.bind("<Button-1>", self.toggle_theme)
        theme_btn.bind("<Enter>", lambda e: theme_btn.configure(bg=self.colors["button_hover"]))
        theme_btn.bind("<Leave>", lambda e: theme_btn.configure(bg=self.colors["bg"]))
        self.title_bar_widgets.append(theme_btn)
        lang_btn = tk.Label(
            control_frame,
            text="语言(language)",
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            cursor="hand2",
            padx=5
            )
        lang_btn.pack(side=tk.LEFT)
        lang_btn.bind("<Button-1>", self.toggle_language)
        lang_btn.bind("<Enter>", lambda e: lang_btn.configure(bg=self.colors["button_hover"]))
        lang_btn.bind("<Leave>", lambda e: lang_btn.configure(bg=self.colors["bg"]))
        self.title_bar_widgets.append(lang_btn)
        minimize_btn = tk.Label(
            control_frame,
            text="—",
            font=('Segoe UI', 12),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            cursor="hand2",
            padx=8
        )
        minimize_btn.pack(side=tk.LEFT)
        minimize_btn.bind("<Button-1>", self.minimize_window)
        minimize_btn.bind("<Enter>", lambda e: minimize_btn.configure(bg=self.colors["button_hover"]))
        minimize_btn.bind("<Leave>", lambda e: minimize_btn.configure(bg=self.colors["bg"]))
        self.title_bar_widgets.append(minimize_btn)
        close_btn = tk.Label(
            control_frame,
            text="×",
            font=('Segoe UI', 14),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            cursor="hand2",
            padx=8
        )
        close_btn.pack(side=tk.LEFT)
        close_btn.bind("<Button-1>", self.close_window)
        close_btn.bind("<Enter>", lambda e: close_btn.configure(bg="#ff4444", fg="white"))
        close_btn.bind("<Leave>", lambda e: close_btn.configure(bg=self.colors["bg"], fg=self.colors["fg"]))
        self.title_bar_widgets.append(close_btn)
        title_bar.bind("<ButtonPress-1>", self.on_title_press)
        title_bar.bind("<B1-Motion>", self.on_title_motion)
        title_label.bind("<ButtonPress-1>", self.on_title_press)
        title_label.bind("<B1-Motion>", self.on_title_motion)

    def darken_color(self, color, amount):
        if color.startswith('#'):
            color = color[1:]
        r, g, b = int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)
        r = max(0, r - amount)
        g = max(0, g - amount)
        b = max(0, b - amount)
        return f"#{r:02x}{g:02x}{b:02x}"

    def lighten_color(self, color, amount):
        if color.startswith('#'):
            color = color[1:]
        r, g, b = int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)
        r = min(255, r + amount)
        g = min(255, g + amount)
        b = min(255, b + amount)
        return f"#{r:02x}{g:02x}{b:02x}"

    def on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)
        self.update_boundary_indicators()

    def on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.update_boundary_indicators()

    def on_mousewheel(self, event):
        try:
            focused_widget = self.root.focus_get()
            if focused_widget and hasattr(focused_widget, 'winfo_toplevel'):
                 toplevel = focused_widget.winfo_toplevel()
                 if toplevel == self.root:
                     pass
                 else:
                     return
            else:
                pass
        except:
            pass
        if event.num == 4 or event.delta > 0:
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5 or event.delta < 0:
            self.canvas.yview_scroll(1, "units")
        self.update_boundary_indicators()

    def update_boundary_indicators(self):
        _, y0 = self.canvas.yview()
        if y0 <= 0:
            self.top_boundary.config(bg=self.colors["bg"])
        else:
            self.top_boundary.config(bg=self.darken_color(self.colors["bg"], 20))
        _, y1 = self.canvas.yview()
        if y1 >= 1:
            self.bottom_boundary.config(bg=self.colors["bg"])
        else:
            self.bottom_boundary.config(bg=self.darken_color(self.colors["bg"], 20))

    def on_title_press(self, event):
        self.x = event.x
        self.y = event.y

    def on_title_motion(self, event):
        deltax = event.x - self.x
        deltay = event.y - self.y
        x = self.root.winfo_x() + deltax
        y = self.root.winfo_y() + deltay
        self.root.geometry(f"+{x}+{y}")
        self.window_position = (x, y)
        self.save_config()

    def minimize_window(self, event=None):
        if self.fullscreen:
            self.toggle_fullscreen()
        self.root.iconify()

    def close_window(self, event=None):
        self.save_config()
        self.root.destroy()

    def emergency_close(self, event=None):
        print("Emergency close triggered by F4")
        self.root.destroy()

    def toggle_fullscreen(self, event=None):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.pre_fullscreen_geometry = f"{self.root.winfo_width()}x{self.root.winfo_height()}+{self.root.winfo_x()}+{self.root.winfo_y()}"
            self.root.overrideredirect(False)
            self.root.attributes("-fullscreen", True)
        else:
            self.root.attributes("-fullscreen", False)
            self.root.overrideredirect(True)
            self.root.geometry(self.pre_fullscreen_geometry)
        self.save_config()

    def show_help(self, event=None):
        if self.help_window:
            try:
                self.help_window.lift()
                self.help_window.focus_force()
                return
            except:
                self.help_window = None
        self.create_help_window()

    def create_help_window(self):
        self.help_window = tk.Toplevel(self.root)
        help_win = self.help_window
        help_win.title("帮助")
        help_win.geometry("500x500")
        help_win.configure(bg=self.colors["bg"])
        help_win.overrideredirect(True)
        help_win.attributes('-topmost', True)
        x = self.root.winfo_x() + (self.root.winfo_width() - 500) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 500) // 2
        help_win.geometry(f"500x500+{x}+{y}")
        main_frame = tk.Frame(
            help_win,
            bg=self.colors["bg"],
            highlightthickness=1,
            highlightbackground=self.colors["border"]
        )
        main_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        title_bar = tk.Frame(main_frame, bg=self.colors["bg"], height=30)
        title_bar.pack(fill=tk.X)
        title_bar.pack_propagate(False)
        title_label = tk.Label(
            title_bar,
            text="帮助",
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["title_fg"]
        )
        title_label.pack(side=tk.LEFT, padx=10)
        close_btn = tk.Label(
            title_bar,
            text="×",
            font=('Segoe UI', 14),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            cursor="hand2",
            padx=8
        )
        close_btn.pack(side=tk.RIGHT)
        close_btn.bind("<Button-1>", lambda e: help_win.destroy())
        close_btn.bind("<Enter>", lambda e: close_btn.configure(bg="#ff4444", fg="white"))
        close_btn.bind("<Leave>", lambda e: close_btn.configure(bg=self.colors["bg"], fg=self.colors["fg"]))
        content_frame = tk.Frame(main_frame, bg=self.colors["bg"])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        help_text = scrolledtext.ScrolledText(
            content_frame,
            wrap=tk.WORD,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            relief=tk.FLAT,
            highlightthickness=0
        )
        help_text.pack(fill=tk.BOTH, expand=True)
        help_text.vbar.configure(width=0)
        if self.language_mode == 0:
            help_content = """关于 Datebase
开发者：Momster，保留所有权利。
基本操作:
- 点击左上角的 + 按钮添加新日期
- 双击日期条目可以查看详细信息
- 使用鼠标滚轮或触摸板上下滚动查看所有日期
- 右键点击日期条目可以打开、编辑或删除
快捷键:
- F4: 紧急关闭程序 (最高优先级)
- F11: 切换全屏模式
- Ctrl+H: 打开帮助窗口
- Ctrl+R: 切换深色/浅色模式
- Ctrl+L: 切换中英文
- Ctrl+N: 添加新日期
- Delete 或 Ctrl+D: 删除选中日期 (需要二次确认)
- Ctrl+U: 编辑选中日期
- Ctrl+P: 切换隐私模式
日期格式:
- 支持 MM-DD 格式 (如: 12-25)
- 支持 YYYY-MM-DD 格式 (如: 2023-12-25)
颜色方案:
- 每个日期条目可以分配不同的颜色方案
- 点击主题按钮可以切换整体颜色方案
- 深色/浅色模式会自动切换
其他功能:
- 程序会自动保存窗口位置和大小
- 配置和日期数据会自动保存
- 支持无边框窗口，可拖动标题栏移动窗口
提示:
- 距离今天的日期会用不同颜色标识
- 今天的日期会特别突出显示
- 明天和一周内的日期也会有不同的视觉提示
"""
        else:
            help_content = """About Datebase
Developer: Momster, all rights reserved.
Basic Operations:
- Click the + button on top left to add new date
- Double click date items to view details
- Use mouse wheel or touchpad to scroll up/down
- Right-click date items to open, edit or delete
Shortcut Keys:
- F4: Emergency close (Highest priority)
- F11: Toggle fullscreen
- Ctrl+H: Open help window
- Ctrl+R: Toggle dark/light mode
- Ctrl+L: Toggle language
- Ctrl+N: Add new date
- Delete or Ctrl+D: Delete selected date (Requires confirmation)
- Ctrl+U: Edit selected date
- Ctrl+P: Toggle privacy mode
Date Formats:
- MM-DD format supported (e.g.: 12-25)
- YYYY-MM-DD format supported (e.g.: 2023-12-25)
Color Schemes:
- Each date item can have different color scheme
- Click theme button to change overall color scheme
- Dark/light mode switches automatically
Other Features:
- Window position and size are saved automatically
- Config and date data are saved automatically
- Borderless window supported, drag title bar to move
Tips:
- Dates relative to today are color coded
- Today's date is highlighted specially
- Tomorrow and within week dates have different visual cues
"""
        help_text.insert(tk.END, help_content)
        help_text.config(state=tk.DISABLED)

        size_frame = tk.Frame(content_frame, bg=self.colors["bg"])
        size_frame.pack(fill=tk.X, pady=(10, 0))

        size_label_text = "窗口尺寸:" if self.language_mode == 0 else "Window Size:"
        size_label = tk.Label(
            size_frame,
            text=size_label_text,
            font=('Segoe UI', 10, 'bold'),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            anchor="w"
        )
        size_label.pack(fill=tk.X, pady=(0, 5))

        size_input_frame = tk.Frame(size_frame, bg=self.colors["bg"])
        size_input_frame.pack(fill=tk.X)

        width_label_text = "宽:" if self.language_mode == 0 else "W:"
        width_label = tk.Label(
            size_input_frame,
            text=width_label_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"]
        )
        width_label.pack(side=tk.LEFT)

        self.width_entry = ModernEntry(
            size_input_frame,
            placeholder=str(self.root.winfo_width()),
            width=80,
            height=30
        )
        self.width_entry.pack(side=tk.LEFT, padx=(5, 10))
        self.width_entry.insert(0, str(self.root.winfo_width()))

        height_label_text = "高:" if self.language_mode == 0 else "H:"
        height_label = tk.Label(
            size_input_frame,
            text=height_label_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"]
        )
        height_label.pack(side=tk.LEFT)

        self.height_entry = ModernEntry(
            size_input_frame,
            placeholder=str(self.root.winfo_height()),
            width=80,
            height=30
        )
        self.height_entry.pack(side=tk.LEFT, padx=(5, 10))
        self.height_entry.insert(0, str(self.root.winfo_height()))

        apply_text = "应用尺寸" if self.language_mode == 0 else "Apply Size"
        apply_btn = ModernButton(
            size_input_frame,
            text=apply_text,
            command=self.apply_window_size,
            width=100,
            height=30,
            bg=self.colors["highlight"],
            fg="white",
            hover_bg=self.darken_color(self.colors["highlight"], 20)
        )
        apply_btn.pack(side=tk.LEFT, padx=(10, 0))

        title_bar.bind("<ButtonPress-1>", lambda e: self.on_dialog_title_press(e, help_win))
        title_bar.bind("<B1-Motion>", lambda e: self.on_dialog_title_motion(e, help_win))
        title_label.bind("<ButtonPress-1>", lambda e: self.on_dialog_title_press(e, help_win))
        title_label.bind("<B1-Motion>", lambda e: self.on_dialog_title_motion(e, help_win))
        help_win.protocol("WM_DELETE_WINDOW", lambda: help_win.destroy())
        help_win.bind("<Escape>", lambda e: help_win.destroy())
        help_win.grab_set()
        help_win.focus_set()

    def apply_window_size(self):
        try:
            new_width = int(self.width_entry.get().strip())
            new_height = int(self.height_entry.get().strip())
            if new_width < 800 or new_height < 600:
                error_text = "窗口尺寸不能小于 800x600!" if self.language_mode == 0 else "Window size cannot be less than 800x600!"
                messagebox.showerror("错误", error_text, parent=self.help_window)
                return
            self.root.geometry(f"{new_width}x{new_height}")
            self.window_size = (new_width, new_height)
            self.save_config()
        except ValueError:
            error_text = "请输入有效的数字!" if self.language_mode == 0 else "Please enter valid numbers!"
            messagebox.showerror("错误", error_text, parent=self.help_window)

    def on_dialog_title_press(self, event, window):
        self.dialog_x = event.x
        self.dialog_y = event.y

    def on_dialog_title_motion(self, event, window):
        deltax = event.x - self.dialog_x
        deltay = event.y - self.dialog_y
        x = window.winfo_x() + deltax
        y = window.winfo_y() + deltay
        window.geometry(f"+{x}+{y}")

    def add_from_simple_mode(self, event=None):
        dialog = tk.Toplevel(self.root)
        dialog.title("添加日期")
        dialog.geometry("400x450")
        dialog.configure(bg=self.colors["bg"])
        dialog.overrideredirect(True)
        dialog.attributes('-topmost', True)
        x = self.root.winfo_x() + (self.root.winfo_width() - 400) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 450) // 2
        dialog.geometry(f"400x450+{x}+{y}")
        main_frame = tk.Frame(
            dialog,
            bg=self.colors["bg"],
            highlightthickness=1,
            highlightbackground=self.colors["border"]
        )
        main_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        title_bar = tk.Frame(main_frame, bg=self.colors["bg"], height=30)
        title_bar.pack(fill=tk.X)
        title_bar.pack_propagate(False)
        title_text = "添加日期" if self.language_mode == 0 else "Add Date"
        title_label = tk.Label(
            title_bar,
            text=title_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["title_fg"]
        )
        title_label.pack(side=tk.LEFT, padx=10)
        close_btn = tk.Label(
            title_bar,
            text="×",
            font=('Segoe UI', 14),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            cursor="hand2",
            padx=8
        )
        close_btn.pack(side=tk.RIGHT)
        close_btn.bind("<Button-1>", lambda e: dialog.destroy())
        close_btn.bind("<Enter>", lambda e: close_btn.configure(bg="#ff4444", fg="white"))
        close_btn.bind("<Leave>", lambda e: close_btn.configure(bg=self.colors["bg"], fg=self.colors["fg"]))
        content_frame = tk.Frame(main_frame, bg=self.colors["bg"])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        name_label_text = "名称:" if self.language_mode == 0 else "Name:"
        name_label = tk.Label(
            content_frame,
            text=name_label_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            anchor="w"
        )
        name_label.pack(fill=tk.X, pady=(0, 5))
        name_entry = ModernEntry(
            content_frame,
            placeholder="输入名称" if self.language_mode == 0 else "Enter name",
            width=360,
            height=35
        )
        name_entry.pack(fill=tk.X, pady=(0, 15))
        date_label_text = "日期 (MM-DD 或 YYYY-MM-DD):" if self.language_mode == 0 else "Date (MM-DD or YYYY-MM-DD):"
        date_label = tk.Label(
            content_frame,
            text=date_label_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            anchor="w"
        )
        date_label.pack(fill=tk.X, pady=(0, 5))
        date_entry = ModernEntry(
            content_frame,
            placeholder="例如: 12-25 或 2023-12-25" if self.language_mode == 0 else "e.g.: 12-25 or 2023-12-25",
            width=360,
            height=35
        )
        date_entry.pack(fill=tk.X, pady=(0, 15))
        note_label_text = "备注:" if self.language_mode == 0 else "Note:"
        note_label = tk.Label(
            content_frame,
            text=note_label_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            anchor="w"
        )
        note_label.pack(fill=tk.X, pady=(0, 5))
        note_entry = ModernEntry(
            content_frame,
            placeholder="输入备注 (可选)" if self.language_mode == 0 else "Enter note (optional)",
            width=360,
            height=35
        )
        note_entry.pack(fill=tk.X, pady=(0, 15))
        scheme_label_text = "颜色方案:" if self.language_mode == 0 else "Color Scheme:"
        scheme_label = tk.Label(
            content_frame,
            text=scheme_label_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            anchor="w"
        )
        scheme_label.pack(fill=tk.X, pady=(0, 5))
        scheme_combo = ModernComboBox(
            content_frame,
            values=list(self.color_schemes.keys()),
            width=360,
            height=35
        )
        scheme_combo.pack(fill=tk.X, pady=(0, 20))
        button_frame = tk.Frame(content_frame, bg=self.colors["bg"])
        button_frame.pack(fill=tk.X, pady=(20, 0))
        def save_entry():
            name = name_entry.get().strip()
            date_str = date_entry.get().strip()
            note_str = note_entry.get().strip()
            scheme_name = scheme_combo.get()
            if not name:
                error_text = "请输入名称！" if self.language_mode == 0 else "Please enter a name!"
                messagebox.showerror("错误", error_text, parent=dialog)
                return
            if name in self.data:
                error_text = f"名称 '{name}' 已存在！" if self.language_mode == 0 else f"Name '{name}' already exists!"
                messagebox.showerror("错误", error_text, parent=dialog)
                return
            if not date_str:
                error_text = "请输入日期！" if self.language_mode == 0 else "Please enter a date!"
                messagebox.showerror("错误", error_text, parent=dialog)
                return
            if not self.validate_date(date_str):
                error_text = "日期格式不正确！ 请使用 MM-DD 或 YYYY-MM-DD 格式。" if self.language_mode == 0 else "Invalid date format! Please use MM-DD or YYYY-MM-DD format."
                messagebox.showerror("错误", error_text, parent=dialog)
                return
            self.data[name] = {"date": date_str, "scheme": scheme_name, "note": note_str}
            self.save_data_and_refresh()
            dialog.destroy()
        cancel_text = "取消" if self.language_mode == 0 else "Cancel"
        save_text = "保存" if self.language_mode == 0 else "Save"
        cancel_btn = ModernButton(
            button_frame,
            text=cancel_text,
            command=dialog.destroy,
            width=100,
            height=35,
            bg="#e2e8f0",
            fg="#4a5568",
            hover_bg="#cbd5e0"
        )
        cancel_btn.pack(side=tk.RIGHT, padx=(10, 0))
        save_btn = ModernButton(
            button_frame,
            text=save_text,
            command=save_entry,
            width=100,
            height=35,
            bg=self.colors["highlight"],
            fg="white",
            hover_bg=self.darken_color(self.colors["highlight"], 20)
        )
        save_btn.pack(side=tk.RIGHT)
        name_entry.bind('<Return>', lambda e: date_entry.entry.focus())
        date_entry.bind('<Return>', lambda e: note_entry.entry.focus())
        note_entry.bind('<Return>', lambda e: save_entry())
        title_bar.bind("<ButtonPress-1>", lambda e: self.on_dialog_title_press(e, dialog))
        title_bar.bind("<B1-Motion>", lambda e: self.on_dialog_title_motion(e, dialog))
        title_label.bind("<ButtonPress-1>", lambda e: self.on_dialog_title_press(e, dialog))
        title_label.bind("<B1-Motion>", lambda e: self.on_dialog_title_motion(e, dialog))
        dialog.bind("<Escape>", lambda e: dialog.destroy())
        dialog.grab_set()
        dialog.focus_set()
        name_entry.entry.focus()

    def refresh_upcoming_dates(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.create_add_item(self.scrollable_frame)
        upcoming_dates = self.get_upcoming_dates()
        if not upcoming_dates:
            self.create_empty_placeholder(self.scrollable_frame)
        else:
            for i, (name, date_info) in enumerate(upcoming_dates):
                date_str = date_info["date"]
                scheme_name = date_info.get("scheme", list(self.color_schemes.keys())[0])
                days_until = self.calculate_days_until(date_str)
                display_name = self.mask_text(name) if self.privacy_mode else name
                self.create_date_item(self.scrollable_frame, display_name, date_str, days_until, scheme_name)
        self.scrollable_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.update_boundary_indicators()

    def create_add_item(self, parent):
        add_frame = tk.Frame(
            parent,
            height=self.item_height,
            bg=self.colors["bg"],
            highlightbackground=self.colors["border"],
            highlightthickness=1
        )
        add_frame.pack(fill=tk.X, pady=(0, self.item_padding))
        add_frame.pack_propagate(False)
        add_frame.bind("<Button-1>", self.add_from_simple_mode)
        add_label = tk.Label(
            add_frame,
            text="＋ 添加新日期" if self.language_mode == 0 else "＋ Add New Date",
            font=('Segoe UI', 12),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            cursor="hand2"
        )
        add_label.pack(expand=True)
        add_label.bind("<Button-1>", self.add_from_simple_mode)

    def create_empty_placeholder(self, parent):
        placeholder_frame = tk.Frame(
            parent,
            height=self.item_height,
            bg=self.colors["bg"],
            highlightbackground=self.colors["border"],
            highlightthickness=1
        )
        placeholder_frame.pack(fill=tk.X, pady=(0, self.item_padding))
        placeholder_frame.pack_propagate(False)
        placeholder_text = "暂无日期 点击上方'添加新日期'按钮" if self.language_mode == 0 else "No dates yet. Click 'Add New Date' above"
        placeholder_label = tk.Label(
            placeholder_frame,
            text=placeholder_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            justify=tk.CENTER
        )
        placeholder_label.pack(expand=True)

    def create_date_item(self, parent, name, date_str, days_until, scheme_name):
        item_scheme = self.color_schemes.get(scheme_name, self.color_schemes[list(self.color_schemes.keys())[0]])
        item_colors = item_scheme["dark"] if self.is_dark_mode else item_scheme["light"]
        if days_until == 0:
            bg_color = item_colors["today_bg"]
            text_color = item_colors["today_fg"]
            border_color = item_colors["today_border"]
            emoji = "🎉"
            status_text = "今天" if self.language_mode == 0 else "Today"
        elif days_until == 1:
            bg_color = item_colors["tomorrow_bg"]
            text_color = item_colors["tomorrow_fg"]
            border_color = item_colors["tomorrow_border"]
            emoji = "⏰"
            status_text = "明天" if self.language_mode == 0 else "Tomorrow"
        elif days_until <= 7:
            bg_color = item_colors["week_bg"]
            text_color = item_colors["week_fg"]
            border_color = item_colors["week_border"]
            emoji = "📅"
            status_text = f"{days_until}天后" if self.language_mode == 0 else f"In {days_until} days"
        else:
            bg_color = item_colors["future_bg"]
            text_color = item_colors["future_fg"]
            border_color = item_colors["future_border"]
            emoji = "📌"
            weeks = days_until // 7
            days = days_until % 7
            if weeks > 0 and days > 0:
                status_text = f"{weeks}周{days}天后" if self.language_mode == 0 else f"In {weeks} weeks {days} days"
            elif weeks > 0:
                status_text = f"{weeks}周后" if self.language_mode == 0 else f"In {weeks} weeks"
            else:
                status_text = f"{days_until}天后" if self.language_mode == 0 else f"In {days_until} days"
        item_frame = tk.Frame(
            parent,
            height=self.item_height,
            bg=bg_color,
            highlightbackground=border_color,
            highlightthickness=1
        )
        item_frame.pack(fill=tk.X, pady=(0, self.item_padding))
        item_frame.pack_propagate(False)
        item_frame.bind("<Double-Button-1>", lambda e, n=name: self.view_date_details(n))
        item_frame.bind("<Button-1>", lambda e, n=name, f=item_frame: self.select_item(n, f))
        item_frame.bind("<Button-3>", lambda e, n=name: self.show_context_menu(e, n))
        content_frame = tk.Frame(item_frame, bg=bg_color)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        top_frame = tk.Frame(content_frame, bg=bg_color)
        top_frame.pack(fill=tk.X, pady=(0, 5))
        name_label = tk.Label(
            top_frame,
            text=name,
            font=('Segoe UI', 14, 'bold'),
            bg=bg_color,
            fg=text_color,
            anchor='w'
        )
        name_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        name_label.bind("<Double-Button-1>", lambda e, n=name: self.view_date_details(n))
        name_label.bind("<Button-1>", lambda e, n=name, f=item_frame: self.select_item(n, f))
        name_label.bind("<Button-3>", lambda e, n=name: self.show_context_menu(e, n))
        status_label = tk.Label(
            top_frame,
            text=status_text,
            font=('Segoe UI', 10),
            bg=bg_color,
            fg=text_color
        )
        status_label.pack(side=tk.RIGHT)
        status_label.bind("<Double-Button-1>", lambda e, n=name: self.view_date_details(n))
        status_label.bind("<Button-1>", lambda e, n=name, f=item_frame: self.select_item(n, f))
        status_label.bind("<Button-3>", lambda e, n=name: self.show_context_menu(e, n))
        middle_frame = tk.Frame(content_frame, bg=bg_color)
        middle_frame.pack(fill=tk.X, pady=(0, 5))
        date_label = tk.Label(
            middle_frame,
            text=date_str,
            font=('Segoe UI', 12),
            bg=bg_color,
            fg=text_color,
            anchor='w'
        )
        date_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        date_label.bind("<Double-Button-1>", lambda e, n=name: self.view_date_details(n))
        date_label.bind("<Button-1>", lambda e, n=name, f=item_frame: self.select_item(n, f))
        date_label.bind("<Button-3>", lambda e, n=name: self.show_context_menu(e, n))
        emoji_label = tk.Label(
            middle_frame,
            text=emoji,
            font=('Segoe UI Emoji', 16),
            bg=bg_color,
            fg=text_color
        )
        emoji_label.pack(side=tk.RIGHT)
        emoji_label.bind("<Double-Button-1>", lambda e, n=name: self.view_date_details(n))
        emoji_label.bind("<Button-1>", lambda e, n=name, f=item_frame: self.select_item(n, f))
        emoji_label.bind("<Button-3>", lambda e, n=name: self.show_context_menu(e, n))

    def select_item(self, name, frame):
        if self.selected_item and self.selected_item.winfo_exists():
            item_name = self.selected_item_name
            if item_name and item_name in self.data:
                scheme_name = self.data[item_name].get("scheme", list(self.color_schemes.keys())[0])
                item_scheme = self.color_schemes.get(scheme_name, self.color_schemes[list(self.color_schemes.keys())[0]])
                item_colors = item_scheme["dark"] if self.is_dark_mode else item_scheme["light"]
                days_until = self.calculate_days_until(self.data[item_name]["date"])
                if days_until == 0:
                    bg_color = item_colors["today_bg"]
                    border_color = item_colors["today_border"]
                elif days_until == 1:
                    bg_color = item_colors["tomorrow_bg"]
                    border_color = item_colors["tomorrow_border"]
                elif days_until <= 7:
                    bg_color = item_colors["week_bg"]
                    border_color = item_colors["week_border"]
                else:
                    bg_color = item_colors["future_bg"]
                    border_color = item_colors["future_border"]
                self.selected_item.config(highlightbackground=border_color, bg=bg_color)
                content_frame = self.selected_item.winfo_children()[0]
                content_frame.configure(bg=bg_color)
                for child in content_frame.winfo_children():
                    child.configure(bg=bg_color)
        self.selected_item = frame
        self.selected_item_name = name
        current_bg = frame.cget("bg")
        selected_bg = self.darken_color(current_bg, 20)
        frame.config(highlightbackground="blue", bg=selected_bg)
        content_frame = frame.winfo_children()[0]
        content_frame.configure(bg=selected_bg)
        for child in content_frame.winfo_children():
            child.configure(bg=selected_bg)

    def create_context_menu(self):
        self.context_menu = tk.Menu(self.root, tearoff=0)
        open_text = "打开" if self.language_mode == 0 else "Open"
        edit_text = "编辑" if self.language_mode == 0 else "Edit"
        delete_text = "删除" if self.language_mode == 0 else "Delete"
        self.context_menu.add_command(label=open_text, command=self.open_selected_item)
        self.context_menu.add_command(label=edit_text, command=self.edit_selected_item)
        self.context_menu.add_command(label=delete_text, command=self.delete_selected_item_right_click)

    def show_context_menu(self, event, name):
        open_text = "打开" if self.language_mode == 0 else "Open"
        edit_text = "编辑" if self.language_mode == 0 else "Edit"
        delete_text = "删除" if self.language_mode == 0 else "Delete"
        self.context_menu.entryconfigure(0, label=open_text, command=lambda: self.view_date_details(name))
        self.context_menu.entryconfigure(1, label=edit_text, command=lambda: self.edit_date_from_simple(name))
        if self.selected_item_name == name:
            self.context_menu.entryconfigure(2, label=delete_text, command=self.delete_selected_item_right_click)
        else:
            self.context_menu.entryconfigure(2, label=delete_text, command=lambda: self.delete_date_right_click(name))
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()

    def open_selected_item(self):
        if self.selected_item_name and self.selected_item_name in self.data:
            self.view_date_details(self.selected_item_name)

    def edit_selected_item(self, event=None):
        if self.selected_item_name and self.selected_item_name in self.data:
            self.view_date_details(self.selected_item_name)
            self.edit_date_from_simple(self.selected_item_name)

    def delete_selected_item(self, event=None):
        if self.selected_item_name and self.selected_item_name in self.data:
            self.delete_date(self.selected_item_name)
            self.selected_item = None
            self.selected_item_name = None
            self.delete_pending = False

    def delete_selected_item_right_click(self):
        if self.selected_item_name and self.selected_item_name in self.data:
             self.delete_date_right_click(self.selected_item_name)

    def delete_date(self, name):
        if name in self.data:
            del self.data[name]
            self.save_data_and_refresh()
            self.selected_item = None
            self.selected_item_name = None
            self.delete_pending = False

    def delete_date_right_click(self, name):
        if name in self.data:
            del self.data[name]
            self.save_data_and_refresh()
            if self.selected_item_name == name:
                self.selected_item = None
                self.selected_item_name = None
            self.delete_pending = False

    def view_date_details(self, name):
        if self.view_window:
            try:
                self.view_window.lift()
                self.view_window.focus_force()
                if hasattr(self.view_window, 'current_name') and self.view_window.current_name == name:
                    return
                else:
                    self.view_window.destroy()
            except:
                self.view_window = None
        date_info = self.data.get(name, {"date": "", "scheme": list(self.color_schemes.keys())[0], "note": ""})
        current_date = date_info["date"]
        current_scheme = date_info.get("scheme", list(self.color_schemes.keys())[0])
        current_note = date_info.get("note", "")
        days_until = self.calculate_days_until(current_date)
        self.view_window = tk.Toplevel(self.root)
        view_win = self.view_window
        view_win.current_name = name
        view_win.title(f"查看 - {name}")
        view_win.geometry("400x400")
        view_win.configure(bg=self.colors["bg"])
        view_win.overrideredirect(True)
        view_win.attributes('-topmost', True)
        x = self.root.winfo_x() + (self.root.winfo_width() - 400) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 400) // 2
        view_win.geometry(f"400x400+{x}+{y}")
        main_frame = tk.Frame(
            view_win,
            bg=self.colors["bg"],
            highlightthickness=1,
            highlightbackground=self.colors["border"]
        )
        main_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        title_bar = tk.Frame(main_frame, bg=self.colors["bg"], height=30)
        title_bar.pack(fill=tk.X)
        title_bar.pack_propagate(False)
        display_name = self.mask_text(name) if self.privacy_mode else name
        title_text = f"查看 - {display_name}" if self.language_mode == 0 else f"View - {display_name}"
        title_label = tk.Label(
            title_bar,
            text=title_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["title_fg"]
        )
        title_label.pack(side=tk.LEFT, padx=10)
        close_btn = tk.Label(
            title_bar,
            text="×",
            font=('Segoe UI', 14),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            cursor="hand2",
            padx=8
        )
        close_btn.pack(side=tk.RIGHT)
        close_btn.bind("<Button-1>", lambda e: view_win.destroy())
        close_btn.bind("<Enter>", lambda e: close_btn.configure(bg="#ff4444", fg="white"))
        close_btn.bind("<Leave>", lambda e: close_btn.configure(bg=self.colors["bg"], fg=self.colors["fg"]))
        content_frame = tk.Frame(main_frame, bg=self.colors["bg"])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        name_label_text = f"名称: {display_name}" if self.language_mode == 0 else f"Name: {display_name}"
        name_label = tk.Label(
            content_frame,
            text=name_label_text,
            font=('Segoe UI', 12, 'bold'),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            anchor="w"
        )
        name_label.pack(fill=tk.X, pady=(0, 10))
        date_label_text = f"日期: {current_date}" if self.language_mode == 0 else f"Date: {current_date}"
        date_label = tk.Label(
            content_frame,
            text=date_label_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            anchor="w"
        )
        date_label.pack(fill=tk.X, pady=(0, 10))
        if days_until == 0:
            days_text = "今天" if self.language_mode == 0 else "Today"
        elif days_until == 1:
            days_text = "明天" if self.language_mode == 0 else "Tomorrow"
        elif days_until <= 7:
            days_text = f"{days_until}天后" if self.language_mode == 0 else f"In {days_until} days"
        else:
            weeks = days_until // 7
            days = days_until % 7
            if weeks > 0 and days > 0:
                days_text = f"{weeks}周{days}天后" if self.language_mode == 0 else f"In {weeks} weeks {days} days"
            elif weeks > 0:
                days_text = f"{weeks}周后" if self.language_mode == 0 else f"In {weeks} weeks"
            else:
                days_text = f"{days_until}天后" if self.language_mode == 0 else f"In {days_until} days"
        days_label_text = f"距离: {days_text}" if self.language_mode == 0 else f"Days until: {days_text}"
        days_label = tk.Label(
            content_frame,
            text=days_label_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            anchor="w"
        )
        days_label.pack(fill=tk.X, pady=(0, 10))
        scheme_label_text = f"颜色方案: {current_scheme}" if self.language_mode == 0 else f"Color Scheme: {current_scheme}"
        scheme_label = tk.Label(
            content_frame,
            text=scheme_label_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            anchor="w"
        )
        scheme_label.pack(fill=tk.X, pady=(0, 10))
        note_label_text = "备注:" if self.language_mode == 0 else "Note:"
        note_label = tk.Label(
            content_frame,
            text=note_label_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            anchor="w"
        )
        note_label.pack(fill=tk.X, pady=(0, 5))
        note_display = scrolledtext.ScrolledText(
            content_frame,
            wrap=tk.WORD,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=self.colors["border"],
            height=5
        )
        note_display.pack(fill=tk.X, pady=(0, 20))
        note_display.insert(tk.END, current_note if current_note else ("(无)" if self.language_mode == 0 else "(None)"))
        note_display.config(state=tk.DISABLED)
        button_frame = tk.Frame(content_frame, bg=self.colors["bg"])
        button_frame.pack(fill=tk.X, pady=(0, 0))
        def go_to_edit():
            view_win.destroy()
            self.edit_date_from_simple(name)
        edit_text = "编辑" if self.language_mode == 0 else "Edit"
        close_text = "关闭" if self.language_mode == 0 else "Close"
        edit_btn = ModernButton(
            button_frame,
            text=edit_text,
            command=go_to_edit,
            width=100,
            height=35,
            bg=self.colors["highlight"],
            fg="white",
            hover_bg=self.darken_color(self.colors["highlight"], 20)
        )
        edit_btn.pack(side=tk.RIGHT, padx=(10, 0))
        close_btn_bottom = ModernButton(
            button_frame,
            text=close_text,
            command=view_win.destroy,
            width=100,
            height=35,
            bg="#e2e8f0",
            fg="#4a5568",
            hover_bg="#cbd5e0"
        )
        close_btn_bottom.pack(side=tk.RIGHT)
        title_bar.bind("<ButtonPress-1>", lambda e: self.on_dialog_title_press(e, view_win))
        title_bar.bind("<B1-Motion>", lambda e: self.on_dialog_title_motion(e, view_win))
        title_label.bind("<ButtonPress-1>", lambda e: self.on_dialog_title_press(e, view_win))
        title_label.bind("<B1-Motion>", lambda e: self.on_dialog_title_motion(e, view_win))
        view_win.protocol("WM_DELETE_WINDOW", lambda: view_win.destroy())
        view_win.bind("<Escape>", lambda e: view_win.destroy())
        view_win.grab_set()
        view_win.focus_set()

    def edit_date_from_simple(self, name):
        date_info = self.data.get(name, {"date": "", "scheme": list(self.color_schemes.keys())[0], "note": ""})
        current_date = date_info["date"]
        current_scheme = date_info.get("scheme", list(self.color_schemes.keys())[0])
        current_note = date_info.get("note", "")
        dialog = tk.Toplevel(self.root)
        dialog.title("编辑日期")
        dialog.geometry("400x450")
        dialog.configure(bg=self.colors["bg"])
        dialog.overrideredirect(True)
        dialog.attributes('-topmost', True)
        x = self.root.winfo_x() + (self.root.winfo_width() - 400) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 450) // 2
        dialog.geometry(f"400x450+{x}+{y}")
        main_frame = tk.Frame(
            dialog,
            bg=self.colors["bg"],
            highlightthickness=1,
            highlightbackground=self.colors["border"]
        )
        main_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        title_bar = tk.Frame(main_frame, bg=self.colors["bg"], height=30)
        title_bar.pack(fill=tk.X)
        title_bar.pack_propagate(False)
        display_name = self.mask_text(name) if self.privacy_mode else name
        title_text = f"编辑 - {display_name}" if self.language_mode == 0 else f"Edit - {display_name}"
        title_label = tk.Label(
            title_bar,
            text=title_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["title_fg"]
        )
        title_label.pack(side=tk.LEFT, padx=10)
        close_btn = tk.Label(
            title_bar,
            text="×",
            font=('Segoe UI', 14),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            cursor="hand2",
            padx=8
        )
        close_btn.pack(side=tk.RIGHT)
        close_btn.bind("<Button-1>", lambda e: dialog.destroy())
        close_btn.bind("<Enter>", lambda e: close_btn.configure(bg="#ff4444", fg="white"))
        close_btn.bind("<Leave>", lambda e: close_btn.configure(bg=self.colors["bg"], fg=self.colors["fg"]))
        content_frame = tk.Frame(main_frame, bg=self.colors["bg"])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        name_label_text = "名称:" if self.language_mode == 0 else "Name:"
        name_label = tk.Label(
            content_frame,
            text=name_label_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            anchor="w"
        )
        name_label.pack(fill=tk.X, pady=(0, 5))
        name_entry = ModernEntry(
            content_frame,
            placeholder="输入名称" if self.language_mode == 0 else "Enter name",
            width=360,
            height=35
        )
        name_entry.pack(fill=tk.X, pady=(0, 15))
        name_entry.insert(0, name)
        date_label_text = "日期 (MM-DD 或 YYYY-MM-DD):" if self.language_mode == 0 else "Date (MM-DD or YYYY-MM-DD):"
        date_label = tk.Label(
            content_frame,
            text=date_label_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            anchor="w"
        )
        date_label.pack(fill=tk.X, pady=(0, 5))
        date_entry = ModernEntry(
            content_frame,
            placeholder="例如: 12-25 或 2023-12-25" if self.language_mode == 0 else "e.g.: 12-25 or 2023-12-25",
            width=360,
            height=35
        )
        date_entry.pack(fill=tk.X, pady=(0, 15))
        date_entry.insert(0, current_date)
        note_label_text = "备注:" if self.language_mode == 0 else "Note:"
        note_label = tk.Label(
            content_frame,
            text=note_label_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            anchor="w"
        )
        note_label.pack(fill=tk.X, pady=(0, 5))
        note_entry = ModernEntry(
            content_frame,
            placeholder="输入备注 (可选)" if self.language_mode == 0 else "Enter note (optional)",
            width=360,
            height=35
        )
        note_entry.pack(fill=tk.X, pady=(0, 15))
        note_entry.insert(0, current_note)
        scheme_label_text = "颜色方案:" if self.language_mode == 0 else "Color Scheme:"
        scheme_label = tk.Label(
            content_frame,
            text=scheme_label_text,
            font=('Segoe UI', 10),
            bg=self.colors["bg"],
            fg=self.colors["fg"],
            anchor="w"
        )
        scheme_label.pack(fill=tk.X, pady=(0, 5))
        scheme_combo = ModernComboBox(
            content_frame,
            values=list(self.color_schemes.keys()),
            width=360,
            height=35
        )
        scheme_combo.pack(fill=tk.X, pady=(0, 20))
        scheme_combo.selected.set(current_scheme)
        scheme_combo.canvas.itemconfig(scheme_combo.text, text=current_scheme)
        button_frame = tk.Frame(content_frame, bg=self.colors["bg"])
        button_frame.pack(fill=tk.X, pady=(20, 0))
        def save_update():
            new_name = name_entry.get().strip()
            date_str = date_entry.get().strip()
            note_str = note_entry.get().strip()
            scheme_name = scheme_combo.get()
            if not new_name:
                error_text = "请输入名称！" if self.language_mode == 0 else "Please enter a name!"
                messagebox.showerror("错误", error_text, parent=dialog)
                return
            if not date_str:
                error_text = "请输入日期！" if self.language_mode == 0 else "Please enter a date!"
                messagebox.showerror("错误", error_text, parent=dialog)
                return
            if not self.validate_date(date_str):
                error_text = "日期格式不正确！ 请使用 MM-DD 或 YYYY-MM-DD 格式。" if self.language_mode == 0 else "Invalid date format! Please use MM-DD or YYYY-MM-DD format."
                messagebox.showerror("错误", error_text, parent=dialog)
                return
            if new_name != name and new_name in self.data:
                error_text = f"名称 '{new_name}' 已存在！" if self.language_mode == 0 else f"Name '{new_name}' already exists!"
                messagebox.showerror("错误", error_text, parent=dialog)
                return
            if new_name != name:
                del self.data[name]
                self.data[new_name] = {"date": date_str, "scheme": scheme_name, "note": note_str}
            else:
                self.data[name] = {"date": date_str, "scheme": scheme_name, "note": note_str}
            self.save_data_and_refresh()
            dialog.destroy()
        cancel_text = "取消" if self.language_mode == 0 else "Cancel"
        save_text = "保存" if self.language_mode == 0 else "Save"
        cancel_btn = ModernButton(
            button_frame,
            text=cancel_text,
            command=dialog.destroy,
            width=100,
            height=35,
            bg="#e2e8f0",
            fg="#4a5568",
            hover_bg="#cbd5e0"
        )
        cancel_btn.pack(side=tk.RIGHT, padx=(10, 0))
        save_btn = ModernButton(
            button_frame,
            text=save_text,
            command=save_update,
            width=100,
            height=35,
            bg=self.colors["highlight"],
            fg="white",
            hover_bg=self.darken_color(self.colors["highlight"], 20)
        )
        save_btn.pack(side=tk.RIGHT)
        name_entry.bind('<Return>', lambda e: date_entry.entry.focus())
        date_entry.bind('<Return>', lambda e: note_entry.entry.focus())
        note_entry.bind('<Return>', lambda e: save_update())
        title_bar.bind("<ButtonPress-1>", lambda e: self.on_dialog_title_press(e, dialog))
        title_bar.bind("<B1-Motion>", lambda e: self.on_dialog_title_motion(e, dialog))
        title_label.bind("<ButtonPress-1>", lambda e: self.on_dialog_title_press(e, dialog))
        title_label.bind("<B1-Motion>", lambda e: self.on_dialog_title_motion(e, dialog))
        dialog.bind("<Escape>", lambda e: dialog.destroy())
        dialog.grab_set()
        dialog.focus_set()
        name_entry.entry.focus()
        name_entry.entry.select_range(0, tk.END)

    def calculate_days_until(self, date_str):
        today = datetime.now().date()
        try:
            if len(date_str) == 5:  # MM-DD
                date_obj = datetime.strptime(date_str, "%m-%d")
                date_obj = date(today.year, date_obj.month, date_obj.day)
            else:  # YYYY-MM-DD
                date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
            delta = date_obj - today
            days_until = delta.days
            if days_until < 0:
                try:
                    next_year_date = date(today.year + 1, date_obj.month, date_obj.day)
                except ValueError:
                    next_year_date = date(today.year + 1, date_obj.month, date_obj.day - 1)
                days_until = (next_year_date - today).days
            return days_until
        except Exception as e:
            print(f"计算天数时出错: {e} for date: {date_str}")
            return float('inf')

    def get_upcoming_dates(self):
        upcoming = []
        for name, date_info in self.data.items():
            date_str = date_info["date"]
            days_until = self.calculate_days_until(date_str)
            if days_until != float('inf'):
                upcoming.append((name, date_info))
        upcoming.sort(key=lambda x: self.calculate_days_until(x[1]["date"]))
        return upcoming

    def validate_date(self, date_string):
        try:
            if len(date_string) == 5:  # MM-DD
                datetime.strptime(date_string, "%m-%d")
            elif len(date_string) == 10:  # YYYY-MM-DD
                datetime.strptime(date_string, "%Y-%m-%d")
            else:
                return False
            return True
        except ValueError:
            return False

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = DatebaseManager()
    app.run()
