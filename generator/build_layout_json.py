"""
Одноразовий (допоміжний) скрипт: перетворює текстові списки номерів комірок
(з діапазонами на кшталт "19-22") у файл assets/reactor_layout.json.

Запускати вручну, коли треба перегенерувати дані:
    python3 generator/build_layout_json.py
"""

import json
import os

# --- вихідні дані, як ти їх дала ---

OR_RAW = """9, 11, 13, 17, 19-22, 24, 28, 31, 34, 38, 39, 41, 44, 46, 47, 51, 52, 55,
58, 59, 63, 64, 67, 70, 73, 74, 79, 82, 85, 90, 91, 94, 97, 100, 101, 105, 106,
109, 112, 113, 117, 118, 120, 123, 125, 126, 130, 133, 136, 140, 142-145,
147, 151, 153, 155"""

KNV_RAW = """1, 3, 4, 6, 8, 10, 12, 14, 18, 23, 27, 29, 30, 32, 33, 35, 40, 43, 45, 50,
54, 57, 62, 65, 66, 69, 71, 72, 76, 77, 80, 81, 83, 84, 87, 88, 92, 93, 96,
98, 99, 104, 108, 111, 114, 119, 122, 124, 129, 131, 132, 134, 135, 137,
141, 146, 150, 152, 154, 156, 158, 159, 162, 163"""

TP_RAW = """2, 5, 9, 11, 13, 16, 17, 19-22, 24, 25, 28, 29, 31, 34, 37, 38, 39, 41, 42,
44, 46-48, 51-53, 55, 56, 58-60, 62-64, 67, 68, 70, 71, 73-75, 78-80, 82,
85-87, 89-91, 94, 95, 97, 98, 100-102, 105-107, 109, 110, 112-114, 116-118,
120, 121, 123-127, 130, 133, 136, 139, 140, 142-145, 147, 148, 151, 153,
155, 160, 161"""


def parse_numbers(raw: str) -> set[int]:
    """"1, 3, 19-22" -> {1, 3, 19, 20, 21, 22}"""
    result = set()
    tokens = raw.replace("\n", " ").split(",")
    for token in tokens:
        token = token.strip()
        if not token:
            continue
        if "-" in token:
            start, end = token.split("-")
            result.update(range(int(start), int(end) + 1))
        else:
            result.add(int(token))
    return result


def main():
    or_cells = parse_numbers(OR_RAW)
    knv_cells = parse_numbers(KNV_RAW)
    tp_cells = parse_numbers(TP_RAW)

    print(f"ОР: {len(or_cells)} комірок (очікувалось 61)")
    print(f"КНВ: {len(knv_cells)} комірок (очікувалось 64)")
    print(f"ТП: {len(tp_cells)} комірок (очікувалось 95)")

    layout = {}
    for cell_id in range(1, 164):
        layout[str(cell_id)] = {
            "fuel": True,  # кожна з 163 позицій - паливна збірка
            "or": cell_id in or_cells,
            "knv": cell_id in knv_cells,
            "tp": cell_id in tp_cells,
        }

    out_path = os.path.join(os.path.dirname(__file__), "..", "assets", "reactor_layout.json")
    out_path = os.path.abspath(out_path)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(layout, f, ensure_ascii=False, indent=2)

    print(f"Записано: {out_path}")


if __name__ == "__main__":
    main()
