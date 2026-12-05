"""Headless Link 3 - Link 4 interference study."""

import math
import FreeCAD as App

doc3 = App.openDocument(
    "/work/cad/prototypes/link-3-revised-prototype.FCStd"
)

doc4 = App.openDocument(
    "/work/cad/prototypes/link-4-revised-prototype.FCStd"
)

doc3.recompute()
doc4.recompute()

link3 = doc3.getObject("Body").Shape.copy()
link4 = doc4.getObject("Body").Shape.copy()

assert link3.isValid()
assert link4.isValid()

# Grounded J4 standard DH parameters.
a = 0.0
d = 222.63
alpha = -math.pi / 2
theta_offset = 0.0

lower_limit = -165
upper_limit = 165

# Numerical overlap tolerance in mm^3.
tolerance = 0.001


def transform(q_deg):

    theta = math.radians(q_deg) + theta_offset

    c = math.cos(theta)
    s = math.sin(theta)

    ca = math.cos(alpha)
    sa = math.sin(alpha)

    matrix = App.Matrix()

    matrix.A11 = c
    matrix.A12 = -s * ca
    matrix.A13 = s * sa
    matrix.A14 = a * c

    matrix.A21 = s
    matrix.A22 = c * ca
    matrix.A23 = -c * sa
    matrix.A24 = a * s

    matrix.A31 = 0
    matrix.A32 = sa
    matrix.A33 = ca
    matrix.A34 = d

    matrix.A41 = 0
    matrix.A42 = 0
    matrix.A43 = 0
    matrix.A44 = 1

    return matrix


print("LINK 3 - LINK 4 INTERFERENCE TEST")
print("=" * 65)

print("J4 limits:", lower_limit, upper_limit)
print("Link 3 volume:", link3.Volume)
print("Link 4 volume:", link4.Volume)

print()
print(
    f"{'Angle':>8}"
    f"{'Overlap mm^3':>18}"
    f"{'Status':>13}"
)

print("-" * 39)

tested = 0
collisions = []

maximum_overlap = 0.0
worst_angle = None

for angle in range(lower_limit, upper_limit + 1):

    moved = link4.copy()
    moved.transformShape(transform(angle))

    intersection = link3.common(moved)

    overlap = intersection.Volume

    collision = overlap > tolerance

    tested += 1

    if collision:
        collisions.append((angle, overlap))

    if overlap > maximum_overlap:
        maximum_overlap = overlap
        worst_angle = angle

    if (
        angle % 15 == 0
        or angle == lower_limit
        or angle == upper_limit
        or collision
    ):

        status = "FAIL" if collision else "PASS"

        print(
            f"{angle:8d}"
            f"{overlap:18.6f}"
            f"{status:>13}"
        )

print("\nINTERFERENCE SUMMARY")
print("=" * 65)

print("Positions tested:", tested)

print(
    "Collision-free positions:",
    tested - len(collisions),
)

print("Positions with interference:", len(collisions))

print(
    f"Maximum overlap: {maximum_overlap:.6f} mm^3"
)

print("Worst angle:", worst_angle)

if collisions:

    print("\nINTERFERENCE DETECTED")

    print("First collision:", collisions[0])
    print("Last collision:", collisions[-1])

    moved = link4.copy()
    moved.transformShape(transform(worst_angle))

    intersection = link3.common(moved)
    bb = intersection.BoundBox

    print("\nWorst interference bounding box:")

    print("X:", bb.XMin, bb.XMax)
    print("Y:", bb.YMin, bb.YMax)
    print("Z:", bb.ZMin, bb.ZMax)

else:

    print("\nSUCCESS: No interference detected.")

App.closeDocument(doc4.Name)
App.closeDocument(doc3.Name)

print("Original CAD files remain unchanged.")

raise SystemExit(1 if collisions else 0)
