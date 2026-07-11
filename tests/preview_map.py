"""
Допоміжний скрипт (не частина гри) - просто малює картограму,
щоб візуально перевірити, що геометрія і категорії комірок правильні.

Запуск:
    python3 tests/preview_map.py
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import matplotlib.pyplot as plt
from matplotlib.patches import RegularPolygon

from core.layout_loader import load_layout

COLORS = {
    "or": "#e74c3c",     # орган регулювання - червоний
    "knv": "#3498db",    # КНВ - синій
    "tp": "#f1c40f",     # ТП - жовтий
    "fuel": "#ecf0f1",   # звичайна паливна збірка - світло-сірий
}


def cell_color(cell):
    if cell.has_or:
        return COLORS["or"]
    if cell.has_knv:
        return COLORS["knv"]
    if cell.has_tp:
        return COLORS["tp"]
    return COLORS["fuel"]


def main():
    cells = load_layout()

    fig, ax = plt.subplots(figsize=(10, 10))
    hex_radius = 0.55

    for cell in cells.values():
        hexagon = RegularPolygon(
            (cell.x, cell.y),
            numVertices=6,
            radius=hex_radius,
            orientation=0,
            edgecolor="black",
            facecolor=cell_color(cell),
            linewidth=0.5,
        )
        ax.add_patch(hexagon)
        ax.text(cell.x, cell.y, str(cell.cell_id), ha="center", va="center", fontsize=5)

    ax.set_xlim(-1, 15)
    ax.set_ylim(-1, 14)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("ВВЕР-1000: ОР (червоний) / КНВ (синій) / ТП (жовтий)")

    out_path = os.path.join(os.path.dirname(__file__), "..", "map_preview.png")
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    print(f"Збережено: {out_path}")


if __name__ == "__main__":
    main()
