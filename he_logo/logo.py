"""
Sprocket Generator - Python version
Generates #667 chain sprockets with 8 teeth and text labels
Exports to PNG, PDF, and SVG formats
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from matplotlib.textpath import TextPath
from matplotlib.patches import PathPatch


def draw_sprocket(ax, center_x, center_y, outer_diameter, bore_diameter, color):
    """
    Draw an 8-tooth #667 chain sprocket

    Parameters:
    -----------
    ax : matplotlib.axes.Axes
        The axes to draw on
    center_x : float
        X coordinate of sprocket center
    center_y : float
        Y coordinate of sprocket center
    outer_diameter : float
        Desired visual outer diameter
    bore_diameter : float
        Diameter of center hole
    color : str
        Fill color for the sprocket
    """
    # #667 Chain specifications (in mm)
    chain_pitch = 5.08  # 0.200 inches = 5.08mm
    roller_diameter = 3.175  # 0.125 inches = 3.175mm
    num_teeth = 8

    # Calculate proper sprocket dimensions based on chain geometry
    pitch_diameter = chain_pitch / np.sin(np.pi / num_teeth)  # PD = P / sin(180°/N)
    calculated_od = pitch_diameter + roller_diameter * 0.8  # Approx outer diameter

    # Scale factor to achieve desired visual outer diameter
    scale_factor = outer_diameter / calculated_od

    # Scaled dimensions
    pitch_radius = pitch_diameter / 2 * scale_factor
    outer_radius = calculated_od / 2 * scale_factor
    root_radius = pitch_radius - roller_diameter * 0.5 * scale_factor  # Root circle
    bore_radius = bore_diameter / 2

    # Tooth geometry
    tooth_angle = 360 / num_teeth
    roller_radius = roller_diameter / 2 * scale_factor
    seat_radius = roller_radius * 1.05  # Slightly larger for clearance
    tooth_tip_width = chain_pitch * 0.5 * scale_factor
    tooth_base_width = chain_pitch * 0.8 * scale_factor

    # Draw each tooth
    for i in range(num_teeth):
        angle = np.radians(i * tooth_angle)

        # Calculate base points on root circle
        base_angle = np.arctan(tooth_base_width / 2 / root_radius)

        # Create base arc on root circle
        theta_base = np.linspace(-base_angle, base_angle, 15)
        base_x = root_radius * np.sin(theta_base)
        base_y = -root_radius * np.cos(theta_base)

        # Create curved seating at top of tooth for roller
        # Left curve
        theta_left = np.linspace(np.pi, np.pi / 2, 10)
        left_curve_x = (
            -tooth_tip_width / 2 + seat_radius + seat_radius * np.cos(theta_left)
        )
        left_curve_y = -outer_radius + seat_radius + seat_radius * np.sin(theta_left)

        # Top curve
        theta_top = np.linspace(np.pi / 2, 0, 10)
        top_curve_x = seat_radius * np.cos(theta_top)
        top_curve_y = -outer_radius + seat_radius * np.sin(theta_top)

        # Right curve
        theta_right = np.linspace(0, -np.pi / 2, 10)
        right_curve_x = (
            tooth_tip_width / 2 - seat_radius + seat_radius * np.cos(theta_right)
        )
        right_curve_y = -outer_radius + seat_radius + seat_radius * np.sin(theta_right)

        # Combine all points for tooth profile
        tooth_x = np.concatenate(
            [
                base_x,
                [-tooth_tip_width / 2],
                left_curve_x,
                top_curve_x,
                right_curve_x,
                [tooth_tip_width / 2],
            ]
        )

        tooth_y = np.concatenate(
            [
                base_y,
                [-outer_radius + seat_radius],
                left_curve_y,
                top_curve_y,
                right_curve_y,
                [-outer_radius + seat_radius],
            ]
        )

        # Rotate tooth to correct angle
        cos_a, sin_a = np.cos(angle), np.sin(angle)
        rot_x = tooth_x * cos_a - tooth_y * sin_a + center_x
        rot_y = tooth_x * sin_a + tooth_y * cos_a + center_y

        # Draw tooth
        tooth = patches.Polygon(
            np.column_stack([rot_x, rot_y]), facecolor=color, edgecolor="none", zorder=2
        )
        ax.add_patch(tooth)

    # Draw sprocket body (root circle)
    body = patches.Circle(
        (center_x, center_y), root_radius, facecolor=color, edgecolor="none", zorder=1
    )
    ax.add_patch(body)

    # Draw center bore/hole
    bore = patches.Circle(
        (center_x, center_y),
        bore_radius,
        facecolor="#F7F6F3",
        edgecolor="none",
        zorder=3,
    )
    ax.add_patch(bore)


def measure_text(text, font="sans-serif", font_weight="bold", font_size=20):
    """
    Measure the width and height of text without rendering it

    Parameters:
    -----------
    text : str
        The text to measure
    font : str
        Font family name
    font_weight : str or int
        Font weight ('normal', 'bold', or numeric value)
    font_size : float
        Font size in points

    Returns:
    --------
    dict : {'width': float, 'height': float}
        Dimensions of the text in display coordinates
    """
    # Create temporary figure for measurement
    fig, ax = plt.subplots(figsize=(1, 1))

    # Create text object
    t = ax.text(0, 0, text, fontsize=font_size, fontweight=font_weight, fontfamily=font)

    # Force rendering to get accurate measurements
    fig.canvas.draw()

    # Get bounding box
    bbox = t.get_window_extent(renderer=fig.canvas.get_renderer())

    # Convert to data coordinates
    bbox_data = bbox.transformed(ax.transData.inverted())
    width = bbox_data.width
    height = bbox_data.height

    plt.close(fig)

    return {"width": width, "height": height}


def render_text(
    ax,
    x,
    y,
    text,
    font="sans-serif",
    font_weight="bold",
    font_size=20,
    color="white",
    h_align="center",
    v_align="center",
):
    """
    Render text on the axes

    Parameters:
    -----------
    ax : matplotlib.axes.Axes
        The axes to draw on
    x : float
        X coordinate
    y : float
        Y coordinate
    text : str
        The text to render
    font : str
        Font family name
    font_weight : str or int
        Font weight ('normal', 'bold', or numeric value)
    font_size : float
        Font size in points
    color : str
        Text color
    h_align : str
        Horizontal alignment ('left', 'center', 'right')
    v_align : str
        Vertical alignment ('top', 'center', 'bottom', 'baseline')

    Returns:
    --------
    text_obj : matplotlib.text.Text
        The created text object
    """
    text_obj = ax.text(
        x,
        y,
        text,
        fontsize=font_size,
        fontweight=font_weight,
        fontfamily=font,
        color=color,
        ha=h_align,
        va=v_align,
        zorder=10,
    )

    return text_obj


def create_sprocket_image(output_prefix="sprockets", dpi=150, show=True):
    """
    Create and save sprocket images in multiple formats

    Parameters:
    -----------
    output_prefix : str
        Prefix for output filenames
    dpi : int
        Resolution for PNG output
    show : bool
        Whether to display the image
    """
    # Create figure
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.set_xlim(0, 800)
    ax.set_ylim(0, 400)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_facecolor("#F7F6F3")
    fig.patch.set_facecolor("#F7F6F3")

    # Draw three example sprockets with different parameters
    print("Drawing sprockets...")

    # Small orange sprocket
    draw_sprocket(ax, 150, 200, 120, 25, "#FF7A00")

    # Medium blue sprocket
    draw_sprocket(ax, 400, 200, 180, 40, "#07335F")

    # Large cyan sprocket
    draw_sprocket(ax, 650, 200, 240, 60, "#00C2CB")

    # Add text labels
    print("Adding text labels...")
    label_text = "8T"

    # Measure text (demonstration)
    dimensions = measure_text(label_text, font_size=20, font_weight="bold")
    print(
        f"Text '{label_text}' dimensions: {dimensions['width']:.1f} x {dimensions['height']:.1f}"
    )

    # Render text on each sprocket
    render_text(
        ax, 150, 200, label_text, font_size=20, font_weight="bold", color="white"
    )
    render_text(
        ax, 400, 200, label_text, font_size=20, font_weight="bold", color="white"
    )
    render_text(
        ax, 650, 200, label_text, font_size=20, font_weight="bold", color="white"
    )

    # Add description labels below sprockets
    render_text(
        ax,
        150,
        80,
        "OD: 120, Bore: 25",
        font_size=10,
        font_weight="normal",
        color="#333333",
    )
    render_text(
        ax,
        400,
        60,
        "OD: 180, Bore: 40",
        font_size=10,
        font_weight="normal",
        color="#333333",
    )
    render_text(
        ax,
        650,
        40,
        "OD: 240, Bore: 60",
        font_size=10,
        font_weight="normal",
        color="#333333",
    )

    # Save to multiple formats
    print(f"Saving images with prefix '{output_prefix}'...")

    # PNG - high quality raster
    png_file = f"{output_prefix}.png"
    plt.savefig(
        png_file, dpi=dpi, bbox_inches="tight", facecolor="#F7F6F3", edgecolor="none"
    )
    print(f"  ✓ Saved {png_file}")

    # PDF - vector format
    pdf_file = f"{output_prefix}.pdf"
    plt.savefig(pdf_file, bbox_inches="tight", facecolor="#F7F6F3", edgecolor="none")
    print(f"  ✓ Saved {pdf_file}")

    # SVG - web-compatible vector (static, no JavaScript)
    svg_file = f"{output_prefix}.svg"
    plt.savefig(svg_file, bbox_inches="tight", facecolor="#F7F6F3", edgecolor="none")
    print(f"  ✓ Saved {svg_file}")

    # Display
    if show:
        plt.show()
    else:
        plt.close()

    print("Done!")


if __name__ == "__main__":
    # Create sprocket images
    create_sprocket_image(output_prefix="sprockets", dpi=150, show=True)

    # Example: Create custom sprocket configuration
    print("\nCreating custom configuration...")
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.set_xlim(0, 400)
    ax.set_ylim(0, 400)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_facecolor("#FFFFFF")
    fig.patch.set_facecolor("#FFFFFF")

    # Single large sprocket
    draw_sprocket(ax, 200, 200, 300, 80, "#FF7A00")
    render_text(ax, 200, 200, "8T", font_size=36, font_weight="bold", color="white")

    plt.savefig(
        "custom_sprocket.png",
        dpi=150,
        bbox_inches="tight",
        facecolor="#FFFFFF",
        edgecolor="none",
    )
    print("  ✓ Saved custom_sprocket.png")
    plt.close()

    print("\nAll files created successfully!")
