"""Headless dynamic parametric verification of Link 3."""

import math
import FreeCAD as App

path = "/work/cad/prototypes/link-3-prototype.FCStd"

doc = App.openDocument(path)
doc.recompute()

body = doc.getObject("Body")
prototype = doc.getObject("Prototype")
kdb = doc.getObject("KDB")

spindle = doc.getObject("Spindle")
flange = doc.getObject("Flange")
support = doc.getObject("Support")
housing = doc.getObject("TurretHousing")
bore = doc.getObject("TurretBore")
clearance = doc.getObject("ShaftClearance")


def close(actual, expected):

    assert math.isclose(
        actual,
        expected,
        rel_tol=1e-7,
        abs_tol=1e-6,
    ), f"Actual {actual}, expected {expected}"


def bounds():

    bb = body.Shape.BoundBox

    return [
        bb.XMin, bb.XMax,
        bb.YMin, bb.YMax,
        bb.ZMin, bb.ZMax,
    ]


def verify_geometry():

    shape = body.Shape

    assert shape.isValid(), "Invalid shape"
    assert len(shape.Solids) == 1, "Disconnected solid"

    for obj in [
        spindle, flange, support, housing, bore, clearance
    ]:
        assert obj.Shape.isValid(), obj.Name

    # Verify spindle-to-flange connection.
    close(
        spindle.Placement.Base.y + spindle.Height.Value,
        flange.Placement.Base.y,
    )

    # Verify centered support.
    close(
        support.Placement.Base.x,
        -support.Length.Value / 2,
    )

    close(
        support.Placement.Base.y,
        flange.Placement.Base.y,
    )

    # Verify housing remains centered.
    close(
        housing.Placement.Base.z
        + housing.Height.Value / 2,
        support.Height.Value,
    )

    # Verify bore remains aligned with housing.
    close(
        bore.Placement.Base.z,
        housing.Placement.Base.z,
    )

    close(
        bore.Height.Value,
        housing.Height.Value,
    )

    assert housing.Radius.Value > bore.Radius.Value

    # Verify shaft clearance remains aligned.

    close(
        clearance.Radius.Value,
        bore.Radius.Value,
    )

    close(
        clearance.Placement.Base.z
        + clearance.Height.Value,
        housing.Placement.Base.z,
    )

    assert clearance.Height.Value > 0

    return shape.Volume


original_volume = verify_geometry()
original_bounds = bounds()

print("LINK 3 DYNAMIC PARAMETRIC VERIFICATION")
print("=" * 60)

print(f"Original volume: {original_volume:.6f}")
print("Original bounds:", original_bounds)

tests = [
    (prototype, "B1", "spindle_length", 35),
    (prototype, "B9", "flange_clearance", 2),
    (prototype, "B4", "support_width", 45),
    (prototype, "B10", "housing_center_z", 130),
    (prototype, "B7", "housing_axial_allowance", 15.2),
    (prototype, "B6", "housing_outer_diameter", 60),
    (kdb, "B5", "turret_bore_diameter", 35),
    (prototype, "B14", "shaft_clearance_start_z", 50),
]

passed = 0

for sheet, cell, name, value in tests:

    original = sheet.getContents(cell)

    print(f"\nTEST: {name}")
    print(f"Change: {original} -> {value}")

    try:

        assert sheet.getAlias(cell) == name

        sheet.set(cell, str(value))
        doc.recompute()

        volume = verify_geometry()

        assert abs(volume-original_volume) > 0.01

        if name == "spindle_length":
            close(spindle.Height.Value, value)
            close(spindle.Placement.Base.y, -28.5)

        elif name == "flange_clearance":
            close(flange.Placement.Base.y, 8)
            close(spindle.Placement.Base.y, -17)

        elif name == "support_width":
            close(support.Length.Value, value)
            close(support.Placement.Base.x, -22.5)

        elif name == "housing_center_z":
            close(support.Height.Value, value)
            close(housing.Placement.Base.z, 100)
            close(clearance.Height.Value, 40)

        elif name == "housing_axial_allowance":
            close(housing.Height.Value, 66)
            close(housing.Placement.Base.z, 87)
            close(clearance.Height.Value, 27)

        elif name == "housing_outer_diameter":
            close(housing.Radius.Value, 30)

        elif name == "turret_bore_diameter":
            close(bore.Radius.Value, 17.5)
            close(clearance.Radius.Value, 17.5)

        elif name == "shaft_clearance_start_z":
            close(clearance.Placement.Base.z, 50)
            close(clearance.Height.Value, 40)

        print(f"Updated volume: {volume:.6f}")
        print("Updated bounds:", bounds())
        print("Valid connected solid: True")
        print("Feature positions: PASS")

        passed += 1

    finally:

        sheet.set(cell, original)
        doc.recompute()

        restored_volume = verify_geometry()

        close(restored_volume, original_volume)

        for actual, expected in zip(
            bounds(), original_bounds
        ):
            close(actual, expected)

        print("Original geometry restored: PASS")


print("\nFINAL VERIFICATION")
print("=" * 60)

print(f"Tests passed: {passed}/{len(tests)}")
print(f"Restored volume: {body.Shape.Volume:.6f}")
print("Restored bounds:", bounds())

assert passed == len(tests)

# Do not save temporary parameter changes.
App.closeDocument(doc.Name)

print("\nSUCCESS: All dynamic tests passed.")
