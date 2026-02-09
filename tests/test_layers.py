#!/usr/bin/env python3
"""
Test and example of the layer system in qdtrig.
"""

import cadlib.qdtrig as qdtrig

# The default layers are already created:
# qdtrig.LAYER_CONSTRUCTION - for construction guides (gray)
# qdtrig.LAYER_TOOLPATH - for tool paths (black)

# Example 1: Create elements with default layer
print("Example 1: Using default layer (LAYER_CONSTRUCTION)")
circle1 = qdtrig.Circle(qdtrig.Point(0, 0), 5)
print(f"  Circle layer: {circle1.layer}")
print(f"  Circle display color: {circle1.stroke_color}")

# Example 2: Create elements with specific layer
print("\nExample 2: Using specific layer (LAYER_TOOLPATH)")
line1 = qdtrig.Line(
    qdtrig.Point(0, 0), qdtrig.Point(10, 10), layer=qdtrig.LAYER_TOOLPATH
)
print(f"  Line layer: {line1.layer}")
print(f"  Line display color: {line1.stroke_color}")

# Example 3: Override color for specific element
print("\nExample 3: Override color for specific element")
arc1 = qdtrig.Arc(
    qdtrig.Point(0, 0), 5, 0, 90, layer=qdtrig.LAYER_CONSTRUCTION, stroke_color="red"
)
print(f"  Arc layer: {arc1.layer}")
print(f"  Arc color override: {arc1.stroke_color}")
print(f"  Arc display color: {arc1.stroke_color}")

# Example 4: Create custom layer
print("\nExample 4: Create custom layer")
LAYER_CUSTOM = qdtrig.Layer("custom layer", "blue")
circle2 = qdtrig.Circle(qdtrig.Point(5, 5), 3, layer=LAYER_CUSTOM)
print(f"  Circle layer: {circle2.layer}")
print(f"  Circle display color: {circle2.stroke_color}")

# Example 5: Change default layer for all new elements
print("\nExample 5: Change default layer")
qdtrig.GeometricElement.set_default_layer(qdtrig.LAYER_TOOLPATH)
circle3 = qdtrig.Circle(qdtrig.Point(10, 10), 2)
print(f"  Circle layer: {circle3.layer}")
print(f"  Circle display color: {circle3.stroke_color}")

# Reset to original default
qdtrig.GeometricElement.set_default_layer(qdtrig.LAYER_CONSTRUCTION)

print("\n✓ All layer tests completed successfully!")
