import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle
from matplotlib.collections import PatchCollection


def involute_points(base_r, s_vals):
    """Return involute points for parameter s (array) for base circle radius base_r.
    Param s is the involute parameter (dimensionless)."""
    x = base_r * (np.cos(s_vals) + s_vals * np.sin(s_vals))
    y = base_r * (np.sin(s_vals) - s_vals * np.cos(s_vals))
    return np.vstack((x, y)).T  # (N,2)


def rotate(points, ang):
    """Rotate Nx2 points by angle ang (radians)."""
    c, s = np.cos(ang), np.sin(ang)
    R = np.array([[c, -s], [s, c]])
    return points.dot(R.T)


def make_sprocket(
    N=20,
    module=2.0,
    pressure_angle_deg=20.0,
    addendum=None,
    dedendum=None,
    resolution=80,
    show_pitch_circle=True,
):
    """
    Build polygons for a sprocket-like wheel with involute teeth.
    - N: number of teeth
    - module: gear module (metric) — pitch diameter = module * N
    - pressure_angle_deg: standard pressure angle (deg)
    - addendum/dedendum: if None, use common approximations (addendum=module, dedendum=1.25*module)
    - resolution: points along each involute flank
    Returns: list of matplotlib Patches
    """
    if addendum is None:
        addendum = module
    if dedendum is None:
        dedendum = 1.25 * module

    phi = np.deg2rad(pressure_angle_deg)

    pitch_radius = (module * N) / 2.0  # r_p
    base_radius = pitch_radius * np.cos(phi)  # r_b
    outer_radius = pitch_radius + addendum
    root_radius = pitch_radius - dedendum

    # angular pitch and tooth thickness at pitch circle
    pitch_ang = 2 * np.pi / N
    tooth_thickness = (
        np.pi * module / 2.0
    )  # standard circular thickness at pitch circle
    half_tooth_ang = tooth_thickness / (2.0 * pitch_radius)

    # involute parameter s at pitch circle: r = base_r * sqrt(1 + s^2) -> s = sqrt((r/r_b)^2 - 1)
    if base_radius <= 0:
        raise ValueError("Base radius <= 0. Check module/N/pressure angle.")
    s_at_pitch = np.sqrt(max((pitch_radius / base_radius) ** 2 - 1.0, 0.0))
    s_at_outer = np.sqrt(max((outer_radius / base_radius) ** 2 - 1.0, 0.0))

    # param values from base circle (s=0) outwards to outer circle (s_at_outer)
    s_vals = np.linspace(0.0, s_at_outer, resolution)

    # raw involute in base-frame (starts tangent at base circle point angle 0)
    inv = involute_points(base_radius, s_vals)  # (resolution,2)

    # angle of involute point at pitch circle (raw)
    # find index closest to s_at_pitch
    ip = np.argmin(np.abs(s_vals - s_at_pitch))
    Ang_inv_at_pitch = np.arctan2(inv[ip, 1], inv[ip, 0])  # current angular position

    # we want that involute point to sit at +half_tooth_ang from centerline
    delta = half_tooth_ang - Ang_inv_at_pitch

    # right flank: rotate the involute by delta
    right_flank = rotate(inv, delta)

    # left flank: mirror right flank across x-axis (flip y) -> symmetric other side
    left_flank = right_flank.copy()
    left_flank[:, 1] *= -1.0

    # Now we will build one tooth polygon:
    # - travel left flank from base -> outer
    # - outer arc from left outer to right outer
    # - travel right flank outer -> base (reverse)
    # - root arc from right base to left base to close

    # extract outer points (last point)
    left_outer = left_flank[-1]
    right_outer = right_flank[-1]

    # extract base points (first point)
    left_base = left_flank[0]
    right_base = right_flank[0]

    # outer arc angles
    ang_left_outer = np.arctan2(left_outer[1], left_outer[0])
    ang_right_outer = np.arctan2(right_outer[1], right_outer[0])
    # ensure arc goes the short way across top (increase angles)
    if ang_left_outer < ang_right_outer:
        ang_left_outer += 2 * np.pi
    outer_arc_angles = np.linspace(
        ang_right_outer, ang_left_outer, max(6, resolution // 6)
    )

    outer_arc = np.column_stack(
        (
            outer_radius * np.cos(outer_arc_angles),
            outer_radius * np.sin(outer_arc_angles),
        )
    )

    # root arc angles: curve the troth (inner)
    ang_right_base = np.arctan2(right_base[1] * 0.9, right_base[0] * 0.9)  # approximate
    ang_left_base = np.arctan2(left_base[1] * 0.9, left_base[0] * 0.9)
    # ensure continuity
    if ang_right_base < ang_left_base:
        ang_right_base += 2 * np.pi
    root_arc_angles = np.linspace(
        ang_left_base, ang_right_base, max(6, resolution // 6)
    )
    root_arc = np.column_stack(
        (root_radius * np.cos(root_arc_angles), root_radius * np.sin(root_arc_angles))
    )

    # assemble one tooth polygon (clockwise)
    tooth_coords = []
    tooth_coords += list(left_flank)  # base->outer
    tooth_coords += list(outer_arc)  # outer arc left->right
    tooth_coords += list(right_flank[::-1])  # outer->base on right side
    tooth_coords += list(root_arc)  # root arc back to left base

    # create patches: replicate tooth N times
    patches = []
    for k in range(N):
        ang = k * pitch_ang
        coords_rot = rotate(np.array(tooth_coords), ang)
        patches.append(Polygon(coords_rot, closed=True))

    # also add pitch circle/base/outer for visual reference
    pitch_circle = Circle(
        (0, 0), pitch_radius, fill=False, linewidth=0.7, linestyle="--"
    )
    base_circle = Circle((0, 0), base_radius, fill=False, linewidth=0.7, linestyle=":")
    outer_circle = Circle(
        (0, 0), outer_radius, fill=False, linewidth=0.7, linestyle=":"
    )
    root_circle = Circle((0, 0), root_radius, fill=False, linewidth=0.7, linestyle=":")

    return patches, pitch_circle, base_circle, outer_circle, root_circle


if __name__ == "__main__":
    # Example parameters
    N = 18
    module = 2.5
    pressure_angle = 20.0
    patches, pitch_c, base_c, outer_c, root_c = make_sprocket(
        N=N, module=module, pressure_angle_deg=pressure_angle, resolution=240
    )

    fig, ax = plt.subplots(figsize=(7, 7))
    pc = PatchCollection(patches, edgecolor="k", facecolor="lightgray", linewidths=0.5)
    ax.add_collection(pc)

    # add circles
    for c, style in [(pitch_c, "--"), (base_c, ":"), (outer_c, ":"), (root_c, ":")]:
        ax.add_patch(c)

    ax.set_aspect("equal")
    ax.autoscale_view()
    ax.set_title(
        f"Sprocket (involute teeth) — N={N}, module={module}, pressure={pressure_angle}°"
    )
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    plt.show()
