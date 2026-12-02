"""Main CustomTkinter desktop application for Digital Clock."""

from __future__ import annotations

import datetime
import platform
import time
import tkinter as tk
from tkinter import colorchooser, messagebox

import customtkinter as ctk

from .alarm import format_alarm_console_message, parse_alarm_time
from .settings_dialog import open_settings_dialog
from .themes import (
    DATE_FORMATS,
    DEFAULT_FONT_SIZE,
    MAX_FONT_SIZE,
    MIN_FONT_SIZE,
    THEMES,
    pick_mono_family,
    pick_sans_family,
)


class DigitalClockApp:
    """CustomTkinter desktop Digital Clock with settings menu, alarm, stopwatch, and timer."""

    def __init__(self, root: ctk.CTk) -> None:
        self.root = root
        self.root.title("Digital Clock")
        self.root.geometry("760x500")
        self.root.minsize(140, 56)
        self.root.resizable(False, False)

        self.mono_family = pick_mono_family(root)
        self.sans_family = pick_sans_family(root)

        # Core state
        self.mode = "clock"  # "clock" | "stopwatch" | "timer" | "alarm"
        self.theme_names = list(THEMES.keys())
        self.theme_index = 0
        self.date_format_index = 0
        self.is_24h = False
        self.show_seconds = True
        self.compact_mode = False
        self.mini_mode = False
        self._drag_offset_x = 0
        self._drag_offset_y = 0
        self.alpha = 1.0

        # Appearance customization overrides (Settings menu)
        self.custom_bg: str | None = None
        self.custom_fg: str | None = None
        self.clock_font_size = DEFAULT_FONT_SIZE
        self.settings_window: ctk.CTkToplevel | None = None

        # Stopwatch state
        self.sw_running = False
        self.sw_elapsed = 0.0
        self.sw_last_tick = 0.0
        self.sw_laps: list[str] = []

        # Timer state
        self.timer_total = 300.0
        self.timer_remaining = 300.0
        self.timer_running = False
        self.timer_last_tick = 0.0
        self.timer_finished = False

        # Alarm state
        self.alarm_armed = False
        self.alarm_hour = 7
        self.alarm_minute = 30
        self.alarm_label = "Alarm"
        self.alarm_ringing = False
        self.alarm_last_triggered_minute = ""
        self.alarm_alert_window: ctk.CTkToplevel | None = None
        self.alarm_time_var = tk.StringVar(value=f"{self.alarm_hour:02d}:{self.alarm_minute:02d}")
        self.alarm_label_var = tk.StringVar(value=self.alarm_label)
        self.alarm_feedback_var = tk.StringVar(value="")

        # CustomTkinter Fonts
        self.font_clock = ctk.CTkFont(
            family=self.mono_family,
            size=self.clock_font_size,
            weight="bold",
        )
        self.font_ampm = ctk.CTkFont(family=self.mono_family, size=18, weight="bold")
        self.font_date = ctk.CTkFont(family=self.sans_family, size=14)
        self.font_meta = ctk.CTkFont(family=self.mono_family, size=11)
        self.font_ui = ctk.CTkFont(family=self.sans_family, size=12, weight="bold")
        self.font_ui_sm = ctk.CTkFont(family=self.sans_family, size=11)
        self.font_alarm_input = ctk.CTkFont(family=self.mono_family, size=18, weight="bold")

        self._build_menu()
        self._build_ui()
        self._bind_shortcuts()
        self.apply_theme()
        self._tick()

    def _build_menu(self) -> None:
        menubar = tk.Menu(self.root)

        settings_menu = tk.Menu(menubar, tearoff=0)
        settings_menu.add_command(
            label="Appearance Settings...",
            command=lambda: open_settings_dialog(self),
        )
        settings_menu.add_separator()
        settings_menu.add_command(
            label="Change Background Color...",
            command=self.choose_background_color,
        )
        settings_menu.add_command(
            label="Change Text Color...",
            command=self.choose_text_color,
        )

        font_size_menu = tk.Menu(settings_menu, tearoff=0)
        for label, size in [
            ("Small (42 pt)", 42),
            ("Medium (64 pt)", 64),
            ("Large (84 pt)", 84),
            ("Extra Large (104 pt)", 104),
        ]:
            font_size_menu.add_command(
                label=label,
                command=lambda s=size: self.set_font_size(s),
            )
        settings_menu.add_cascade(label="Font Size", menu=font_size_menu)

        theme_menu = tk.Menu(settings_menu, tearoff=0)
        for idx, name in enumerate(self.theme_names):
            theme_menu.add_command(
                label=name,
                command=lambda i=idx: self.select_theme(i),
            )
        settings_menu.add_cascade(label="Color Preset", menu=theme_menu)

        date_menu = tk.Menu(settings_menu, tearoff=0)
        for idx, (label, _) in enumerate(DATE_FORMATS):
            date_menu.add_command(
                label=label,
                command=lambda i=idx: self.set_date_format(i),
            )
        settings_menu.add_cascade(label="Date Format", menu=date_menu)

        settings_menu.add_separator()
        settings_menu.add_command(
            label="Reset Custom Appearance",
            command=self.reset_appearance,
        )
        menubar.add_cascade(label="Settings", menu=settings_menu)

        alarm_menu = tk.Menu(menubar, tearoff=0)
        alarm_menu.add_command(label="Open Alarm Tab", command=lambda: self.set_mode("alarm"))
        alarm_menu.add_command(label="Test Alarm Alert", command=self.trigger_alarm_now)
        menubar.add_cascade(label="Alarm", menu=alarm_menu)

        self.menubar = menubar
        self.root.config(menu=menubar)

    def _build_ui(self) -> None:
        self.header_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        self.header_frame.pack(fill="x", padx=20, pady=(14, 6))

        self.mode_bar = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        self.mode_bar.pack(side="left")

        self.mode_buttons: dict[str, ctk.CTkButton] = {}
        for key, label, btn_w in [
            ("clock", "Clock", 68),
            ("stopwatch", "Stopwatch", 86),
            ("timer", "Timer", 68),
            ("alarm", "Alarm", 68),
        ]:
            btn = ctk.CTkButton(
                self.mode_bar,
                text=label,
                font=self.font_ui,
                width=btn_w,
                height=32,
                corner_radius=8,
                command=lambda m=key: self.set_mode(m),
            )
            btn.pack(side="left", padx=(0, 6))
            self.mode_buttons[key] = btn

        self.window_bar = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        self.window_bar.pack(side="right")

        self.btn_settings = ctk.CTkButton(
            self.window_bar,
            text="Settings",
            font=self.font_ui_sm,
            width=72,
            height=30,
            corner_radius=8,
            command=lambda: open_settings_dialog(self),
        )
        self.btn_settings.pack(side="left", padx=(0, 6))

        self.btn_mini = ctk.CTkButton(
            self.window_bar,
            text="Mini Clock",
            font=self.font_ui_sm,
            width=82,
            height=30,
            corner_radius=8,
            command=self.toggle_mini_mode,
        )
        self.btn_mini.pack(side="left", padx=(0, 6))

        self.btn_compact = ctk.CTkButton(
            self.window_bar,
            text="Compact",
            font=self.font_ui_sm,
            width=74,
            height=30,
            corner_radius=8,
            command=self.toggle_compact,
        )
        self.btn_compact.pack(side="left", padx=(0, 6))

        self.btn_theme = ctk.CTkButton(
            self.window_bar,
            text="Theme",
            font=self.font_ui_sm,
            width=114,
            height=30,
            corner_radius=8,
            command=self.cycle_theme,
        )
        self.btn_theme.pack(side="left")

        # Mode-specific interactive controls (packed BEFORE center_frame so large fonts never hide options)
        self.controls_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        self.controls_frame.pack(fill="x", side="bottom", padx=20, pady=(4, 14))

        self.mode_controls = ctk.CTkFrame(self.controls_frame, fg_color="transparent")
        self.mode_controls.pack(fill="x")

        self.utility_row = ctk.CTkFrame(self.controls_frame, fg_color="transparent")
        self.utility_row.pack(fill="x", pady=(12, 0))

        self.lbl_opacity = ctk.CTkLabel(
            self.utility_row,
            text="Opacity",
            font=self.font_ui_sm,
            fg_color="transparent",
        )
        self.lbl_opacity.pack(side="left")

        self.opacity_slider = ctk.CTkSlider(
            self.utility_row,
            from_=45,
            to=100,
            number_of_steps=55,
            width=130,
            command=self._on_opacity_change,
        )
        self.opacity_slider.set(100)
        self.opacity_slider.pack(side="left", padx=(10, 16))

        self.lbl_shortcuts = ctk.CTkLabel(
            self.utility_row,
            text="F: 12/24h  |  T: Theme  |  M: Compact  |  S: Settings",
            font=self.font_ui_sm,
            fg_color="transparent",
        )
        self.lbl_shortcuts.pack(side="right")

        # Main central display (packed last with expand=True so header & controls always stay visible)
        self.center_frame = ctk.CTkFrame(self.root, fg_color="transparent", corner_radius=0)
        self.center_frame.pack(expand=True, fill="both", padx=24, pady=12)

        self.display_stack = ctk.CTkFrame(self.center_frame, fg_color="transparent")
        self.display_stack.pack(expand=True)

        self.time_row = ctk.CTkFrame(self.display_stack, fg_color="transparent")
        self.time_row.pack()

        self.lbl_time = ctk.CTkLabel(
            self.time_row,
            text="00:00:00",
            font=self.font_clock,
            fg_color="transparent",
        )
        self.lbl_time.pack(side="left", anchor="s")

        self.lbl_ampm = ctk.CTkLabel(
            self.time_row,
            text="",
            font=self.font_ampm,
            fg_color="transparent",
        )
        self.ampm_packed = False

        self.lbl_subtitle = ctk.CTkLabel(
            self.display_stack,
            text="",
            font=self.font_date,
            fg_color="transparent",
        )
        self.lbl_subtitle.pack(pady=(6, 0))

        self.lbl_meta = ctk.CTkLabel(
            self.display_stack,
            text="",
            font=self.font_meta,
            fg_color="transparent",
        )
        self.lbl_meta.pack(pady=(4, 0))

        self._bind_mini_interactions()
        self._render_mode_controls()

    def _bind_mini_interactions(self) -> None:
        """Allow dragging, double-clicking to restore, and right-clicking in Mini Clock mode."""
        widgets = (
            self.center_frame,
            self.display_stack,
            self.time_row,
            self.lbl_time,
            self.lbl_ampm,
            self.lbl_subtitle,
        )
        for w in widgets:
            w.bind("<ButtonPress-1>", self._start_window_drag)
            w.bind("<B1-Motion>", self._on_window_drag)
            w.bind("<Double-Button-1>", self._on_mini_double_click)
            w.bind("<Button-3>", self._on_mini_context_menu)
            w.bind("<Button-2>", self._on_mini_context_menu)

    def _start_window_drag(self, event: tk.Event) -> None:
        if not self.mini_mode:
            return
        self._drag_offset_x = event.x_root - self.root.winfo_x()
        self._drag_offset_y = event.y_root - self.root.winfo_y()

    def _on_window_drag(self, event: tk.Event) -> None:
        if not self.mini_mode:
            return
        new_x = event.x_root - self._drag_offset_x
        new_y = event.y_root - self._drag_offset_y
        self.root.geometry(f"+{new_x}+{new_y}")

    def _on_mini_double_click(self, _event: tk.Event) -> None:
        if self.mini_mode:
            self.toggle_mini_mode()

    def _on_mini_context_menu(self, event: tk.Event) -> None:
        if not self.mini_mode:
            return
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Restore Full Window", command=self.toggle_mini_mode)
        menu.add_command(label="Toggle 12h / 24h", command=self.toggle_24h)
        menu.add_command(label="Toggle Seconds", command=self.toggle_seconds)
        menu.add_command(label="Next Date Format", command=self.cycle_date_format)
        menu.add_command(label="Cycle Theme", command=self.cycle_theme)
        menu.add_separator()
        menu.add_command(label="Quit", command=self.root.destroy)
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def _bind_shortcuts(self) -> None:
        self.root.bind("<space>", self._on_space)
        self.root.bind("f", lambda _e: self._if_not_entry(self.toggle_24h))
        self.root.bind("F", lambda _e: self._if_not_entry(self.toggle_24h))
        self.root.bind("t", lambda _e: self._if_not_entry(self.cycle_theme))
        self.root.bind("T", lambda _e: self._if_not_entry(self.cycle_theme))
        self.root.bind("m", lambda _e: self._if_not_entry(self.toggle_compact))
        self.root.bind("M", lambda _e: self._if_not_entry(self.toggle_compact))
        self.root.bind("s", lambda _e: self._if_not_entry(lambda: open_settings_dialog(self)))
        self.root.bind("S", lambda _e: self._if_not_entry(lambda: open_settings_dialog(self)))
        self.root.bind("<Escape>", lambda _e: self.toggle_mini_mode() if self.mini_mode else None)

    def _if_not_entry(self, fn: object) -> None:
        focused = self.root.focus_get()
        if isinstance(focused, tk.Entry):
            return
        fn()  # type: ignore[operator]

    def _on_space(self, _event: tk.Event) -> None:
        focused = self.root.focus_get()
        if isinstance(focused, tk.Entry):
            return
        if self.mode == "stopwatch":
            self.toggle_stopwatch()
        elif self.mode == "timer":
            self.toggle_timer()
        elif self.mode == "alarm" and self.alarm_ringing:
            self.dismiss_alarm()

    def _clear_mode_controls(self) -> None:
        for child in self.mode_controls.winfo_children():
            child.destroy()

    def make_button(
        self,
        parent: ctk.CTkBaseClass,
        text: str,
        command: object,
        primary: bool = False,
        width: int = 100,
    ) -> ctk.CTkButton:
        t = self.current_theme()
        return ctk.CTkButton(
            parent,
            text=text,
            font=self.font_ui,
            fg_color=t["accent"] if primary else t["surface"],
            hover_color=t["accent_hover"] if primary else t["hover"],
            text_color=t["accent_fg"] if primary else t["fg"],
            width=width,
            height=32,
            corner_radius=8,
            command=command,  # type: ignore[arg-type]
        )

    def _render_mode_controls(self) -> None:
        self._clear_mode_controls()
        t = self.current_theme()

        row = ctk.CTkFrame(self.mode_controls, fg_color="transparent")
        row.pack()

        if self.mode == "clock":
            fmt_label = "24-Hour" if self.is_24h else "12-Hour"
            sec_label = "Hide Seconds" if self.show_seconds else "Show Seconds"
            date_label = DATE_FORMATS[self.date_format_index][0]
            self.make_button(
                row, f"Format: {fmt_label}", self.toggle_24h, primary=True, width=132
            ).pack(side="left", padx=4)
            self.make_button(row, sec_label, self.toggle_seconds, width=112).pack(
                side="left", padx=4
            )
            self.make_button(
                row, f"Date: {date_label}", self.cycle_date_format, width=132
            ).pack(side="left", padx=4)
            self.make_button(
                row, "Appearance Settings", lambda: open_settings_dialog(self), width=150
            ).pack(side="left", padx=4)

        elif self.mode == "stopwatch":
            run_label = "Pause" if self.sw_running else ("Resume" if self.sw_elapsed > 0 else "Start")
            self.make_button(row, run_label, self.toggle_stopwatch, primary=True, width=96).pack(
                side="left", padx=4
            )
            self.make_button(row, "Lap", self.record_lap, width=82).pack(side="left", padx=4)
            self.make_button(row, "Reset", self.reset_stopwatch, width=82).pack(side="left", padx=4)

            if self.sw_laps:
                lap_text = "   |   ".join(self.sw_laps[-3:])
                ctk.CTkLabel(
                    self.mode_controls,
                    text=lap_text,
                    font=self.font_meta,
                    text_color=t["muted"],
                    fg_color="transparent",
                ).pack(pady=(6, 0))

        elif self.mode == "timer":
            run_label = "Pause" if self.timer_running else "Start"
            self.make_button(row, run_label, self.toggle_timer, primary=True, width=92).pack(
                side="left", padx=4
            )
            self.make_button(row, "Reset", self.reset_timer, width=82).pack(side="left", padx=4)
            for mins in (1, 5, 15, 25):
                self.make_button(
                    row,
                    f"{mins}m",
                    lambda m=mins: self.set_timer_minutes(m),
                    width=58,
                ).pack(side="left", padx=3)

        elif self.mode == "alarm":
            row.pack_forget()
            input_row = ctk.CTkFrame(self.mode_controls, fg_color="transparent")
            input_row.pack(pady=(0, 8), anchor="center")

            ctk.CTkLabel(
                input_row,
                text="Time (HH:MM):",
                font=self.font_ui_sm,
                text_color=t["muted"],
                fg_color="transparent",
            ).pack(side="left", padx=(0, 6))

            time_entry = ctk.CTkEntry(
                input_row,
                textvariable=self.alarm_time_var,
                width=116,
                height=38,
                justify="center",
                font=self.font_alarm_input,
                fg_color=t["surface"],
                text_color=t["fg"],
                border_color=t["border"],
            )
            time_entry.pack(side="left", padx=(0, 10))
            time_entry.bind("<Return>", lambda _e: self.apply_alarm_input(arm=True))

            ctk.CTkLabel(
                input_row,
                text="Label:",
                font=self.font_ui_sm,
                text_color=t["muted"],
                fg_color="transparent",
            ).pack(side="left", padx=(0, 6))

            label_entry = ctk.CTkEntry(
                input_row,
                textvariable=self.alarm_label_var,
                width=148,
                height=34,
                font=self.font_ui_sm,
                fg_color=t["surface"],
                text_color=t["fg"],
                border_color=t["border"],
            )
            label_entry.pack(side="left", padx=(0, 10))
            label_entry.bind("<Return>", lambda _e: self.apply_alarm_input(arm=True))

            self.make_button(
                input_row,
                "Set & Arm",
                lambda: self.apply_alarm_input(arm=True),
                primary=True,
                width=98,
            ).pack(side="left")

            action_row = ctk.CTkFrame(self.mode_controls, fg_color="transparent")
            action_row.pack(anchor="center")

            self.make_button(action_row, "-1h", lambda: self.adjust_alarm(-1, 0), width=54).pack(
                side="left", padx=2
            )
            self.make_button(action_row, "+1h", lambda: self.adjust_alarm(1, 0), width=54).pack(
                side="left", padx=2
            )
            self.make_button(action_row, "-5m", lambda: self.adjust_alarm(0, -5), width=54).pack(
                side="left", padx=2
            )
            self.make_button(action_row, "+5m", lambda: self.adjust_alarm(0, 5), width=54).pack(
                side="left", padx=2
            )

            if self.alarm_ringing:
                self.make_button(
                    action_row, "Dismiss Alarm", self.dismiss_alarm, primary=True, width=124
                ).pack(side="left", padx=6)
            else:
                arm_label = "Disarm" if self.alarm_armed else "Arm"
                self.make_button(action_row, arm_label, self.toggle_alarm, width=82).pack(
                    side="left", padx=6
                )

            self.make_button(action_row, "Test Alert", self.trigger_alarm_now, width=94).pack(
                side="left", padx=2
            )

            if self.alarm_feedback_var.get():
                ctk.CTkLabel(
                    self.mode_controls,
                    textvariable=self.alarm_feedback_var,
                    font=self.font_meta,
                    text_color=t["accent"],
                    fg_color="transparent",
                ).pack(pady=(6, 0))

    def current_theme(self) -> dict[str, str]:
        base = dict(THEMES[self.theme_names[self.theme_index]])
        if self.custom_bg:
            base["bg"] = self.custom_bg
        if self.custom_fg:
            base["fg"] = self.custom_fg
        return base

    def apply_theme(self) -> None:
        t = self.current_theme()
        ctk.set_appearance_mode(t["mode"])
        self.root.configure(fg_color=t["bg"])

        for key, btn in self.mode_buttons.items():
            active = key == self.mode
            btn.configure(
                fg_color=t["accent"] if active else t["surface"],
                hover_color=t["accent_hover"] if active else t["hover"],
                text_color=t["accent_fg"] if active else t["fg"],
            )

        self.btn_settings.configure(
            fg_color=t["surface"],
            hover_color=t["hover"],
            text_color=t["fg"],
        )
        self.btn_mini.configure(
            fg_color=t["accent"] if self.mini_mode else t["surface"],
            hover_color=t["accent_hover"] if self.mini_mode else t["hover"],
            text_color=t["accent_fg"] if self.mini_mode else t["fg"],
        )
        self.btn_compact.configure(
            fg_color=t["accent"] if self.compact_mode else t["surface"],
            hover_color=t["accent_hover"] if self.compact_mode else t["hover"],
            text_color=t["accent_fg"] if self.compact_mode else t["fg"],
        )
        self.btn_theme.configure(
            fg_color=t["surface"],
            hover_color=t["hover"],
            text_color=t["fg"],
            text=self.theme_names[self.theme_index],
        )

        self.center_frame.configure(
            border_width=1 if self.mini_mode else 0,
            border_color=t["border"],
        )
        self.lbl_time.configure(text_color=t["fg"])
        self.lbl_ampm.configure(text_color=t["accent"])
        self.lbl_subtitle.configure(text_color=t["fg"] if self.mini_mode else t["muted"])
        self.lbl_meta.configure(text_color=t["muted"])
        self.lbl_opacity.configure(text_color=t["muted"])
        self.lbl_shortcuts.configure(text_color=t["muted"])
        self.opacity_slider.configure(
            fg_color=t["surface"],
            progress_color=t["accent"],
            button_color=t["accent"],
            button_hover_color=t["accent_hover"],
        )

        self._render_mode_controls()

    # Settings & customization methods
    def choose_background_color(self) -> None:
        initial = self.current_theme()["bg"]
        _, hex_color = colorchooser.askcolor(
            color=initial,
            title="Choose Digital Clock Background Color",
            parent=self.root,
        )
        if hex_color:
            self.custom_bg = hex_color
            self.apply_theme()

    def choose_text_color(self) -> None:
        initial = self.current_theme()["fg"]
        _, hex_color = colorchooser.askcolor(
            color=initial,
            title="Choose Digital Clock Text Color",
            parent=self.root,
        )
        if hex_color:
            self.custom_fg = hex_color
            self.apply_theme()

    def _ensure_window_fits(self) -> None:
        """Keep the window sized cleanly so neither large fonts nor controls clip."""
        self.root.update_idletasks()
        if self.mini_mode:
            req_w = max(156, self.root.winfo_reqwidth() + 18)
            req_h = max(60, self.root.winfo_reqheight() + 10)
            self.root.geometry(f"{req_w}x{req_h}")
            return

        base_w, base_h = (720, 390) if self.compact_mode else (760, 500)
        req_w = max(base_w, self.root.winfo_reqwidth() + 16)
        req_h = max(base_h, self.root.winfo_reqheight() + 12)
        self.root.geometry(f"{req_w}x{req_h}")

    def _apply_clock_font_size(self) -> None:
        if self.mini_mode:
            self.font_clock.configure(size=18)
            self.font_ampm.configure(size=10)
            self.font_date.configure(size=11)
        elif self.compact_mode:
            effective = max(MIN_FONT_SIZE, int(self.clock_font_size * 0.72))
            self.font_clock.configure(size=effective)
            self.font_ampm.configure(size=max(12, int(effective * 0.28)))
            self.font_date.configure(size=14)
        else:
            self.font_clock.configure(size=self.clock_font_size)
            self.font_ampm.configure(size=max(12, int(self.clock_font_size * 0.28)))
            self.font_date.configure(size=14)
        self._ensure_window_fits()

    def set_font_size(self, size: int) -> None:
        clamped = max(MIN_FONT_SIZE, min(MAX_FONT_SIZE, int(size)))
        self.clock_font_size = clamped
        self._apply_clock_font_size()

    def set_date_format(self, index: int) -> None:
        self.date_format_index = index % len(DATE_FORMATS)
        self._render_mode_controls()

    def cycle_date_format(self) -> None:
        self.set_date_format(self.date_format_index + 1)

    def select_theme(self, index: int) -> None:
        self.theme_index = index % len(self.theme_names)
        self.custom_bg = None
        self.custom_fg = None
        self.apply_theme()

    def reset_appearance(self) -> None:
        self.custom_bg = None
        self.custom_fg = None
        self.date_format_index = 0
        self.set_font_size(DEFAULT_FONT_SIZE)
        self.apply_theme()

    # Windows-taskbar-style Mini Clock mode
    def toggle_mini_mode(self) -> None:
        self.mini_mode = not self.mini_mode
        if self.mini_mode:
            self.mode = "clock"
            self.root.config(menu="")
            self.header_frame.pack_forget()
            self.controls_frame.pack_forget()
            self.lbl_meta.pack_forget()
            self.lbl_subtitle.pack_configure(pady=(1, 0))
            self.center_frame.pack_configure(padx=0, pady=0)
            self.display_stack.pack_configure(padx=10, pady=5)
            self.root.overrideredirect(True)
            self.root.attributes("-topmost", True)
            if self.ampm_packed:
                self.lbl_ampm.pack_configure(padx=(5, 0), pady=(0, 2))
            self.apply_theme()
            self._apply_clock_font_size()
            # Place near bottom-right taskbar corner initially; user can drag anywhere
            self.root.update_idletasks()
            w = max(144, self.root.winfo_reqwidth() + 18)
            h = max(56, self.root.winfo_reqheight() + 10)
            x = max(0, self.root.winfo_screenwidth() - w - 16)
            y = max(0, self.root.winfo_screenheight() - h - 48)
            self.root.geometry(f"{w}x{h}+{x}+{y}")
        else:
            self.root.overrideredirect(False)
            self.root.attributes("-topmost", False)
            self.root.config(menu=self.menubar)
            if self.ampm_packed:
                self.lbl_ampm.pack_configure(padx=(10, 0), pady=(0, 12))
            self.center_frame.pack_forget()
            self.header_frame.pack(fill="x", padx=20, pady=(14, 6))
            self.controls_frame.pack(fill="x", side="bottom", padx=20, pady=(4, 14))
            self.center_frame.pack(expand=True, fill="both", padx=24, pady=12)
            self.display_stack.pack_configure(padx=0, pady=0)
            self.lbl_subtitle.pack_configure(pady=(6, 0))
            if self.compact_mode:
                self.lbl_meta.pack_forget()
                self.lbl_shortcuts.pack_forget()
                self.header_frame.pack_configure(padx=14, pady=(10, 4))
                self.center_frame.pack_configure(padx=16, pady=4)
                self.controls_frame.pack_configure(padx=14, pady=(2, 10))
            else:
                self.lbl_meta.pack(pady=(4, 0))
                self.lbl_shortcuts.pack(side="right")
            self.apply_theme()
            self._apply_clock_font_size()

    # Actions
    def set_mode(self, mode: str) -> None:
        self.mode = mode
        self.apply_theme()
        self._ensure_window_fits()

    def toggle_24h(self) -> None:
        self.is_24h = not self.is_24h
        self._render_mode_controls()

    def toggle_seconds(self) -> None:
        self.show_seconds = not self.show_seconds
        self._render_mode_controls()

    def cycle_theme(self) -> None:
        self.theme_index = (self.theme_index + 1) % len(self.theme_names)
        self.custom_bg = None
        self.custom_fg = None
        self.apply_theme()

    def toggle_compact(self) -> None:
        if self.mini_mode:
            self.toggle_mini_mode()
        self.compact_mode = not self.compact_mode
        if self.compact_mode:
            self.lbl_meta.pack_forget()
            self.lbl_shortcuts.pack_forget()
            self.header_frame.pack_configure(padx=14, pady=(10, 4))
            self.center_frame.pack_configure(padx=16, pady=4)
            self.controls_frame.pack_configure(padx=14, pady=(2, 10))
        else:
            self.lbl_meta.pack(pady=(4, 0))
            self.lbl_shortcuts.pack(side="right")
            self.header_frame.pack_configure(padx=20, pady=(14, 6))
            self.center_frame.pack_configure(padx=24, pady=12)
            self.controls_frame.pack_configure(padx=20, pady=(4, 14))
        self.apply_theme()
        self._apply_clock_font_size()

    def _on_opacity_change(self, value: float) -> None:
        self.alpha = max(0.45, min(1.0, float(value) / 100.0))
        try:
            self.root.attributes("-alpha", self.alpha)
        except tk.TclError:
            pass

    # Stopwatch methods
    def toggle_stopwatch(self) -> None:
        now = time.monotonic()
        if self.sw_running:
            self.sw_elapsed += now - self.sw_last_tick
            self.sw_running = False
        else:
            self.sw_last_tick = now
            self.sw_running = True
        self._render_mode_controls()

    def record_lap(self) -> None:
        elapsed = self._current_stopwatch_seconds()
        if elapsed <= 0:
            return
        mins, rem = divmod(elapsed, 60)
        secs = int(rem)
        centis = int((rem - secs) * 100)
        self.sw_laps.append(f"L{len(self.sw_laps) + 1} {int(mins):02d}:{secs:02d}.{centis:02d}")
        self._render_mode_controls()

    def reset_stopwatch(self) -> None:
        self.sw_running = False
        self.sw_elapsed = 0.0
        self.sw_laps.clear()
        self._render_mode_controls()

    def _current_stopwatch_seconds(self) -> float:
        if self.sw_running:
            return self.sw_elapsed + (time.monotonic() - self.sw_last_tick)
        return self.sw_elapsed

    # Timer methods
    def set_timer_minutes(self, minutes: int) -> None:
        self.timer_running = False
        self.timer_finished = False
        self.timer_total = float(minutes * 60)
        self.timer_remaining = self.timer_total
        self._render_mode_controls()

    def toggle_timer(self) -> None:
        if self.timer_remaining <= 0:
            self.timer_remaining = self.timer_total
        self.timer_finished = False
        now = time.monotonic()
        if self.timer_running:
            self.timer_remaining = max(0.0, self.timer_remaining - (now - self.timer_last_tick))
            self.timer_running = False
        else:
            self.timer_last_tick = now
            self.timer_running = True
        self._render_mode_controls()

    def reset_timer(self) -> None:
        self.timer_running = False
        self.timer_finished = False
        self.timer_remaining = self.timer_total
        self._render_mode_controls()

    # Alarm methods
    def apply_alarm_input(self, arm: bool = True) -> None:
        parsed = parse_alarm_time(self.alarm_time_var.get())
        if parsed is None:
            self.alarm_feedback_var.set("Invalid time format. Use HH:MM (e.g. 07:30 or 19:45).")
            return
        self.alarm_hour, self.alarm_minute = parsed
        self.alarm_label = self.alarm_label_var.get().strip() or "Alarm"
        self.alarm_time_var.set(f"{self.alarm_hour:02d}:{self.alarm_minute:02d}")
        self.alarm_last_triggered_minute = ""
        self.alarm_ringing = False
        if arm:
            self.alarm_armed = True
            self.alarm_feedback_var.set(
                f"Alarm armed for {self.alarm_hour:02d}:{self.alarm_minute:02d} ({self.alarm_label})"
            )
            print(
                f"[ALARM SET] {self.alarm_hour:02d}:{self.alarm_minute:02d} — {self.alarm_label}",
                flush=True,
            )
        self._render_mode_controls()

    def adjust_alarm(self, dh: int, dm: int) -> None:
        total_minutes = (self.alarm_hour * 60 + self.alarm_minute + dh * 60 + dm) % (24 * 60)
        self.alarm_hour, self.alarm_minute = divmod(total_minutes, 60)
        self.alarm_time_var.set(f"{self.alarm_hour:02d}:{self.alarm_minute:02d}")
        self.alarm_last_triggered_minute = ""
        self.alarm_feedback_var.set("")
        self._render_mode_controls()

    def toggle_alarm(self) -> None:
        if not self.alarm_armed:
            self.apply_alarm_input(arm=True)
        else:
            self.alarm_armed = False
            self.alarm_ringing = False
            self.alarm_feedback_var.set("Alarm disarmed.")
            self._render_mode_controls()

    def trigger_alarm_now(self) -> None:
        self._fire_alarm(datetime.datetime.now().astimezone())

    def _fire_alarm(self, now: datetime.datetime) -> None:
        self.alarm_ringing = True
        label = self.alarm_label_var.get().strip() or self.alarm_label or "Alarm"
        msg = format_alarm_console_message(now, self.alarm_hour, self.alarm_minute, label)
        print(msg, flush=True)
        self.alarm_feedback_var.set(msg)
        self.root.bell()
        self._show_alarm_alert(now.strftime("%H:%M:%S"), label)
        if self.mode == "alarm":
            self._render_mode_controls()

    def _show_alarm_alert(self, timestamp: str, label: str) -> None:
        if self.alarm_alert_window is not None and self.alarm_alert_window.winfo_exists():
            self.alarm_alert_window.lift()
            return

        t = self.current_theme()
        popup = ctk.CTkToplevel(self.root)
        popup.title("Digital Clock — Alarm Alert")
        popup.geometry("380x190")
        popup.resizable(False, False)
        popup.configure(fg_color=t["bg"])
        popup.attributes("-topmost", True)
        popup.after(100, popup.lift)
        self.alarm_alert_window = popup

        body = ctk.CTkFrame(popup, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=22, pady=20)

        ctk.CTkLabel(
            body,
            text=f"Alarm: {label}",
            font=self.font_date,
            text_color=t["danger"],
            fg_color="transparent",
        ).pack(anchor="w")

        ctk.CTkLabel(
            body,
            text=f"Current time reached {timestamp}",
            font=self.font_meta,
            text_color=t["fg"],
            fg_color="transparent",
        ).pack(anchor="w", pady=(10, 0))

        self.make_button(
            body, "Dismiss Alarm", self.dismiss_alarm, primary=True, width=130
        ).pack(side="bottom", anchor="e")

    def dismiss_alarm(self) -> None:
        self.alarm_ringing = False
        self.alarm_armed = False
        self.alarm_feedback_var.set("Alarm dismissed.")
        if self.alarm_alert_window is not None and self.alarm_alert_window.winfo_exists():
            self.alarm_alert_window.destroy()
        self.alarm_alert_window = None
        self._render_mode_controls()

    def _set_ampm_text(self, text: str) -> None:
        if text:
            self.lbl_ampm.configure(text=text)
            if not self.ampm_packed:
                pad_x = (5, 0) if self.mini_mode else (10, 0)
                pad_y = (0, 2) if self.mini_mode else (0, 12)
                self.lbl_ampm.pack(side="left", anchor="s", padx=pad_x, pady=pad_y)
                self.ampm_packed = True
        else:
            if self.ampm_packed:
                self.lbl_ampm.pack_forget()
                self.ampm_packed = False
            self.lbl_ampm.configure(text="")

    # Main tick loop
    def _tick(self) -> None:
        now = datetime.datetime.now().astimezone()
        t = self.current_theme()

        hhmm = now.strftime("%H:%M")
        if (
            self.alarm_armed
            and not self.alarm_ringing
            and now.hour == self.alarm_hour
            and now.minute == self.alarm_minute
            and self.alarm_last_triggered_minute != hhmm
        ):
            self.alarm_last_triggered_minute = hhmm
            self._fire_alarm(now)

        if self.alarm_ringing and now.second % 2 == 0:
            self.root.bell()

        if self.mode == "clock":
            if self.is_24h:
                fmt = "%H:%M:%S" if self.show_seconds else "%H:%M"
                self.lbl_time.configure(text=now.strftime(fmt), text_color=t["fg"])
                self._set_ampm_text("")
            else:
                fmt = "%I:%M:%S" if self.show_seconds else "%I:%M"
                self.lbl_time.configure(text=now.strftime(fmt), text_color=t["fg"])
                self._set_ampm_text(now.strftime("%p"))

            _, date_fmt = DATE_FORMATS[self.date_format_index]
            self.lbl_subtitle.configure(text=now.strftime(date_fmt))
            tz_name = now.tzname() or "Local"
            utc_offset = now.strftime("%z")
            formatted_offset = (
                f"UTC{utc_offset[:3]}:{utc_offset[3:]}" if len(utc_offset) == 5 else ""
            )
            alarm_note = (
                f"  ·  Alarm {self.alarm_hour:02d}:{self.alarm_minute:02d}"
                if self.alarm_armed
                else ""
            )
            self.lbl_meta.configure(
                text=f"{tz_name} · {formatted_offset} · Python {platform.python_version()}{alarm_note}"
            )

        elif self.mode == "stopwatch":
            elapsed = self._current_stopwatch_seconds()
            hours = int(elapsed // 3600)
            mins = int((elapsed % 3600) // 60)
            secs = int(elapsed % 60)
            centis = int((elapsed - int(elapsed)) * 100)
            if hours > 0:
                self.lbl_time.configure(
                    text=f"{hours:02d}:{mins:02d}:{secs:02d}", text_color=t["fg"]
                )
                self._set_ampm_text(f".{centis:02d}")
            else:
                self.lbl_time.configure(
                    text=f"{mins:02d}:{secs:02d}.{centis:02d}", text_color=t["fg"]
                )
                self._set_ampm_text("")
            status = "Running" if self.sw_running else ("Paused" if elapsed > 0 else "Ready")
            self.lbl_subtitle.configure(text=f"Stopwatch · {status}")
            self.lbl_meta.configure(text=f"{len(self.sw_laps)} recorded laps")

        elif self.mode == "timer":
            if self.timer_running:
                now_mono = time.monotonic()
                self.timer_remaining = max(
                    0.0, self.timer_remaining - (now_mono - self.timer_last_tick)
                )
                self.timer_last_tick = now_mono
                if self.timer_remaining <= 0.0:
                    self.timer_running = False
                    self.timer_finished = True
                    print("[TIMER] Countdown completed!", flush=True)
                    self.root.bell()
                    messagebox.showinfo("Digital Clock", "Countdown timer finished!", parent=self.root)
                    self._render_mode_controls()

            rem = int(round(self.timer_remaining))
            mins, secs = divmod(rem, 60)
            hours, mins = divmod(mins, 60)
            if hours > 0:
                self.lbl_time.configure(
                    text=f"{hours:02d}:{mins:02d}:{secs:02d}",
                    text_color=t["danger"] if self.timer_finished else t["fg"],
                )
            else:
                self.lbl_time.configure(
                    text=f"{mins:02d}:{secs:02d}",
                    text_color=t["danger"] if self.timer_finished else t["fg"],
                )
            self._set_ampm_text("")
            state_txt = (
                "Completed"
                if self.timer_finished
                else ("Counting down" if self.timer_running else "Paused")
            )
            self.lbl_subtitle.configure(text=f"Countdown Timer · {state_txt}")
            self.lbl_meta.configure(text=f"Preset total: {int(self.timer_total // 60)} min")

        elif self.mode == "alarm":
            if self.is_24h:
                alarm_str = f"{self.alarm_hour:02d}:{self.alarm_minute:02d}"
                ampm_str = ""
            else:
                h12 = self.alarm_hour % 12 or 12
                alarm_str = f"{h12:02d}:{self.alarm_minute:02d}"
                ampm_str = "AM" if self.alarm_hour < 12 else "PM"

            self.lbl_time.configure(
                text=alarm_str,
                text_color=t["danger"] if self.alarm_ringing else t["fg"],
            )
            self._set_ampm_text(ampm_str)
            if self.alarm_ringing:
                self.lbl_subtitle.configure(text=f"Alarm Ringing · {self.alarm_label}")
            elif self.alarm_armed:
                self.lbl_subtitle.configure(text=f"Alarm Armed · {self.alarm_label}")
            else:
                self.lbl_subtitle.configure(text=f"Alarm Disarmed · {self.alarm_label}")
            self.lbl_meta.configure(text=f"Current time: {now.strftime('%H:%M:%S')}")

        self.root.after(50, self._tick)


def main() -> None:
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    root = ctk.CTk()
    DigitalClockApp(root)
    root.mainloop()
