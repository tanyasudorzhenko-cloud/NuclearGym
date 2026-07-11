"""
Обчислення вершин правильного шестикутника для tkinter Canvas.
Орієнтація "гострим кутом вгору" (pointy-top), як і на прев'ю-картинці.
"""

import math


def hex_vertices(cx: float, cy: float, radius: float, orientation: float = 0.0):
    """Повертає список (x, y) - 6 вершин шестикутника з центром (cx, cy)."""
    points = []
    for i in range(6):
        theta = math.radians(60 * i) + orientation
        x = cx + radius * math.sin(theta)
        y = cy + radius * math.cos(theta)
        points.append((x, y))
    return points
