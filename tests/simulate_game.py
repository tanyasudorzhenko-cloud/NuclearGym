import sys
import os
import random

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.layout_loader import load_layout
from game.game_modes import MODES
from game.game_engine import GameEngine
from game.phrases import random_win_phrase, random_lose_phrase


def simulate(mode_id: str, selected_categories=None, cheat: bool = True):
    """
    cheat=True  -> бот завжди клікає правильно (перевіряємо, що можна виграти)
    cheat=False -> бот клікає повністю навмання (перевіряємо, що можна програти)
    """
    cells = load_layout()
    mode = MODES[mode_id]
    engine = GameEngine(cells, mode, selected_categories)

    print(f"\n=== Режим: {mode.title} | lives={mode.lives} | pool={len(engine.pool)} ===")

    clicks = 0
    while not engine.is_over and clicks < 500:
        clicks += 1

        if mode.mode_type == "sequential_tasks":
            print(f"Завдання: {engine.current_task.text}")

        if cheat:
            if mode.mode_type == "free_hunt":
                remaining = [cid for cid in engine.pool if cid not in engine.found_ids]
            else:
                cat = engine.current_task.category
                remaining = [
                    cid for cid, c in engine.pool.items()
                    if cid not in engine.found_ids and c.matches(cat)
                ]
            target = remaining[0]
        else:
            target = random.choice(list(cells.keys()))

        result = engine.submit_answer(target)
        print(f"  клік по {target}: {result.message}")

    print(f"Результат: {'ПЕРЕМОГА' if engine.is_won else 'ПОРАЗКА'}, "
          f"score={engine.score}, lives={engine.lives}, клікiв={clicks}")
    if engine.is_won:
        print("Фраза:", random_win_phrase())
    else:
        print("Фраза:", random_lose_phrase())


if __name__ == "__main__":
    simulate("engineer_2", selected_categories=["or"], cheat=True)
    simulate("leading_engineer", cheat=True)
    simulate("leading_engineer", cheat=False)
