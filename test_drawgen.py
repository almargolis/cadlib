import math

import drawgen


def test_angle_from_center():
    # circe at origin
    c = drawgen.Point(0, 0)
    a = drawgen.angle_from_center(drawgen.Point(5, 5), c)
    assert a == 45
    a = drawgen.angle_from_center(drawgen.Point(-5, 5), c)
    assert a == 135


def fclose(r1, r2):
    if abs(r1 - r2) < 0.00001:
        return True
    else:
        return False


def test_distance_between_points():
    d = drawgen.distance_between_points(drawgen.Point(0, 0), drawgen.Point(0, 1))
    assert d == 1
    d = drawgen.distance_between_points(drawgen.Point(0, 0), drawgen.Point(2, 2))
    assert fclose(d, 2.82842712475)


def test_angle_from_center():
    # this tests for a specific problem with sprocket
    c = drawgen.Point(0.0000, 1.1958)
    p = drawgen.Point(-0.0531, 1.1558)
    result_a = drawgen.angle_from_center(p, c)
    assert result_a == 0


def test_angle_from_vertices():
    # 45-45-90
    p1 = drawgen.Point(5, 0)
    p2 = drawgen.Point(0, 5)
    result_a = drawgen.angle_from_vertices(p1, p2)
    assert result_a == 45


def test_find_third_vertex():
    p1 = drawgen.Point(0, 0)
    p2 = drawgen.Point(4, 0)

    # Triangle with sides: 3 (opposite p1), 5 (opposite p2), 4 (from p1 to p2)
    side_a = 3  # from p2 to p3
    side_b = 5  # from p1 to p3
    side_c = 4  # from p1 to p2

    result = drawgen.find_third_vertex(p1, p2, side_a, side_b, side_c)
    assert result is not None
    v1, v2 = result
    print(f"Possible vertex 1: {v1}")
    print(f"Possible vertex 2: {v2}")

    # Verify solution 1
    print("\nVerification for vertex 1:")
    dist_p1_v1 = math.sqrt((v1.x - p1.x) ** 2 + (v1.y - p1.y) ** 2)
    dist_p2_v1 = math.sqrt((v1.x - p2.x) ** 2 + (v1.y - p2.y) ** 2)
    print(f"Distance p1 to v1: {dist_p1_v1:.4f} (should be {side_b})")
    print(f"Distance p2 to v1: {dist_p2_v1:.4f} (should be {side_a})")
    assert fclose(v1.x, 4)
    assert fclose(v1.y, 3)


def test_center_from_points():
    c = drawgen.Point(0.0, 0.0)
    r = 2.0
    a1 = 20
    p1 = drawgen.Point(r * math.cos(math.radians(a1)), r * math.sin(math.radians(a1)))
    q = 1
    a2 = 40
    p2 = drawgen.Point(r * math.cos(math.radians(a2)), r * math.sin(math.radians(a2)))
    result_c = drawgen.center_from_points(p1, p2, r, q, debug=1)
    assert fclose(result_c.x, c.x)
    assert fclose(result_c.y, c.y)


def test_arc_from_points_and_radius():
    # center on origin, radius is
    #
    c = drawgen.Point(0.0, 0.0)
    r = 2.0
    a1 = 20
    q = 1
    p1 = drawgen.Point(r * math.sin(math.radians(a1)), r * math.cos(math.radians(a1)))
    a2 = 40
    p2 = drawgen.Point(r * math.sin(math.radians(a2)), r * math.cos(math.radians(a2)))
    arc = drawgen.arc_from_points_and_radius(p1, p2, r, q)
    assert fclose(arc.c.x, c.x)
    assert fclose(arc.c.y, c.y)
    assert fclose(arc.r, r)
    assert fclose(arc.a1, a1)
    assert fclose(arc.a2, a2)


def test_point_at_line_intersection():
    hub_locator = drawgen.Circle(drawgen.Point(0, 0), 0.1875)
    left_key = drawgen.Line(
        drawgen.Point(-0.0625, 0.0000), drawgen.Point(-0.0625, 0.7500)
    )
    corners = hub_locator.point_at_line_intersection(left_key)
    print(corners[0], corners[1])
    assert corners[0].x == left_key.p1.x
    assert fclose(corners[0].y, 0.17677)
    corner = hub_locator.point_at_line_intersection(left_key, 2)
    angle = drawgen.angle_from_center(corner, hub_locator.c)
    print(corner, angle)
    assert fclose(angle, 109.471220)


def test_all_points_of_line_intersection():
    test_c = drawgen.Circle(drawgen.Point(5, 5), 5)
    test_l = drawgen.Line(drawgen.Point(0, 0), drawgen.Point(10, 10))
    result = test_c.all_points_of_line_intersection(test_l)
    print([p.__str__() for p in result])
    test_c = drawgen.Circle(drawgen.Point(5, 5), 5)
    test_l = drawgen.Line(drawgen.Point(0, 0), drawgen.Point(0, 10))
    result = test_c.all_points_of_line_intersection(test_l)
    print([p.__str__() for p in result])
    test_c = drawgen.Circle(drawgen.Point(6, 5), 5)
    test_l = drawgen.Line(drawgen.Point(0, 0), drawgen.Point(0, 10))
    result = test_c.all_points_of_line_intersection(test_l)
    print([p.__str__() for p in result])
    assert False
