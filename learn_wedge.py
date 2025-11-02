import matplotlib.pyplot as plt
from matplotlib.patches import Wedge, Arc

fig, ax = plt.subplots()

# Create a wedge
# Wedge(center_x, center_y, outer_radius, theta1, theta2, width=None)
# theta1 and theta2 are in degrees
wedge1 = Wedge((0, 0), 1, 30, 90, width=0.3, color="blue", label="Wedge 1")
wedge2 = Wedge((0, 0), 1, 120, 180, color="red", label="Wedge 2")
arc1 = Arc((0, 0), 1, 1, angle=0, theta1=0, theta2=90, color="black", linewidth=2)

ax.add_patch(wedge1)
ax.add_patch(wedge2)
ax.add_patch(arc1)

ax.set_aspect("equal")  # Ensures circular shape
ax.set_xlim(-1.5, 1.5)
ax.set_ylim(-1.5, 1.5)
plt.legend()
plt.show()
