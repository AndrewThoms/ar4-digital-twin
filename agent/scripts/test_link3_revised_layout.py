"""Temporary revised Link 3 geometry and clearance test."""

import FreeCAD as App
import Part

V = App.Vector

doc2 = App.openDocument(
    "/work/cad/prototypes/link-2-assembly-prototype.FCStd"
)

link2 = doc2.getObject("Body").Shape.copy()

# J4 turret: Z3 = -25 to +35.
housing = Part.makeCylinder(
    26, 60, V(0, 0, -25)
)

# J3 flange: Y3 = 18.5 to 26.5.
flange = Part.makeCylinder(
    27.5, 8,
    V(0, 18.5, 0),
    V(0, 1, 0)
)

# J3 spindle: Y3 = 15.5 to 40.5.
spindle = Part.makeCylinder(
    10, 25,
    V(0, 15.5, 0),
    V(0, 1, 0)
)

# Combine structural components.
assembly = housing.fuse(flange)
assembly = assembly.fuse(spindle)

# Cut continuous J4 bearing and shaft clearance.
bore = Part.makeCylinder(
    15.875, 80,
    V(0, 0, -35)
)

assembly = assembly.cut(bore)
assembly = assembly.removeSplitter()

print("REVISED LINK 3 GEOMETRY")
print("=" * 65)

print("Volume:", assembly.Volume)
print("Valid:", assembly.isValid())
print("Solids:", len(assembly.Solids))

bb = assembly.BoundBox

print("X:", bb.XMin, bb.XMax)
print("Y:", bb.YMin, bb.YMax)
print("Z:", bb.ZMin, bb.ZMax)

assert assembly.isValid()
assert len(assembly.Solids) == 1

# Revised J4 hollow shaft.
shaft = Part.makeCylinder(
    12.7, 116.3,
    V(0, 0, -40.5)
).cut(
    Part.makeCylinder(
        11.811, 116.3,
        V(0, 0, -40.5)
    )
)

print("\nJ4 SHAFT CLEARANCE")
print("=" * 65)

shaft_overlap = assembly.common(shaft).Volume
shaft_distance = assembly.distToShape(shaft)[0]

print("Overlap:", shaft_overlap)
print("Minimum distance:", shaft_distance)

print("\nLINK 2 / LINK 3 CLEARANCE")
print("=" * 65)

collisions = []
minimum_distance = float("inf")
maximum_overlap = 0.0

angles = range(-89, 53)

for angle in angles:

    rz = App.Rotation(
        V(0, 0, 1), 180 + angle
    )

    rx = App.Rotation(
        V(1, 0, 0), 90
    )

    rotation = rz.multiply(rx)

    matrix = App.Placement(
        V(0, 0, 0), rotation
    ).toMatrix()

    moved = assembly.copy()
    moved.transformShape(matrix)

    overlap = link2.common(moved).Volume
    distance = link2.distToShape(moved)[0]

    maximum_overlap = max(
        maximum_overlap, overlap
    )

    minimum_distance = min(
        minimum_distance, distance
    )

    if overlap > 0.001:
        collisions.append((angle, overlap))

    if angle % 15 == 0 or angle in [-89, 52]:

        print(
            f"J3={angle:4d} deg | "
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
print("J4 shaft overlap:", shaft_overlap)

if collisions:
    print("RESULT: Further geometry revision required.")
elif shaft_overlap > 0.001:
    print("RESULT: Shaft clearance revision required.")
else:
    print("SUCCESS: Revised Link 3 clearance verified.")

App.closeDocument(doc2.Name)

print("\nNo CAD files modified.")
