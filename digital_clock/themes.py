"""Theme palettes and font discovery helpers for Digital Clock."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import customtkinter as ctk

DEFAULT_FONT_SIZE = 64
MIN_FONT_SIZE = 28
MAX_FONT_SIZE = 120

DATE_FORMATS: list[tuple[str, str]] = [
    ("Full", "%A, %B %d, %Y"),
    ("Short", "%b %d, %Y"),
    ("MM/DD/YYYY", "%m/%d/%Y"),
    ("DD/MM/YYYY", "%d/%m/%Y"),
    ("YYYY-MM-DD", "%Y-%m-%d"),
    ("Day & Date", "%a, %d %b"),
]

WINDOW_POSITIONS: list[str] = [
    "Center",
    "Bottom Right",
    "Bottom Left",
    "Top Right",
    "Top Left",
]


def compute_window_coordinates(
    position: str,
    screen_w: int,
    screen_h: int,
    win_w: int,
    win_h: int,
    margin: int = 24,
) -> tuple[int, int]:
    """Calculate (x, y) window coordinates for Center or any screen corner."""
    if position == "Bottom Right":
        return max(0, screen_w - win_w - margin), max(0, screen_h - win_h - margin - 36)
    if position == "Bottom Left":
        return margin, max(0, screen_h - win_h - margin - 36)
    if position == "Top Right":
        return max(0, screen_w - win_w - margin), margin
    if position == "Top Left":
        return margin, margin
    return max(0, (screen_w - win_w) // 2), max(0, (screen_h - win_h) // 2)

THEMES: dict[str, dict[str, str]] = {
    "Obsidian": {
        "mode": "dark",
        "bg": "#0F172A",
        "surface": "#1E293B",
        "hover": "#334155",
        "border": "#334155",
        "fg": "#F8FAFC",
        "muted": "#94A3B8",
        "accent": "#38BDF8",
        "accent_hover": "#0EA5E9",
        "accent_fg": "#0F172A",
        "danger": "#F87171",
    },
    "Studio Paper": {
        "mode": "light",
        "bg": "#F8FAFC",
        "surface": "#E2E8F0",
        "hover": "#CBD5E1",
        "border": "#CBD5E1",
        "fg": "#0F172A",
        "muted": "#64748B",
        "accent": "#2563EB",
        "accent_hover": "#1D4ED8",
        "accent_fg": "#FFFFFF",
        "danger": "#DC2626",
    },
    "Phosphor Amber": {
        "mode": "dark",
        "bg": "#14110F",
        "surface": "#241E1A",
        "hover": "#3B3026",
        "border": "#3B3026",
        "fg": "#FBBF24",
        "muted": "#A89078",
        "accent": "#F59E0B",
        "accent_hover": "#D97706",
        "accent_fg": "#14110F",
        "danger": "#EF4444",
    },
    "Emerald Terminal": {
        "mode": "dark",
        "bg": "#091510",
        "surface": "#122920",
        "hover": "#1F4434",
        "border": "#1F4434",
        "fg": "#34D399",
        "muted": "#6EE7B7",
        "accent": "#10B981",
        "accent_hover": "#059669",
        "accent_fg": "#052E16",
        "danger": "#FB7185",
    },
}


def pick_mono_family(root: ctk.CTk) -> str:
    """Choose the cleanest available monospace font on the user's OS."""
    from tkinter import font as tkfont

    available = set(tkfont.families(root))
    candidates = [
        "JetBrains Mono",
        "SF Mono",
        "Cascadia Mono",
        "Consolas",
        "DejaVu Sans Mono",
        "Menlo",
        "Liberation Mono",
        "Courier New",
    ]
    for name in candidates:
        if name in available:
            return name
    return "Courier"


def pick_sans_family(root: ctk.CTk) -> str:
    """Choose a clean sans-serif UI font on the user's OS."""
    from tkinter import font as tkfont

    available = set(tkfont.families(root))
    candidates = [
        "SF Pro Text",
        "Segoe UI",
        "Inter",
        "Helvetica Neue",
        "DejaVu Sans",
        "Arial",
    ]
    for name in candidates:
        if name in available:
            return name
    return "Arial"
