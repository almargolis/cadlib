#!/usr/bin/env python3
"""
Test and example of the layer system in my_trig.
"""

import my_trig

# The default layers are already created:
# my_trig.LAYER_CONSTRUCTION - for construction guides (gray)
# my_trig.LAYER_TOOLPATH - for tool paths (black)

# Example 1: Create elements with default layer
print("Example 1: Using default layer (LAYER_CONSTRUCTION)")
circle1 = my_trig.Circle(my_trig.Point(0, 0), 5)
print(f"  Circle layer: {circle1.layer}")
print(f"  Circle display color: {circle1.get_display_color()}")

# Example 2: Create elements with specific layer
print("\nExample 2: Using specific layer (LAYER_TOOLPATH)")
line1 = my_trig.Line(
    my_trig.Point(0, 0), my_trig.Point(10, 10), layer=my_trig.LAYER_TOOLPATH
)
print(f"  Line layer: {line1.layer}")
print(f"  Line display color: {line1.get_display_color()}")

# Example 3: Override color for specific element
print("\nExample 3: Override color for specific element")
arc1 = my_trig.Arc(
    my_trig.Point(0, 0), 5, 0, 90, layer=my_trig.LAYER_CONSTRUCTION, color="red"
)
print(f"  Arc layer: {arc1.layer}")
print(f"  Arc color override: {arc1.color}")
print(f"  Arc display color: {arc1.get_display_color()}")

# Example 4: Create custom layer
print("\nExample 4: Create custom layer")
LAYER_CUSTOM = my_trig.Layer("custom layer", "blue")
circle2 = my_trig.Circle(my_trig.Point(5, 5), 3, layer=LAYER_CUSTOM)
print(f"  Circle layer: {circle2.layer}")
print(f"  Circle display color: {circle2.get_display_color()}")

# Example 5: Change default layer for all new elements
print("\nExample 5: Change default layer")
my_trig.GeometricElement.default_layer = my_trig.LAYER_TOOLPATH
circle3 = my_trig.Circle(my_trig.Point(10, 10), 2)
print(f"  Circle layer: {circle3.layer}")
print(f"  Circle display color: {circle3.get_display_color()}")

# Reset to original default
my_trig.GeometricElement.default_layer = my_trig.LAYER_CONSTRUCTION

print("\n✓ All layer tests completed successfully!")
