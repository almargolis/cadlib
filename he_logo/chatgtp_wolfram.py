import math
from typing import Tuple, List, Optional


def circle_line_intersection(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    r: float,
    h: float = 0.0,
    k: float = 0.0,
    tol: float = 1e-12,
) -> Optional[List[Tuple[float, float]]]:
    """
    Compute intersection points between a circle and a line segment or infinite line.

    Circle: (x - h)^2 + (y - k)^2 = r^2
    Line: through (x1, y1) and (x2, y2)

    Returns:
        List of (x, y) intersection points, or None if no intersection.
    """

    # Translate coordinates so circle center is at the origin
    x1, y1 = x1 - h, y1 - k
    x2, y2 = x2 - h, y2 - k

    dx = x2 - x1
    dy = y2 - y1
    dr2 = dx * dx + dy * dy
    dr = math.sqrt(dr2)
    D = x1 * y2 - x2 * y1

    # Discriminant
    delta = r * r * dr2 - D * D
    print("discriminant", delta)
    if delta < -tol:
        # No intersection
        return None

    # Clamp small negative values to zero (due to rounding)
    if abs(delta) < tol:
        delta = 0.0

    sqrt_delta = math.sqrt(delta)
    sgn_dy = 1 if dy >= 0 else -1

    # Intersection formulas from MathWorld
    xs1 = (D * dy + sgn_dy * dx * sqrt_delta) / dr2
    ys1 = (-D * dx + abs(dy) * sqrt_delta) / dr2

    if delta == 0:
        # Tangent — one intersection
        pts = [(xs1 + h, ys1 + k)]
    else:
        xs2 = (D * dy - sgn_dy * dx * sqrt_delta) / dr2
        ys2 = (-D * dx - abs(dy) * sqrt_delta) / dr2
        pts = [(xs1 + h, ys1 + k), (xs2 + h, ys2 + k)]

    return pts


print(
    circle_line_intersection(
        0.0,
        0.0,
        10.0,
        10.0,
        5.0,
        5.0,
        5.0,
    )
)
