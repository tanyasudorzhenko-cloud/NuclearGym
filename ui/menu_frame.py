import tkinter as tk
from tkinter import messagebox

from game.game_modes import MODES, CATEGORY_LABELS


class MenuFrame(tk.Frame):
    """
    Екран вибору рівня.

    on_start(mode_id: str, categories: list[str] | None) - викликається,
    коли гравець натискає "Почати гру".
    """

    def __init__(self, master, on_start):
        super().__init__(master, padx=20, pady=20)
        self.on_start = on_start

        tk.Label(
            self,
            text="Тренажер оператора активної зони ВВЕР-1000",
            font=("Arial", 16, "bold"),
        ).pack(pady=(0, 15))

        tk.Label(self, text="Обери посаду:", font=("Arial", 12, "bold")).pack(anchor="w")

        self.mode_var = tk.StringVar(value="engineer")
        for mode_id, mode in MODES.items():
            extra = f", {mode.task_count} завдань" if mode.task_count else ""
            tk.Radiobutton(
                self,
                text=f"{mode.title}  (життів: {mode.lives}{extra})",
                variable=self.mode_var,
                value=mode_id,
                font=("Arial", 11),
                command=self._on_mode_change,
            ).pack(anchor="w", padx=20)

        tk.Label(self, text="Що шукаємо:", font=("Arial", 12, "bold")).pack(
            anchor="w", pady=(15, 0)
        )

        self.categories_frame = tk.Frame(self)
        self.categories_frame.pack(anchor="w", padx=20)

        self.category_vars = {}
        self.category_checks = {}
        for cat, label in CATEGORY_LABELS.items():
            var = tk.BooleanVar(value=(cat == "or"))
            self.category_vars[cat] = var
            chk = tk.Checkbutton(
                self.categories_frame, text=label, variable=var, font=("Arial", 11)
            )
            chk.pack(anchor="w")
            self.category_checks[cat] = chk

        tk.Button(
            self,
            text="Почати гру",
            font=("Arial", 13, "bold"),
            bg="#2ecc71",
            command=self._start,
        ).pack(pady=20)

        self._on_mode_change()

    def _on_mode_change(self):
        mode = MODES[self.mode_var.get()]
        state = "normal" if mode.player_selects_categories else "disabled"
        for chk in self.category_checks.values():
            chk.config(state=state)

    def _start(self):
        mode_id = self.mode_var.get()
        mode = MODES[mode_id]

        categories = None
        if mode.player_selects_categories:
            categories = [c for c, v in self.category_vars.items() if v.get()]
            if not categories:
                messagebox.showwarning(
                    "Увага", "Обери хоча б одну категорію для пошуку."
                )
                return

        self.on_start(mode_id, categories)
