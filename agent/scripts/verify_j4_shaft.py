"""Verify the J4 shaft's native parametric FreeCAD geometry."""

import FreeCAD as App
import math
import hashlib
from pathlib import Path

path = Path(
    "/work/cad/prototypes/j4-shaft-prototype.FCStd"
)

original_hash = hashlib.sha256(
    path.read_bytes()
).hexdigest()

doc = App.openDocument(str(path))
sheet = doc.KDB


def verify(name, outer, wall, length):

    doc.recompute()

    inner = outer - 2 * wall

    expected_volume = (
        math.pi / 4
        * (outer**2 - inner**2)
        * length
    )

    shape = doc.Shaft.Shape

    assert not shape.isNull()
    assert shape.isValid()
    assert len(shape.Solids) == 1

    assert math.isclose(
        float(sheet.get("B5")),
        inner,
        abs_tol=1e-9,
    )

    assert math.isclose(
        shape.Volume,
        expected_volume,
        rel_tol=1e-6,
    )

    box = shape.BoundBox

    for actual, expected in zip(
        [box.XLength, box.YLength, box.ZLength],
        [outer, outer, length],
    ):
        assert math.isclose(
            actual,
            expected,
            abs_tol=1e-5,
        )

    print(f"PASS: {name}")
    print(f"  Inside diameter: {inner:.3f} mm")
    print(f"  Volume: {shape.Volume:.3f} mm^3")


try:

    verify("Original geometry", 25.4, 0.889, 116.3)

    sheet.set("B4", "150")
    verify("Modified length", 25.4, 0.889, 150)

    sheet.set("B4", "116.3")
    sheet.set("B2", "28")
    verify("Modified outside diameter", 28, 0.889, 116.3)

    sheet.set("B2", "25.4")
    sheet.set("B3", "1.0")
    verify("Modified wall thickness", 25.4, 1.0, 116.3)

    sheet.set("B3", "1.5")
    verify("Thicker wall", 25.4, 1.5, 116.3)

    sheet.set("B3", "0.889")
    verify("Restored geometry", 25.4, 0.889, 116.3)

finally:

    App.closeDocument(doc.Name)

assert original_hash == hashlib.sha256(
    path.read_bytes()
).hexdigest()

print("PASS: Original document unchanged.")
print("SUCCESS: All parametric verification tests passed.")
