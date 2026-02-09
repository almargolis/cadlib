import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle


def draw_sprocket(
    ax,
    center_x,
    center_y,
    num_teeth,
    outer_radius,
    inner_radius,
    tooth_height_factor=0.2,
):
    """
    Draws a simple sprocket on a given Matplotlib Axes object.

    Args:
        ax (matplotlib.axes.Axes): The axes to draw the sprocket on.
        center_x (float): The x-coordinate of the sprocket's center.
        center_y (float): The y-coordinate of the sprocket's center.
        num_teeth (int): The number of teeth on the sprocket.
        outer_radius (float): The radius to the tips of the teeth.
        inner_radius (float): The radius of the central disc.
        tooth_height_factor (float): The relative height of the tooth notch.
    """
    tooth_base_radius = (
        inner_radius + (outer_radius - inner_radius) * tooth_height_factor
    )

    # Generate points for the sprocket shape
    angles = np.linspace(0, 2 * np.pi, num_teeth * 2, endpoint=False)
    radii = np.where(np.arange(len(angles)) % 2 == 0, outer_radius, tooth_base_radius)

    x = center_x + radii * np.cos(angles)
    y = center_y + radii * np.sin(angles)

    # Create and add the main sprocket polygon
    sprocket_polygon = Polygon(
        np.column_stack([x, y]), closed=True, facecolor="gray", edgecolor="black"
    )
    ax.add_patch(sprocket_polygon)

    # Draw the central bore hole
    bore_hole = Circle(
        (center_x, center_y), radius=inner_radius * 0.3, facecolor="black"
    )
    ax.add_patch(bore_hole)


# Create the plot
fig, ax = plt.subplots(figsize=(8, 8))
ax.set_aspect("equal")  # Ensure the aspect ratio is equal to make the sprocket round

# Define sprocket parameters
center_x = 0
center_y = 0
num_teeth = 16
outer_radius = 5.0
inner_radius = 4.0

# Draw the sprocket
draw_sprocket(ax, center_x, center_y, num_teeth, outer_radius, inner_radius)

# Set plot limits and labels
ax.set_xlim(center_x - outer_radius - 1, center_x + outer_radius + 1)
ax.set_ylim(center_y - outer_radius - 1, center_y + outer_radius + 1)
ax.set_title(f"Sprocket with {num_teeth} Teeth")
ax.grid(True)
plt.show()
