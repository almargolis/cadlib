"""cadlib -- CAD primitives for producing images and drawings."""

__version__ = "0.1.0"

from cadlib.qdtrig import (
    # Classes
    Arc,
    Circle,
    Drawing,
    GeometricElement,
    Layer,
    Line,
    Point,
    # Built-in layers
    LAYER_CONSTRUCTION,
    LAYER_TOOLPATH,
    # Factory functions
    ClosedBlock,
    arc_from_circle_and_points,
    arc_from_points_and_center,
    arc_from_points_and_radius,
    arc_from_points_and_radius_and_height,
    line_from_pt_angle_len,
    line_from_pt_line_angle,
    line_from_pt_offsets_angle_len,
    # Utility functions
    angle_from_center,
    angle_from_vertices,
    center_from_points,
    distance_between_points,
)

from cadlib.sprocket import Sprocket
