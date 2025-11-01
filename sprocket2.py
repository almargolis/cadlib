import matplotlib.pyplot as plt
import numpy as np


def involute_profile(base_radius, max_angle, num_points=100):
    """Generates the x, y coordinates for an involute curve."""
    t = np.linspace(0, max_angle, num_points)
    x = base_radius * (np.cos(t) + t * np.sin(t))
    y = base_radius * (np.sin(t) - t * np.cos(t))
    return x, y


def plot_involute_gear(teeth=20, module=10, pressure_angle=20):
    """
    Draws a sprocket with involute profile teeth using Matplotlib.

    Args:
        teeth (int): Number of teeth.
        module (float): Metric module (mm).
        pressure_angle (float): Pressure angle in degrees.
    """
    # Convert pressure angle to radians
    pressure_angle_rad = np.deg2rad(pressure_angle)

    # Calculate key circle radii
    pitch_radius = (teeth * module) / 2
    base_radius = pitch_radius * np.cos(pressure_angle_rad)
    addendum_radius = pitch_radius + module
    dedendum_radius = pitch_radius - 1.25 * module

    # Calculate involute curve
    # The maximum angle for the involute is determined by the addendum circle
    t_max = np.sqrt((addendum_radius / base_radius) ** 2 - 1)
    x_involute, y_involute = involute_profile(base_radius, t_max)

    # Determine tooth thickness and tooth space at the pitch circle
    # The half-angle of the tooth at the pitch circle
    pitch_angle_half = (np.pi / (2 * teeth)) - (
        x_involute[-1] * y_involute[0] - x_involute[0] * y_involute[-1]
    ) / (2 * pitch_radius**2)

    # Calculate the angle at the base circle where the involute starts
    t_start = np.tan(pressure_angle_rad) - pressure_angle_rad

    # The involute profile is mirrored to create a tooth
    x_tooth = np.concatenate(
        [
            np.flip(
                x_involute * np.cos(pitch_angle_half)
                - y_involute * np.sin(pitch_angle_half)
            ),
            np.array([0]),
            x_involute * np.cos(-pitch_angle_half)
            - y_involute * np.sin(-pitch_angle_half),
        ]
    )
    y_tooth = np.concatenate(
        [
            np.flip(
                x_involute * np.sin(pitch_angle_half)
                + y_involute * np.cos(pitch_angle_half)
            ),
            np.array([0]),
            x_involute * np.sin(-pitch_angle_half)
            + y_involute * np.cos(-pitch_angle_half),
        ]
    )

    # Create the tooth root
    theta_root_start = np.arctan2(y_tooth[0], x_tooth[0])
    theta_root_end = np.arctan2(y_tooth[-1], x_tooth[-1])
    theta_root = np.linspace(theta_root_end, -theta_root_start, 50)
    x_root = dedendum_radius * np.cos(theta_root)
    y_root = dedendum_radius * np.sin(theta_root)

    # Combine tooth and root
    x_full_tooth = np.concatenate([x_tooth, x_root])
    y_full_tooth = np.concatenate([y_tooth, y_root])

    # Plot the gear
    plt.figure(figsize=(8, 8))
    ax = plt.gca()

    # Plot the full gear by rotating the single tooth
    for i in range(teeth):
        angle = i * 2 * np.pi / teeth
        rotation_matrix = np.array(
            [[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]]
        )
        rotated_coords = rotation_matrix @ np.vstack([x_full_tooth, y_full_tooth])
        plt.fill(rotated_coords[0, :], rotated_coords[1, :], "k", edgecolor="k", lw=1)

    # Add construction circles for reference
    pitch_circle = plt.Circle(
        (0, 0), pitch_radius, color="gray", linestyle="--", fill=False
    )
    base_circle = plt.Circle(
        (0, 0), base_radius, color="red", linestyle="--", fill=False
    )
    ax.add_artist(pitch_circle)
    ax.add_artist(base_circle)

    plt.title(f"Involute Gear with {teeth} Teeth")
    plt.axis("equal")
    plt.grid(True)
    plt.show()


# Example usage: Draw a sprocket with 20 teeth, module 10, and 20 degree pressure angle
plot_involute_gear(teeth=20, module=10, pressure_angle=20)
