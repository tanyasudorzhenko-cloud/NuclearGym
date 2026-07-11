import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import tests.fake_tkinter  # підміняє sys.modules["tkinter"] ДО імпорту ui-модулів

from ui.menu_frame import MenuFrame
from ui.game_frame import GameFrame


def fake_root():
    class Root:
        _children = []
    return Root()


def test_menu_creates_and_starts():
    started = {}

    def on_start(mode_id, categories):
        started["mode_id"] = mode_id
        started["categories"] = categories

    menu = MenuFrame(fake_root(), on_start=on_start)
    menu.mode_var.set("engineer_1")
    menu._on_mode_change()
    menu._start()

    assert started["mode_id"] == "engineer_1"
    print("MenuFrame: OK ->", started)


def test_game_frame_click_flow():
    def on_back():
        print("Повернення в меню викликано")

    frame = GameFrame(fake_root(), mode_id="leading_engineer", categories=None, on_back_to_menu=on_back)

    # Клікаємо по кількох комірках підряд, як реальний гравець (наосліп через find_closest)
    for cell_id in list(frame.cells.keys())[:5]:
        frame.canvas._next_id  # no-op, просто перевіряємо що об'єкт живий

    # Симулюємо клік через реальний метод _on_click з фейковою подією
    class FakeEvent:
        x, y = 0, 0

    frame._on_click(FakeEvent())
    print("GameFrame: перший клік пройшов без помилок. Lives:", frame.engine.lives)


if __name__ == "__main__":
    test_menu_creates_and_starts()
    test_game_frame_click_flow()
    print("Усі UI-тести (з заглушкою tkinter) пройшли без помилок.")
