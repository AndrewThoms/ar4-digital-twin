import FreeCAD as App
from pathlib import Path

root = Path("/work/cad/prototypes")

for jaw in (1, 2):

    name = f"gripper-jaw-{jaw}"

    path = root / (name + ".FCStd")

    doc = App.openDocument(str(path))

    finger = doc.getObject("Finger")
    body = doc.getObject("Body")

    assert finger is not None
    assert body is not None

    expression = (
        "Prototype.block_x / 2 - Prototype.finger_x"
        if jaw == 1 else
        "-Prototype.block_x / 2"
    )

    finger.setExpression(
        "Placement.Base.x",
        expression
    )

    doc.recompute()

    shape = body.Shape

    assert shape.isValid()
    assert len(shape.Solids) == 1
    assert abs(shape.Volume - 5496) < 0.01

    print("\nComponent:", name)
    print("Finger expression:", expression)
    print("Finger X:", finger.Placement.Base.x)
    print("Volume:", shape.Volume)
    print("Valid:", shape.isValid())

    doc.save()

    shape.exportStl(
        str(root / (name + ".stl"))
    )

    App.closeDocument(doc.Name)

print("\nSUCCESS: Both jaw placements corrected.")
