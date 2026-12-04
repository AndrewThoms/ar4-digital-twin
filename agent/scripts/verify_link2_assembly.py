"""Verify the revised Link 2 parametric assembly."""

import FreeCAD as App
import math

doc = App.openDocument(
    "/work/cad/prototypes/link-2-assembly-prototype.FCStd"
)

body = doc.getObject("Body")
prototype = doc.getObject("Prototype")
kdb = doc.getObject("KDB")

doc.recompute()

original_volume = body.Shape.Volume

print("LINK 2 DYNAMIC PARAMETRIC VERIFICATION")
print("=" * 70)


def test(sheet, alias, value, expected_z=None):

    cell = sheet.getCellFromAlias(alias)
    original = sheet.getContents(cell)

    before = body.Shape.Volume

    try:
        sheet.set(cell, str(value))
        doc.recompute()

        shape = body.Shape
        bb = shape.BoundBox

        assert shape.isValid(), alias
        assert len(shape.Solids) == 1, alias

        assert not math.isclose(
            shape.Volume,
            before,
            abs_tol=0.01
        ), f"{alias}: volume did not change"

        if expected_z is not None:
            assert abs(
                bb.ZMin - expected_z[0]
            ) < 0.001

            assert abs(
                bb.ZMax - expected_z[1]
            ) < 0.001

        print(
            f"{alias:28s} = {value:7.2f} | "
            f"Volume={shape.Volume:12.3f} | PASS"
        )

    finally:
        sheet.set(cell, original)
        doc.recompute()

    assert math.isclose(
        body.Shape.Volume,
        original_volume,
        abs_tol=0.01
    ), f"{alias}: restoration failed"


test(
    prototype,
    "plate_lateral_offset",
    40.0,
    (-30.0, 46.0)
)

test(prototype, "flange_diameter", 55.0)

test(prototype, "flange_thickness", 6.0)

test(prototype, "tension_ring_diameter", 55.0)

test(
    prototype,
    "tension_ring_thickness",
    7.0,
    (-32.0, 41.0)
)

test(
    prototype,
    "spindle_start_z",
    -30.0,
    (-35.0, 41.0)
)

test(kdb, "gearbox_shaft_diameter", 16.0)

test(kdb, "spindle_diameter", 32.0)

print("\nRESTORED GEOMETRY")
print("=" * 70)

print("Volume:", body.Shape.Volume)
print("Valid:", body.Shape.isValid())
print("Solids:", len(body.Shape.Solids))
print("Body offset:", body.Placement.Base.z)

assert body.Shape.isValid()
assert len(body.Shape.Solids) == 1

assert math.isclose(
    body.Shape.Volume,
    original_volume,
    abs_tol=0.01
)

print("\nSUCCESS: All 8 dynamic tests passed.")

App.closeDocument(doc.Name)

print("No CAD files modified.")
