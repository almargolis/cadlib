# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

cadlib is a 2D CAD geometry library written in Python. It models manual drafting workflows: constructing geometry by creating points, lines, circles, and arcs, then using transformations (mirror, rotate) to build complex shapes. The primary application is drawing ANSI standard sprockets, output as SVG or matplotlib plots.

## Environment

- Python 3.14, virtual environment in `cadlib.venv/`
- Activate: `source cadlib.venv/bin/activate`
- Dependencies: matplotlib, numpy, svgwrite (no pytest installed; tests run as scripts)
- No build system or package manager config (no pyproject.toml, setup.py, etc.)

## Running

```bash
# Sprocket to SVG
source cadlib.venv/bin/activate && python sprocket_cad.py svg

# Sprocket to matplotlib window
source cadlib.venv/bin/activate && python sprocket_cad.py matplotlib

# Test files (run individually, not via pytest)
source cadlib.venv/bin/activate && python test_qdtrig.py
```

## Architecture

### qdtrig.py — Core geometry library

All geometry lives in this single module. Key classes:

- **Point** — (x, y) with transformations (mirror_x, mirror_y, mirror_point, mirror_line, rotate)
- **GeometricElement** — Base class for drawable elements. Manages layer assignment, stroke color/width, and auto-registers with a Drawing instance on creation. Has a class-level `default_drawing` singleton.
- **Arc(GeometricElement)** — Center, radius, two angles (degrees). Angles are 0-360, measured counterclockwise from positive x-axis. Has `p1`/`p2` properties computing endpoints from angles.
- **Circle(GeometricElement)** — Center and radius. Provides `point_at_angle()`, `point_at_line_intersection()`, `create_tangent_circle_from_center()`.
- **Line(GeometricElement)** — Two points. Provides `point_at_distance_from_p1()`, `point_at_line_intersection()`, `create_tangent_circle_from_center()`.
- **Layer** — Groups elements for rendering. Has stroke_color, fill_color, is_path (for SVG path grouping). Two built-in layers: `LAYER_CONSTRUCTION` (gray) and `LAYER_TOOLPATH` (red).
- **Drawing** — Collection of elements with coordinate transformation for SVG output (shift, scale, y-inversion).

Factory functions create geometry from various inputs:
- `arc_from_points_and_radius()`, `arc_from_points_and_center()`, `arc_from_circle_and_points()`, `arc_from_points_and_radius_and_height()`
- `line_from_pt_angle_len()`, `line_from_pt_line_angle()`, `line_from_pt_offsets_angle_len()`

### sprocket_cad.py — Sprocket application

Implements ANSI sprocket geometry per the gearseds design specification. The `Sprocket` class:
1. Computes pitch circle, seating circle, and tooth geometry from chain type and tooth count
2. Constructs one tooth profile using arcs (seating curve, flank, tip)
3. Mirrors across tooth centerline, then rotates copies around center
4. Draws a keyed hub
5. Outputs via `create_svg()` or `create_matplotlib()`

### Important patterns

- **Auto-registration**: Creating any GeometricElement automatically appends it to the active Drawing. There is no explicit "add to drawing" step.
- **Transformations return new objects**: mirror/rotate methods create new elements (which also auto-register with the drawing).
- **Quadrant disambiguation**: `center_from_points()` and `point_at_line_intersection()` use a quadrant parameter `q` (1-4, counterclockwise from positive x/y) to pick among ambiguous solutions.
- **SVG coordinate inversion**: Drawing.scale_y() inverts y for SVG (math coordinates are y-up, SVG is y-down).
- **Angles everywhere in degrees**, 0-360 range, counterclockwise from positive x-axis.

