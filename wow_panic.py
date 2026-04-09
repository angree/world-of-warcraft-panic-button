"""
WoW Panic Button - Minimizes/restores all World of Warcraft windows with a single hotkey.
Default hotkey: Numpad Minus (scan code 74). Configurable via wow_panic.cfg.
Works globally - listens for the key even when the script is not focused.

Requirements: pip install keyboard
"""

import configparser
import ctypes
import ctypes.wintypes as wintypes
import keyboard
import sys
from pathlib import Path

# Win32 constants
SW_MINIMIZE = 6
SW_RESTORE = 9
GWL_STYLE = -16
WS_MINIMIZE = 0x20000000

user32 = ctypes.windll.user32

EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)


def get_window_text(hwnd):
    length = user32.GetWindowTextLengthW(hwnd)
    if length == 0:
        return ""
    buf = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buf, length + 1)
    return buf.value


def get_class_name(hwnd):
    buf = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, buf, 256)
    return buf.value


def find_wow_windows():
    windows = []

    def callback(hwnd, _lparam):
        if user32.IsWindowVisible(hwnd):
            class_name = get_class_name(hwnd)
            title = get_window_text(hwnd)
            # Primary match: WoW client's window class.
            # Fallback match: window title must START with "World of Warcraft"
            # (not just contain it) -- otherwise any terminal/editor/browser
            # that happens to have "World of Warcraft" somewhere in its title
            # would get minimized too.
            if class_name == "GxWindowClass" or title.startswith("World of Warcraft"):
                windows.append(hwnd)
        return True

    user32.EnumWindows(EnumWindowsProc(callback), 0)
    return windows


def is_minimized(hwnd):
    style = user32.GetWindowLongW(hwnd, GWL_STYLE)
    return bool(style & WS_MINIMIZE)


def toggle_wow_windows():
    windows = find_wow_windows()
    if not windows:
        print("[!] Nie znaleziono okien World of Warcraft.")
        return

    any_visible = any(not is_minimized(hwnd) for hwnd in windows)

    for hwnd in windows:
        if any_visible:
            user32.ShowWindow(hwnd, SW_MINIMIZE)
            print(f"  Zminimalizowano: {get_window_text(hwnd)}")
        else:
            user32.ShowWindow(hwnd, SW_RESTORE)
            print(f"  Przywrocono: {get_window_text(hwnd)}")

    action = "zminimalizowanych" if any_visible else "przywroconych"
    print(f"[OK] {len(windows)} okien {action}.")


CONFIG_FILE = Path(__file__).with_name("wow_panic.cfg")
DEFAULT_SCAN_CODE = 74  # Numpad Minus

DEFAULT_CONFIG = """\
# ==============================================================
#  WoW Panic Button - configuration
# ==============================================================
#
#  This file controls the global hotkey used to minimize and
#  restore all World of Warcraft windows.
#
#  The hotkey is set by its keyboard SCAN CODE (an integer).
#  Scan codes are hardware-level and are the only reliable way
#  to distinguish e.g. numpad "-" from the regular "-" on the
#  main row.
#
#  HOW TO CHANGE THE HOTKEY:
#    1. Comment out the active "scan_code = ..." line below
#       by putting a "#" at the start of it.
#    2. Uncomment exactly ONE of the alternatives (remove the
#       leading "#" from the "scan_code = ..." line).
#    3. Save this file and restart the script.
#
#  DEFAULT: scan_code = 74  (Numpad Minus)
#  If you change it and later want to go back, set it to 74.
#
#  To find the scan code of any other key, run:
#    python -c "import keyboard; keyboard.hook(lambda e: print(e.scan_code, e.name)); keyboard.wait()"
#  press the key you want, and note the first number printed.
#
# ==============================================================

[hotkey]

# Numpad Minus  (DEFAULT -- the original "panic button")
scan_code = 74

# ---- Alternatives: uncomment ONE and comment out the line above ----

# Numpad *  (asterisk / multiply)
#scan_code = 55

# Numpad +  (plus)
#scan_code = 78

# Numpad .  (decimal / delete)
#scan_code = 83

# Scroll Lock
#scan_code = 70

# F12
#scan_code = 88
"""

# Friendly names for scan codes shown in the startup banner.
KNOWN_KEYS = {
    74: "Numpad Minus",
    55: "Numpad *",
    78: "Numpad +",
    83: "Numpad .",
    70: "Scroll Lock",
    88: "F12",
}


def load_scan_code():
    """Read the hotkey scan code from wow_panic.cfg next to the script.

    - Creates the file with defaults if it doesn't exist.
    - Uses strict=False so an accidentally-uncommented duplicate
      scan_code line won't crash (the last one wins).
    - On any parse error falls back to the default, so the program
      always starts without prompting the user.
    """
    if not CONFIG_FILE.exists():
        try:
            CONFIG_FILE.write_text(DEFAULT_CONFIG, encoding="utf-8")
            print(f"[i] Utworzono plik konfiguracyjny: {CONFIG_FILE.name}")
        except OSError as e:
            print(f"[!] Nie mozna utworzyc {CONFIG_FILE.name}: {e}")
            return DEFAULT_SCAN_CODE

    parser = configparser.ConfigParser(
        inline_comment_prefixes=("#", ";"),
        strict=False,
    )
    try:
        parser.read(CONFIG_FILE, encoding="utf-8")
        return int(parser.get("hotkey", "scan_code"))
    except (configparser.Error, ValueError, OSError) as e:
        print(f"[!] Blad w {CONFIG_FILE.name} ({e}), uzywam domyslnego scan code {DEFAULT_SCAN_CODE}.")
        return DEFAULT_SCAN_CODE


def main():
    scan_code = load_scan_code()
    key_name = KNOWN_KEYS.get(scan_code, f"scan code {scan_code}")

    def on_key_press(event):
        if event.scan_code == scan_code:
            toggle_wow_windows()

    print("=== WoW Panic Button ===")
    print()
    print(f"Klawisz: {key_name} (scan code {scan_code})")
    print("  - Nacisnij aby zminimalizowac wszystkie okna WoW")
    print("  - Nacisnij ponownie aby je przywrocic")
    print("  - Nacisnij Ctrl+C aby zakonczyc program")
    print()
    print(f"(Aby zmienic klawisz, edytuj {CONFIG_FILE.name})")
    print("Nasluchiwanie aktywne (dziala w tle)...")

    keyboard.on_press(on_key_press)

    try:
        keyboard.wait()
    except KeyboardInterrupt:
        print("\nZakonczono.")
        sys.exit(0)


if __name__ == "__main__":
    main()
