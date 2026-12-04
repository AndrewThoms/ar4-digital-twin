"""Evaluate J4 shaft placement inside Link 3."""

import FreeCAD as App

doc3 = App.openDocument(
    "/work/cad/prototypes/link-3-prototype.FCStd"
)

doc4 = App.openDocument(
    "/work/cad/prototypes/j4-shaft-prototype.FCStd"
)

doc3.recompute()
doc4.recompute()

link3 = doc3.getObject("Body").Shape.copy()
shaft = doc4.getObject("Body").Shape.copy()

assert link3.isValid()
assert shaft.isValid()

assert len(link3.Solids) == 1
assert len(shaft.Solids) == 1

shaft_length = shaft.BoundBox.ZLength

assert abs(shaft_length - 116.3) < 0.001

housing = doc3.getObject("TurretHousing")

housing_start = housing.Placement.Base.z
housing_length = housing.Height.Value
housing_end = housing_start + housing_length

housing_center = (
    housing_start + housing_length / 2
)

shaft_start = (
    housing_center - shaft_length / 2
)

shaft_end = shaft_start + shaft_length

print("J4 SHAFT CLEARANCE TEST")
print("=" * 65)

print("Housing start:", housing_start)
print("Housing end:", housing_end)
print("Housing center:", housing_center)

print("Shaft length:", shaft_length)
print("Proposed shaft start:", shaft_start)
print("Proposed shaft end:", shaft_end)

# The shaft is already aligned with +Z.
# Translate it into the proposed frame 3 position.

positioned = shaft.copy()

positioned.translate(
    App.Vector(
        0,
        0,
        shaft_start - shaft.BoundBox.ZMin,
    )
)

intersection = link3.common(positioned)

overlap = intersection.Volume

distance = link3.distToShape(positioned)[0]

print("\nASSEMBLY RESULTS")
print("=" * 65)

print("Shaft volume:", positioned.Volume)
print("Intersection volume:", overlap)
print("Minimum distance:", distance)

if overlap > 0.001:

    print("RESULT: Shaft interference detected.")

    bb = intersection.BoundBox

    print("\nINTERFERENCE BOUNDING BOX")

    print("X:", bb.XMin, bb.XMax)
    print("Y:", bb.YMin, bb.YMax)
    print("Z:", bb.ZMin, bb.ZMax)

else:

    print("SUCCESS: No shaft interference detected.")

App.closeDocument(doc4.Name)
App.closeDocument(doc3.Name)
