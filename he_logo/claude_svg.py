import svgwrite
import math


def arc_to_svg_path(cx, cy, r, start_angle, end_angle):
    """
    Convert arc definition to SVG path commands.

    Args:
        cx, cy: Center point coordinates
        r: Radius
        start_angle: Start angle in degrees
        end_angle: End angle in degrees

    Returns:
        String with SVG path commands
    """
    # Convert angles to radians
    start_rad = math.radians(start_angle)
    end_rad = math.radians(end_angle)

    # Calculate start and end points
    start_x = cx + r * math.cos(start_rad)
    start_y = cy + r * math.sin(start_rad)
    end_x = cx + r * math.cos(end_rad)
    end_y = cy + r * math.sin(end_rad)

    # Determine if we need the large arc flag
    angle_diff = (end_angle - start_angle) % 360
    large_arc = 1 if angle_diff > 180 else 0

    # SVG arc is always drawn clockwise when sweep=1
    sweep = 1 if angle_diff > 0 else 0

    # Build the path: Move to start, then Arc to end
    path_data = f"M {start_x},{start_y} A {r},{r} 0 {large_arc},{sweep} {end_x},{end_y}"

    return path_data


# Example usage
dwg = svgwrite.Drawing("arcs.svg", size=("600px", "600px"))

# Example: Draw multiple arcs from your collection
arcs = [
    {"cx": 200, "cy": 200, "r": 100, "start": 0, "end": 120},
    {"cx": 300, "cy": 300, "r": 100, "start": 120, "end": 0},
    {"cx": 400, "cy": 400, "r": 100, "start": 0, "end": 120},
]

colors = ["red", "green", "blue"]

for arc, color in zip(arcs, colors):
    path_data = arc_to_svg_path(
        arc["cx"], arc["cy"], arc["r"], arc["start"], arc["end"]
    )
    path = dwg.path(d=path_data, fill="none", stroke=color, stroke_width=3)
    dwg.add(path)

dwg.save()
