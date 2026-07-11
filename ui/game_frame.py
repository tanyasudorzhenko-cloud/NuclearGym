import tkinter as tk

from core.layout_loader import load_layout
from game.game_modes import MODES, CATEGORY_LABELS
from game.game_engine import GameEngine
from game.phrases import random_win_phrase, random_lose_phrase
from ui.hex_geometry import hex_vertices

SCALE = 46          # пікселів на одиницю світових координат
HEX_RADIUS = 0.52   # радіус шестикутника у світових координатах
MARGIN = 40

COLOR_UNKNOWN = "#dfe6e9"   # ще не знайдена комірка - завжди однаковий колір
COLOR_BORDER = "#2c3e50"
COLOR_WRONG_FLASH = "#c0392b"

COLOR_FOUND = {
    "or": "#e74c3c",
    "knv": "#3498db",
    "tp": "#f1c40f",
}
COLOR_FOUND_DEFAULT = "#7f8c8d"


def _lives_word(n: int) -> str:
    """Повертає правильну форму слова 'життя' залежно від числа (1 життя, 2 життя, 5 життів)."""
    if n % 10 == 1 and n % 100 != 11:
        return "життя"
    if 2 <= n % 10 <= 4 and not (12 <= n % 100 <= 14):
        return "життя"
    return "життів"


class GameFrame(tk.Frame):
    """
    on_back_to_menu() - викликається, коли гравець тисне "У меню" після завершення гри.
    """

    def __init__(self, master, mode_id, categories, on_back_to_menu):
        super().__init__(master, padx=10, pady=10)
        self.on_back_to_menu = on_back_to_menu

        mode = MODES[mode_id]
        self.cells = load_layout()
        self.engine = GameEngine(self.cells, mode, categories)

        # --- верхня панель зі станом гри ---
        top = tk.Frame(self)
        top.pack(fill="x", pady=(0, 8))

        tk.Label(top, text=mode.title, font=("Arial", 13, "bold")).pack(side="left")

        self.lives_label = tk.Label(top, font=("Arial", 13, "bold"), fg="#c0392b")
        self.lives_label.pack(side="left", padx=15)

        self.score_label = tk.Label(top, font=("Arial", 13, "bold"), fg="#27ae60")
        self.score_label.pack(side="left", padx=15)

        self.task_label = tk.Label(top, font=("Arial", 13), fg="#2c3e50")
        self.task_label.pack(side="left", padx=15)

        # --- канвас з картограмою ---
        max_x = max(c.x for c in self.cells.values())
        max_y = max(c.y for c in self.cells.values())
        canvas_w = int(max_x * SCALE + MARGIN * 2)
        canvas_h = int(max_y * SCALE + MARGIN * 2)
        self.canvas_h = canvas_h

        self.canvas = tk.Canvas(self, width=canvas_w, height=canvas_h, bg="white")
        self.canvas.pack()

        self.cell_items = {}
        self._draw_cells()

        self.canvas.bind("<Button-1>", self._on_click)

        self._refresh_labels()

    # --- малювання ---

    def _world_to_canvas(self, x, y):
        cx = x * SCALE + MARGIN
        cy = self.canvas_h - (y * SCALE + MARGIN)  # інвертуємо Y (у tkinter вона росте вниз)
        return cx, cy

    def _draw_cells(self):
        for cell_id, cell in self.cells.items():
            cx, cy = self._world_to_canvas(cell.x, cell.y)
            points = hex_vertices(cx, cy, HEX_RADIUS * SCALE)
            flat_points = [coord for point in points for coord in point]

            item = self.canvas.create_polygon(
                flat_points,
                fill=COLOR_UNKNOWN,
                outline=COLOR_BORDER,
                width=1,
                tags=(f"cell_{cell_id}",),
            )
            self.cell_items[cell_id] = item
            self.canvas.create_text(cx, cy, text=str(cell_id), font=("Arial", 7))

    def _found_color(self, cell) -> str:
        for cat, color in COLOR_FOUND.items():
            if cell.matches(cat):
                return color
        return COLOR_FOUND_DEFAULT

    # --- взаємодія ---

    def _on_click(self, event):
        if self.engine.is_over:
            return

        item = self.canvas.find_closest(event.x, event.y)
        if not item:
            return
        tags = self.canvas.gettags(item[0])
        cell_tag = next((t for t in tags if t.startswith("cell_")), None)
        if not cell_tag:
            return
        cell_id = int(cell_tag.split("_")[1])

        result = self.engine.submit_answer(cell_id)

        if result.correct:
            cell = self.cells[cell_id]
            self.canvas.itemconfig(self.cell_items[cell_id], fill=self._found_color(cell))
        elif not result.already_found:
            self._flash_wrong(cell_id)
            lives = self.engine.lives
            self._show_error_popup(
                f"Щось пішло не так!\nЗалишилося {lives} {_lives_word(lives)}"
            )

        self._refresh_labels()

        if self.engine.is_over:
            self.after(300, self._show_end_screen)

    def _flash_wrong(self, cell_id):
        """Коротко підсвічує невірну комірку червоним і повертає назад."""
        item = self.cell_items[cell_id]
        self.canvas.itemconfig(item, fill=COLOR_WRONG_FLASH)
        self.after(250, lambda: self.canvas.itemconfig(item, fill=COLOR_UNKNOWN))

    def _show_error_popup(self, message: str, duration_ms: int = 1000):
        """Невеличке вікно з помилкою, яке саме закривається через duration_ms."""
        popup = tk.Toplevel(self)
        popup.title("Помилка")
        popup.resizable(False, False)
        popup.attributes("-topmost", True)

        tk.Label(
            popup,
            text=message,
            font=("Arial", 12),
            fg="#c0392b",
            justify="center",
            padx=25,
            pady=15,
        ).pack()

        popup.after(duration_ms, popup.destroy)

    def _refresh_labels(self):
        self.lives_label.config(text=f"Життя: {self.engine.lives}")
        self.score_label.config(text=f"Очки: {self.engine.score}")

        if self.engine.mode.mode_type == "sequential_tasks":
            if self.engine.current_task:
                n = self.engine.tasks_done + 1
                total = self.engine.mode.task_count
                self.task_label.config(text=f"[{n}/{total}] {self.engine.current_task.text}")
            else:
                self.task_label.config(text="")
        else:
            remaining = self.engine.remaining_by_category()
            text = "; ".join(f"{CATEGORY_LABELS[c]}: {n}" for c, n in remaining.items())
            self.task_label.config(text=f"Залишилось: {text}")

    # --- завершення гри ---

    def _show_end_screen(self):
        won = self.engine.is_won
        phrase = random_win_phrase() if won else random_lose_phrase()
        title = "ПЕРЕМОГА!" if won else "ПОРАЗКА"
        color = "#27ae60" if won else "#c0392b"

        overlay = tk.Toplevel(self)
        overlay.title(title)
        overlay.resizable(False, False)

        tk.Label(overlay, text=title, font=("Arial", 20, "bold"), fg=color).pack(
            padx=30, pady=(20, 10)
        )
        tk.Label(
            overlay, text=phrase, font=("Arial", 13), wraplength=320, justify="center"
        ).pack(padx=30, pady=5)
        tk.Label(overlay, text=f"Очки: {self.engine.score}", font=("Arial", 12)).pack(pady=5)
        tk.Button(
            overlay, text="У меню", font=("Arial", 11), command=lambda: self._back(overlay)
        ).pack(pady=15)

    def _back(self, overlay):
        overlay.destroy()
        self.on_back_to_menu()
