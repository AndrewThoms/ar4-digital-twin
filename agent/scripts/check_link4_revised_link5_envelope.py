"""Preliminary Link 5 rotational clearance investigation."""

import math
import FreeCAD as App
import Part

V = App.Vector

doc = App.openDocument(
    "/work/cad/prototypes/link-4-revised-prototype.FCStd"
)

doc.recompute()

link4 = doc.getObject("Body").Shape.copy()

assert link4.isValid()

# Temporary Link 5 envelopes in frame 5.

housing = Part.makeCylinder(
    22.5, 45, V(0, 0, -24)
).cut(
    Part.makeCylinder(
        17.75, 45, V(0, 0, -24)
    )
)

gearbox = Part.makeCylinder(
    17.5, 49.5, V(0, 0, -28.5)
)

motor = Part.makeBox(
    35.2, 35.2, 28,
    V(-17.6, -17.6, -56.5)
)

# Conservative rectangular rear cover envelope.

rear = Part.makeBox(
    35.2, 35.2, 6.5,
    V(-17.6, -17.6, -63)
)

components = {
    "Housing": housing,
    "Gearbox": gearbox,
    "Motor": motor,
    "Rear cover": rear,
}


def transform(angle):

    rz = App.Rotation(V(0, 0, 1), angle)
    rx = App.Rotation(V(1, 0, 0), 90)

    return App.Placement(
        V(0, 0, 0),
        rz.multiply(rx),
    ).toMatrix()


print("LINK 5 PRELIMINARY CLEARANCE STUDY")
print("=" * 75)

results = {
    name: [] for name in components
}

tolerance = 0.001

for angle in range(-105, 106):

    matrix = transform(angle)

    for name, shape in components.items():

        moved = shape.copy()
        moved.transformShape(matrix)

        overlap = link4.common(moved).Volume

        results[name].append((angle, overlap))

    if angle % 15 == 0:

        print(f"\nJ5 angle: {angle:+4d} degrees")

        for name, values in results.items():

            overlap = values[-1][1]

            print(
                f"  {name:15s}"
                f" {overlap:12.3f} mm^3"
            )


print("\nINTERFERENCE SUMMARY")
print("=" * 75)

for name, values in results.items():

    collisions = [
        (angle, overlap)
        for angle, overlap in values
        if overlap > tolerance
    ]

    worst = max(values, key=lambda item: item[1])

    print(f"\n{name}")
    print("  Positions tested:", len(values))
    print("  Positions with interference:", len(collisions))
    print("  Maximum overlap:", worst[1])
    print("  Worst angle:", worst[0])

    if collisions:
        print("  First collision:", collisions[0])
        print("  Last collision:", collisions[-1])

App.closeDocument(doc.Name)

print("\nDiagnostic completed.")
print("Original CAD file remains unchanged.")
