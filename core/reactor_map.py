"""
Геометрія активної зони ВВЕР-1000.

Активна зона має форму шестикутника, складеного з 15 рядів комірок.
SHAPE[i] - кількість комірок у ряді i (ряд 0 - найнижчий ряд картограми).

Нумерація комірок: 1..163, починаючи з лівої комірки нижнього ряду,
далі зліва направо, потім перехід на наступний ряд (вище).
"""

SHAPE = [6, 9, 10, 11, 12, 13, 14, 13, 14, 13, 12, 11, 10, 9, 6]

TOTAL_CELLS = sum(SHAPE)  # має дорівнювати 163


def build_cells(dx: float = 1.0, dy: float = 0.9):
    """
    Повертає словник {cell_id: {"row": r, "col": c, "x": x, "y": y}}

    row, col - логічні координати (потрібні лише для дебагу),
    x, y - координати центру шестикутника для малювання.
    """
    max_width = max(SHAPE)
    cells = {}
    cell_id = 1

    for r, row_len in enumerate(SHAPE):
        offset_x = (max_width - row_len) * dx / 2
        y = r * dy
        for c in range(row_len):
            x = c * dx + offset_x
            cells[cell_id] = {"row": r, "col": c, "x": x, "y": y}
            cell_id += 1

    return cells


if __name__ == "__main__":
    cells = build_cells()
    print(f"Всього комірок: {len(cells)} (очікується {TOTAL_CELLS})")
    print("Перша комірка:", cells[1])
    print("Остання комірка:", cells[TOTAL_CELLS])
