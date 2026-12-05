"""Correct kDB spreadsheet formatting and references."""

import FreeCAD as App
from pathlib import Path
import math

root = Path("/work/cad")

for n in (0, 1, 2, 5):

    path = root / f"link-{n}.FCStd"

    doc = App.openDocument(str(path))
    doc.recompute()

    body = next(
        o for o in doc.Objects
        if o.TypeId == "PartDesign::Body"
    )

    before = body.Shape.Volume

    sheet = doc.getObject("KDB")
    assert sheet is not None

    if n == 0:

        sheet.Label = "kDB"

        for r in range(1, 7):

            cell = f"A{r}"

            name = sheet.getContents(cell).lstrip("'")

            sheet.set(
                cell,
                f"'/links/link-0.md#{name}"
            )

    elif n == 1:

        sheet.set("B3", str(-math.pi / 2))
        sheet.set("C3", "'rad")

    elif n == 2:

        sheet.set("A1", "'/joints/j2.md#dh_a")

    elif n == 5:

        sheet.set("B10", str(math.pi / 2))
        sheet.set("C10", "'rad")

    doc.recompute()

    after = body.Shape.Volume

    assert body.Shape.isValid()
    assert len(body.Shape.Solids) == 1

    assert math.isclose(
        before, after,
        rel_tol=1e-8,
        abs_tol=1e-6
    ), f"Unexpected geometry change in Link {n}"

    doc.save()

    print(f"\nLink {n}: corrected")
    print("Volume before:", before)
    print("Volume after:", after)
    print("Geometry unchanged: PASS")

    App.closeDocument(doc.Name)

print("\nSUCCESS: Spreadsheet corrections completed.")
