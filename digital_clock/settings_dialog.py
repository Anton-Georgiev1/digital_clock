"""CustomTkinter appearance settings dialog for background color, text color, and font size."""

from __future__ import annotations

import tkinter as tk
from typing import TYPE_CHECKING

import customtkinter as ctk

from .themes import DATE_FORMATS, DEFAULT_FONT_SIZE, MAX_FONT_SIZE, MIN_FONT_SIZE

if TYPE_CHECKING:
    from .app import DigitalClockApp


def open_settings_dialog(app: DigitalClockApp) -> None:
    """Open or focus the CustomTkinter Appearance Settings window."""
    if app.settings_window is not None and app.settings_window.winfo_exists():
        app.settings_window.lift()
        app.settings_window.focus_force()
        return

    t = app.current_theme()
    win = ctk.CTkToplevel(app.root)
    win.title("Digital Clock — Settings")
    win.geometry("450x460")
    win.resizable(False, False)
    win.configure(fg_color=t["bg"])
    win.after(100, win.lift)
    app.settings_window = win

    container = ctk.CTkFrame(win, fg_color="transparent")
    container.pack(fill="both", expand=True, padx=22, pady=20)

    ctk.CTkLabel(
        container,
        text="Display Appearance",
        font=app.font_date,
        text_color=t["fg"],
    ).pack(anchor="w", pady=(0, 14))

    # Background color row
    bg_row = ctk.CTkFrame(container, fg_color="transparent")
    bg_row.pack(fill="x", pady=6)
    ctk.CTkLabel(
        bg_row,
        text="Background Color",
        font=app.font_ui,
        text_color=t["fg"],
    ).pack(side="left")

    bg_hex_var = tk.StringVar(value=app.current_theme()["bg"])

    def pick_bg() -> None:
        app.choose_background_color()
        bg_hex_var.set(app.current_theme()["bg"])

    app.make_button(bg_row, "Pick Color", pick_bg, width=92).pack(side="right")
    ctk.CTkEntry(
        bg_row,
        textvariable=bg_hex_var,
        width=96,
        font=app.font_meta,
        fg_color=t["surface"],
        text_color=t["fg"],
        border_color=t["border"],
    ).pack(side="right", padx=8)

    # Text color row
    fg_row = ctk.CTkFrame(container, fg_color="transparent")
    fg_row.pack(fill="x", pady=6)
    ctk.CTkLabel(
        fg_row,
        text="Text Color",
        font=app.font_ui,
        text_color=t["fg"],
    ).pack(side="left")

    fg_hex_var = tk.StringVar(value=app.current_theme()["fg"])

    def pick_fg() -> None:
        app.choose_text_color()
        fg_hex_var.set(app.current_theme()["fg"])

    app.make_button(fg_row, "Pick Color", pick_fg, width=92).pack(side="right")
    ctk.CTkEntry(
        fg_row,
        textvariable=fg_hex_var,
        width=96,
        font=app.font_meta,
        fg_color=t["surface"],
        text_color=t["fg"],
        border_color=t["border"],
    ).pack(side="right", padx=8)

    def apply_hex_colors() -> None:
        for field, attr in (
            (bg_hex_var.get().strip(), "custom_bg"),
            (fg_hex_var.get().strip(), "custom_fg"),
        ):
            if field.startswith("#") and len(field) in (4, 7):
                try:
                    win.winfo_rgb(field)
                    setattr(app, attr, field)
                except tk.TclError:
                    pass
        app.apply_theme()

    # Date format row
    date_row = ctk.CTkFrame(container, fg_color="transparent")
    date_row.pack(fill="x", pady=(8, 4))
    ctk.CTkLabel(
        date_row,
        text="Date Format",
        font=app.font_ui,
        text_color=t["fg"],
    ).pack(side="left")

    format_names = [label for label, _ in DATE_FORMATS]
    date_var = tk.StringVar(value=format_names[app.date_format_index])

    def on_date_select(choice: str) -> None:
        if choice in format_names:
            app.set_date_format(format_names.index(choice))

    ctk.CTkOptionMenu(
        date_row,
        values=format_names,
        variable=date_var,
        width=164,
        fg_color=t["surface"],
        button_color=t["accent"],
        button_hover_color=t["accent_hover"],
        text_color=t["fg"],
        dropdown_fg_color=t["surface"],
        dropdown_text_color=t["fg"],
        dropdown_hover_color=t["hover"],
        command=on_date_select,
    ).pack(side="right")

    # Font size slider
    size_label_var = tk.StringVar(value=f"Clock Font Size: {app.clock_font_size} pt")
    ctk.CTkLabel(
        container,
        textvariable=size_label_var,
        font=app.font_ui,
        text_color=t["fg"],
    ).pack(anchor="w", pady=(14, 4))

    def on_size_slide(val: float) -> None:
        size = int(round(val))
        app.set_font_size(size)
        size_label_var.set(f"Clock Font Size: {size} pt")

    size_slider = ctk.CTkSlider(
        container,
        from_=MIN_FONT_SIZE,
        to=MAX_FONT_SIZE,
        number_of_steps=MAX_FONT_SIZE - MIN_FONT_SIZE,
        fg_color=t["surface"],
        progress_color=t["accent"],
        button_color=t["accent"],
        button_hover_color=t["accent_hover"],
        command=on_size_slide,
    )
    size_slider.set(app.clock_font_size)
    size_slider.pack(fill="x", pady=(2, 14))

    # Quick size presets
    preset_row = ctk.CTkFrame(container, fg_color="transparent")
    preset_row.pack(fill="x", pady=(0, 16))
    for label, sz in [("42 pt", 42), ("64 pt", 64), ("84 pt", 84), ("104 pt", 104)]:
        def set_preset(s: int = sz) -> None:
            size_slider.set(s)
            app.set_font_size(s)
            size_label_var.set(f"Clock Font Size: {s} pt")

        app.make_button(preset_row, label, set_preset, width=78).pack(side="left", padx=(0, 6))

    # Footer actions
    footer = ctk.CTkFrame(container, fg_color="transparent")
    footer.pack(fill="x", side="bottom", pady=(8, 0))
    app.make_button(footer, "Apply Hex", apply_hex_colors, primary=True, width=96).pack(side="left")

    def on_reset() -> None:
        app.reset_appearance()
        size_slider.set(DEFAULT_FONT_SIZE)
        size_label_var.set(f"Clock Font Size: {DEFAULT_FONT_SIZE} pt")
        date_var.set(DATE_FORMATS[0][0])
        bg_hex_var.set(app.current_theme()["bg"])
        fg_hex_var.set(app.current_theme()["fg"])

    app.make_button(footer, "Reset Defaults", on_reset, width=116).pack(side="left", padx=8)
    app.make_button(footer, "Close", win.destroy, width=80).pack(side="right")
