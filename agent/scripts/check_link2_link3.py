"""Headless interference test between Links 2 and 3."""

import math
import FreeCAD as App

doc2 = App.openDocument(
    "/work/cad/prototypes/link-2-prototype.FCStd"
)

doc3 = App.openDocument(
    "/work/cad/prototypes/link-3-prototype.FCStd"
)

doc2.recompute()
doc3.recompute()

shape2 = doc2.getObject("Body").Shape.copy()
shape3 = doc3.getObject("Body").Shape.copy()

assert shape2.isValid()
assert shape3.isValid()

# Grounded J3 standard DH parameters.
theta_offset = math.pi
alpha = math.pi / 2
a = 0.0
d = 0.0

lower_limit = -89
upper_limit = 52

volume_tolerance = 0.001


def dh_transform(angle):

    theta = theta_offset + math.radians(angle)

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

    return matrix


print("LINK 2 - LINK 3 INTERFERENCE TEST")
print("=" * 65)

print("J3 limits:", lower_limit, upper_limit)
print("Link 2 volume:", shape2.Volume)
print("Link 3 volume:", shape3.Volume)

print()
print(f"{'Angle':>8} {'Overlap mm^3':>16} {'Status':>12}")
print("-" * 40)

results = []

for angle in range(lower_limit, upper_limit + 1):

    transformed = shape3.copy()

    transformed.transformShape(
        dh_transform(angle)
    )

    intersection = shape2.common(transformed)

    overlap = intersection.Volume

    collision = overlap > volume_tolerance

    results.append((angle, overlap, collision))

    if angle % 10 == 0 or angle in [
        lower_limit, upper_limit
    ]:

        status = "COLLISION" if collision else "PASS"

        print(
            f"{angle:8d} "
            f"{overlap:16.6f} "
            f"{status:>12}"
        )

collisions = [
    item for item in results if item[2]
]

worst = max(results, key=lambda item: item[1])

print("\nINTERFERENCE SUMMARY")
print("=" * 65)

print("Positions tested:", len(results))
print("Collision-free positions:",
      len(results) - len(collisions))
print("Positions with interference:",
      len(collisions))

print(f"Maximum overlap: {worst[1]:.6f} mm^3")
print(f"Worst angle: {worst[0]} degrees")

if collisions:

    print("First collision angle:", collisions[0][0])
    print("Last collision angle:", collisions[-1][0])

    print("\nRESULT: Geometry revision required.")

else:

    print("\nSUCCESS: No interference detected.")

App.closeDocument(doc3.Name)
App.closeDocument(doc2.Name)
