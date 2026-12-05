import FreeCAD as App
from pathlib import Path
import math

root = Path("/work/cad")

for n in (1, 6):

    doc = App.openDocument(
        str(root / f"link-{n}.FCStd")
    )

    body = next(
        obj for obj in doc.Objects
        if obj.TypeId == "PartDesign::Body"
    )

    doc.recompute()
    before = body.Shape.Volume

    if n == 1:

        sheet = doc.getObject("KDB")

        for row in range(1, 101):

            cell = f"A{row}"
            original = sheet.getContents(cell)

            updated = original.replace(
                "/links/link-0.md",
                "/links/base.md"
            )

            if original != updated:
                sheet.set(cell, updated)
                print("Updated:", cell, updated)

    elif n == 6:

        sketch = doc.getObject("Sketch003")

        sketch.setExpression(
            "Constraints[8]",
            "KDB.gripper_base_width"
        )

        print("Flange width directly bound to kDB.")

    doc.recompute()

    after = body.Shape.Volume

    assert body.Shape.isValid()

    assert math.isclose(
        before, after,
        rel_tol=1e-8
    )

    doc.save()

    print(f"Link {n}: PASS")
    print("Volume unchanged:", after)

    App.closeDocument(doc.Name)

print("\nSUCCESS: References corrected.")
