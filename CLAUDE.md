# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Single-file Windows utility that minimizes/restores every World of Warcraft window at once via a global hotkey (Numpad Minus). Entry point is `wow_panic.py`; `wow_panic.bat` is a double-click launcher that `cd`s to the script directory and runs Python.

## Run / Dependencies

- Install: `pip install keyboard` (the only third-party dependency).
- Run: `python wow_panic.py` or double-click `wow_panic.bat`.
- The `keyboard` package installs a low-level Windows hook; it typically requires running the terminal **as Administrator**, otherwise `keyboard.on_press` silently fails to capture keys while other apps are focused.
- Windows-only. The script calls `ctypes.windll.user32` directly and will not import on non-Windows platforms.
- No tests, no linter config, no build step.

## Architecture notes

- **WoW window detection** (`find_wow_windows`, `wow_panic.py`): enumerates top-level windows with `EnumWindows` and matches on either the window class `GxWindowClass` *or* a title that **starts with** `"World of Warcraft"`. Both checks are intentional — the class name catches the game client reliably, the title check is a fallback. The title check is `startswith`, **not** `in`: an earlier version used `in` and false-matched terminals whose titles happened to contain the phrase (e.g. an IDE/Claude Code window showing README content). Do not regress this to `in`.
- **Toggle logic** (`toggle_wow_windows`, `wow_panic.py:60`): reads current state of all matched windows; if *any* is not minimized, it minimizes all of them, otherwise it restores all of them. This is why the button behaves as a single "panic" toggle rather than per-window. `is_minimized` checks the `WS_MINIMIZE` style bit via `GetWindowLongW`, not `IsIconic`.
- **Hotkey dispatch** (`main` / inner `on_key_press` in `wow_panic.py`): uses `keyboard.on_press` with a **scan-code** comparison rather than `keyboard.add_hotkey("num -")`. This is deliberate — binding by name conflates numpad minus with the main-row `-`, and scan-code matching is the only way to target *only* the numpad key. Do not "simplify" this to `add_hotkey`.
- **Config** (`load_scan_code`, `wow_panic.py`): scan code is read from `wow_panic.cfg` (INI, `[hotkey] scan_code = N`) sitting next to the script. The file is auto-created with defaults on first run and the loader falls back to `DEFAULT_SCAN_CODE = 74` on any parse error — the program must **never** prompt the user at startup. `ConfigParser` is built with `strict=False` so that a user who uncomments an alternative without commenting out the default still gets a working config (last value wins). If you add new pre-filled alternatives, update both `DEFAULT_CONFIG` and `KNOWN_KEYS` (the latter drives the friendly name in the startup banner).
- User-facing console strings are in Polish (ASCII, no diacritics — likely to survive the default Windows console code page). Preserve that style if adding new messages.

## Gotchas

- `keyboard.wait()` blocks forever; the program exits only via `Ctrl+C` (`KeyboardInterrupt` is caught in `main`).
- `EnumWindowsProc` must be kept alive for the duration of the `EnumWindows` call — the current code passes it inline, which is fine, but don't refactor it into a place where the callback object could be GC'd mid-enumeration.
