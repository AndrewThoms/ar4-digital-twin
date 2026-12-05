"""Verify the compact Link 3 parametric model."""

import FreeCAD as App
import math

doc = App.openDocument(
    "/work/cad/prototypes/link-3-revised-prototype.FCStd"
)

body = doc.getObject("Body")
prototype = doc.getObject("Prototype")
kdb = doc.getObject("KDB")

doc.recompute()

shape = body.Shape
original_volume = shape.Volume

print("REVISED LINK 3 NATIVE GEOMETRY")
print("=" * 65)

assert shape.isValid()
assert len(shape.Solids) == 1

expected_volume = 93716.83795465485

assert math.isclose(
    original_volume,
    expected_volume,
    rel_tol=0.001
)

bb = shape.BoundBox

actual_bounds = [
    bb.XMin, bb.XMax,
    bb.YMin, bb.YMax,
    bb.ZMin, bb.ZMax
]

expected_bounds = [
    -27.5, 27.5,
    -26.0, 40.5,
    -27.5, 35.0
]

print("Volume:", original_volume)
print("Bounding box:", actual_bounds)
print("Valid:", shape.isValid())
print("Solids:", len(shape.Solids))

assert all(
    abs(a - b) < 0.01
    for a, b in zip(actual_bounds, expected_bounds)
)

print("\nSPREADSHEET EXPRESSIONS")
print("=" * 65)

for obj in doc.Objects:

    if obj.TypeId.startswith("PartDesign::"):

        print(obj.Name, obj.TypeId)

        for prop, expression in obj.ExpressionEngine:
            print(f"  {prop} = {expression}")

print("\nDYNAMIC PARAMETER TESTS")
print("=" * 65)


def test(sheet, alias, value):

    cell = sheet.getCellFromAlias(alias)

    assert cell, f"Missing alias: {alias}"

    original = sheet.getContents(cell)

    try:
        sheet.set(cell, str(value))
        doc.recompute()

        shape = body.Shape

        assert shape.isValid(), alias
        assert len(shape.Solids) == 1, alias

        if alias == "housing_center_z":

            housing = doc.getObject("TurretHousing")
            bore = doc.getObject("TurretBore")

            expected_z = value - housing.Height.Value / 2

            assert abs(
                housing.Placement.Base.z - expected_z
            ) < 0.01

            assert abs(
                bore.Placement.Base.z - (expected_z - 10)
            ) < 0.01

        elif alias == "spindle_length":

            spindle = doc.getObject("J3Spindle")

            assert abs(
                spindle.Height.Value - value
            ) < 0.01

            assert abs(
                spindle.Placement.Base.y - (40.5 - value)
            ) < 0.01

            assert abs(
                spindle.Placement.Base.y
                + spindle.Height.Value - 40.5
            ) < 0.01

        else:

            assert abs(
                shape.Volume - original_volume
            ) > 0.01, f"No volume change: {alias}"

        print(
            f"{alias:28s} | "
            f"{value:7.2f} | "
            f"{shape.Volume:12.3f} | PASS"
        )

    finally:
        sheet.set(cell, original)
        doc.recompute()

    assert math.isclose(
        body.Shape.Volume,
        original_volume,
        abs_tol=0.01
    )


test(prototype, "housing_outer_diameter", 54)
test(prototype, "housing_center_z", 8)
test(prototype, "housing_axial_allowance", 12)
test(prototype, "flange_diameter", 57)
test(prototype, "flange_thickness", 9)
test(prototype, "spindle_length", 27)
test(kdb, "spindle_diameter", 22)
test(kdb, "turret_bore_diameter", 33)

print("\nRESTORED GEOMETRY")
print("=" * 65)

print("Volume:", body.Shape.Volume)
print("Valid:", body.Shape.isValid())
print("Solids:", len(body.Shape.Solids))

print("\nSUCCESS: All 8 dynamic tests passed.")

App.closeDocument(doc.Name)

print("No CAD files modified.")
