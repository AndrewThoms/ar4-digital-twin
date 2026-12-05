"""Headless dynamic parametric verification of Link 4."""

import math
import FreeCAD as App

path = "/work/cad/prototypes/link-4-revised-prototype.FCStd"

doc = App.openDocument(path)
doc.recompute()

body = doc.getObject("Body")
prototype = doc.getObject("Prototype")
kdb = doc.getObject("KDB")

housing = doc.getObject("HousingOuter")
cavity = doc.getObject("HousingCavity")
shaft = doc.getObject("ShaftOuter")
pulley = doc.getObject("PulleyOuter")
bore = doc.getObject("ShaftBore")
support = doc.getObject("SupportArm")
nose = doc.getObject("SupportNose")
opening = doc.getObject("BearingOpening")

features = [
    housing, cavity, shaft, pulley,
    bore, support, nose, opening,
]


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

    assert shape.isValid(), "Invalid body"
    assert len(shape.Solids) == 1, "Disconnected solid"

    for obj in features:
        assert obj.Shape.isValid(), obj.Name

    # Shaft and bore remain aligned.
    close(
        shaft.Placement.Base.y,
        bore.Placement.Base.y,
    )

    close(
        shaft.Height.Value,
        bore.Height.Value,
    )

    assert shaft.Radius.Value > bore.Radius.Value

    # Pulley remains seated against housing.
    close(
        pulley.Placement.Base.y - pulley.Height.Value,
        housing.Placement.Base.y + housing.Width.Value,
    )

    # Housing cavity remains centered.
    close(
        housing.Length.Value - cavity.Length.Value,
        2 * (
            cavity.Placement.Base.x
            - housing.Placement.Base.x
        ),
    )

    close(
        housing.Width.Value - cavity.Width.Value,
        2 * (
            cavity.Placement.Base.y
            - housing.Placement.Base.y
        ),
    )

    close(
        housing.Height.Value - cavity.Height.Value,
        2 * (
            cavity.Placement.Base.z
            - housing.Placement.Base.z
        ),
    )

    # Support remains attached to housing.
    close(
        support.Placement.Base.z,
        housing.Placement.Base.z + housing.Height.Value,
    )

    close(
        support.Width.Value,
        housing.Placement.Base.y
        + float(prototype.get("support_housing_overlap")),
    )

    # Bearing opening remains centered on J5 axis.
    close(opening.Placement.Base.x, 0)
    close(opening.Placement.Base.y, 0)

    close(
        opening.Placement.Base.z,
        nose.Placement.Base.z,
    )

    close(
        opening.Height.Value,
        support.Height.Value,
    )

    assert nose.Radius.Value > opening.Radius.Value

    return shape.Volume


original_volume = verify_geometry()
original_bounds = bounds()

print("REVISED LINK 4 DYNAMIC PARAMETRIC VERIFICATION")
print("=" * 65)

print(f"Original volume: {original_volume:.6f}")
print("Original bounds:", original_bounds)

tests = [
    (kdb, "B4", "shaft_length", 125),
    (kdb, "B2", "shaft_wall_thickness", 1.2),
    (prototype, "B3", "pulley_outer_diameter", 55),
    (prototype, "B4", "pulley_thickness", 12),
    (prototype, "B6", "housing_length", 105),
    (prototype, "B7", "housing_width", 55),
    (prototype, "B8", "housing_depth", 50),
    (prototype, "B9", "housing_wall_thickness", 6),
    (prototype, "B11", "support_thickness", 18),
    (kdb, "B12", "bearing_30203_outer_diameter", 42),
    (prototype, "", "support_housing_overlap", 20),
    (prototype, "", "turret_end_z3", 40),

]

passed = 0

for sheet, cell, name, value in tests:

    cell = sheet.getCellFromAlias(name)

    assert cell, f"Missing spreadsheet alias: {name}"

    original = sheet.getContents(cell)

    print(f"\nTEST: {name}")
    print(f"Change: {original} -> {value}")

    try:

        assert sheet.getAlias(cell) == name

        sheet.set(cell, str(value))
        doc.recompute()

        volume = verify_geometry()

        assert abs(volume - original_volume) > 0.01

        if name == "shaft_length":
            close(shaft.Height.Value, 125)
            close(bore.Height.Value, 125)
            close(shaft.Placement.Base.y, 271.83)

        elif name == "shaft_wall_thickness":
            close(bore.Radius.Value, 11.5)

        elif name == "pulley_outer_diameter":
            close(pulley.Radius.Value, 27.5)

        elif name == "pulley_thickness":
            close(pulley.Height.Value, 12)
            close(housing.Placement.Base.y, 75.13)
            close(shaft.Placement.Base.y, 266.13)

        elif name == "housing_length":
            close(housing.Width.Value, 105)
            close(cavity.Width.Value, 95)
            close(housing.Placement.Base.y, 67.13)

        elif name == "housing_width":
            close(housing.Length.Value, 55)
            close(cavity.Length.Value, 45)
            close(housing.Placement.Base.x, -27.5)

        elif name == "housing_depth":
            close(housing.Height.Value, 50)
            close(cavity.Height.Value, 40)
            close(support.Placement.Base.z, 25)
            close(opening.Placement.Base.z, 25)

        elif name == "housing_wall_thickness":
            close(cavity.Length.Value, 38)
            close(cavity.Width.Value, 88)
            close(cavity.Height.Value, 33)

        elif name == "support_thickness":
            close(support.Height.Value, 18)
            close(nose.Height.Value, 18)
            close(opening.Height.Value, 18)

        elif name == "bearing_30203_outer_diameter":
            close(opening.Radius.Value, 21)

        elif name == "support_housing_overlap":
            close(support.Width.Value, 92.13)

        elif name == "turret_end_z3":
            close(shaft.Placement.Base.y, 258.13)
            close(pulley.Placement.Base.y, 182.13)
            close(housing.Placement.Base.y, 67.13)
            close(support.Width.Value, 82.13)

        print(f"Updated volume: {volume:.6f}")
        print("Updated bounds:", bounds())
        print("Valid connected solid: True")
        print("Feature relationships: PASS")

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
print("=" * 65)

print(f"Tests passed: {passed}/{len(tests)}")
print(f"Restored volume: {body.Shape.Volume:.6f}")
print("Restored bounds:", bounds())

assert passed == len(tests)

# Do not save temporary parameter changes.
App.closeDocument(doc.Name)

print("\nSUCCESS: All dynamic tests passed.")
