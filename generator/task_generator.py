"""
Генератор завдань для режимів "sequential_tasks" (Інженер 1 категорії,
Провідний інженер). Комп'ютер сам обирає, яку категорію шукати наступною,
і формує текст завдання.

У режимах "free_hunt" цей генератор не потрібен - гравець сам вирішує,
що шукає, і клікає без явного "завдання".
"""

import random
from dataclasses import dataclass

from game.game_modes import CATEGORY_LABELS


@dataclass
class Task:
    category: str   # "or" | "knv" | "tp"
    text: str       # "Знайди ОР"


TASK_TEXTS = {
    "or": "Знайди орган регулювання (ОР)",
    "knv": "Знайди канал вимірювання (КНВ)",
    "tp": "Знайди температурний датчик (ТП)",
}


class TaskGenerator:
    def __init__(self, pool: dict, categories: list[str]):
        """
        pool       - {cell_id: ReactorCell} - усі комірки, серед яких грають
        categories - список категорій, які взагалі можуть траплятись у завданнях
                     (для sequential-режимів це завжди ["or", "knv", "tp"])
        """
        self.pool = pool
        self.categories = categories

    def _remaining_categories(self, found_ids: set[int]) -> list[str]:
        """Категорії, у яких ще є хоча б одна незнайдена комірка в pool."""
        remaining = []
        for cat in self.categories:
            has_unfound = any(
                cell.matches(cat)
                for cid, cell in self.pool.items()
                if cid not in found_ids
            )
            if has_unfound:
                remaining.append(cat)
        return remaining

    def next_task(self, found_ids: set[int]) -> Task | None:
        """Повертає нове випадкове завдання або None, якщо шукати вже нічого."""
        remaining = self._remaining_categories(found_ids)
        if not remaining:
            return None
        category = random.choice(remaining)
        return Task(category=category, text=TASK_TEXTS[category])
