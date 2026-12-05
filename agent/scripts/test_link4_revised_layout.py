"""Test revised Link 4 geometry before agent construction."""

import FreeCAD as App
import Part

V = App.Vector

# J5 housing.
housing = Part.makeBox(
    50, 100, 45,
    V(-25, 72.13, -22.5)
)

cavity = Part.makeBox(
    40, 90, 35,
    V(-20, 77.13, -17.5)
)

housing = housing.cut(cavity)

# J4 shaft.
shaft = Part.makeCylinder(
    12.7, 116.3,
    V(0, 263.13, 0),
    V(0, -1, 0)
)

# Timing pulley.
pulley = Part.makeCylinder(
    25, 15,
    V(0, 187.13, 0),
    V(0, -1, 0)
)

# Shaft bore.
shaft_bore = Part.makeCylinder(
    11.811, 116.3,
    V(0, 263.13, 0),
    V(0, -1, 0)
)

# Shortened bearing support.
support = Part.makeBox(
    50, 87.13, 15,
    V(-25, 0, 22.5)
)

nose = Part.makeCylinder(
    25, 15,
    V(0, 0, 22.5)
)

bearing_opening = Part.makeCylinder(
    20, 15,
    V(0, 0, 22.5)
)

link4 = housing.fuse(shaft).fuse(pulley)

link4 = link4.cut(shaft_bore)

link4 = link4.fuse(support).fuse(nose)

link4 = link4.cut(bearing_opening).removeSplitter()

print("REVISED LINK 4 TEMPORARY GEOMETRY")
print("=" * 65)

print("Volume:", link4.Volume)
print("Valid:", link4.isValid())
print("Solids:", len(link4.Solids))

bb = link4.BoundBox

print("X:", bb.XMin, bb.XMax)
print("Y:", bb.YMin, bb.YMax)
print("Z:", bb.ZMin, bb.ZMax)

assert link4.isValid()
assert len(link4.Solids) == 1

print("SUCCESS: Temporary Link 4 geometry valid.")
