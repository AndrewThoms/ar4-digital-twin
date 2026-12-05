import FreeCAD as App
from pathlib import Path
import math

path = Path("/work/cad/link-6.FCStd")

doc = App.openDocument(str(path))

sheet = doc.getObject("KDB")
prototype = doc.getObject("Prototype")
body = doc.getObject("Body")

doc.recompute()

before = body.Shape.Volume

# Find an unused spreadsheet row.
row = 1

while sheet.getContents(f"A{row}"):
    row += 1

sheet.set(
    f"A{row}",
    "'/grippers/gripper.md#base_size_x"
)

sheet.set(f"B{row}", "60")
sheet.set(f"C{row}", "'mm")
sheet.setAlias(f"B{row}", "gripper_base_width")

cell = prototype.getCellFromAlias("flange_x")

prototype.set(
    cell,
    "=KDB.gripper_base_width"
)

doc.recompute()

after = body.Shape.Volume

assert body.Shape.isValid()
assert math.isclose(before, after, rel_tol=1e-8)

doc.save()

print("Volume before:", before)
print("Volume after:", after)
print("Flange width:", prototype.get(cell))
print("SUCCESS: Flange width grounded.")

App.closeDocument(doc.Name)
