# Digital Clock

A lightweight, customizable desktop clock written in Python using **CustomTkinter**. Alongside a clean time and date display, it includes a stopwatch, countdown timer, customizable alarms, an adjustable appearance settings panel, and a frameless Windows-taskbar-style **Mini Clock** mode that stays visible on top of your workspace.

---

## Features

- **Digital Clock**
  - Toggle between **12-hour** and **24-hour** time formats and show or hide seconds.
  - Switch between **6 date formats**: `Full`, `Short`, `MM/DD/YYYY`, `DD/MM/YYYY`, `YYYY-MM-DD`, and `Day & Date`.
  - Displays your local timezone name and UTC offset.
- **Mini Clock Mode**
  - Collapses into a small, frameless, always-on-top time-and-date widget (`~144×56 px`) modeled after the Windows system tray clock.
  - Drag anywhere on the widget to move it around your screen.
  - **Double-click** or press **`Esc`** to return to the full window, or **right-click** to toggle 12/24h, seconds, date format, theme, or quit.
- **Compact Mode**
  - Tightens the window layout while keeping all tabs, mode controls, and the **Opacity** slider (`45%–100%`) accessible.
- **Alarm**
  - Type an alarm time directly in `HH:MM` or `HH:MM AM/PM` format with a custom label, or fine-tune using `±1h` and `±5m` buttons.
  - Monitors the clock across every tab and triggers a desktop alert popup, system bell, and a `[ALARM]` log entry in the console when the time matches.
  - Includes a **Test Alert** button to preview the alert before relying on it.
- **Stopwatch & Countdown Timer**
  - High-precision stopwatch with split **Lap** tracking and reset.
  - Countdown timer with `1m`, `5m`, `15m`, and `25m` quick presets and a completion notification.
- **Themes & Appearance Settings**
  - Cycle through four built-in themes: **Obsidian**, **Studio Paper**, **Phosphor Amber**, and **Emerald Terminal**.
  - Open **Settings** from the menu bar or toolbar to pick custom **background** and **text** hex colors, change the **date format**, and scale the clock font from **14 pt to 120 pt**.

---

## Requirements

- **Python 3.8 or higher**
- **CustomTkinter** (`customtkinter`)
- **Tkinter** (included with standard Python installers on Windows and macOS; on some Linux distributions it is packaged separately)

---

## Getting Started

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/digital_clock.git
   cd digital_clock
   ```

2. **Create and activate a virtual environment**

   On **Windows (PowerShell)**:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   On **macOS / Linux**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   *(Linux note: if `tkinter` is missing on Debian/Ubuntu, install it once with `sudo apt install python3-tk`.)*

3. **Install dependencies**
   ```bash
   pip install customtkinter
   ```

4. **Run the application**
   ```bash
   python main.py
   ```
   You can also launch it as a Python module:
   ```bash
   python -m digital_clock
   ```

---

## Keyboard Shortcuts

| Key | Action |
| --- | --- |
| `F` | Toggle 12-hour / 24-hour format |
| `T` | Cycle through color themes |
| `M` | Toggle Compact mode |
| `S` | Open Appearance Settings |
| `Space` | Start/Pause Stopwatch or Timer, or dismiss a ringing Alarm |
| `Esc` | Exit Mini Clock mode back to the full window |

---

## Project Structure

```text
digital_clock/
├── main.py                      # Application entry point
├── .gitignore                   # Excludes .venv, __pycache__, and local artifacts
└── digital_clock/
    ├── __init__.py              # Package exports
    ├── __main__.py              # Allows `python -m digital_clock`
    ├── app.py                   # Main window, clock loop, mini/compact modes, and tabs
    ├── alarm.py                 # Time parser (12h/24h) and alarm console message formatter
    ├── settings_dialog.py       # Appearance Settings dialog (colors, date format, font size)
    └── themes.py                # Theme palettes, date formats, and OS font detection
```
