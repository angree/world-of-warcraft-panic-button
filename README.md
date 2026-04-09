# WoW Panic Button

A tiny Windows script that minimizes (and restores) **all** your World of Warcraft windows with a single global hotkey. The classic "panic button" — boss walks in, you smash Numpad Minus, and WoW is gone.

Runs in the background: the script window doesn't need to be focused, the hotkey works globally.

## How it works

- Press **Numpad Minus** to minimize every open WoW window.
- Press **Numpad Minus** again to restore them.
- Windows are detected by class name `GxWindowClass` *or* by a title containing `World of Warcraft` — so it works with retail, classic, and multiple clients at once (multi-boxing).
- The hotkey is bound by **scan code** (74 = numpad minus), not by key name — so it won't collide with the regular `-` on the main row while you're typing or chatting in-game.

## Requirements

- Windows
- Python 3.8+
- The [`keyboard`](https://pypi.org/project/keyboard/) package

```bash
pip install keyboard
```

## Running it

Two options:

**1. Double-click `wow_panic.bat`** — the simplest way.

**2. From a terminal:**

```bash
python wow_panic.py
```

> **Important:** the `keyboard` package installs a low-level Windows keyboard hook, so the terminal (or the `.bat`) should be run **as Administrator**. Otherwise the hotkey may silently fail to fire while the WoW window is focused, because WoW runs with elevated input privileges.

To stop the script, press `Ctrl+C` in its console window.

## Why Numpad Minus?

Because on 99% of keyboards it's far from any normal WoW keybinds, you can't hit it by accident while playing, and it's still fast to reach with one hand.

## Changing the hotkey

Open `wow_panic.cfg` (created automatically next to the script on first run) and edit the `scan_code` value under `[hotkey]`. A few pre-filled alternatives are included as commented-out lines — `Numpad *`, `Numpad +`, `Numpad .`, `Scroll Lock`, `F12`. Comment out the active line, uncomment exactly one alternative, save, and restart the script.

The default is `scan_code = 74` (Numpad Minus) — if you change it and want to revert, set it back to 74.

To find the scan code of any other key, run:

```bash
python -c "import keyboard; keyboard.hook(lambda e: print(e.scan_code, e.name)); keyboard.wait()"
```

…press the key you want, and note the first number printed.

## License

MIT — see [LICENSE](LICENSE).
