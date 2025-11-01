#!/usr/bin/env python3
"""
Test and example of transformation methods in my_trig for creating sprocket teeth.
"""

import my_trig
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection

# Setup: Create a simple tooth profile on one side
# For this example, let's create two arcs representing one side of a tooth

center = my_trig.Point(0, 0)
tooth_count = 8
tooth_angle = 360 / tooth_count  # For an 8-tooth sprocket
tooth_height = 10
pitch_radius = 30
top_extent = pitch_radius + tooth_height * 1.5
display_extent = pitch_radius + tooth_height * 1.75
all_arcs = []


def repeat_arcs():
    for tooth_num in range(1, 8):  # Create 7 more teeth (we already have tooth 0)
        rotation_angle = tooth_num * tooth_angle
        print(f"  Tooth {tooth_num}: rotating by {rotation_angle}°")

        # Rotate all 4 arcs that make up one tooth
        rotated_arc1 = arc1.rotate(center, rotation_angle)
        rotated_arc2 = arc2.rotate(center, rotation_angle)
        rotated_arc1_mir = arc1_mirrored.rotate(center, rotation_angle)
        rotated_arc2_mir = arc2_mirrored.rotate(center, rotation_angle)

        all_arcs.extend(
            [rotated_arc1, rotated_arc2, rotated_arc1_mir, rotated_arc2_mir]
        )


base_circle = my_trig.Circle(center, pitch_radius)
tooth_right_edge_guide = my_trig.line_from_pt_angle_len(center, 90, top_extent)
tooth_right_shoulder_guide = my_trig.line_from_pt_angle_len(
    center, 90 + (tooth_angle / 6), top_extent
)
tooth_tip_guide = my_trig.line_from_pt_angle_len(
    center, 90 + (tooth_angle/2), top_extent
)
tooth_right_pt_1 = base_circle.point_at_line_intersection(tooth_right_edge_guide, 1)
tooth_right_shoulder_pt_1 = tooth_right_shoulder_guide.point_at_distance_from_p1(
    pitch_radius + (tooth_height / 3)
)
tooth_tip_pt_1 = tooth_tip_guide.point_at_distance_from_p1(pitch_radius + tooth_height)


# what we need to know is the endpoints of the arcs that form the tooh.
# my_trig lets us model manual drafting style by drawing a line and

# Create two arcs on one side of a tooth (simplified example)
my_trig.GeometricElement.set_default_layer(my_trig.LAYER_TOOLPATH)
arc1 = my_trig.arc_from_points_and_height(tooth_right_pt_1, tooth_right_shoulder_pt_1,
                                    my_trig.distance_between_points(tooth_right_pt_1, tooth_right_shoulder_pt_1)*0.1)
arc2 = my_trig.arc_from_points_and_height(tooth_right_shoulder_pt_1, tooth_tip_pt_1,
                                    my_trig.distance_between_points(tooth_right_shoulder_pt_1, tooth_tip_pt_1)*0.1)
all_arcs = [arc1, arc2]

print("Original arcs (one side of tooth):")
print(f"  Arc 1: {arc1}")
print(f"  Arc 2: {arc2}")


# Mirror the arcs across the vertical axis (x=0) to create the other side
print("\nMirrored arcs (other side of tooth):")
arc1_mirrored = arc1.mirror_line(tooth_tip_guide)
arc2_mirrored = arc2.mirror_line(tooth_tip_guide)
print(f"  Arc 1 mirrored: {arc1_mirrored}")
print(f"  Arc 2 mirrored: {arc2_mirrored}")


# Now we have a complete tooth! Let's rotate it around to create more teeth
print("\nCreating full sprocket with 8 teeth:")
all_arcs = [arc1, arc2, arc1_mirrored, arc2_mirrored]


print(f"\nTotal arcs created: {len(all_arcs)}")

# Visualize the result
fig, ax = plt.subplots(figsize=(8, 8))

draw_layers = my_trig.LAYER_TOOLPATH
draw_layers = None
patches = my_trig.GeometricElement.get_all_patches(draw_layers=draw_layers)
pc = PatchCollection(patches, match_original=True)
ax.add_collection(pc)

# Add center point
ax.plot(0, 0, "ko", markersize=5)

ax.set_aspect("equal")
ax.set_xlim(-display_extent, display_extent)
ax.set_ylim(-display_extent, display_extent)
ax.set_title(f"{tooth_count}-Tooth Sprocket Created with Mirror and Rotate")
ax.grid(True, alpha=0.3)

plt.savefig("sprocket_transformation_example.png", dpi=150, bbox_inches="tight")
print("\n✓ Saved visualization to sprocket_transformation_example.png")
plt.show()

print("\n✓ All transformation tests completed successfully!")
