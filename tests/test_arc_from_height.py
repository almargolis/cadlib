#!/usr/bin/env python3
"""
Test arc_from_points_and_radius_and_height function.
"""

import cadlib.qdtrig as qdtrig
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection

# Create figure
fig, axes = plt.subplots(2, 2, figsize=(12, 12))

# Test case 1: Positive arc height (bulges left)
ax = axes[0, 0]
p1 = qdtrig.Point(0, 0)
p2 = qdtrig.Point(10, 0)
arc1 = qdtrig.arc_from_points_and_radius_and_height(p1, p2, 2, stroke_color="blue")

print("Test 1: Positive arc height")
print(f"  Arc: {arc1}")
if isinstance(arc1, qdtrig.Arc):
    print(f"  Center: {arc1.c}, Radius: {arc1.r:.3f}")
    ax.add_patch(arc1.draw_patch())
    ax.plot([arc1.c.x], [arc1.c.y], "ro", markersize=5, label="Center")

# Draw chord
ax.plot([p1.x, p2.x], [p1.y, p2.y], "k--", alpha=0.5, label="Chord")
ax.plot([p1.x, p2.x], [p1.y, p2.y], "ko", markersize=8)

ax.set_aspect("equal")
ax.grid(True, alpha=0.3)
ax.legend()
ax.set_title("Positive arc_height = 2 (bulges left/up)")

# Test case 2: Negative arc height (bulges right)
ax = axes[0, 1]
arc2 = qdtrig.arc_from_points_and_radius_and_height(p1, p2, -2, stroke_color="green")

print("\nTest 2: Negative arc height")
print(f"  Arc: {arc2}")
if isinstance(arc2, qdtrig.Arc):
    print(f"  Center: {arc2.c}, Radius: {arc2.r:.3f}")
    ax.add_patch(arc2.draw_patch())
    ax.plot([arc2.c.x], [arc2.c.y], "ro", markersize=5, label="Center")

ax.plot([p1.x, p2.x], [p1.y, p2.y], "k--", alpha=0.5, label="Chord")
ax.plot([p1.x, p2.x], [p1.y, p2.y], "ko", markersize=8)

ax.set_aspect("equal")
ax.grid(True, alpha=0.3)
ax.legend()
ax.set_title("Negative arc_height = -2 (bulges right/down)")

# Test case 3: Large arc height (more curved)
ax = axes[1, 0]
arc3 = qdtrig.arc_from_points_and_radius_and_height(p1, p2, 5, stroke_color="red")

print("\nTest 3: Large arc height")
print(f"  Arc: {arc3}")
if isinstance(arc3, qdtrig.Arc):
    print(f"  Center: {arc3.c}, Radius: {arc3.r:.3f}")
    ax.add_patch(arc3.draw_patch())
    ax.plot([arc3.c.x], [arc3.c.y], "ro", markersize=5, label="Center")

ax.plot([p1.x, p2.x], [p1.y, p2.y], "k--", alpha=0.5, label="Chord")
ax.plot([p1.x, p2.x], [p1.y, p2.y], "ko", markersize=8)

ax.set_aspect("equal")
ax.grid(True, alpha=0.3)
ax.legend()
ax.set_title("Large arc_height = 5")

# Test case 4: Small arc height (nearly straight) -> should return Line
ax = axes[1, 1]
arc4 = qdtrig.arc_from_points_and_radius_and_height(p1, p2, 0.5, stroke_color="purple")

print("\nTest 4: Small arc height")
print(f"  Arc: {arc4}")
if isinstance(arc4, qdtrig.Arc):
    print(f"  Center: {arc4.c}, Radius: {arc4.r:.3f}")
    ax.add_patch(arc4.draw_patch())
    ax.plot([arc4.c.x], [arc4.c.y], "ro", markersize=5, label="Center")
elif isinstance(arc4, qdtrig.Line):
    print("  Returned Line (arc height too small)")
    ax.add_patch(arc4.draw_patch())

ax.plot([p1.x, p2.x], [p1.y, p2.y], "k--", alpha=0.5, label="Chord")
ax.plot([p1.x, p2.x], [p1.y, p2.y], "ko", markersize=8)

ax.set_aspect("equal")
ax.grid(True, alpha=0.3)
ax.legend()
ax.set_title("Small arc_height = 0.5")

plt.tight_layout()
plt.savefig("arc_from_height_test.png", dpi=150, bbox_inches="tight")
print("\n✓ Saved visualization to arc_from_height_test.png")
plt.show()

print("\n✓ All tests completed!")
