from collections import deque
from enum import IntEnum
import time
import threading
import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk
import pyautogui


class Effect(IntEnum):
    NONE = 0
    PLUS = 1
    MINUS = -1


MIN_POS = 1
MAX_POS = 7
GOAL_VALUE = 4
START_PLATE_IDX = 0

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class ChestPinSolver(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Chest Pin Solver")
        self.geometry("1450x950")
        self.minsize(1200, 850)

        self.num_pins_var = tk.IntVar(value=5)
        self.delay_var = tk.DoubleVar(value=0.05)

        self.initial_vars = []
        self.effect_vars = []
        self.solution_controls = []

        self.build_ui()

    def build_ui(self):
        for widget in self.winfo_children():
            widget.destroy()

        n = self.safe_num_pins()
        width = max(1250, 300 + (n + 1) * 175)
        height = max(950, 560 + (n + 1) * 82)

        self.geometry(f"{width}x{height}")

        self.main = ctk.CTkFrame(self, corner_radius=14)
        self.main.pack(fill="both", expand=True, padx=22, pady=22)

        self.build_top_panel()
        self.build_effect_panel()
        self.build_solution_panel()

    def build_top_panel(self):
        panel = ctk.CTkFrame(self.main, corner_radius=12)
        panel.pack(fill="x", padx=18, pady=(18, 10))

        left = ctk.CTkFrame(panel, fg_color="transparent")
        left.pack(side="left", padx=22, pady=18)

        ctk.CTkLabel(left, text="Number of pins", font=("Segoe UI", 17, "bold")).pack(anchor="w")

        row = ctk.CTkFrame(left, fg_color="transparent")
        row.pack(anchor="w", pady=(10, 0))

        ctk.CTkButton(row, text="-", width=38, command=self.dec_pins).pack(side="left", padx=(0, 6))
        ctk.CTkEntry(row, textvariable=self.num_pins_var, width=70, justify="center").pack(side="left")
        ctk.CTkButton(row, text="+", width=38, command=self.inc_pins).pack(side="left", padx=(6, 0))

        ctk.CTkButton(left, text="Apply", width=160, command=self.rebuild_for_pin_count).pack(
            anchor="w", pady=(12, 0)
        )

        right = ctk.CTkFrame(panel, fg_color="transparent")
        right.pack(side="left", fill="x", expand=True, padx=30, pady=18)

        ctk.CTkLabel(right, text="Initial positions", font=("Segoe UI", 17, "bold")).pack(anchor="w")

        initial_frame = ctk.CTkFrame(right, fg_color="transparent")
        initial_frame.pack(anchor="w", pady=(10, 0))

        self.initial_vars = []
        n = self.safe_num_pins()

        for i in range(n):
            cell = ctk.CTkFrame(initial_frame, fg_color="transparent")
            cell.pack(side="left", padx=12)

            ctk.CTkLabel(cell, text=f"P{i + 1}", font=("Segoe UI", 14)).pack()

            var = tk.IntVar(value=4)
            self.initial_vars.append(var)

            ctk.CTkEntry(cell, textvariable=var, width=62, justify="center").pack(pady=(4, 0))

        delay_frame = ctk.CTkFrame(panel, fg_color="transparent")
        delay_frame.pack(side="right", padx=22, pady=18)

        ctk.CTkLabel(delay_frame, text="Macro delay", font=("Segoe UI", 17, "bold")).pack(anchor="w")
        ctk.CTkEntry(delay_frame, textvariable=self.delay_var, width=90, justify="center").pack(
            anchor="w", pady=(10, 0)
        )
        ctk.CTkLabel(delay_frame, text="seconds per key", text_color="#9ca3af").pack(anchor="w", pady=(4, 0))

    def build_effect_panel(self):
        panel = ctk.CTkFrame(self.main, corner_radius=12)

        n = self.safe_num_pins()
        effect_height = min(760, 120 + (n + 1) * 78)

        panel.pack(fill="both", expand=True, padx=18, pady=10)

        ctk.CTkLabel(
            panel,
            text="Effect when moving selected pin RIGHT / D",
            font=("Segoe UI", 20, "bold"),
        ).pack(anchor="w", padx=22, pady=(18, 10))

        outer = ctk.CTkFrame(panel, fg_color="transparent", height=effect_height)
        outer.pack(fill="both", expand=True, padx=22, pady=(0, 18))
        outer.pack_propagate(False)

        canvas = tk.Canvas(
            outer,
            bg="#1f2937",
            highlightthickness=0,
            bd=0,
        )
        canvas.grid(row=0, column=0, sticky="nsew")

        v_scroll = ctk.CTkScrollbar(outer, orientation="vertical", command=canvas.yview)
        v_scroll.grid(row=0, column=1, sticky="ns", padx=(8, 0))

        h_scroll = ctk.CTkScrollbar(outer, orientation="horizontal", command=canvas.xview)
        h_scroll.grid(row=1, column=0, sticky="ew", pady=(8, 0))

        outer.grid_rowconfigure(0, weight=1)
        outer.grid_columnconfigure(0, weight=1)

        canvas.configure(
            xscrollcommand=h_scroll.set,
            yscrollcommand=v_scroll.set,
        )

        grid_frame = ctk.CTkFrame(canvas, fg_color="#1f2937", corner_radius=10)
        canvas.create_window((0, 0), window=grid_frame, anchor="nw")

        def update_scroll_region(_event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        grid_frame.bind("<Configure>", update_scroll_region)

        def mousewheel_vertical(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        def mousewheel_horizontal(event):
            canvas.xview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind("<MouseWheel>", mousewheel_vertical)
        canvas.bind("<Shift-MouseWheel>", mousewheel_horizontal)

        self.effect_vars = []

        col_width = 155
        row_height = 56
        pad_x = 10
        pad_y = 10

        ctk.CTkLabel(
            grid_frame,
            text="Selected pin",
            width=col_width,
            text_color="#a3a3a3",
        ).grid(row=0, column=0, padx=pad_x, pady=pad_y)

        for col in range(n):
            ctk.CTkLabel(
                grid_frame,
                text=f"P{col + 1}",
                width=col_width,
                font=("Segoe UI", 15, "bold"),
            ).grid(row=0, column=col + 1, padx=pad_x, pady=pad_y)

        for row in range(n):
            ctk.CTkLabel(
                grid_frame,
                text=f"P{row + 1}",
                width=col_width,
                font=("Segoe UI", 15, "bold"),
            ).grid(row=row + 1, column=0, padx=pad_x, pady=pad_y)

            row_vars = []

            for col in range(n):
                var = tk.IntVar(value=0)
                row_vars.append(var)

                cell = ctk.CTkFrame(
                    grid_frame,
                    corner_radius=8,
                    width=col_width,
                    height=row_height,
                )
                cell.grid(row=row + 1, column=col + 1, padx=pad_x, pady=pad_y)
                cell.grid_propagate(False)

                if row == col:
                    ctk.CTkLabel(cell, text="self", text_color="#9ca3af").pack(expand=True)
                else:
                    segmented = ctk.CTkSegmentedButton(
                        cell,
                        values=["-", "0", "+"],
                        width=col_width - 16,
                        height=36,
                        command=lambda value, v=var: self.segment_to_var(value, v),
                    )
                    segmented.set("0")
                    segmented.pack(expand=True, padx=8, pady=8)

            self.effect_vars.append(row_vars)

    def build_solution_panel(self):
        panel = ctk.CTkFrame(self.main, corner_radius=12)
        panel.pack(fill="x", padx=18, pady=(10, 18))

        header = ctk.CTkFrame(panel, fg_color="transparent")
        header.pack(fill="x", padx=22, pady=(18, 6))

        ctk.CTkLabel(header, text="Solution", font=("Segoe UI", 20, "bold")).pack(side="left")

        self.steps_label = ctk.CTkLabel(header, text="Steps: 0", text_color="#a3a3a3")
        self.steps_label.pack(side="right")

        self.solution_box = ctk.CTkTextbox(panel, height=90, font=("Consolas", 17))
        self.solution_box.pack(fill="x", padx=22, pady=(6, 14))

        buttons = ctk.CTkFrame(panel, fg_color="transparent")
        buttons.pack(fill="x", padx=22, pady=(0, 18))

        ctk.CTkButton(buttons, text="Solve", height=42, command=self.solve_from_ui).pack(
            side="left", fill="x", expand=True, padx=(0, 8)
        )

        ctk.CTkButton(buttons, text="Copy to clipboard", height=42, command=self.copy_solution).pack(
            side="left", fill="x", expand=True, padx=8
        )

        ctk.CTkButton(buttons, text="Start macro", height=42, command=self.start_macro).pack(
            side="left", fill="x", expand=True, padx=8
        )

        ctk.CTkButton(
            buttons,
            text="Clear",
            height=42,
            fg_color="#374151",
            hover_color="#4b5563",
            command=self.clear_solution,
        ).pack(side="left", fill="x", expand=True, padx=(8, 0))

    def segment_to_var(self, value, var):
        if value == "-":
            var.set(-1)
        elif value == "+":
            var.set(1)
        else:
            var.set(0)

    def safe_num_pins(self):
        try:
            return max(1, min(12, int(self.num_pins_var.get())))
        except Exception:
            return 5

    def inc_pins(self):
        self.num_pins_var.set(min(12, self.safe_num_pins() + 1))
        self.rebuild_for_pin_count()

    def dec_pins(self):
        self.num_pins_var.set(max(1, self.safe_num_pins() - 1))
        self.rebuild_for_pin_count()

    def rebuild_for_pin_count(self):
        self.num_pins_var.set(self.safe_num_pins())
        self.build_ui()

    def read_config(self):
        n = self.safe_num_pins()

        initial_state = tuple(int(v.get()) for v in self.initial_vars)

        if len(initial_state) != n:
            raise ValueError("Initial state length mismatch.")

        if any(pos < MIN_POS or pos > MAX_POS for pos in initial_state):
            raise ValueError(f"Initial positions must be between {MIN_POS} and {MAX_POS}.")

        goal_state = tuple([GOAL_VALUE] * n)

        right_effects = []

        for selected in range(n):
            row = []

            for affected in range(n):
                if selected == affected:
                    row.append(Effect.NONE)
                else:
                    row.append(Effect(self.effect_vars[selected][affected].get()))

            right_effects.append(tuple(row))

        return initial_state, goal_state, right_effects

    def apply_move(self, state, plate_idx, direction, right_effects):
        delta = [0] * len(state)
        delta[plate_idx] += direction

        for i, effect in enumerate(right_effects[plate_idx]):
            delta[i] += int(effect) * direction

        new_state = tuple(state[i] + delta[i] for i in range(len(state)))

        if any(pos < MIN_POS or pos > MAX_POS for pos in new_state):
            return None

        return new_state

    def reconstruct_path(self, parent, parent_move, goal_state):
        path = []
        state = goal_state

        while parent[state] is not None:
            plate_idx, move_name = parent_move[state]
            path.append((plate_idx, move_name, state))
            state = parent[state]

        path.reverse()
        return path

    def solve(self, initial_state, goal_state, right_effects):
        queue = deque([initial_state])
        visited = {initial_state}
        parent = {initial_state: None}
        parent_move = {}

        while queue:
            state = queue.popleft()

            if state == goal_state:
                return self.reconstruct_path(parent, parent_move, goal_state)

            for plate_idx in range(len(state)):
                for direction, move_name in [(+1, "A"), (-1, "D")]:
                    new_state = self.apply_move(state, plate_idx, direction, right_effects)

                    if new_state is None or new_state in visited:
                        continue

                    visited.add(new_state)
                    parent[new_state] = state
                    parent_move[new_state] = (plate_idx, move_name)
                    queue.append(new_state)

        return None

    def solution_to_controls(self, solution):
        controls = []
        current_plate_idx = START_PLATE_IDX

        for plate_idx, move_name, _state in solution:
            diff = plate_idx - current_plate_idx

            if diff > 0:
                controls.extend(["W"] * diff)
            elif diff < 0:
                controls.extend(["S"] * (-diff))

            controls.append(move_name)
            current_plate_idx = plate_idx

        return controls

    def solve_from_ui(self):
        try:
            initial_state, goal_state, right_effects = self.read_config()
            solution = self.solve(initial_state, goal_state, right_effects)
        except Exception as exc:
            messagebox.showerror("Input error", str(exc))
            return

        if solution is None:
            self.solution_controls = []
            self.set_solution_text("No solution found.")
            self.steps_label.configure(text="Steps: 0")
            return

        self.solution_controls = self.solution_to_controls(solution)
        self.set_solution_text(" ".join(self.solution_controls))
        self.steps_label.configure(text=f"Steps: {len(self.solution_controls)}")

    def set_solution_text(self, text):
        self.solution_box.delete("1.0", "end")
        self.solution_box.insert("1.0", text)

    def copy_solution(self):
        text = self.solution_box.get("1.0", "end").strip()
        self.clipboard_clear()
        self.clipboard_append(text)

    def clear_solution(self):
        self.solution_controls = []
        self.set_solution_text("")
        self.steps_label.configure(text="Steps: 0")

    def start_macro(self):
        if not self.solution_controls:
            messagebox.showinfo("Macro", "No macro to run.")
            return

        try:
            delay = float(self.delay_var.get())
        except Exception:
            messagebox.showerror("Input error", "Macro delay must be a number.")
            return

        if delay < 0:
            messagebox.showerror("Input error", "Macro delay cannot be negative.")
            return

        messagebox.showinfo("Macro", "Focus the game window. Macro starts in 3 seconds.")

        thread = threading.Thread(target=self.run_macro, args=(delay,), daemon=True)
        thread.start()

    def run_macro(self, delay):
        time.sleep(3)

        for key in self.solution_controls:
            pyautogui.press(key.lower())
            time.sleep(delay)


if __name__ == "__main__":
    app = ChestPinSolver()
    app.mainloop()