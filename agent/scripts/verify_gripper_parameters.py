import FreeCAD as App
from pathlib import Path
import math

root = Path("/work/cad/prototypes")

tests = [
    ("gripper-base", "KDB", "base_x", 62),
    ("gripper-jaw-1", "KDB", "jaw_height", 33.35),
    ("gripper-jaw-2", "KDB", "jaw_height", 33.35),
]

passed = 0

for name, sheet_name, alias, new_value in tests:

    doc = App.openDocument(
        str(root / (name + ".FCStd"))
    )

    sheet = doc.getObject(sheet_name)
    body = doc.getObject("Body")

    cell = sheet.getCellFromAlias(alias)
    original = sheet.getContents(cell)

    doc.recompute()
    before = body.Shape.Volume

    try:
        sheet.set(cell, str(new_value))
        doc.recompute()

        shape = body.Shape
        after = shape.Volume

        valid = (
            shape.isValid()
            and len(shape.Solids) == 1
            and not math.isclose(before, after)
        )

        print("\nComponent:", name)
        print("Changed parameter:", alias)
        print("Original volume:", before)
        print("Modified volume:", after)
        print("Valid:", shape.isValid())
        print("Dynamic test:", "PASS" if valid else "FAIL")

    finally:
        sheet.set(cell, original)
        doc.recompute()

    restored = math.isclose(
        body.Shape.Volume,
        before,
        rel_tol=1e-8
    )

    print("Original geometry restored:", restored)

    passed += int(valid and restored)

    App.closeDocument(doc.Name)

print("\nDynamic tests passed:", passed, "/", len(tests))

assert passed == len(tests)
