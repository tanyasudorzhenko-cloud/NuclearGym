"""
Рівні складності (посади). Дві різні механіки:

- "free_hunt"       - гравець сам обирає категорії (ОР/КНВ/ТП, можна кілька)
                       і шукає ВСІ комірки цих категорій, без повторів,
                       поки не знайде все або не скінчаться життя.

- "sequential_tasks"- комп'ютер сам обирає категорію для кожного завдання
                       і показує текст "Знайди ОР" / "Знайди КНВ" / "Знайди ТП".
                       Гра триває фіксовану кількість завдань (task_count).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class GameMode:
    id: str
    title: str
    lives: int
    mode_type: str          # "free_hunt" | "sequential_tasks"
    player_selects_categories: bool
    task_count: int | None = None  # тільки для sequential_tasks


MODES: dict[str, GameMode] = {
    "engineer": GameMode(
        id="engineer",
        title="Інженер",
        lives=10,
        mode_type="free_hunt",
        player_selects_categories=True,
    ),
    "engineer_2": GameMode(
        id="engineer_2",
        title="Інженер 2 категорії",
        lives=5,
        mode_type="free_hunt",
        player_selects_categories=True,
    ),
    "engineer_1": GameMode(
        id="engineer_1",
        title="Інженер 1 категорії",
        lives=7,
        mode_type="sequential_tasks",
        player_selects_categories=False,
        task_count=25,
    ),
    "leading_engineer": GameMode(
        id="leading_engineer",
        title="Провідний інженер",
        lives=3,
        mode_type="sequential_tasks",
        player_selects_categories=False,
        task_count=25,
    ),
}

CATEGORY_LABELS = {
    "or": "орган регулювання (ОР)",
    "knv": "канал вимірювання (КНВ)",
    "tp": "температурний датчик (ТП)",
}
