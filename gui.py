"""
Glidify Windows 11 — Native Fluent Dark GUI
Completely self-contained desktop interface with an interactive gliding scroll demo.
"""

import os
import sys
import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

from core.autostart import is_windows_autostart_enabled, set_windows_autostart
from core.config import AppSettings
from core.hook import hook_manager

# Design Tokens (matches website Windows 11 Fluent Dark demo)
BG_BASE = "#0d111a"
BG_CARD = "#151b28"
BG_CARD_ALT = "#1b2334"
BG_CARD_HOVER = "#232d42"
BG_INPUT = "#0b0f17"
BORDER = "#283349"
TEXT_PRIMARY = "#f8fafc"
TEXT_SECONDARY = "#cbd5e1"
TEXT_MUTED = "#7c8ca5"
ACCENT = "#38bdf8"
ACCENT_DARK = "#0b1220"
COL_GREEN = "#10b981"
COL_AMBER = "#f59e0b"
COL_RED = "#ef4444"

PRESETS = [
    ("Gentle", 115.0, 750.0, 1.60, 0.970, "appleGlide"),
    ("Balanced", 130.0, 650.0, 1.85, 0.960, "appleGlide"),
    ("Snappy", 110.0, 420.0, 1.45, 0.940, "appleGlide"),
    ("Direct", 80.0, 200.0, 1.10, 0.880, "linear"),
]

DEMO_CARDS = [
    ("01", "Morning reading list"),
    ("02", "Weekend trip itinerary"),
    ("03", "Recipe: lemon pasta"),
    ("04", "Photo album · Autumn"),
    ("05", "Monthly budget notes"),
    ("06", "Podcast favorites"),
    ("07", "Home project checklist"),
    ("08", "End of page — smooth stop!"),
]


class GlidifyGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Glidify — Windows 11")
        self.root.geometry("900x690")
        self.root.minsize(820, 610)
        self.root.configure(bg=BG_BASE)

        self._bundle_dir = (
            sys._MEIPASS
            if getattr(sys, "frozen", False)
            else os.path.dirname(os.path.abspath(__file__))
        )
        self._header_icon_img = None
        self._flick_after_id: Optional[str] = None
        self._feedback_after_id: Optional[str] = None
        self._slider_sync: list[tuple[tk.DoubleVar, tk.Label, str, bool]] = []
        self._preset_buttons: dict[str, tk.Button] = {}

        # Demo playground state
        self._demo_smooth = True
        self._demo_at_bottom = False
        self._demo_scroll_y = 0.0
        self._demo_max_scroll = 250.0

        # Window icon (both iconbitmap for Win32 .ico and iconphoto for crisp taskbar/titlebar fallback)
        self._window_icon_imgs = []
        icon_path = os.path.join(self._bundle_dir, "assets", "icons", "icon.ico")
        if os.path.exists(icon_path):
            try:
                self.root.iconbitmap(icon_path)
            except Exception:
                pass
        try:
            from PIL import Image, ImageTk

            for icon_name in ("128x128.png", "32x32.png"):
                png_file = os.path.join(self._bundle_dir, "assets", "icons", icon_name)
                if os.path.exists(png_file):
                    self._window_icon_imgs.append(ImageTk.PhotoImage(Image.open(png_file)))
            if self._window_icon_imgs:
                self.root.iconphoto(True, *self._window_icon_imgs)
        except Exception:
            pass

        self.settings = hook_manager.settings
        if sys.platform == "win32":
            reg_enabled = is_windows_autostart_enabled()
            if reg_enabled != self.settings.start_with_windows:
                self.settings.start_with_windows = reg_enabled
                self.settings.save()

        self._init_styles()
        self._build_header()
        self._build_tabs()
        self._build_footer()
        self._highlight_matching_preset()

        self.root.protocol("WM_DELETE_WINDOW", self.hide_to_tray)
        self._update_metrics()

    # ── Styling ────────────────────────────────────────────────────────────
    def _init_styles(self):
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure(
            "TNotebook",
            background=BG_BASE,
            borderwidth=0,
            tabmargins=[0, 4, 0, 0],
        )
        style.configure(
            "TNotebook.Tab",
            background=BG_CARD,
            foreground=TEXT_MUTED,
            padding=[18, 9],
            font=("Segoe UI", 9, "bold"),
            borderwidth=0,
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", BG_CARD_ALT), ("active", BG_CARD_HOVER)],
            foreground=[("selected", ACCENT), ("active", TEXT_PRIMARY)],
        )

        style.configure(
            "Horizontal.TScale",
            background=BG_CARD,
            troughcolor=BG_INPUT,
            sliderlength=16,
            borderwidth=0,
        )

        style.configure(
            "TCombobox",
            fieldbackground=BG_INPUT,
            background=BG_CARD_ALT,
            foreground=TEXT_PRIMARY,
            borderwidth=0,
            arrowcolor=TEXT_SECONDARY,
        )
        self.root.option_add("*TCombobox*Listbox.background", BG_CARD_ALT)
        self.root.option_add("*TCombobox*Listbox.foreground", TEXT_PRIMARY)
        self.root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
        self.root.option_add("*TCombobox*Listbox.selectForeground", ACCENT_DARK)

    # ── Header ─────────────────────────────────────────────────────────────
    def _build_header(self):
        hdr = tk.Frame(self.root, bg=BG_BASE)
        hdr.pack(fill="x", padx=24, pady=(18, 10))

        left = tk.Frame(hdr, bg=BG_BASE)
        left.pack(side="left")

        png_path = os.path.join(self._bundle_dir, "assets", "icons", "128x128.png")
        if not os.path.exists(png_path):
            png_path = os.path.join(self._bundle_dir, "assets", "icons", "32x32.png")
        if os.path.exists(png_path):
            try:
                from PIL import Image, ImageTk

                pil_img = Image.open(png_path).resize((34, 34), Image.Resampling.LANCZOS)
                self._header_icon_img = ImageTk.PhotoImage(pil_img)
                tk.Label(left, image=self._header_icon_img, bg=BG_BASE).pack(
                    side="left", padx=(0, 12)
                )
            except Exception:
                pass

        title_block = tk.Frame(left, bg=BG_BASE)
        title_block.pack(side="left")
        tk.Label(
            title_block,
            text="Glidify",
            font=("Segoe UI", 17, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_BASE,
        ).pack(anchor="w")
        tk.Label(
            title_block,
            text="Smooth Mac-style scrolling for Windows 11",
            font=("Segoe UI", 9),
            fg=TEXT_MUTED,
            bg=BG_BASE,
        ).pack(anchor="w")

        right = tk.Frame(hdr, bg=BG_BASE)
        right.pack(side="right")

        self.status_pill = tk.Label(
            right,
            text="● Active" if self.settings.enabled else "● Paused",
            font=("Segoe UI", 9, "bold"),
            fg=COL_GREEN if self.settings.enabled else COL_AMBER,
            bg=BG_CARD,
            padx=14,
            pady=7,
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        self.status_pill.pack(side="left", padx=(0, 10))

        self.power_btn = tk.Button(
            right,
            text="Pause" if self.settings.enabled else "Resume",
            font=("Segoe UI", 9, "bold"),
            bg=ACCENT if not self.settings.enabled else BG_CARD_ALT,
            fg=ACCENT_DARK if not self.settings.enabled else TEXT_PRIMARY,
            activebackground=BG_CARD_HOVER,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            padx=18,
            pady=6,
            cursor="hand2",
            highlightthickness=1,
            highlightbackground=BORDER,
            command=self._toggle_power,
        )
        self.power_btn.pack(side="left")

    # ── Tabs ───────────────────────────────────────────────────────────────
    def _build_tabs(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=24, pady=(4, 6))

        self.tab_playground = tk.Frame(self.notebook, bg=BG_BASE)
        self.tab_tuning = tk.Frame(self.notebook, bg=BG_BASE)
        self.tab_blacklist = tk.Frame(self.notebook, bg=BG_BASE)
        self.tab_system = tk.Frame(self.notebook, bg=BG_BASE)

        self.notebook.add(self.tab_playground, text="  Playground  ")
        self.notebook.add(self.tab_tuning, text="  Scroll & Trackpad  ")
        self.notebook.add(self.tab_blacklist, text="  Excluded Apps  ")
        self.notebook.add(self.tab_system, text="  General  ")

        self._build_tab_playground()
        self._build_tab_tuning()
        self._build_tab_blacklist()
        self._build_tab_system()

    # ── Tab 1: Playground + Website-Style Gliding Scroll Demo ──────────────
    def _build_tab_playground(self):
        # Preset strip
        preset_card = tk.Frame(
            self.tab_playground,
            bg=BG_CARD,
            highlightthickness=1,
            highlightbackground=BORDER,
            padx=14,
            pady=10,
        )
        preset_card.pack(fill="x", pady=(12, 12))

        tk.Label(
            preset_card,
            text="FEEL PRESET",
            font=("Segoe UI", 8, "bold"),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        ).pack(side="left", padx=(2, 12))

        for name, step, dur, accel, frict, curve in PRESETS:
            btn = tk.Button(
                preset_card,
                text=name,
                font=("Segoe UI", 9, "bold"),
                bg=BG_CARD_ALT,
                fg=TEXT_SECONDARY,
                activebackground=ACCENT,
                activeforeground=ACCENT_DARK,
                relief="flat",
                padx=14,
                pady=5,
                cursor="hand2",
                command=lambda s=step, d=dur, a=accel, f=frict, c=curve: self._apply_preset(
                    s, d, a, f, c
                ),
            )
            btn.pack(side="left", padx=4)
            self._preset_buttons[name] = btn

        # Live activity pill on the right of preset bar
        self.lbl_activity = tk.Label(
            preset_card,
            text="Smoothed events: 0",
            font=("Consolas", 9, "bold"),
            fg=ACCENT,
            bg=BG_INPUT,
            padx=12,
            pady=5,
        )
        self.lbl_activity.pack(side="right")

        # Main split: Left Interactive Card-Feed Demo | Right Quick Feel Sliders
        split = tk.Frame(self.tab_playground, bg=BG_BASE)
        split.pack(fill="both", expand=True)

        # Left Card: Gliding Scroll Demo (matches haistellar.com demo)
        demo_card = tk.Frame(
            split,
            bg=BG_CARD,
            highlightthickness=1,
            highlightbackground=BORDER,
            padx=14,
            pady=12,
        )
        demo_card.pack(side="left", fill="both", expand=True, padx=(0, 8))

        demo_head = tk.Frame(demo_card, bg=BG_CARD)
        demo_head.pack(fill="x", pady=(0, 10))

        toggle_wrap = tk.Frame(
            demo_head,
            bg=BG_INPUT,
            padx=3,
            pady=3,
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        toggle_wrap.pack(side="left")

        self.btn_demo_win = tk.Button(
            toggle_wrap,
            text="Standard Windows",
            font=("Segoe UI", 8, "bold"),
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2",
            command=lambda: self._set_demo_mode(False),
        )
        self.btn_demo_win.pack(side="left")

        self.btn_demo_smooth = tk.Button(
            toggle_wrap,
            text="Glidify Smooth",
            font=("Segoe UI", 8, "bold"),
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2",
            command=lambda: self._set_demo_mode(True),
        )
        self.btn_demo_smooth.pack(side="left", padx=(2, 0))

        self.btn_flick = tk.Button(
            demo_head,
            text="Try a Flick  ↕",
            font=("Segoe UI", 9, "bold"),
            bg="#facc15",
            fg="#1e1b08",
            activebackground="#fde047",
            activeforeground="#1e1b08",
            relief="flat",
            padx=14,
            pady=5,
            cursor="hand2",
            command=self._try_flick,
        )
        self.btn_flick.pack(side="right")

        self.demo_hint = tk.Label(
            demo_card,
            text="Click “Try a Flick” or scroll directly inside the feed below to compare.",
            font=("Segoe UI", 8),
            fg=TEXT_MUTED,
            bg=BG_CARD,
            anchor="w",
        )
        self.demo_hint.pack(fill="x", pady=(0, 8))

        self.demo_canvas = tk.Canvas(
            demo_card,
            bg=BG_INPUT,
            highlightthickness=1,
            highlightbackground=BORDER,
            bd=0,
        )
        self.demo_canvas.pack(fill="both", expand=True)
        self.demo_canvas.bind("<Configure>", lambda _e: self._render_demo_cards())
        self.demo_canvas.bind("<MouseWheel>", self._on_demo_wheel)
        self.demo_canvas.bind("<Button-4>", lambda _e: self._nudge_demo(-65))
        self.demo_canvas.bind("<Button-5>", lambda _e: self._nudge_demo(65))

        # Mini info pills under the demo
        pills = tk.Frame(demo_card, bg=BG_CARD)
        pills.pack(fill="x", pady=(10, 0))
        for tag in ("Mac-Style Momentum", "Mouse & Touchpad", "Auto-Pauses in Games"):
            tk.Label(
                pills,
                text=tag,
                font=("Consolas", 8),
                fg=TEXT_SECONDARY,
                bg=BG_CARD_ALT,
                padx=8,
                pady=4,
            ).pack(side="left", padx=(0, 6))

        self._update_demo_toggle_styles()

        # Right Card: Quick Feel Sliders
        tune_card = tk.Frame(
            split,
            bg=BG_CARD,
            highlightthickness=1,
            highlightbackground=BORDER,
            padx=16,
            pady=14,
            width=285,
        )
        tune_card.pack(side="right", fill="y", padx=(8, 0))
        tune_card.pack_propagate(False)

        tk.Label(
            tune_card,
            text="Quick Feel",
            font=("Segoe UI", 11, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
            anchor="w",
        ).pack(fill="x")
        tk.Label(
            tune_card,
            text="Fine-tune glide speed & coasting.",
            font=("Segoe UI", 8),
            fg=TEXT_MUTED,
            bg=BG_CARD,
            anchor="w",
        ).pack(fill="x", pady=(2, 12))

        self.quick_step_var = tk.DoubleVar(value=self.settings.step_size)
        self._add_slider_row(
            tune_card, "Scroll Distance", self.quick_step_var, 40, 300, False, " px", self._on_quick_change
        )

        self.quick_dur_var = tk.DoubleVar(value=self.settings.animation_duration_ms)
        self._add_slider_row(
            tune_card, "Glide Length", self.quick_dur_var, 150, 900, False, " ms", self._on_quick_change
        )

        self.quick_frict_var = tk.DoubleVar(value=self.settings.friction)
        self._add_slider_row(
            tune_card, "Coasting Smoothness", self.quick_frict_var, 0.85, 0.985, True, "", self._on_quick_change
        )

        # Compact live readout card inside right panel
        stat_box = tk.Frame(tune_card, bg=BG_INPUT, padx=12, pady=10, highlightthickness=1, highlightbackground=BORDER)
        stat_box.pack(fill="x", side="bottom")
        tk.Label(
            stat_box,
            text="LIVE ENGINE TELEMETRY",
            font=("Segoe UI", 7, "bold"),
            fg=TEXT_MUTED,
            bg=BG_INPUT,
        ).pack(anchor="w")
        self.lbl_intercepted = tk.Label(
            stat_box, text="Input ticks: 0", font=("Consolas", 9, "bold"), fg=ACCENT, bg=BG_INPUT
        )
        self.lbl_intercepted.pack(anchor="w", pady=(4, 1))
        self.lbl_dispatched = tk.Label(
            stat_box, text="Smooth frames: 0", font=("Consolas", 9, "bold"), fg=COL_GREEN, bg=BG_INPUT
        )
        self.lbl_dispatched.pack(anchor="w")

    # ── Tab 2: Scroll & Trackpad (2-Column) ────────────────────────────────
    def _build_tab_tuning(self):
        wrap = tk.Frame(self.tab_tuning, bg=BG_BASE)
        wrap.pack(fill="both", expand=True, pady=(12, 0))

        # Left card: Mouse Wheel
        wheel_card = tk.Frame(
            wrap,
            bg=BG_CARD,
            highlightthickness=1,
            highlightbackground=BORDER,
            padx=18,
            pady=16,
        )
        wheel_card.pack(side="left", fill="both", expand=True, padx=(0, 8))

        tk.Label(wheel_card, text="Mouse Wheel", font=("Segoe UI", 11, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w", pady=(0, 10))

        self.step_var = tk.DoubleVar(value=self.settings.step_size)
        self._add_slider_row(wheel_card, "Scroll Distance", self.step_var, 40, 300, False, " px", self._save_settings)

        self.dur_var = tk.DoubleVar(value=self.settings.animation_duration_ms)
        self._add_slider_row(wheel_card, "Animation Duration", self.dur_var, 150, 900, False, " ms", self._save_settings)

        self.accel_var = tk.DoubleVar(value=self.settings.acceleration_factor)
        self._add_slider_row(wheel_card, "Flick Boost", self.accel_var, 1.0, 3.5, True, "×", self._save_settings)

        self.frict_var = tk.DoubleVar(value=self.settings.friction)
        self._add_slider_row(wheel_card, "Coasting", self.frict_var, 0.85, 0.985, True, "", self._save_settings)

        curve_row = tk.Frame(wheel_card, bg=BG_CARD)
        curve_row.pack(fill="x", pady=(10, 8))
        tk.Label(curve_row, text="Easing Curve", font=("Segoe UI", 9), fg=TEXT_SECONDARY, bg=BG_CARD).pack(side="left")

        self.curve_var = tk.StringVar(value=self.settings.easing_curve)
        curve_cb = ttk.Combobox(
            curve_row,
            textvariable=self.curve_var,
            values=["appleGlide", "exponential", "spring", "linear"],
            state="readonly",
            width=15,
        )
        curve_cb.pack(side="right")
        curve_cb.bind("<<ComboboxSelected>>", lambda _e: self._save_settings())

        self.inv_v_var = tk.BooleanVar(value=self.settings.invert_vertical)
        self._add_check(wheel_card, "Invert Vertical Scroll", self.inv_v_var, self._save_settings)

        self.inv_h_var = tk.BooleanVar(value=self.settings.invert_horizontal)
        self._add_check(wheel_card, "Invert Horizontal Tilt", self.inv_h_var, self._save_settings)

        # Right card: Precision Trackpad
        tp_card = tk.Frame(
            wrap,
            bg=BG_CARD,
            highlightthickness=1,
            highlightbackground=BORDER,
            padx=18,
            pady=16,
        )
        tp_card.pack(side="right", fill="both", expand=True, padx=(8, 0))

        tk.Label(tp_card, text="Precision Trackpad", font=("Segoe UI", 11, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w", pady=(0, 10))

        self.tp_mode_var = tk.BooleanVar(value=self.settings.trackpad_mode)
        self._add_check(tp_card, "Enable Dedicated Trackpad Smoothing", self.tp_mode_var, self._save_settings, accent=True)

        self.tp_deadzone_var = tk.DoubleVar(value=self.settings.trackpad_deadzone)
        self._add_slider_row(tp_card, "Resting Jitter Filter", self.tp_deadzone_var, 0.5, 8.0, True, " px", self._save_settings)

        self.tp_momentum_var = tk.DoubleVar(value=self.settings.trackpad_momentum)
        self._add_slider_row(tp_card, "Post-Release Momentum", self.tp_momentum_var, 0.8, 2.5, True, "×", self._save_settings)

        self.tp_inv_var = tk.BooleanVar(value=self.settings.trackpad_invert)
        self._add_check(tp_card, "Invert Trackpad Independently", self.tp_inv_var, self._save_settings)

    # ── Tab 3: Excluded Apps ───────────────────────────────────────────────
    def _build_tab_blacklist(self):
        card = tk.Frame(
            self.tab_blacklist,
            bg=BG_CARD,
            highlightthickness=1,
            highlightbackground=BORDER,
            padx=20,
            pady=18,
        )
        card.pack(fill="both", expand=True, pady=(12, 0))

        tk.Label(card, text="Excluded Applications", font=("Segoe UI", 11, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w")
        tk.Label(
            card,
            text="Smooth scrolling pauses automatically in full-screen games or CAD apps listed below.",
            font=("Segoe UI", 9),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        ).pack(anchor="w", pady=(2, 12))

        add_frame = tk.Frame(card, bg=BG_CARD)
        add_frame.pack(fill="x", pady=(0, 10))

        self.app_entry = tk.Entry(
            add_frame,
            font=("Consolas", 10),
            bg=BG_INPUT,
            fg=TEXT_PRIMARY,
            insertbackground=TEXT_PRIMARY,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=ACCENT,
        )
        self.app_entry.pack(side="left", fill="x", expand=True, padx=(0, 8), ipady=6)

        tk.Button(
            add_frame,
            text="Add",
            font=("Segoe UI", 9, "bold"),
            bg=ACCENT,
            fg=ACCENT_DARK,
            relief="flat",
            padx=16,
            pady=6,
            cursor="hand2",
            command=self._add_app,
        ).pack(side="left", padx=(0, 6))

        tk.Button(
            add_frame,
            text="Detect Active App",
            font=("Segoe UI", 9),
            bg=BG_CARD_ALT,
            fg=TEXT_PRIMARY,
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
            highlightthickness=1,
            highlightbackground=BORDER,
            command=self._detect_app,
        ).pack(side="left")

        list_frame = tk.Frame(card, bg=BG_INPUT, highlightthickness=1, highlightbackground=BORDER)
        list_frame.pack(fill="both", expand=True, pady=(0, 10))

        sb = tk.Scrollbar(list_frame)
        sb.pack(side="right", fill="y")

        self.bl_listbox = tk.Listbox(
            list_frame,
            font=("Consolas", 10),
            bg=BG_INPUT,
            fg=TEXT_PRIMARY,
            selectbackground=COL_RED,
            selectforeground="#ffffff",
            relief="flat",
            borderwidth=0,
            highlightthickness=0,
            yscrollcommand=sb.set,
        )
        self.bl_listbox.pack(side="left", fill="both", expand=True, padx=6, pady=4)
        sb.config(command=self.bl_listbox.yview)

        for app in self.settings.blacklisted_apps:
            self.bl_listbox.insert("end", app)

        tk.Button(
            card,
            text="Remove Selected",
            font=("Segoe UI", 9, "bold"),
            bg=BG_CARD_ALT,
            fg=COL_RED,
            activebackground=COL_RED,
            activeforeground="#ffffff",
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
            highlightthickness=1,
            highlightbackground=BORDER,
            command=self._remove_app,
        ).pack(anchor="e")

    # ── Tab 4: General ─────────────────────────────────────────────────────
    def _build_tab_system(self):
        card = tk.Frame(
            self.tab_system,
            bg=BG_CARD,
            highlightthickness=1,
            highlightbackground=BORDER,
            padx=20,
            pady=18,
        )
        card.pack(fill="both", expand=True, pady=(12, 0))

        tk.Label(card, text="General & Shortcuts", font=("Segoe UI", 11, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w", pady=(0, 10))

        self.autostart_var = tk.BooleanVar(value=self.settings.start_with_windows)
        self._add_check(card, "Start with Windows 11 automatically", self.autostart_var, self._save_settings)

        self.minimized_var = tk.BooleanVar(value=self.settings.start_minimized)
        self._add_check(card, "Start minimized to the system tray", self.minimized_var, self._save_settings)

        self.ctrl_var = tk.BooleanVar(value=self.settings.ctrl_passthrough_zoom)
        self._add_check(card, "Hold Ctrl to zoom natively (browsers & editors)", self.ctrl_var, self._save_settings)

        self.alt_var = tk.BooleanVar(value=self.settings.alt_accelerate)
        self._add_check(card, "Hold Alt for faster double-speed scrolling", self.alt_var, self._save_settings)

        tk.Button(
            card,
            text="Reset to Recommended Defaults",
            font=("Segoe UI", 9, "bold"),
            bg=BG_CARD_ALT,
            fg=COL_AMBER,
            activebackground=BG_CARD_HOVER,
            activeforeground=COL_AMBER,
            relief="flat",
            padx=16,
            pady=7,
            cursor="hand2",
            highlightthickness=1,
            highlightbackground=BORDER,
            command=self._reset_defaults,
        ).pack(anchor="w", pady=(22, 0))

    # ── Footer ─────────────────────────────────────────────────────────────
    def _build_footer(self):
        footer = tk.Frame(self.root, bg=BG_BASE)
        footer.pack(fill="x", padx=24, pady=(4, 14))

        tk.Label(
            footer,
            text="Changes apply immediately to your mouse & trackpad.",
            font=("Segoe UI", 9),
            fg=TEXT_MUTED,
            bg=BG_BASE,
        ).pack(side="left")

        self.saved_feedback = tk.Label(
            footer, text="", font=("Segoe UI", 9, "bold"), fg=COL_GREEN, bg=BG_BASE
        )
        self.saved_feedback.pack(side="right")

    # ── Reusable Widgets ───────────────────────────────────────────────────
    def _add_check(self, parent, text: str, var: tk.BooleanVar, cmd: Callable, accent: bool = False):
        cb = tk.Checkbutton(
            parent,
            text=text,
            variable=var,
            font=("Segoe UI", 9, "bold" if accent else "normal"),
            fg=ACCENT if accent else TEXT_PRIMARY,
            bg=BG_CARD,
            selectcolor=BG_INPUT,
            activebackground=BG_CARD,
            activeforeground=ACCENT if accent else TEXT_PRIMARY,
            command=cmd,
            pady=5,
        )
        cb.pack(anchor="w", pady=2)

    def _add_slider_row(
        self,
        parent,
        label_text: str,
        var: tk.DoubleVar,
        from_: float,
        to: float,
        is_float: bool,
        unit: str,
        callback: Callable,
    ):
        row = tk.Frame(parent, bg=BG_CARD)
        row.pack(fill="x", pady=7)

        hdr = tk.Frame(row, bg=BG_CARD)
        hdr.pack(fill="x")

        tk.Label(hdr, text=label_text, font=("Segoe UI", 9), fg=TEXT_SECONDARY, bg=BG_CARD).pack(side="left")

        def _fmt(val: float) -> str:
            return f"{val:.2f}{unit}" if is_float else f"{int(round(val))}{unit}"

        val_lbl = tk.Label(hdr, text=_fmt(var.get()), font=("Consolas", 9, "bold"), fg=ACCENT, bg=BG_CARD)
        val_lbl.pack(side="right")
        self._slider_sync.append((var, val_lbl, unit, is_float))

        def _on_slide(val: str):
            val_lbl.config(text=_fmt(float(val)))
            callback()

        scale = ttk.Scale(row, from_=from_, to=to, variable=var, style="Horizontal.TScale", command=_on_slide)
        scale.pack(fill="x", pady=(3, 0))

    def _sync_slider_labels(self):
        for var, lbl, unit, is_float in self._slider_sync:
            v = var.get()
            lbl.config(text=f"{v:.2f}{unit}" if is_float else f"{int(round(v))}{unit}")

    def _highlight_matching_preset(self):
        for name, step, dur, accel, frict, curve in PRESETS:
            is_match = (
                abs(self.settings.step_size - step) < 2.0
                and abs(self.settings.animation_duration_ms - dur) < 10.0
                and abs(self.settings.friction - frict) < 0.005
                and self.settings.easing_curve == curve
            )
            btn = self._preset_buttons.get(name)
            if btn is not None:
                btn.config(
                    bg=ACCENT if is_match else BG_CARD_ALT,
                    fg=ACCENT_DARK if is_match else TEXT_SECONDARY,
                )

    # ── Interactive Gliding Scroll Demo ────────────────────────────────────
    def _set_demo_mode(self, smooth: bool):
        self._demo_smooth = smooth
        self._update_demo_toggle_styles()

    def _update_demo_toggle_styles(self):
        if self._demo_smooth:
            self.btn_demo_smooth.config(bg=TEXT_PRIMARY, fg=ACCENT_DARK)
            self.btn_demo_win.config(bg=BG_INPUT, fg=TEXT_MUTED)
        else:
            self.btn_demo_win.config(bg=TEXT_PRIMARY, fg=ACCENT_DARK)
            self.btn_demo_smooth.config(bg=BG_INPUT, fg=TEXT_MUTED)

    def _render_demo_cards(self):
        c = self.demo_canvas
        w = max(c.winfo_width(), 320)
        h = max(c.winfo_height(), 200)
        c.delete("all")

        card_h = 46
        gap = 8
        pad_x = 12
        pad_y = 12
        total_h = pad_y * 2 + len(DEMO_CARDS) * card_h + (len(DEMO_CARDS) - 1) * gap
        self._demo_max_scroll = max(0.0, float(total_h - h))
        if self._demo_scroll_y > self._demo_max_scroll:
            self._demo_scroll_y = self._demo_max_scroll

        for idx, (num, title) in enumerate(DEMO_CARDS):
            y0 = pad_y + idx * (card_h + gap) - self._demo_scroll_y
            y1 = y0 + card_h
            if y1 < -10 or y0 > h + 10:
                continue
            c.create_rectangle(
                pad_x, y0, w - pad_x, y1,
                fill=BG_CARD_ALT,
                outline=BORDER,
                width=1,
            )
            c.create_text(
                pad_x + 14, (y0 + y1) / 2,
                text=num,
                fill="#facc15",
                font=("Consolas", 9, "bold"),
                anchor="w",
            )
            c.create_text(
                pad_x + 44, (y0 + y1) / 2,
                text=title,
                fill=TEXT_PRIMARY,
                font=("Segoe UI", 9, "bold"),
                anchor="w",
            )

    def _cancel_flick_anim(self):
        if self._flick_after_id is not None:
            try:
                self.root.after_cancel(self._flick_after_id)
            except Exception:
                pass
            self._flick_after_id = None

    def _try_flick(self):
        self._cancel_flick_anim()
        target = 0.0 if self._demo_at_bottom else self._demo_max_scroll
        self._demo_at_bottom = not self._demo_at_bottom
        start = self._demo_scroll_y
        dist = target - start
        if abs(dist) < 1.0:
            return

        if not self._demo_smooth:
            # Deliberately choppy 3-step jump matching standard Windows wheel notches
            steps = [start + dist * 0.35, start + dist * 0.72, target]

            def _step(i: int):
                self._demo_scroll_y = steps[i]
                self._render_demo_cards()
                if i + 1 < len(steps):
                    self._flick_after_id = self.root.after(46, lambda: _step(i + 1))
                else:
                    self._flick_after_id = None

            _step(0)
            return

        # Smooth cubic ease-out glide matching current animation_duration_ms
        dur_ms = max(250.0, min(1150.0, float(self.settings.animation_duration_ms) * 1.15))
        frame_ms = 16
        total_frames = max(12, int(dur_ms / frame_ms))

        def _animate(frame: int):
            t = min(1.0, frame / total_frames)
            eased = 1.0 - (1.0 - t) ** 3
            self._demo_scroll_y = start + dist * eased
            self._render_demo_cards()
            if frame < total_frames:
                self._flick_after_id = self.root.after(frame_ms, lambda: _animate(frame + 1))
            else:
                self._flick_after_id = None

        _animate(1)

    def _on_demo_wheel(self, event):
        delta = -1 if event.delta > 0 else 1
        self._nudge_demo(delta * 55)

    def _nudge_demo(self, amount: float):
        self._cancel_flick_anim()
        self._demo_scroll_y = max(0.0, min(self._demo_max_scroll, self._demo_scroll_y + amount))
        self._demo_at_bottom = self._demo_scroll_y >= self._demo_max_scroll * 0.5
        self._render_demo_cards()

    # ── Actions & Settings Persistence ─────────────────────────────────────
    def _flash_saved(self, msg: str = "Saved ✓"):
        if self._feedback_after_id is not None:
            try:
                self.root.after_cancel(self._feedback_after_id)
            except Exception:
                pass
        self.saved_feedback.config(text=msg)
        self._feedback_after_id = self.root.after(
            1300, lambda: self.saved_feedback.config(text="")
        )

    def _toggle_power(self):
        self.settings.enabled = not self.settings.enabled
        hook_manager.update_settings(self.settings)

        if self.settings.enabled:
            self.status_pill.config(text="● Active", fg=COL_GREEN)
            self.power_btn.config(text="Pause", bg=BG_CARD_ALT, fg=TEXT_PRIMARY)
        else:
            self.status_pill.config(text="● Paused", fg=COL_AMBER)
            self.power_btn.config(text="Resume", bg=ACCENT, fg=ACCENT_DARK)
        self._flash_saved("Engine Active ✓" if self.settings.enabled else "Engine Paused")

    def _apply_preset(self, step: float, dur: float, accel: float, frict: float, curve: str):
        self.settings.step_size = step
        self.settings.animation_duration_ms = dur
        self.settings.acceleration_factor = accel
        self.settings.friction = frict
        self.settings.easing_curve = curve

        self.quick_step_var.set(step)
        self.quick_dur_var.set(dur)
        self.quick_frict_var.set(frict)

        self.step_var.set(step)
        self.dur_var.set(dur)
        self.accel_var.set(accel)
        self.frict_var.set(frict)
        self.curve_var.set(curve)

        self._sync_slider_labels()
        self._save_settings()

    def _on_quick_change(self):
        self.settings.step_size = self.quick_step_var.get()
        self.settings.animation_duration_ms = self.quick_dur_var.get()
        self.settings.friction = self.quick_frict_var.get()

        self.step_var.set(self.settings.step_size)
        self.dur_var.set(self.settings.animation_duration_ms)
        self.frict_var.set(self.settings.friction)

        self._sync_slider_labels()
        self._save_settings()

    def _save_settings(self):
        self.settings.step_size = self.step_var.get()
        self.settings.animation_duration_ms = self.dur_var.get()
        self.settings.acceleration_factor = self.accel_var.get()
        self.settings.friction = self.frict_var.get()
        self.settings.easing_curve = self.curve_var.get()
        self.settings.invert_vertical = self.inv_v_var.get()
        self.settings.invert_horizontal = self.inv_h_var.get()

        self.settings.trackpad_mode = self.tp_mode_var.get()
        self.settings.trackpad_deadzone = self.tp_deadzone_var.get()
        self.settings.trackpad_momentum = self.tp_momentum_var.get()
        self.settings.trackpad_invert = self.tp_inv_var.get()

        self.settings.start_with_windows = self.autostart_var.get()
        set_windows_autostart(self.settings.start_with_windows)
        self.settings.start_minimized = self.minimized_var.get()
        self.settings.ctrl_passthrough_zoom = self.ctrl_var.get()
        self.settings.alt_accelerate = self.alt_var.get()

        self.quick_step_var.set(self.settings.step_size)
        self.quick_dur_var.set(self.settings.animation_duration_ms)
        self.quick_frict_var.set(self.settings.friction)
        self._sync_slider_labels()
        self._highlight_matching_preset()

        hook_manager.update_settings(self.settings)
        self._flash_saved("Saved ✓")

    def _add_app(self):
        name = self.app_entry.get().strip()
        if name and name not in self.settings.blacklisted_apps:
            self.settings.blacklisted_apps.append(name)
            self.bl_listbox.insert("end", name)
            self.app_entry.delete(0, "end")
            self._save_settings()

    def _remove_app(self):
        sel = self.bl_listbox.curselection()
        if sel:
            idx = sel[0]
            val = self.bl_listbox.get(idx)
            if val in self.settings.blacklisted_apps:
                self.settings.blacklisted_apps.remove(val)
            self.bl_listbox.delete(idx)
            self._save_settings()

    def _detect_app(self):
        proc = hook_manager.get_foreground_process()
        if proc:
            self.app_entry.delete(0, "end")
            self.app_entry.insert(0, proc)

    def _reset_defaults(self):
        def_s = AppSettings()
        self.settings = def_s
        hook_manager.update_settings(def_s)

        self.step_var.set(def_s.step_size)
        self.dur_var.set(def_s.animation_duration_ms)
        self.accel_var.set(def_s.acceleration_factor)
        self.frict_var.set(def_s.friction)
        self.curve_var.set(def_s.easing_curve)
        self.inv_v_var.set(def_s.invert_vertical)
        self.inv_h_var.set(def_s.invert_horizontal)

        self.tp_mode_var.set(def_s.trackpad_mode)
        self.tp_deadzone_var.set(def_s.trackpad_deadzone)
        self.tp_momentum_var.set(def_s.trackpad_momentum)
        self.tp_inv_var.set(def_s.trackpad_invert)

        self.quick_step_var.set(def_s.step_size)
        self.quick_dur_var.set(def_s.animation_duration_ms)
        self.quick_frict_var.set(def_s.friction)

        self.autostart_var.set(def_s.start_with_windows)
        self.minimized_var.set(def_s.start_minimized)
        self.ctrl_var.set(def_s.ctrl_passthrough_zoom)
        self.alt_var.set(def_s.alt_accelerate)
        set_windows_autostart(def_s.start_with_windows)

        self.bl_listbox.delete(0, "end")
        for app in def_s.blacklisted_apps:
            self.bl_listbox.insert("end", app)

        self._sync_slider_labels()
        self._highlight_matching_preset()
        self._flash_saved("Defaults Restored ✓")

    def _update_metrics(self):
        try:
            intercepted, dispatched = hook_manager.get_metrics()
            self.lbl_activity.config(text=f"Smoothed events: {intercepted:,}")
            self.lbl_intercepted.config(text=f"Input ticks: {intercepted:,}")
            self.lbl_dispatched.config(text=f"Smooth frames: {dispatched:,}")
        except Exception:
            pass
        self.root.after(400, self._update_metrics)

    def hide_to_tray(self):
        self._cancel_flick_anim()
        self.root.withdraw()

    def show_from_tray(self):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()


def launch_gui():
    root = tk.Tk()
    app = GlidifyGUI(root)
    return root, app
