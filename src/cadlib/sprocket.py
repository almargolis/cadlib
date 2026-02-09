#
# Draw a sprocket
# http://gearseds.com/files/design_draw_sprocket_5.pdf
#

import math
import sys
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, FancyArrowPatch, Arc
from matplotlib.collections import PatchCollection
import svgwrite


from . import qdtrig

# Quadrants are numbered counter clockwise
# Angles are measured counter clockwise with zero on
#   the x-axis in the increasing direction


class Sprocket:
    __slots__ = (
        "a_angle",
        "ansi_chain_type",
        "b_angle",
        "b_circle",
        "b_pt",
        "c_pt",
        "center_pt",
        "cx_line",
        "cy_line",
        "dr_roller_diameter",
        "e_length",
        "line_1_2",
        "line_3_4",
        "m_offset",
        "n_number_of_teeth",
        "p_chain_pitch",
        "pc_pitch_circle",
        "pd_pitch_diameter",
        "pr_pitch_radius",
        "sc_seating_circle",
        "sd_ds_seating_curve_diameter",
        "sr_r_seating_curve_radius",
        "t_offset",
        "tooth_arc_3",
        "tooth_tip_locator",
        "v_offset",
        "w_offset",
        "x_pt",
        "x_y_e_arc",
        "y_pt",
        "yz_line",
    )

    def __init__(self, ansi_chain_type, n_number_of_teeth):
        self.ansi_chain_type = ansi_chain_type
        self.n_number_of_teeth = n_number_of_teeth
        if ansi_chain_type == "25":
            self.p_chain_pitch = 0.25  # inch
            self.dr_roller_diameter = 0.130
        elif ansi_chain_type == "35":
            self.p_chain_pitch = 0.375
            self.dr_roller_diameter = 0.200
        elif ansi_chain_type == "41":
            self.p_chain_pitch = 0.5
            self.dr_roller_diameter = 0.306
        elif ansi_chain_type == "40":
            self.p_chain_pitch = 0.5
            self.dr_roller_diameter = 0.3125  # 5/16 inch
        else:
            raise ValueError("Unknown chain type")
        self.pd_pitch_diameter = self.p_chain_pitch / math.sin(
            math.radians(180.0 / self.n_number_of_teeth)
        )
        self.center_pt = qdtrig.Point(0, 0)
        self.pr_pitch_radius = self.pd_pitch_diameter / 2.0
        self.pc_pitch_circle = qdtrig.Circle(
            self.center_pt, self.pr_pitch_radius, stroke_color="blue"
        )
        self.sd_ds_seating_curve_diameter = (1.0005 * self.dr_roller_diameter) + 0.003
        self.sr_r_seating_curve_radius = self.sd_ds_seating_curve_diameter / 2.0
        working_length = self.pr_pitch_radius + (self.sd_ds_seating_curve_diameter * 2)
        top_extent_y = self.center_pt.y + working_length
        left_extent_x = self.center_pt.x - (self.sd_ds_seating_curve_diameter * 2)
        right_extent_x = self.center_pt.x + (self.sd_ds_seating_curve_diameter * 2)
        self.line_1_2 = qdtrig.Line(
            self.center_pt,
            qdtrig.Point(
                self.center_pt.x,
                top_extent_y,
            ),
        )
        self.line_3_4 = qdtrig.Line(
            qdtrig.Point(left_extent_x, self.center_pt.y + self.pr_pitch_radius),
            qdtrig.Point(
                right_extent_x,
                self.center_pt.y + self.pr_pitch_radius,
            ),
        )
        self.sc_seating_circle = qdtrig.Circle(
            qdtrig.Point(0, self.pr_pitch_radius),
            self.sr_r_seating_curve_radius,
            name="seating_circle",
        )
        self.m_offset = (
            0.8
            * self.dr_roller_diameter
            * math.cos(math.radians(35) + (math.radians(60) / self.n_number_of_teeth))
        )
        self.t_offset = (
            0.8
            * self.dr_roller_diameter
            * math.sin(math.radians(35) + (math.radians(60) / self.n_number_of_teeth))
        )
        self.v_offset = (
            1.4
            * self.dr_roller_diameter
            * math.sin(math.radians(180 / self.n_number_of_teeth))
        )
        self.w_offset = (
            1.4
            * self.dr_roller_diameter
            * math.cos(math.radians(180 / self.n_number_of_teeth))
        )
        line_1_2_offset = self.line_1_2.create_offset_line(-self.w_offset, 0)
        line_3_4_offset = self.line_3_4.create_offset_line(0, -self.v_offset)
        self.b_pt = line_1_2_offset.point_at_line_intersection(line_3_4_offset)
        self.c_pt = qdtrig.Point(
            (self.center_pt.x + self.m_offset),
            (self.center_pt.y + self.pr_pitch_radius + self.t_offset),
        )
        self.a_angle = 35.0 + (60.0 / self.n_number_of_teeth)
        self.b_angle = 18.0 - (56.0 / self.n_number_of_teeth)
        self.e_length = (1.3025 * self.dr_roller_diameter) + 0.0015
        self.cx_line = qdtrig.line_from_pt_angle_len(
            self.c_pt, self.a_angle, -(self.e_length * 1.5)
        )
        self.x_pt = self.sc_seating_circle.point_at_line_intersection(self.cx_line, 3)
        self.cy_line = qdtrig.line_from_pt_angle_len(
            self.c_pt, self.a_angle - self.b_angle, -self.e_length, name="cy_line"
        )
        self.y_pt = self.cy_line.p2
        self.yz_line = qdtrig.line_from_pt_line_angle(
            self.y_pt, self.cy_line, 90, self.e_length
        )
        # The radius of self.b_circle should be F which I didn't bother to
        # calculate because it was easier to just draw as a tangent.
        # For my test, I manually validated. There would be something to be
        # said to calculate F and programatically verify consistency.
        self.b_circle = self.yz_line.create_tangent_circle_from_center(self.b_pt)
        self.tooth_tip_locator = qdtrig.line_from_pt_angle_len(
            self.center_pt, 90 + (180 / self.n_number_of_teeth), working_length
        )
        tooth_tip_pt = self.b_circle.point_at_line_intersection(
            self.tooth_tip_locator, 1
        )
        #
        self.draw_teeth(self.n_number_of_teeth - 1)
        self.draw_hub()

        qdtrig.GeometricElement.print_elements()

    def draw_hub(self):
        hub_layer = qdtrig.Layer('hub', stroke_color='black', fill_color='black', is_path=True)
        qdtrig.GeometricElement.set_default_layer(hub_layer)
        key_dimensions = 1 / 8
        hub_diamiter = 3 / 8
        hub_locator = qdtrig.Circle(
            self.center_pt, hub_diamiter / 2, layer=qdtrig.LAYER_CONSTRUCTION
        )
        left_key_locator = qdtrig.line_from_pt_offsets_angle_len(
            self.center_pt,
            -key_dimensions / 2,
            0,
            90,
            hub_diamiter + key_dimensions * 3,
            **hub_locator.named_arguments(),
        )
        right_key_locator = left_key_locator.create_offset_line(key_dimensions, 0)
        key_left_corner = hub_locator.point_at_line_intersection(left_key_locator, 2)
        print(f"key_left_corner {key_left_corner}")
        key_left_angle = qdtrig.angle_from_center(key_left_corner, hub_locator.c)
        key_right_corner = hub_locator.point_at_line_intersection(right_key_locator, 1)
        key_right_angle = qdtrig.angle_from_center(key_right_corner, hub_locator.c)
        print(f"Hub {hub_locator}")
        print(f"KeyLeft {left_key_locator}, {key_left_corner}, {key_left_angle}")
        print(f"KeyRight {right_key_locator}, {key_right_corner}, {key_right_angle}")
        qdtrig.Arc(
            self.center_pt,
            hub_diamiter / 2,
            key_left_angle,
            key_right_angle,
            name="hub arc",
        )
        key_left_side = qdtrig.line_from_pt_angle_len(
            key_left_corner, 270, key_dimensions
        )
        key_right_side = qdtrig.line_from_pt_angle_len(
            key_right_corner, 270, key_dimensions
        )
        qdtrig.Line(key_left_side.p2, key_right_side.p2)

    def draw_teeth(self, copies):
        tooth_angle = 360 / self.n_number_of_teeth
        qdtrig.GeometricElement.set_default_layer(qdtrig.LAYER_TOOLPATH)
        # self.x_y_e_arc is first part of tooth
        self.x_y_e_arc = qdtrig.arc_from_points_and_radius(
            self.cy_line.p2, self.x_pt, self.e_length, 3, name="arc2", stroke_color="green"
        )

        tooth_arc1 = qdtrig.arc_from_points_and_center(
            self.x_y_e_arc.p2,
            self.sc_seating_circle.point_at_angle(270),
            self.sc_seating_circle.c,
            name="arc1",
            stroke_color="red",
        )
        self.tooth_arc_3 = qdtrig.arc_from_points_and_center(
            self.x_y_e_arc.p1,
            self.b_circle.point_at_line_intersection(self.tooth_tip_locator, 1),
            self.b_circle.c,
            name="arc3",
            stroke_color="blue",
        )

        arc1_mirrored = tooth_arc1.mirror_line(self.tooth_tip_locator)
        arc2_mirrored = self.x_y_e_arc.mirror_line(self.tooth_tip_locator)
        arc3_mirrored = self.tooth_arc_3.mirror_line(self.tooth_tip_locator)

        loop_ct = 0
        while loop_ct < copies:
            loop_ct += 1
            rotation_angle = loop_ct * tooth_angle
            print(f"  Tooth {loop_ct}: rotating by {rotation_angle}°")

            # Rotate all 6 arcs that make up one tooth
            rotated_arc1 = tooth_arc1.rotate(self.center_pt, rotation_angle)
            rotated_arc2 = self.x_y_e_arc.rotate(self.center_pt, rotation_angle)
            rotated_arc3 = self.tooth_arc_3.rotate(self.center_pt, rotation_angle)
            rotated_arc1_mir = arc1_mirrored.rotate(self.center_pt, rotation_angle)
            rotated_arc2_mir = arc2_mirrored.rotate(self.center_pt, rotation_angle)
            rotated_arc3_mir = arc3_mirrored.rotate(self.center_pt, rotation_angle)


def create_svg(o):
    x_width = 500
    y_width = 500
    qdtrig.GeometricElement.default_drawing.set_coordinate_adjustments(
        x_width, y_width
    )
    qdtrig.LAYER_TOOLPATH.fill_color = "red"
    qdtrig.LAYER_TOOLPATH.is_path = True
    dwg = svgwrite.Drawing("arcs.svg", size=(f"{x_width}px", f"{y_width}px"))

    draw_layers = None
    draw_layers = [qdtrig.LAYER_TOOLPATH, qdtrig.GeometricElement.default_drawing.layers_used['hub']]
    for this_layer in qdtrig.GeometricElement.default_drawing.layers_used.values():
        print("SVG LAYER", this_layer)
        if draw_layers is not None:
            if this_layer not in draw_layers:
                continue
        pen_strokes = []
        for this_element in qdtrig.GeometricElement.default_drawing.drawing_elements:
            if this_element.layer is not this_layer:
                continue
            element_strokes = this_element.draw_svg_path()
            if this_layer.is_path:
                pen_strokes.append(element_strokes)
            else:
                path = dwg.path(
                        d=element_strokes, fill=None, 
                        stroke=this_element.stroke_color, stroke_width=this_element.stroke_width
                )
                dwg.add(path)
        # complete this layer / path
        if this_layer.is_path:
            path_data = " ".join(pen_strokes)
            print("")
            print("PATH", this_layer.name, path_data)
            fill_color = this_layer.fill_color if this_layer.fill_color is not None else 'none'
            path = dwg.path(
                d=path_data, fill=fill_color, stroke=this_layer.stroke_color, 
                stroke_width=this_layer.stroke_width
            )
            dwg.add(path)
    dwg.save()


def create_matplotlib(o):
    # Control variables
    zoom_to_detail = False  # Set to True to zoom in on seating circle area
    draw_layers = None  # Set to qdtrig.LAYER_TOOLPATH to show only toolpath
    draw_layers = qdtrig.LAYER_TOOLPATH
    patches = qdtrig.GeometricElement.get_all_patches(draw_layers=draw_layers)
    fig, ax = plt.subplots(figsize=(7, 7))
    pc = PatchCollection(patches, match_original=True)
    ax.add_collection(pc)
    ax.set_aspect("equal")

    if zoom_to_detail:
        # Zoom in on seating circle area (3x diameter)
        view_size = 3 * o.sc_seating_circle.r
        cx = o.sc_seating_circle.c.x
        cy = o.sc_seating_circle.c.y
        ax.set_xlim(cx - view_size, cx + view_size)
        ax.set_ylim(cy - view_size, cy + view_size)
    else:
        # Show full sprocket - auto-scale with some padding
        ax.autoscale()
        ax.margins(0.1)

    ax.set_title(
        f"Sprocket — N={o.n_number_of_teeth}, ANSI Chain Type {o.ansi_chain_type}"
    )
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    plt.show()


def main():
    """CLI entry point for sprocket generation."""
    o = Sprocket(ansi_chain_type="25", n_number_of_teeth=8)
    if len(sys.argv) > 1 and sys.argv[1] == "svg":
        create_svg(o)
    else:
        create_matplotlib(o)


if __name__ == "__main__":
    main()
