import FreeCAD as App
from pathlib import Path

root = Path("/work/cad/prototypes")

def load(name):
    doc = App.openDocument(str(root / (name + ".FCStd")))
    doc.recompute()

    bodies = [
        obj for obj in doc.Objects
        if obj.TypeId == "PartDesign::Body"
    ]

    assert len(bodies) == 1

    shape = bodies[0].Shape.copy()

    assert shape.isValid()
    assert len(shape.Solids) == 1

    print("\nComponent:", name)
    print("Volume:", shape.Volume)

    bb = shape.BoundBox

    print("Bounds:", [
        bb.XMin, bb.XMax,
        bb.YMin, bb.YMax,
        bb.ZMin, bb.ZMax
    ])

    App.closeDocument(doc.Name)

    return shape

base = load("gripper-base")
jaw1 = load("gripper-jaw-1")
jaw2 = load("gripper-jaw-2")

def translated(shape, x, y, z):
    result = shape.copy()
    result.translate(App.Vector(x, y, z))
    return result

print("\n=== REPRESENTATIVE CLEARANCE TESTS ===")

for q in (0, 7.25, 14.5):

    left = translated(
        jaw1, -6-q, 0, 32.4
    )

    right = translated(
        jaw2, 6+q, 0, 32.4
    )

    overlaps = {
        "Base / Jaw 1": base.common(left).Volume,
        "Base / Jaw 2": base.common(right).Volume,
        "Jaw 1 / Jaw 2": left.common(right).Volume
    }

    print("\nTravel per jaw:", q, "mm")
    print("Nominal finger gap:", 2*q, "mm")

    for name, volume in overlaps.items():
        print(
            name,
            round(volume, 6),
            "mm^3",
            "PASS" if volume < 0.001 else "FAIL"
        )

print("\nClearance testing completed.")
