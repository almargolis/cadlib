# Transformation Methods for Sprocket Tooth Creation

## Overview

The `my_trig` library now includes transformation methods for creating complex geometric patterns like sprocket teeth through mirroring and rotation.

## Available Transformations

### Point Transformations

```python
# Mirror across vertical line
new_point = point.mirror_x(x_axis)

# Mirror across horizontal line
new_point = point.mirror_y(y_axis)

# Mirror across a point (180° rotation)
new_point = point.mirror_point(center)

# Rotate around a point
new_point = point.rotate(center, angle_degrees)
```

### Arc, Circle, and Line Transformations

All geometric elements (Arc, Circle, Line) support:

```python
# Mirror across vertical line at x=x_axis
new_element = element.mirror_x(x_axis)

# Mirror across horizontal line at y=y_axis
new_element = element.mirror_y(y_axis)

# Rotate around center by angle (degrees, counterclockwise)
new_element = element.rotate(center, angle_degrees)
```

**Important:** All transformations preserve `layer` and `color` attributes.

## Typical Workflow for Sprocket Teeth

### Step 1: Design One Side of a Tooth

Create the geometric elements (arcs, lines) that define one half of a tooth:

```python
import my_trig

center = my_trig.Point(0, 0)

# Define arcs for one side of tooth
arc1 = my_trig.Arc(center, 10, 85, 90, layer=my_trig.LAYER_TOOLPATH)
arc2 = my_trig.Arc(center, 10, 70, 85, layer=my_trig.LAYER_TOOLPATH)
```

### Step 2: Mirror to Create Full Tooth

Mirror the elements to create the other side:

```python
# Mirror across vertical axis (x=0) to create symmetric tooth
arc1_mirrored = arc1.mirror_x(0)
arc2_mirrored = arc2.mirror_x(0)

# Now you have a complete tooth
one_tooth = [arc1, arc2, arc1_mirrored, arc2_mirrored]
```

### Step 3: Rotate Around Circumference

Repeat the tooth pattern around the sprocket:

```python
num_teeth = 8
tooth_angle = 360 / num_teeth

all_elements = one_tooth.copy()

for tooth_num in range(1, num_teeth):
    rotation = tooth_num * tooth_angle

    # Rotate all elements that make up one tooth
    for element in one_tooth:
        rotated = element.rotate(center, rotation)
        all_elements.append(rotated)
```

### Step 4: Visualize or Export

```python
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection

fig, ax = plt.subplots(figsize=(8, 8))
patches = [elem.draw_patch() for elem in all_elements]
pc = PatchCollection(patches, match_original=True)
ax.add_collection(pc)
ax.set_aspect("equal")
plt.show()
```

## Advanced: Mirror Across Arbitrary Line

For mirroring across a line that isn't horizontal or vertical, you can:

1. Rotate to make it vertical/horizontal
2. Mirror
3. Rotate back

Or implement a general line mirror function:

```python
def mirror_across_line(point, line):
    # Calculate perpendicular distance and reflection
    # (Implementation would go here)
    pass
```

## Tips

- **Layer Management:** Use `LAYER_CONSTRUCTION` for construction guides and `LAYER_TOOLPATH` for actual cutting paths
- **Color Override:** You can override individual element colors while keeping them on the same layer
- **Angle Normalization:** All angles are automatically normalized to 0-360° range
- **Precision:** Transformations use floating-point arithmetic; small rounding errors may accumulate with many operations

## Example: Complete Sprocket

See `test_transformations.py` for a complete working example that creates an 8-tooth sprocket using these transformation methods.
