"""Evaluate provisional Link 3 housing positions."""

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

body = doc3.getObject("Body")
prototype = doc3.getObject("Prototype")

original = prototype.getContents("B10")

assert prototype.getAlias("B10") == "housing_center_z"


def dh_transform(angle):

    theta = math.pi + math.radians(angle)
    alpha = math.pi / 2

    c = math.cos(theta)
    s = math.sin(theta)

    ca = math.cos(alpha)
    sa = math.sin(alpha)

    matrix = App.Matrix()

    matrix.A11 = c
    matrix.A12 = -s * ca
    matrix.A13 = s * sa

    matrix.A21 = s
    matrix.A22 = c * ca
    matrix.A23 = -c * sa

    matrix.A31 = 0
    matrix.A32 = sa
    matrix.A33 = ca

    return matrix


candidates = [60, 80, 100, 110, 120, 130]

print("LINK 3 HOUSING CLEARANCE OPTIMIZATION")
print("=" * 65)

print(
    f"{'Center Z':>10} "
    f"{'Collisions':>12} "
    f"{'Max overlap':>16} "
    f"{'Volume':>16}"
)

print("-" * 65)

successful = []

try:

    for center in candidates:

        prototype.set("B10", str(center))
        doc3.recompute()

        shape3 = body.Shape.copy()

        assert shape3.isValid()
        assert len(shape3.Solids) == 1

        overlaps = []

        for angle in range(-89, 53):

            transformed = shape3.copy()

            transformed.transformShape(
                dh_transform(angle)
            )

            overlap = shape2.common(
                transformed
            ).Volume

            overlaps.append(overlap)

        collisions = sum(
            value > 0.001
            for value in overlaps
        )

        maximum = max(overlaps)

        print(
            f"{center:10.1f} "
            f"{collisions:12d} "
            f"{maximum:16.6f} "
            f"{shape3.Volume:16.3f}",
            flush=True,
        )

        if collisions == 0:
            successful.append(center)

finally:

    prototype.set("B10", original)
    doc3.recompute()

    print("\nOriginal housing center restored:",
          prototype.getContents("B10"))

print("\nRESULTS")
print("=" * 65)

print("Collision-free candidates:", successful)

if successful:

    print("Smallest tested collision-free center:",
          min(successful), "mm")

else:

    print("Further geometry revision required.")

# Do not save temporary changes.
App.closeDocument(doc3.Name)
App.closeDocument(doc2.Name)

print("\nSUCCESS: Clearance study completed.")
