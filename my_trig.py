import math
import matplotlib.patches as matplot_patch


#
# Layer system for organizing geometric elements
#


class Layer:
    """Represents a drawing layer with a name and color."""

    __slots__ = ("name", "color")

    def __init__(self, name, color):
        self.name = name
        self.color = color

    def __str__(self):
        return f"{self.name}({self.color})"


# Create default layers
LAYER_CONSTRUCTION = Layer("construction guides", "gray")
LAYER_TOOLPATH = Layer("tool paths", "red")


class Drawing:
    """Collection of information about a drawing.

    Most of the time there will only be one instance but this gives the
    opportunity to produce multiple drawings simultaneously.
    """

    __slots__ = (
        "coordinate_int",
        "coordinate_invert_y",
        "coordinate_new_max_y",
        "coordinate_shift_x",
        "coordinate_shift_y",
        "coordinate_scale",
        "default_color",
        "default_layer",
        "drawing_elements",
        "element_names",
        "ext_min_x",
        "ext_max_x",
        "ext_min_y",
        "ext_max_y",
        "layers_used",
    )

    def __init__(self, default_layer=None, default_color=None):
        self.coordinate_int = None
        self.coordinate_invert_y = None
        self.coordinate_new_max_y = None
        self.coordinate_shift_x = None
        self.coordinate_shift_y = None
        self.coordinate_scale = None
        self.default_layer = (
            default_layer if default_layer is not None else LAYER_CONSTRUCTION
        )
        self.default_color = (
            default_color if default_color is not None else self.default_layer.color
        )
        self.drawing_elements = []
        self.element_names = {}
        self.layers_used = {}
        self.ext_min_x = 0
        self.ext_max_x = 0
        self.ext_min_y = 0
        self.ext_max_y = 0

    def append_element(self, element):
        if element.name is not None:
            if element.name in self.element_names:
                raise ValueError(f"Duplicate element name '{element.name}'")
            self.element_names[element.name] = element
        self.drawing_elements.append(element)
        self.layers_used[element.layer.name] = element.layer

    def check_extent(self, p, r=0):
        x_low = p.x - r
        x_high = p.x + r
        y_low = p.y - r
        y_high = p.y + r
        if x_low < self.ext_min_x:
            self.ext_min_x = x_low
        elif x_high > self.ext_max_x:
            self.ext_max_x = x_high
        if y_low < self.ext_min_y:
            self.ext_min_y = y_low
        elif y_high > self.ext_max_y:
            self.ext_max_x = y_high

    def set_coordinate_adjustments(self, x, y, return_int=True, invert_y=True):
        # Margin should maybe be user specified in case
        # no margin is wanted or a specific post-scaling
        # margin is desired.
        # Margin is both to be visually satisfying and to
        # allow space in casse extent calculation is wrong.
        # It should maybe be reviewed after scaling is
        # calculated for the first time. Potentially
        # the margin gets scaled down to invisibility.
        # if the margin gets refined, the scaling would
        # have to be adjusted.
        self.coordinate_invert_y = invert_y
        self.coordinate_int = return_int
        self.coordinate_new_max_y = y
        extent_width = abs(self.ext_max_x - self.ext_min_x)
        extent_height = abs(self.ext_max_y - self.ext_min_y)
        margin_x = extent_width * 0.05
        margin_y = extent_height * 0.05
        self.coordinate_shift_x = margin_x - self.ext_min_x
        self.coordinate_shift_y = margin_y - self.ext_min_y
        scale_x = x / (extent_width + (margin_x * 2))
        scale_y = y / (extent_height + (margin_y * 2))
        self.coordinate_scale = min(scale_x, scale_y)

    def scale_x(self, x):
        new_x = (x + self.coordinate_shift_x) * self.coordinate_scale
        if self.coordinate_int:
            return int(round(new_x))
        else:
            return new_x

    def scale_y(self, y):
        new_y = (y + self.coordinate_shift_y) * self.coordinate_scale
        if self.coordinate_int:
            new_y = int(round(new_y))
        if self.coordinate_invert_y:
            new_y = abs(new_y - self.coordinate_new_max_y)
        return new_y

    def scale_r(self, r):
        # scales any dimension
        new_r = r * self.coordinate_scale
        if self.coordinate_int:
            return int(round(new_r))
        else:
            return new_r

    def set_default_layer(self, layer, color=None):
        self.default_layer = layer
        self.default_color = color if color is not None else layer.color

    def get_all_patches(self, draw_layers=None):
        if isinstance(draw_layers, Layer):
            draw_layers = [
                draw_layers,
            ]
        patches = []
        for this_element in self.drawing_elements:
            if draw_layers is not None:
                if this_element.layer not in draw_layers:
                    continue
            patches.append(this_element.draw_patch())
        return patches

    def print_elements(self, named_only=True):
        for this_layer in self.layers_used.values():
            print("")
            print(f"Layer {this_layer.name}")
            for this_element in self.drawing_elements:
                if named_only and (this_element.name is None):
                    continue
                if this_element.layer is not this_layer:
                    continue
                desc = [this_element.__class__.__name__]
                desc.append(
                    this_element.name if this_element.name is not None else "---"
                )
                desc.append(str(this_element))
                print(" ".join(desc))


class GeometricElement:
    """Base class for drawable geometric elements (Arc, Circle, Line).

    Provides layer and color management with class-level defaults.
    """

    __slots__ = ("color", "drawing", "layer", "name")

    # Class attributes for defaults
    default_drawing = Drawing()

    def __init__(self, layer=None, color=None, name=None, drawing=None):
        """Initialize with optional layer and color.

        Args:
            layer: Layer object, or None to use default_layer
            color: Color string, or None to use default_color
        """
        this_drawing = (
            drawing if drawing is not None else self.__class__.default_drawing
        )
        self.drawing = this_drawing
        self.layer = layer if layer is not None else this_drawing.default_layer
        self.color = color if color is not None else this_drawing.default_color
        self.name = name
        this_drawing.append_element(self)

    @classmethod
    def get_all_patches(cls, draw_layers=None):
        return cls.default_drawing.get_all_patches(draw_layers=draw_layers)

    @classmethod
    def print_elements(cls):
        return cls.default_drawing.print_elements()

    @classmethod
    def set_default_layer(cls, layer, color=None):
        return cls.default_drawing.set_default_layer(layer, color=color)

    def named_arguments(self, specified_args=None):
        argv = {}
        for this_arg in GeometricElement.__slots__:
            if this_arg == "name":
                # don't duplicate the name
                continue
            argv[this_arg] = getattr(self, this_arg)
        if specified_args is not None:
            argv.update(specified_args)
        return argv


#
# Point Functions and class
#


def distance_between_points(p1, p2):
    return math.sqrt((p2.x - p1.x) ** 2 + (p2.y - p1.y) ** 2)


class Point:
    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)

    def __str__(self):
        return f"({self.x:.4f},{self.y:.4f})"

    def as_tuple(self):
        return (self.x, self.y)

    def mirror_x(self, x_axis):
        """Mirror point across vertical line at x=x_axis."""
        return Point(2 * x_axis - self.x, self.y)

    def mirror_y(self, y_axis):
        """Mirror point across horizontal line at y=y_axis."""
        return Point(self.x, 2 * y_axis - self.y)

    def mirror_point(self, center):
        """Mirror point across another point (180° rotation)."""
        return Point(2 * center.x - self.x, 2 * center.y - self.y)

    def mirror_line(self, axis_line):
        """Mirror point across an arbitrary line.

        Args:
            axis_line: Line object to use as mirror axis

        Returns:
            Point mirrored across the axis line
        """
        # Vector along the line
        dx = axis_line.p2.x - axis_line.p1.x
        dy = axis_line.p2.y - axis_line.p1.y

        # Line length squared
        line_length_sq = dx * dx + dy * dy

        if line_length_sq < 1e-20:
            # Degenerate line, just return the point
            return Point(self.x, self.y)

        # Vector from line start to point
        vx = self.x - axis_line.p1.x
        vy = self.y - axis_line.p1.y

        # Project point onto line to find foot of perpendicular
        # t = (v · d) / (d · d)
        t = (vx * dx + vy * dy) / line_length_sq

        # Foot of perpendicular
        foot_x = axis_line.p1.x + t * dx
        foot_y = axis_line.p1.y + t * dy

        # Mirror point is twice the foot minus the original point
        mirror_x = 2 * foot_x - self.x
        mirror_y = 2 * foot_y - self.y

        return Point(mirror_x, mirror_y)

    def rotate(self, center, angle_degrees):
        """Rotate point around center by angle (in degrees, counterclockwise)."""
        angle_rad = math.radians(angle_degrees)
        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)

        # Translate to origin
        dx = self.x - center.x
        dy = self.y - center.y

        # Rotate
        new_x = dx * cos_a - dy * sin_a
        new_y = dx * sin_a + dy * cos_a

        # Translate back
        return Point(center.x + new_x, center.y + new_y)


#
# Arc functions and class
#


def arc_from_points_and_radius(p1, p2, r, q, **argv):
    c = center_from_points(p1, p2, r, q)
    a1 = angle_from_center(p1, c)
    a2 = angle_from_center(p2, c)
    return Arc(c, r, a1, a2, **argv)


def arc_from_points_and_center(p1, p2, c, **argv):
    print(f"arc_from_points_and_center({p1}, {p2}, {c}, {argv})")
    # maybe should check that p2->c also equals r
    r = distance_between_points(p1, c)
    a1 = angle_from_center(p1, c)
    a2 = angle_from_center(p2, c)
    return Arc(c, r, a1, a2, **argv)


def arc_from_circle_and_points(c, p1, p2, **argv):
    a1 = angle_from_center(p1, c.c)
    a2 = angle_from_center(p2, c.c)
    return Arc(c.c, c.r, a1, a2, **argv)


def arc_from_points_and_radius_and_height(p1, p2, arc_height, **argv):
    """Create an Arc or Line from two points and arc height.

    Arc height is the perpendicular distance from the chord midpoint to the arc.
    Positive arc_height creates an arc that bulges "left" as you travel from p1 to p2.
    Negative arc_height creates an arc that bulges "right".

    Args:
        p1: First point on the arc
        p2: Second point on the arc
        arc_height: Perpendicular distance from chord midpoint to arc
                   (positive = left bulge, negative = right bulge)
        layer: Optional layer for the resulting element
        color: Optional color for the resulting element

    Returns:
        Arc object if arc_height is significant, otherwise Line object
    """
    # Check if arc height is negligible - return a line
    if abs(arc_height) < 1e-10:
        return Line(p1, p2, layer, color)

    # Calculate chord length and midpoint
    chord_length = distance_between_points(p1, p2)

    # Check for degenerate case
    if chord_length < 1e-10:
        return Line(p1, p2, layer, color)

    midpoint = Point((p1.x + p2.x) / 2, (p1.y + p2.y) / 2)

    # Calculate radius from arc height and chord length
    # Formula: r = (chord_length² / (8 * arc_height)) + (arc_height / 2)
    h = abs(arc_height)
    d = chord_length
    radius = (d * d) / (8 * h) + h / 2

    # Calculate perpendicular direction to chord
    # Direction from p1 to p2
    dx = p2.x - p1.x
    dy = p2.y - p1.y

    # Perpendicular direction (rotate 90° counterclockwise)
    perp_dx = -dy / chord_length
    perp_dy = dx / chord_length

    # Distance from midpoint to center
    chord_distance = radius - h

    # Determine direction based on sign of arc_height
    # Positive arc_height: arc bulges to the left (perpendicular direction)
    # Negative arc_height: arc bulges to the right (opposite perpendicular)
    if arc_height > 0:
        center = Point(
            midpoint.x + perp_dx * chord_distance,
            midpoint.y + perp_dy * chord_distance,
        )
    else:
        center = Point(
            midpoint.x - perp_dx * chord_distance,
            midpoint.y - perp_dy * chord_distance,
        )

    # Calculate angles
    a1 = angle_from_center(p1, center)
    a2 = angle_from_center(p2, center)

    return Arc(center, radius, a1, a2, **argv)


class Arc(GeometricElement):
    __slots__ = ("c", "r", "a1", "a2")

    def __init__(self, c, r, a1, a2, **argv):
        # angles are in degrees
        super().__init__(**argv)
        self.c = c
        self.r = r
        self.a1 = a1
        self.a2 = a2
        self.drawing.check_extent(c, r)

    def __str__(self):
        return f"[{self.c} r={self.r} {self.a1}->{self.a2} {self.p1}->{self.p2}]"

    @property
    def p1(self):
        """Return the Point at the start of the arc (angle a1)."""
        angle_rad = math.radians(self.a1)
        x = self.c.x + self.r * math.cos(angle_rad)
        y = self.c.y + self.r * math.sin(angle_rad)
        return Point(x, y)

    @property
    def p2(self):
        """Return the Point at the end of the arc (angle a2)."""
        angle_rad = math.radians(self.a2)
        x = self.c.x + self.r * math.cos(angle_rad)
        y = self.c.y + self.r * math.sin(angle_rad)
        return Point(x, y)

    def draw_patch(self):
        try:
            return matplot_patch.Arc(
                self.c.as_tuple(),
                2 * self.r,
                2 * self.r,
                theta1=self.a1,
                theta2=self.a2,
                linewidth=2,
                color=self.color,
                linestyle="-",
            )
        except:
            print(self.__str__())

    def draw_svg_path(self):
        """
        Convert arc definition to SVG path commands.

        Returns:
            String with SVG path commands
        """
        # Convert angles to radians
        # SVG draws in oposite direction
        start_rad = math.radians(self.a2)
        end_rad = math.radians(self.a1)

        # Calculate start and end points
        start_x = self.c.x + self.r * math.cos(start_rad)
        start_y = self.c.y + self.r * math.sin(start_rad)
        end_x = self.c.x + self.r * math.cos(end_rad)
        end_y = self.c.y + self.r * math.sin(end_rad)

        # Convert to SVG coordinates
        start_x = self.drawing.scale_x(start_x)
        start_y = self.drawing.scale_x(start_y)
        end_x = self.drawing.scale_x(end_x)
        end_y = self.drawing.scale_x(end_y)
        svg_r = self.drawing.scale_r(self.r)

        # Determine if we need the large arc flag
        angle_diff = (self.a2 - self.a1) % 360
        large_arc = 1 if angle_diff > 180 else 0

        # SVG seems to always draw clockwise. The definition
        # of sweep seems to imply a change in that but
        # it seems like it is just a hint to locate the center.
        sweep = 0

        # Build the path: Move to start, then Arc to end
        # capital A means absolute coordinates
        # start point is "current location", requiring M
        # A rx ry x-axis-rotation large-arc-flag sweep-flag x y)+
        path_data = f"M {start_x},{start_y} A {svg_r},{svg_r} 0 {large_arc} {sweep} {end_x},{end_y}"

        return path_data

    def mirror_x(self, x_axis):
        """Mirror arc across vertical line at x=x_axis."""
        new_center = self.c.mirror_x(x_axis)
        # When mirroring across vertical, angle θ -> 180° - θ
        # Swap a1 and a2 to preserve arc direction
        new_a1 = 180 - self.a2  # Note: using a2 for new a1
        new_a2 = 180 - self.a1  # Note: using a1 for new a2
        # Normalize to 0-360
        if new_a1 < 0:
            new_a1 += 360
        if new_a2 < 0:
            new_a2 += 360
        return Arc(new_center, self.r, new_a1, new_a2, self.layer, self.color)

    def mirror_y(self, y_axis):
        """Mirror arc across horizontal line at y=y_axis."""
        new_center = self.c.mirror_y(y_axis)
        # When mirroring across horizontal, angle θ -> -θ
        # Swap a1 and a2 to preserve arc direction
        new_a1 = -self.a2  # Note: using a2 for new a1
        new_a2 = -self.a1  # Note: using a1 for new a2
        # Normalize to 0-360
        if new_a1 < 0:
            new_a1 += 360
        if new_a2 < 0:
            new_a2 += 360
        return Arc(new_center, self.r, new_a1, new_a2, self.layer, self.color)

    def mirror_line(self, axis_line, **argv):
        """Mirror arc across an arbitrary line.

        Args:
            axis_line: Line object to use as mirror axis

        Returns:
            Arc mirrored across the axis line
        """
        # Mirror the center
        new_center = self.c.mirror_line(axis_line)

        # Mirror the start and end points
        mirrored_p1 = self.p1.mirror_line(axis_line)
        mirrored_p2 = self.p2.mirror_line(axis_line)

        # IMPORTANT: Swap endpoints to preserve arc direction
        # When mirroring, the traversal direction around the arc reverses
        # So we need to swap p1 and p2 to maintain consistent direction
        new_a1 = angle_from_center(mirrored_p2, new_center)  # Note: p2 becomes new p1
        new_a2 = angle_from_center(mirrored_p1, new_center)  # Note: p1 becomes new p2

        return Arc(new_center, self.r, new_a1, new_a2, **self.named_arguments(argv))

    def rotate(self, center, angle_degrees, **argv):
        """Rotate arc around center by angle (in degrees, counterclockwise)."""
        new_center = self.c.rotate(center, angle_degrees)
        # Rotate the arc's angles
        new_a1 = self.a1 + angle_degrees
        new_a2 = self.a2 + angle_degrees
        # Normalize to 0-360
        while new_a1 >= 360:
            new_a1 -= 360
        while new_a2 >= 360:
            new_a2 -= 360
        while new_a1 < 0:
            new_a1 += 360
        while new_a2 < 0:
            new_a2 += 360
        return Arc(new_center, self.r, new_a1, new_a2, **self.named_arguments(argv))


#
# Circle functions and class
#


def angle_from_center(p, c):
    dx = p.x - c.x
    dy = p.y - c.y
    # Use atan2 which handles all quadrants correctly
    angle_rad = math.atan2(dy, dx)
    angle_deg = math.degrees(angle_rad)
    # atan2 returns -180 to 180, convert to 0-360
    if angle_deg < 0:
        angle_deg += 360
    print(f"angle_from_center({p}, {c}) -> {angle_deg}")
    return angle_deg


def center_from_points(p1, p2, r, q, debug=0):
    # find center of circle from two points on circumference and radius
    if debug > 0:
        print("center_from_points()")
        print(p1, p2, r, q)
    midpoint = Point((p1.x + p2.x) / 2, (p1.y + p2.y) / 2)
    d = distance_between_points(p1, p2)
    # chord_distance is from center to midpoint of chord
    chord_distance = math.sqrt(r**2 - (d / 2) ** 2)
    # arc_height is distance from midpoint of chord to midpoint of arc
    arc_height = r - chord_distance
    c_a, c_b = find_third_vertex(p1, midpoint, chord_distance, r, d / 2)
    if debug > 0:
        print(midpoint, chord_distance, arc_height, d / 2)
        print(c_a, c_b)
    # q is quadrant of p1 relative to  center as origin
    # without this hint, center is ambiguous
    if relative_quadrant(c_a, p1) == q:
        return c_a
    if relative_quadrant(c_b, p1) == q:
        return c_b
    raise ValueError(f"Center not found")


def relative_quadrant(c, p):
    dx = p.x - c.x
    dy = p.y - c.y
    if dx >= 0.0:
        if dy >= 0.0:
            return 1
        else:
            return 4
    elif dy >= 0.0:
        return 2
    else:
        return 3


class Circle(GeometricElement):
    __slots__ = ("c", "r")

    def __init__(self, c, r, **argv):
        super().__init__(**argv)
        self.c = c
        self.r = r
        self.drawing.check_extent(c, r)

    def __str__(self):
        return f"[{self.c} r={self.r}]"

    def point_at_angle(self, angle_degrees):
        """Return the Point on the circumference at the given angle.

        Args:
            angle_degrees: Angle in degrees (0° = right, counterclockwise)

        Returns:
            Point on the circle's circumference
        """
        angle_rad = math.radians(angle_degrees)
        x = self.c.x + self.r * math.cos(angle_rad)
        y = self.c.y + self.r * math.sin(angle_rad)
        return Point(x, y)

    def point_at_line_intersection(self, line, q):
        result = self.all_points_of_line_intersection(line)
        if len(result) == 0:
            return None
        if len(result) == 1:
            # if only one intersection, ignore q
            return result[0]
        if relative_quadrant(self.c, result[0]) == q:
            return result[0]
        if relative_quadrant(self.c, result[1]) == q:
            return result[1]
        return None

    def all_points_of_line_intersection(self, line, tol=1e-12):
        """
        Find intersection point(s) of circle with a line.
        This method by claude code.

        Args:
            line: Line object to intersect with
            q: Optional quadrant (1-4) to disambiguate when there are two intersections.
               Quadrant is relative to circle center.

        Returns:
            Point if q is specified, otherwise tuple of (Point, Point) or None if no intersection
        """
        print(f"Circle.point_at_line_intersection({line}) {self.__str__()}")
        # https://mathworld.wolfram.com/Circle-LineIntersection.html
        # with help from ChatGPT

        # Translate coordinates so circle center is at the origin
        x1, y1 = line.p1.x - self.c.x, line.p1.y - self.c.y
        x2, y2 = line.p2.x - self.c.x, line.p2.y - self.c.y

        dx = x2 - x1
        dy = y2 - y1
        dr2 = dx * dx + dy * dy
        dr = math.sqrt(dr2)
        D = x1 * y2 - x2 * y1

        # Discriminant
        delta = self.r * self.r * dr2 - D * D
        print("discriminant", delta)
        if delta < -tol:
            # No intersection
            return []

        # Clamp small negative values to zero (due to rounding)
        if abs(delta) < tol:
            delta = 0.0

        sqrt_delta = math.sqrt(delta)
        sgn_dy = 1 if dy >= 0 else -1

        # Intersection formulas from MathWorld
        xs1 = (D * dy + sgn_dy * dx * sqrt_delta) / dr2
        ys1 = (-D * dx + abs(dy) * sqrt_delta) / dr2
        p1 = Point(xs1 + self.c.x, ys1 + self.c.y)

        if delta == 0:
            # Tangent — one intersection
            return [p1]

        xs2 = (D * dy - sgn_dy * dx * sqrt_delta) / dr2
        ys2 = (-D * dx - abs(dy) * sqrt_delta) / dr2
        p2 = Point(xs2 + self.c.x, ys2 + self.c.y)

        return [p1, p2]

        """
        The claude code seems confused as is failing sometimes
        # Handle vertical line (undefined slope)
        if line.p1.x == line.p2.x:
            dx = line.p1.x - self.c.x
            if abs(dx) > self.r:
                return None

            # Check for tangency
            y_offset_squared = self.r**2 - dx**2
            if abs(y_offset_squared) < 1e-10:
                # Tangent case
                p = Point(x, self.c.y)
                if q is not None:
                    if relative_quadrant(self.c, p) == q:
                        return p
                    return None
                print(f"Circle.point_at_line_intersection() tangent {p}")
                return p

            y_offset = math.sqrt(y_offset_squared)
            p1 = Point(x, self.c.y + y_offset)
            p2 = Point(x, self.c.y - y_offset)
            if q is not None:
                if relative_quadrant(self.c, p1) == q:
                    return p1
                if relative_quadrant(self.c, p2) == q:
                    return p2
                return None
            return (p1, p2)

        # Line equation: y = m*x + b, where b = y1 - m*x1
        m = line.m
        b = line.p1.y - m * line.p1.x

        # Substitute into circle equation: (x - cx)^2 + (y - cy)^2 = r^2
        # (x - cx)^2 + (m*x + b - cy)^2 = r^2
        # Expand to: A*x^2 + B*x + C = 0
        cx = self.c.x
        cy = self.c.y

        A = 1 + m**2
        B = 2 * (m * (b - cy) - cx)
        C = cx**2 + (b - cy) ** 2 - self.r**2

        discriminant = B**2 - 4 * A * C

        if discriminant < -1e-10:  # Use epsilon for floating point comparison
            return None

        print(f"Circle.point_at_line_intersection() TANGENT {A} {B} {C} {discriminant}")
        # Handle tangent case (discriminant ≈ 0)
        if abs(discriminant) < 1e-10:
            # Tangent: exactly one intersection point
            x = -B / (2 * A)
            y = m * x + b
            p = Point(x, y)

            if q is not None:
                # For tangent case, return the point if it matches quadrant, else None
                if relative_quadrant(self.c, p) == q:
                    return p
                return None

            # When q is None, return single point (not tuple)
            return p

        # Normal case: two intersection points
        sqrt_discriminant = math.sqrt(discriminant)
        x1 = (-B + sqrt_discriminant) / (2 * A)
        x2 = (-B - sqrt_discriminant) / (2 * A)

        y1 = m * x1 + b
        y2 = m * x2 + b

        p1 = Point(x1, y1)
        p2 = Point(x2, y2)
        print(f"Circle.point_at_line_intersection() NORMAL {p1} {p2}")

        if q is not None:
            if relative_quadrant(self.c, p1) == q:
                return p1
            if relative_quadrant(self.c, p2) == q:
                return p2
            return None

        return (p1, p2)
        """

    def create_tangent_circle_from_center(self, center_pt, tangency="external"):
        """
        Create a new circle centered at a given point, tangent to this circle.
        This method by claude code.

        Args:
            center_pt: Point to be the center of the new circle
            tangency: Type of tangency - "external" (default), "internal_larger", or "internal_smaller"
                     - "external": New circle touches outside of self
                     - "internal_larger": New circle contains self
                     - "internal_smaller": New circle is contained by self

        Returns:
            Circle object tangent to self, centered at center_pt
            Returns None if tangency is impossible (e.g., point is inside self for external tangency)
        """
        # Calculate distance between centers
        d = distance_between_points(self.c, center_pt)

        if tangency == "external":
            # External tangency: d = self.r + new_r
            # So new_r = d - self.r
            new_r = d - self.r
            if new_r < 0:
                return None  # Point is inside self, external tangency impossible
        elif tangency == "internal_larger":
            # New circle contains self: new_r - self.r = d
            # So new_r = d + self.r
            new_r = d + self.r
        elif tangency == "internal_smaller":
            # Self contains new circle: self.r - new_r = d
            # So new_r = self.r - d
            new_r = self.r - d
            if new_r < 0:
                return (
                    None  # Point is too far from center, internal tangency impossible
                )
        else:
            raise ValueError(
                f"Invalid tangency type: {tangency}. "
                "Use 'external', 'internal_larger', or 'internal_smaller'"
            )

        return Circle(center_pt, new_r)

    def draw_patch(self):
        return matplot_patch.Circle(
            self.c.as_tuple(),
            self.r,
            fill=False,
            color=self.color,
            linewidth=0.7,
            linestyle="--",
        )

    def mirror_x(self, x_axis):
        """Mirror circle across vertical line at x=x_axis."""
        new_center = self.c.mirror_x(x_axis)
        return Circle(new_center, self.r, self.layer, self.color)

    def mirror_y(self, y_axis):
        """Mirror circle across horizontal line at y=y_axis."""
        new_center = self.c.mirror_y(y_axis)
        return Circle(new_center, self.r, self.layer, self.color)

    def mirror_line(self, axis_line):
        """Mirror circle across an arbitrary line.

        Args:
            axis_line: Line object to use as mirror axis

        Returns:
            Circle mirrored across the axis line
        """
        new_center = self.c.mirror_line(axis_line)
        return Circle(new_center, self.r, self.layer, self.color)

    def rotate(self, center, angle_degrees):
        """Rotate circle around center by angle (in degrees, counterclockwise)."""
        new_center = self.c.rotate(center, angle_degrees)
        return Circle(new_center, self.r, self.layer, self.color)


#
# Line functions and class
#


def line_from_pt_line_angle(p1, line, angle, line_len, **argv):
    a = line.slope_degrees() + angle
    return line_from_pt_angle_len(p1, a, line_len, **argv)


def line_from_pt_angle_len(p1, a, line_len, **argv):
    p2 = Point(
        p1.x + (math.cos(math.radians(a)) * line_len),
        p1.y + (math.sin(math.radians(a)) * line_len),
    )
    return Line(p1, p2, **argv)


def line_from_pt_offsets_angle_len(p1, offset_x, offset_y, a, line_len, **argv):
    # often used to draw construction lines around cicle center
    p1 = Point(p1.x + offset_x, p1.y + offset_y)
    return line_from_pt_angle_len(p1, a, line_len, **argv)


def slope(p1, p2):
    dx = p2.x - p1.x
    dy = p2.y - p1.y
    if dx == 0:
        # Vertical line: return infinity with appropriate sign
        return float("inf") if dy >= 0 else float("-inf")
    return dy / dx


class Line(GeometricElement):
    __slots__ = ("m", "p1", "p2")

    def __init__(self, p1, p2, **argv):
        super().__init__(**argv)
        self.p1 = p1
        self.p2 = p2
        self.m = slope(p1, p2)
        self.drawing.check_extent(p1)
        self.drawing.check_extent(p2)

    def __str__(self):
        return f"[{self.p1}, {self.p2}, {self.m}]"

    def create_offset_line(self, offset_x, offset_y):
        return Line(
            Point(self.p1.x + offset_x, self.p1.y + offset_y),
            Point(self.p2.x + offset_x, self.p2.y + offset_y),
            **self.named_arguments(),
        )

    def slope_degrees(self):
        return math.degrees(math.atan(self.m))

    def point_at_distance_from_p1(self, distance):
        """Return a Point on the line at specified distance from p1.

        Args:
            distance: Distance from p1 along the line.
                     Positive values go toward p2, negative go away from p2.

        Returns:
            Point on the line at the specified distance from p1.
            Note: Can return points beyond p2 if distance > line length.
        """
        # Calculate line length and direction
        line_length = distance_between_points(self.p1, self.p2)

        if line_length == 0:
            # Degenerate line (p1 == p2), just return p1
            return Point(self.p1.x, self.p1.y)

        # Calculate unit direction vector
        dx = (self.p2.x - self.p1.x) / line_length
        dy = (self.p2.y - self.p1.y) / line_length

        # Calculate point at distance
        x = self.p1.x + dx * distance
        y = self.p1.y + dy * distance

        return Point(x, y)

    def point_at_line_intersection(self, other_line, segment_only=True):
        """
        Find intersection point of two lines.
        This method by claude code.

        Args:
            other_line: Line object to intersect with
            segment_only: If True (default), only return intersection if it falls
                         within the p1-p2 bounds of both line segments.
                         If False, treat lines as infinite.

        Returns:
            Point of intersection, or None if lines don't intersect
            (parallel or no intersection within segment bounds)
        """
        # Get coordinates for clarity
        x1, y1 = self.p1.x, self.p1.y
        x2, y2 = self.p2.x, self.p2.y
        x3, y3 = other_line.p1.x, other_line.p1.y
        x4, y4 = other_line.p2.x, other_line.p2.y

        # Calculate denominator (determinant)
        # If zero, lines are parallel
        denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)

        if abs(denom) < 1e-10:  # Use small epsilon for floating point comparison
            return None  # Lines are parallel

        # Calculate parameters t and u
        # t is parameter along self (0 to 1 is within segment)
        # u is parameter along other_line (0 to 1 is within segment)
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
        u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / denom

        if segment_only:
            # Check if intersection is within both segments
            if not (0 <= t <= 1 and 0 <= u <= 1):
                return None

        # Calculate intersection point using parameter t on self
        x = x1 + t * (x2 - x1)
        y = y1 + t * (y2 - y1)

        return Point(x, y)

    def create_tangent_circle_from_center(self, center_pt):
        """
        Create a circle centered at a given point, tangent to this line.
        This method by claude code.

        Args:
            center_pt: Point to be the center of the circle

        Returns:
            Circle object tangent to this line, centered at center_pt.
            The radius is the perpendicular distance from center_pt to the line.
        """
        # Calculate perpendicular distance from point to line
        # Using the formula: |((y2-y1)*x0 - (x2-x1)*y0 + x2*y1 - y2*x1)| / sqrt((y2-y1)^2 + (x2-x1)^2)
        x1, y1 = self.p1.x, self.p1.y
        x2, y2 = self.p2.x, self.p2.y
        x0, y0 = center_pt.x, center_pt.y

        # Calculate numerator (cross product)
        numerator = abs((y2 - y1) * x0 - (x2 - x1) * y0 + x2 * y1 - y2 * x1)

        # Calculate denominator (length of line segment)
        denominator = math.sqrt((y2 - y1) ** 2 + (x2 - x1) ** 2)

        if denominator == 0:
            # Degenerate line (p1 == p2), distance is just distance to the point
            radius = distance_between_points(center_pt, self.p1)
        else:
            radius = numerator / denominator

        return Circle(center_pt, radius)

    def draw_svg_path(self):
        """
        Convert arc definition to SVG path commands.

        Returns:
            String with SVG path commands
        """

        # Convert to SVG coordinates
        start_x = self.drawing.scale_x(start_x)
        start_y = self.drawing.scale_x(start_y)
        end_x = self.drawing.scale_x(end_x)
        end_y = self.drawing.scale_x(end_y)

        # Build the path: Move to start, then Line to end
        # capital L means absolute coordinates
        # start point is "current location", requiring M
        path_data = f"M {start_x},{start_y} A {end_x},{end_y}"

        return path_data

    def draw_patch(self):
        return matplot_patch.FancyArrowPatch(
            self.p1.as_tuple(),
            self.p2.as_tuple(),
            arrowstyle="-",  # No arrow, just line
            linewidth=2,
            color=self.color,
            linestyle="--",
        )

    def mirror_x(self, x_axis):
        """Mirror line across vertical line at x=x_axis."""
        new_p1 = self.p1.mirror_x(x_axis)
        new_p2 = self.p2.mirror_x(x_axis)
        return Line(new_p1, new_p2, self.layer, self.color)

    def mirror_y(self, y_axis):
        """Mirror line across horizontal line at y=y_axis."""
        new_p1 = self.p1.mirror_y(y_axis)
        new_p2 = self.p2.mirror_y(y_axis)
        return Line(new_p1, new_p2, self.layer, self.color)

    def mirror_line(self, axis_line):
        """Mirror line across an arbitrary line.

        Args:
            axis_line: Line object to use as mirror axis

        Returns:
            Line mirrored across the axis line
        """
        new_p1 = self.p1.mirror_line(axis_line)
        new_p2 = self.p2.mirror_line(axis_line)
        return Line(new_p1, new_p2, self.layer, self.color)

    def rotate(self, center, angle_degrees):
        """Rotate line around center by angle (in degrees, counterclockwise)."""
        new_p1 = self.p1.rotate(center, angle_degrees)
        new_p2 = self.p2.rotate(center, angle_degrees)
        return Line(new_p1, new_p2, self.layer, self.color)


#
# Triangle functions
#


def angle_from_vertices(p1, p2):
    # return angle at p1 for right triangle with hypotenuse p1->p2
    opposite = abs(p1.y - p2.y)
    adjacent = abs(p1.x - p2.x)

    if adjacent == 0:
        # Vertical line
        if opposite == 0:
            # Same point - angle is undefined, return 0
            return 0.0
        return 90.0

    tan = opposite / adjacent
    return math.degrees(math.atan(tan))


def find_third_vertex(p1, p2, side_a, side_b, side_c):
    """
    Find the third vertex of a triangle given two vertices and all side lengths.
    Most of this function code by claude.ai

    Args:
        p1: Point(x, y) - first vertex
        p2: Point(x, y) - second vertex
        side_a: float - length of side opposite to p1 (from p2 to p3)
        side_b: float - length of side opposite to p2 (from p1 to p3)
        side_c: float - length of side from p1 to p2

    Returns:
        tuple: (vertex1, vertex2) - two possible positions for third vertex
               or None if triangle is impossible
    """
    # Verify that distance between p1 and p2 matches side_c
    actual_distance = math.sqrt((p2.x - p1.x) ** 2 + (p2.y - p1.y) ** 2)
    if not math.isclose(actual_distance, side_c, rel_tol=1e-9):
        print(
            f"Warning: Distance between p1 and p2 ({actual_distance:.6f}) doesn't match side_c ({side_c})"
        )

    # Check triangle inequality
    if (
        side_a + side_b <= side_c
        or side_a + side_c <= side_b
        or side_b + side_c <= side_a
    ):
        return None

    # Translate so p1 is at origin
    dx = p2.x - p1.x
    dy = p2.y - p1.y

    # Distance between p1 and p2
    d = math.sqrt(dx**2 + dy**2)

    if d == 0:
        return None

    # Using the formula for circle intersection
    # The third vertex is at distance side_b from p1 and side_a from p2

    # Calculate x-coordinate of third vertex in translated/rotated system
    # where p1 is at origin and p2 is at (d, 0)
    x3_prime = (d**2 + side_b**2 - side_a**2) / (2 * d)

    # Calculate y-coordinate (two possibilities: positive and negative)
    y_squared = side_b**2 - x3_prime**2

    if y_squared < 0:
        return None  # No solution

    y3_prime = math.sqrt(y_squared)

    # Rotation angle
    angle = math.atan2(dy, dx)
    cos_angle = math.cos(angle)
    sin_angle = math.sin(angle)

    # Rotate back and translate back for both solutions
    # Solution 1 (positive y)
    p3_a = Point(
        p1.x + x3_prime * cos_angle - y3_prime * sin_angle,
        p1.y + x3_prime * sin_angle + y3_prime * cos_angle,
    )

    # Solution 2 (negative y)
    p3_b = Point(
        p1.x + x3_prime * cos_angle + y3_prime * sin_angle,
        p1.y + x3_prime * sin_angle - y3_prime * cos_angle,
    )

    return (p3_a, p3_b)
