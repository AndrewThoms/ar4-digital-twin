"""Temporary Link 5 structural geometry and clearance."""

import FreeCAD as App
import Part
import math

V = App.Vector

# Housing along the J6 axis.
outer = Part.makeCylinder(
    22.5, 45,
    V(0, 0, -24)
)

bore = Part.makeCylinder(
    17.75, 45,
    V(0, 0, -24)
)

# Main bearing post along positive Y5.
main_post = Part.makeCylinder(
    8.5, 20.5,
    V(0, 17, 0),
    V(0, 1, 0)
)

# Pulley post along negative Y5.
pulley_post = Part.makeCylinder(
    4, 20.5,
    V(0, -17, 0),
    V(0, -1, 0)
)

# Cut gearbox cavity after adding both posts.
housing = outer.fuse(main_post).fuse(pulley_post)
housing = housing.cut(bore).removeSplitter()

# Separate bearing cap.
cap_start = 37.5 + 5.95122

cap = Part.makeCylinder(
    22.5, 10,
    V(0, cap_start, 0),
    V(0, 1, 0)
)

cap_hole = Part.makeCylinder(
    3, 10,
    V(0, cap_start, 0),
    V(0, 1, 0)
)

cap = cap.cut(cap_hole).removeSplitter()

# Simplified rigid cap connection.
connector = Part.makeCylinder(
    8.5,
    5.95122 + 2,
    V(0, 37.5, 0),
    V(0, 1, 0)
)

link5 = housing.fuse(connector).fuse(cap)
link5 = link5.cut(cap_hole).removeSplitter()

assert link5.isValid()
assert len(link5.Solids) == 1

bb = link5.BoundBox

print("CONNECTED LINK 5 GEOMETRY")
print("=" * 65)

print("Volume:", link5.Volume)
print("Valid:", link5.isValid())
print("Solids:", len(link5.Solids))

print("X:", bb.XMin, bb.XMax)
print("Y:", bb.YMin, bb.YMax)
print("Z:", bb.ZMin, bb.ZMax)

print("Dimensions:", [
    bb.XLength,
    bb.YLength,
    bb.ZLength,
])

print()

print("LINK 5 TEMPORARY GEOMETRY")
print("=" * 65)

print("Housing volume:", housing.Volume)
print("Housing valid:", housing.isValid())
print("Housing solids:", len(housing.Solids))

print("Cap volume:", cap.Volume)
print("Cap valid:", cap.isValid())

assert housing.isValid()
assert len(housing.Solids) == 1
assert cap.isValid()

# Verify gearbox cavity.
gearbox = Part.makeCylinder(
    17.5, 49.5,
    V(0, 0, -28.5)
)

overlap = link5.common(gearbox).Volume

print("\nGearbox interference:", overlap)

assert overlap < 1e-6

# Load permanent Link 4.
doc = App.openDocument(
    "/work/cad/prototypes/link-4-revised-prototype.FCStd"
)

link4 = doc.getObject("Body").Shape.copy()

print("\nLINK 4 / LINK 5 CLEARANCE")
print("=" * 65)

collisions = 0
maximum_overlap = 0.0

for angle in range(-105, 106):

    rotation = (
        App.Rotation(V(0, 0, 1), angle)
        * App.Rotation(V(1, 0, 0), 90)
    )

    placement = App.Placement(V(0, 0, 0), rotation)

    moved = link5.copy()
    moved.Placement = placement

    overlap = link4.common(moved).Volume

    maximum_overlap = max(maximum_overlap, overlap)

    if overlap > 1e-6:
        collisions += 1

    if angle % 15 == 0:

        print(
            f"J5={angle:4d} deg | "
            f"Overlap={overlap:.6f} mm^3"
        )

print("\nSUMMARY")
print("=" * 65)

print("Positions tested:", 211)
print("Collisions:", collisions)
print("Collision-free:", 211 - collisions)
print("Maximum overlap:", maximum_overlap)

App.closeDocument(doc.Name)

assert collisions == 0

print("SUCCESS: Temporary Link 5 clearance passed.")
print("No CAD files modified.")
