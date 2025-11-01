import numpy as np
import matplotlib.pyplot as plt


def involute(r_b, theta):
    x = r_b * (np.cos(theta) + theta * np.sin(theta))
    y = r_b * (np.sin(theta) - theta * np.cos(theta))
    return x, y


def cycloid(r, theta):
    x = r * (theta - np.sin(theta))
    y = r * (1 - np.cos(theta))
    return x, y


# Define parameters
involute_r_b = 2.0
cycloid_r = 1.0
theta_involute = np.linspace(0, 3, 500)
theta_cycloid = np.linspace(0, 2 * np.pi, 500)

# Generate the profiles
x_involute, y_involute = involute(involute_r_b, theta_involute)
x_cycloid, y_cycloid = cycloid(cycloid_r, theta_cycloid)

# Plot both curves
plt.figure(figsize=(10, 8))
plt.plot(x_involute, y_involute, label="Involute Profile", color="blue")
plt.plot(x_cycloid, y_cycloid, label="Cycloid Profile", color="red")
plt.title("Comparison of Involute and Cycloid Profiles")
plt.xlabel("X-axis")
plt.ylabel("Y-axis")
plt.axis("equal")
plt.legend()
plt.grid(True)
plt.show()
