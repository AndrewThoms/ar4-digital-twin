import FreeCAD as App
from pathlib import Path
import math

path = Path("/work/cad/base.FCStd")

doc = App.openDocument(str(path))

sheet = doc.getObject("KDB")

body = next(
    obj for obj in doc.Objects
    if obj.TypeId == "PartDesign::Body"
)

before = body.Shape.Volume

doc.Label = "base"

for row in range(1, 101):

    cell = f"A{row}"

    original = sheet.getContents(cell)

    updated = original.replace(
        "/links/link-0.md",
        "/links/base.md"
    )

    if updated != original:

        sheet.set(cell, updated)

        print("Updated:", cell, updated)

doc.recompute()

assert body.Shape.isValid()

assert math.isclose(
    before,
    body.Shape.Volume,
    rel_tol=1e-8
)

doc.save()

App.closeDocument(doc.Name)

print("SUCCESS: Base references updated.")
