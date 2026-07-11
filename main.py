import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

import tkinter as tk

from ui.menu_frame import MenuFrame
from ui.game_frame import GameFrame


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Тренажер оператора активної зони ВВЕР-1000")
        self.current_frame = None
        self.show_menu()

    def show_menu(self):
        if self.current_frame is not None:
            self.current_frame.destroy()
        self.current_frame = MenuFrame(self.root, on_start=self.start_game)
        self.current_frame.pack()

    def start_game(self, mode_id, categories):
        if self.current_frame is not None:
            self.current_frame.destroy()
        self.current_frame = GameFrame(
            self.root, mode_id, categories, on_back_to_menu=self.show_menu
        )
        self.current_frame.pack()


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
