#
# Draw a sprocket
# http://gearseds.com/files/design_draw_sprocket_5.pdf
#

import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, FancyArrowPatch, Arc
from matplotlib.collections import PatchCollection

import my_trig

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
        "tooth_arc_2",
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
        self.center_pt = my_trig.Point(0, 0)
        self.pr_pitch_radius = self.pd_pitch_diameter / 2.0
        self.pc_pitch_circle = my_trig.Circle(self.center_pt, self.pr_pitch_radius)
        self.sd_ds_seating_curve_diameter = (1.0005 * self.dr_roller_diameter) + 0.003
        self.sr_r_seating_curve_radius = self.sd_ds_seating_curve_diameter / 2.0
        working_length = self.pr_pitch_radius + (self.sd_ds_seating_curve_diameter * 2)
        top_extent_y = self.center_pt.y + working_length
        left_extent_x = self.center_pt.x - (self.sd_ds_seating_curve_diameter * 2)
        right_extent_x = self.center_pt.x + (self.sd_ds_seating_curve_diameter * 2)
        self.line_1_2 = my_trig.Line(
            self.center_pt,
            my_trig.Point(
                self.center_pt.x,
                top_extent_y,
            ),
        )
        self.line_3_4 = my_trig.Line(
            my_trig.Point(left_extent_x, self.center_pt.y + self.pr_pitch_radius),
            my_trig.Point(
                right_extent_x,
                self.center_pt.y + self.pr_pitch_radius,
            ),
        )
        self.sc_seating_circle = my_trig.Circle(
            my_trig.Point(0, self.pr_pitch_radius), self.sr_r_seating_curve_radius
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
        line_1_2_offset = self.line_1_2.move(-self.w_offset, 0)
        line_3_4_offset = self.line_3_4.move(0, -self.v_offset)
        self.b_pt = line_1_2_offset.point_at_line_intersection(line_3_4_offset)
        self.c_pt = my_trig.Point(
            (self.center_pt.x + self.m_offset),
            (self.center_pt.y + self.pr_pitch_radius + self.t_offset),
        )
        self.a_angle = 35.0 + (60.0 / self.n_number_of_teeth)
        self.b_angle = 18.0 - (56.0 / self.n_number_of_teeth)
        self.e_length = (1.3025 * self.dr_roller_diameter) + 0.0015
        self.cx_line = my_trig.line_from_pt_angle_len(
            self.c_pt, self.a_angle, -(self.e_length * 1.5)
        )
        self.x_pt = self.sc_seating_circle.point_at_line_intersection(self.cx_line, 3)
        self.cy_line = my_trig.line_from_pt_angle_len(
            self.c_pt, self.a_angle - self.b_angle, -self.e_length
        )
        self.y_pt = self.cy_line.p2
        self.yz_line = my_trig.line_from_pt_line_angle(
            self.y_pt, self.cy_line, 90, self.e_length
        )
        # The radius of self.b_circle should be F which I didn't bother to
        # calculate because it was easier to just draw as a tangent.
        # For my test, I manually validated. There would be something to be
        # said to calculate F and programatically verify consistency.
        self.b_circle = self.yz_line.create_tangent_circle_from_center(self.b_pt)
        self.tooth_tip_locator = my_trig.line_from_pt_angle_len(
            self.center_pt, 90 + (180 / self.n_number_of_teeth), working_length
        )
        tooth_tip_pt = self.b_circle.point_at_line_intersection(
            self.tooth_tip_locator, 1
        )
        #

        my_trig.GeometricElement.set_default_layer(my_trig.LAYER_TOOLPATH)
        # self.x_y_e_arc is first part of tooth
        self.x_y_e_arc = my_trig.arc_from_points_and_radius(
            self.cy_line.p2, self.x_pt, self.e_length, 3
        )
        """
        self.tooth_arc_2 = my_trig.arc_from_circle_and_points(
            self.b_circle,
            self.x_y_e_arc.p2,
            self.b_circle.point_at_line_intersection(self.tooth_tip_locator, 1),
        ) """
        self.tooth_arc_2 = my_trig.arc_from_points_and_center(self.x_y_e_arc.p1,
                    self.b_circle.point_at_line_intersection(self.tooth_tip_locator, 1),
                    self.b_circle.c)
        arc_1_mirror = self.x_y_e_arc.mirror_line(self.tooth_tip_locator)
        arc_2_mirror = self.tooth_arc_2.mirror_line(self.tooth_tip_locator)
        print(f"pr={self.pr_pitch_radius}, m={self.m_offset} t={self.t_offset}")
        print(f"sr={self.sr_r_seating_curve_radius} c={self.c_pt}")
        print(f"b  {self.b_circle} V={self.v_offset} W={self.w_offset}")
        print(f"a/ {self.a_angle}")
        print(f"cx {self.cx_line}")
        print(f"b/ {self.b_angle}")
        print(f"E  {self.e_length}")
        print(f"cy={self.cy_line} x_y_arc={self.x_y_e_arc}")
        print(f"arc2={self.tooth_arc_2}")
        print("******")
        my_trig.GeometricElement.print_elements()


if __name__ == "__main__":
    o = Sprocket(ansi_chain_type="25", n_number_of_teeth=30)
    # Example parameters
    N = 18
    module = 2.5
    pressure_angle = 20.0
    draw_layers = my_trig.LAYER_TOOLPATH
    draw_layers = None
    patches = my_trig.GeometricElement.get_all_patches(draw_layers=draw_layers)
    fig, ax = plt.subplots(figsize=(7, 7))
    pc = PatchCollection(patches, match_original=True)
    ax.add_collection(pc)
    ax.set_aspect("equal")

    # Zoom in on seating circle area (3x diameter)
    view_size = 3 * o.sc_seating_circle.r
    cx = o.sc_seating_circle.c.x
    cy = o.sc_seating_circle.c.y
    ax.set_xlim(cx - view_size, cx + view_size)
    ax.set_ylim(cy - view_size, cy + view_size)

    ax.set_title(
        f"Sprocket (involute teeth) — N={N}, module={module}, pressure={pressure_angle}°"
    )
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    plt.show()
