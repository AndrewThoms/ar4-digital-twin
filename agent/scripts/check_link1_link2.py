"""Check revised Link 2 clearance against Link 1."""

import FreeCAD as App
import math

V = App.Vector

doc1 = App.openDocument(
    "/work/cad/prototypes/link-1-prototype.FCStd"
)

doc2 = App.openDocument(
    "/work/cad/prototypes/link-2-assembly-prototype.FCStd"
)

link1 = doc1.getObject("Body").Shape.copy()
link2 = doc2.getObject("Body").Shape.copy()

assert link1.isValid()
assert link2.isValid()

angles = range(-42, 91)

collisions = []
minimum_distance = float("inf")
maximum_overlap = 0.0

print("FINAL LINK 1 / LINK 2 CLEARANCE TEST")
print("=" * 65)

for angle in angles:

    theta = math.radians(angle - 90)

    rotation = App.Rotation(
        V(0, 0, 1), angle - 90
    )

    translation = V(
        305 * math.cos(theta),
        305 * math.sin(theta),
        0
    )

    matrix = App.Placement(
        translation, rotation
    ).toMatrix()

    moved = link2.copy()
    moved.transformShape(matrix)

    overlap = link1.common(moved).Volume
    distance = link1.distToShape(moved)[0]

    maximum_overlap = max(
        maximum_overlap, overlap
    )

    minimum_distance = min(
        minimum_distance, distance
    )

    if overlap > 0.001:
        collisions.append((angle, overlap))

    if angle % 15 == 0:
        print(
            f"J2={angle:4d} deg | "
            f"Overlap={overlap:.6f} mm^3 | "
            f"Distance={distance:.6f} mm"
        )

print("\nSUMMARY")
print("=" * 65)

print("Angles tested:", len(angles))
print("Collisions:", len(collisions))
print("Collision-free:", len(angles) - len(collisions))
print("Maximum overlap:", maximum_overlap)
print("Minimum distance:", minimum_distance)

App.closeDocument(doc2.Name)
App.closeDocument(doc1.Name)

assert not collisions, collisions

print("\nSUCCESS: Link 1 / Link 2 clearance verified.")
print("No CAD files modified.")
