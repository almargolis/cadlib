import numpy as np
import matplotlib.pyplot as plt


def generate_cycloid_tooth(pitch_diameter, num_teeth, roller_diameter, num_points=100):
    """
    Generates the coordinates for a single cycloidal tooth profile.

    Parameters:
    - pitch_diameter: The diameter of the pitch circle.
    - num_teeth: The number of teeth on the sprocket.
    - roller_diameter: The diameter of the rolling circle (often a pin or roller chain).
    - num_points: The number of data points to generate for each curve.

    Returns:
    - Lists of x and y coordinates for the left and right halves of the tooth.
    """
    R_p = pitch_diameter / 2.0
    R_r = roller_diameter / 2.0

    # Angular step size based on number of teeth
    pitch_angle = 2 * np.pi / num_teeth

    # Calculate the half-angle for the tooth and space
    tooth_half_angle = pitch_angle / 2.0

    # Generate the curve from the inner (hypocycloid) to the outer (epicycloid)
    theta_epicycloid = np.linspace(0, tooth_half_angle, num_points)
    theta_hypocycloid = np.linspace(-tooth_half_angle, 0, num_points)

    # Epicycloid (outer curve, addendum) - forms the 'face' of the tooth
    x_ep = (R_p + R_r) * np.cos(theta_epicycloid) - R_r * np.cos(
        ((R_p + R_r) / R_r) * theta_epicycloid
    )
    y_ep = (R_p + R_r) * np.sin(theta_epicycloid) - R_r * np.sin(
        ((R_p + R_r) / R_r) * theta_epicycloid
    )

    # Hypocycloid (inner curve, dedendum) - forms the 'flank' of the tooth
    x_hyp = (R_p - R_r) * np.cos(theta_hypocycloid) + R_r * np.cos(
        ((R_p - R_r) / R_r) * theta_hypocycloid
    )
    y_hyp = (R_p - R_r) * np.sin(theta_hypocycloid) + R_r * np.sin(
        ((R_p - R_r) / R_r) * theta_hypocycloid
    )

    # Combine the left and right sides of the tooth profile
    x_profile = np.concatenate([np.flip(x_hyp), x_ep])
    y_profile = np.concatenate([np.flip(y_hyp), y_ep])

    return x_profile, y_profile


def plot_sprocket(pitch_diameter, num_teeth, roller_diameter):
    """
    Plots a complete sprocket with cycloidal teeth.

    Parameters:
    - pitch_diameter: The diameter of the pitch circle.
    - num_teeth: The number of teeth on the sprocket.
    - roller_diameter: The diameter of the rolling circle.
    """
    # Generate a single tooth profile
    x_tooth, y_tooth = generate_cycloid_tooth(
        pitch_diameter, num_teeth, roller_diameter
    )

    # Set up the plot
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.set_aspect("equal")
    ax.set_title(f"Cycloidal Sprocket Profile ({num_teeth} Teeth)")
    ax.grid(True, linestyle="--")

    # Plot the pitch circle
    pitch_circle = plt.Circle(
        (0, 0),
        pitch_diameter / 2,
        color="gray",
        linestyle="--",
        fill=False,
        label="Pitch Circle",
    )
    ax.add_patch(pitch_circle)

    # Plot each tooth by rotating the generated profile
    for i in range(num_teeth):
        angle = i * 2 * np.pi / num_teeth
        rotation_matrix = np.array(
            [[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]]
        )

        rotated_coords = np.dot(rotation_matrix, np.vstack([x_tooth, y_tooth]))
        ax.plot(rotated_coords[0], rotated_coords[1], "k-")

    ax.legend()
    plt.show()


# --- Example Usage ---
pitch_diameter = 100  # in mm
num_teeth = 20
roller_diameter = 10  # For a roller chain

plot_sprocket(pitch_diameter, num_teeth, roller_diameter)
