#!/usr/bin/env python3
"""
Test mirror_line method for mirroring across an arbitrary line axis.
"""

import my_trig
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection

# Setup
center = my_trig.Point(0, 0)

# Create a tooth_tip_guide line at an angle (like a radial line for a tooth)
tooth_angle = 90  # degrees from horizontal
tooth_tip_guide = my_trig.line_from_pt_angle_len(
    center,
    tooth_angle,
    15,
    layer=my_trig.LAYER_CONSTRUCTION,
    color="gray"
)

print(f"Tooth tip guide: {tooth_tip_guide}")
print(f"  From: {tooth_tip_guide.p1}")
print(f"  To: {tooth_tip_guide.p2}")

# Create a half-tooth on one side (simplified with two arcs)
# These arcs represent one side of a sprocket tooth
arc1 = my_trig.Arc(
    center,
    10,
    85,
    90,
    layer=my_trig.LAYER_TOOLPATH,
    color="blue"
)

arc2 = my_trig.Arc(
    center,
    10,
    70,
    85,
    layer=my_trig.LAYER_TOOLPATH,
    color="green"
)

print("\nOriginal half-tooth arcs:")
print(f"  Arc 1: angles {arc1.a1:.1f}° to {arc1.a2:.1f}°")
print(f"  Arc 2: angles {arc2.a1:.1f}° to {arc2.a2:.1f}°")

# Mirror the arcs across the tooth_tip_guide to create the other half
arc1_mirrored = arc1.mirror_line(tooth_tip_guide)
arc2_mirrored = arc2.mirror_line(tooth_tip_guide)

print("\nMirrored arcs (other half of tooth):")
print(f"  Arc 1 mirrored: angles {arc1_mirrored.a1:.1f}° to {arc1_mirrored.a2:.1f}°")
print(f"  Arc 2 mirrored: angles {arc2_mirrored.a1:.1f}° to {arc2_mirrored.a2:.1f}°")

# Visualize
fig, ax = plt.subplots(figsize=(10, 10))

# Draw the mirror axis (tooth_tip_guide)
ax.add_patch(tooth_tip_guide.draw_patch())
ax.text(
    tooth_tip_guide.p2.x,
    tooth_tip_guide.p2.y + 1,
    "Mirror Axis\n(tooth_tip_guide)",
    ha="center",
    fontsize=10,
    color="gray"
)

# Draw original half-tooth
ax.add_patch(arc1.draw_patch())
ax.add_patch(arc2.draw_patch())

# Draw mirrored half-tooth
ax.add_patch(arc1_mirrored.draw_patch())
ax.add_patch(arc2_mirrored.draw_patch())

# Add labels
ax.text(-8, 7, "Original\nhalf-tooth", ha="center", fontsize=10, color="blue")
ax.text(8, 7, "Mirrored\nhalf-tooth", ha="center", fontsize=10, color="green")

# Add center point
ax.plot(0, 0, 'ko', markersize=8, label="Center")

# Add construction circle
construction_circle = my_trig.Circle(center, 10, layer=my_trig.LAYER_CONSTRUCTION)
ax.add_patch(construction_circle.draw_patch())

ax.set_aspect("equal")
ax.set_xlim(-12, 12)
ax.set_ylim(-12, 12)
ax.grid(True, alpha=0.3)
ax.legend()
ax.set_title("Mirror Across Arbitrary Line (Tooth Tip Guide)")

plt.savefig("mirror_line_test.png", dpi=150, bbox_inches="tight")
print("\n✓ Saved visualization to mirror_line_test.png")
plt.show()

print("\n✓ Mirror line test completed!")
