"""Digital Clock — Pure Python Desktop Application built with CustomTkinter."""

from __future__ import annotations

from typing import Any

__all__ = ["DigitalClockApp", "main"]


def __getattr__(name: str) -> Any:
    if name in __all__:
        from . import app

        return getattr(app, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
