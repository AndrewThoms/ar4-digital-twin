"""Create a parametric lateral offset for Link 2."""

from pathlib import Path
import math
import tomllib

import FreeCAD as App
import Mesh

repo = Path("/work")

config = tomllib.loads(
    (repo / "agent/prototypes/link-2.toml").read_text()
)

offset = config["geometry"]["plate_lateral_offset"]

source = repo / "cad/prototypes/link-2-prototype.FCStd"

destination = (
    repo / "cad/prototypes/link-2-offset-prototype.FCStd"
)

mesh_path = destination.with_suffix(".stl")

doc = App.openDocument(str(source))

body = doc.getObject("Body")
sheet = doc.getObject("Prototype")

assert body is not None
assert sheet is not None

doc.recompute()

original_volume = body.Shape.Volume

# Find an unused spreadsheet row.
row = 1

while any(
    sheet.getContents(f"{column}{row}")
    for column in ["A", "B", "C"]
):
    row += 1

sheet.set(f"A{row}", "plate_lateral_offset")
sheet.set(f"B{row}", str(offset))
sheet.setAlias(f"B{row}", "plate_lateral_offset")
sheet.set(f"C{row}", "mm")

body.setExpression(
    "Placement.Base.z",
    "Prototype.plate_lateral_offset"
)

doc.recompute()

print("LINK 2 PARAMETRIC OFFSET REVISION")
print("=" * 65)

print("Original volume:", original_volume)
print("Offset spreadsheet row:", row)

# Verify that changing the spreadsheet
# changes the absolute position.

for test_offset in [0, 35, 40, -35, offset]:

    sheet.set(f"B{row}", str(test_offset))

    doc.recompute()

    shape = body.Shape
    bb = shape.BoundBox

    expected_min = test_offset - 6
    expected_max = test_offset + 6

    assert shape.isValid()
    assert len(shape.Solids) == 1

    assert math.isclose(
        shape.Volume,
        original_volume,
        rel_tol=1e-8
    )

    assert abs(bb.ZMin - expected_min) < 0.001
    assert abs(bb.ZMax - expected_max) < 0.001

    print(
        f"Offset={test_offset:6.1f} mm | "
        f"ZMin={bb.ZMin:7.2f} | "
        f"ZMax={bb.ZMax:7.2f} | PASS"
    )

# Save the restored configuration as a new file.

doc.recompute()

doc.saveAs(str(destination))

Mesh.export([body], str(mesh_path))

print()
print("Final offset:", body.Placement.Base.z)
print("Final volume:", body.Shape.Volume)
print("Valid:", body.Shape.isValid())
print("Solids:", len(body.Shape.Solids))

print()
print("Saved:", destination)
print("Saved:", mesh_path)

App.closeDocument(doc.Name)

print("Original prototype preserved.")
