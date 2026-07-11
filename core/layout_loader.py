"""
Об'єднує геометрію (reactor_map.build_cells) з атрибутами комірок
(assets/reactor_layout.json) в один список об'єктів ReactorCell.
"""

import json
import os
from dataclasses import dataclass, field

from core.reactor_map import build_cells

LAYOUT_JSON_PATH = os.path.join(
    os.path.dirname(__file__), "..", "assets", "reactor_layout.json"
)


@dataclass
class ReactorCell:
    cell_id: int
    x: float
    y: float
    fuel: bool = True
    has_or: bool = False   # орган регулювання
    has_knv: bool = False  # канал вимірювання нейтронного потоку
    has_tp: bool = False   # температурний датчик
    found: bool = False    # чи вже знайдений гравцем у поточній грі

    def matches(self, category: str) -> bool:
        """category: 'or' | 'knv' | 'tp'"""
        return {
            "or": self.has_or,
            "knv": self.has_knv,
            "tp": self.has_tp,
        }[category]


def load_layout() -> dict[int, ReactorCell]:
    geometry = build_cells()

    with open(LAYOUT_JSON_PATH, "r", encoding="utf-8") as f:
        attributes = json.load(f)

    cells: dict[int, ReactorCell] = {}
    for cell_id_str, attrs in attributes.items():
        cell_id = int(cell_id_str)
        geo = geometry[cell_id]
        cells[cell_id] = ReactorCell(
            cell_id=cell_id,
            x=geo["x"],
            y=geo["y"],
            fuel=attrs["fuel"],
            has_or=attrs["or"],
            has_knv=attrs["knv"],
            has_tp=attrs["tp"],
        )
    return cells


if __name__ == "__main__":
    cells = load_layout()
    print(f"Завантажено {len(cells)} комірок")

    or_count = sum(1 for c in cells.values() if c.has_or)
    knv_count = sum(1 for c in cells.values() if c.has_knv)
    tp_count = sum(1 for c in cells.values() if c.has_tp)
    print(f"ОР: {or_count}, КНВ: {knv_count}, ТП: {tp_count}")
