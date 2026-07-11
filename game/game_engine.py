"""
GameEngine - серце гри.

Приймає клік гравця по комірці, перевіряє правильність відповідно до
поточного режиму, оновлює lives/score, і каже коли гра закінчена
(перемога чи поразка).
"""

from dataclasses import dataclass, field

from core.layout_loader import ReactorCell
from game.game_modes import GameMode
from generator.task_generator import TaskGenerator, Task

ALL_CATEGORIES = ["or", "knv", "tp"]
SCORE_CORRECT = 10


@dataclass
class AnswerResult:
    correct: bool
    already_found: bool = False
    message: str = ""


class GameEngine:
    def __init__(self, cells: dict[int, ReactorCell], mode: GameMode, selected_categories: list[str] | None = None):
        self.cells = cells
        self.mode = mode

        # У free_hunt-режимах гравець сам обирає категорії.
        # У sequential-режимах завжди беремо всі три - категорію обирає комп'ютер.
        if mode.player_selects_categories:
            if not selected_categories:
                raise ValueError("Для цього режиму потрібно передати selected_categories")
            self.selected_categories = selected_categories
        else:
            self.selected_categories = ALL_CATEGORIES

        # Пул комірок, серед яких взагалі йде гра в цьому раунді
        self.pool: dict[int, ReactorCell] = {
            cid: cell
            for cid, cell in cells.items()
            if any(cell.matches(cat) for cat in self.selected_categories)
        }

        self.lives = mode.lives
        self.score = 0
        self.found_ids: set[int] = set()
        self.mistakes: list[int] = []
        self.tasks_done = 0

        self.task_generator = TaskGenerator(self.pool, self.selected_categories)
        self.current_task: Task | None = None
        if mode.mode_type == "sequential_tasks":
            self.current_task = self.task_generator.next_task(self.found_ids)

    # --- стан гри ---

    @property
    def is_lost(self) -> bool:
        return self.lives <= 0

    @property
    def is_won(self) -> bool:
        if self.is_lost:
            return False
        if self.mode.mode_type == "free_hunt":
            return len(self.found_ids) == len(self.pool)
        else:  # sequential_tasks
            reached_limit = self.tasks_done >= (self.mode.task_count or 0)
            no_more_tasks = self.current_task is None
            return reached_limit or no_more_tasks

    @property
    def is_over(self) -> bool:
        return self.is_lost or self.is_won

    def remaining_by_category(self) -> dict[str, int]:
        """Скільки ще лишилось незнайдених комірок кожної обраної категорії."""
        result = {}
        for cat in self.selected_categories:
            result[cat] = sum(
                1
                for cid, cell in self.pool.items()
                if cid not in self.found_ids and cell.matches(cat)
            )
        return result

    # --- основна дія ---

    def submit_answer(self, cell_id: int) -> AnswerResult:
        if self.is_over:
            return AnswerResult(correct=False, message="Гра вже завершена")

        if cell_id not in self.cells:
            return AnswerResult(correct=False, message="Такої комірки не існує")

        if cell_id in self.found_ids:
            return AnswerResult(correct=False, already_found=True, message="Цю комірку вже знайдено")

        cell = self.cells[cell_id]

        if self.mode.mode_type == "free_hunt":
            is_correct = cell_id in self.pool
        else:  # sequential_tasks
            is_correct = self.current_task is not None and cell.matches(self.current_task.category)

        if is_correct:
            self.found_ids.add(cell_id)
            cell.found = True
            self.score += SCORE_CORRECT
            self.tasks_done += 1

            if self.mode.mode_type == "sequential_tasks":
                self.current_task = self.task_generator.next_task(self.found_ids)

            return AnswerResult(correct=True, message=f"Правильно! Комірка {cell_id}")

        self.lives -= 1
        self.mistakes.append(cell_id)
        return AnswerResult(correct=False, message=f"Невірно. Життів лишилось: {self.lives}")
