# Chest Pin Solver (Chest Opener)

A small GUI tool that finds and optionally automates the keypress sequence to set a group of chest pins to a target value.

**Quick summary**: load the app, enter the initial pin positions, configure how pressing RIGHT (D) on a selected pin affects the other pins, press `Solve` and optionally run the macro to send keys to the active window.

**Requirements**
- Python 3.8+
- pip packages: `customtkinter`, `pyautogui`

Install dependencies (recommended):

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Or install directly:

```bash
pip install customtkinter pyautogui
```

**Files**
- `main.py` — GUI application and solver (located in this folder).

**Usage**
1. Run the app:

```bash
python main.py
```

2. In the GUI:
- Set `Number of pins` and press `Apply`.
- Enter initial positions for each pin (values between 1 and 7).
- Configure the effect grid: the row is the selected pin (the one you press RIGHT/D), columns show how each other pin changes when that pin is moved right. Use `-`, `0`, `+` for minus/none/plus.
- Press `Solve` to compute a sequence of controls. The solution shows a sequence of moves: `W`/`S` to move the selection cursor and `A`/`D` (shown as `A` and `D`) to move a selected pin.
- Optionally press `Start macro` to automatically send the keystrokes to the currently focused window. You will be prompted to focus the target window.

**Macro safety / Notes**
- The macro calls `pyautogui.press()` to send keys to the active window. Focus the correct window before running the macro.
- Use responsibly — automating input can interfere with other applications.

**Command-line / developer notes**
- The solver uses breadth-first search to find the shortest sequence from the initial state to the target (all pins = 4 by default).
- Constants (min/max pin values, goal value, cursor start index) are defined near the top of `main.py`.

**Push to GitHub**
If this folder is not yet a git repository, initialize and push:

```bash
git init
git add .
git commit -m "Add Chest Pin Solver GUI and solver"
git branch -M main
git remote add origin <your-repo-url>
git push -u origin main
```

**License**
Pick a license that fits your needs (MIT is a common permissive choice).

---
If you want, I can also add a `requirements.txt`, a `.gitignore`, or commit & push this repo for you — tell me which.
