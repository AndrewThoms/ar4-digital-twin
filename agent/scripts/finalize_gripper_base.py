import FreeCAD as App
import Part
from pathlib import Path

source = Path("/work/.home/out/gripper-base.FCStd")
destination = Path("/work/cad/prototypes")

destination.mkdir(parents=True, exist_ok=True)

doc = App.openDocument(str(source))

for name in ("TestMesh", "ExportMesh"):
    if doc.getObject(name):
        doc.removeObject(name)
        print("Removed temporary object:", name)

doc.recompute()

body = doc.getObject("Body")
shape = body.Shape

assert shape.isValid()
assert len(shape.Solids) == 1
assert abs(shape.Volume - 38505.162672) < 0.01

# Preserve the original hollow parametric geometry.
doc.saveAs(str(destination / "gripper-base.FCStd"))

shape.exportStl(
    str(destination / "gripper-base.stl")
)

# Create a separate exterior collision solid.
shells = sorted(
    shape.Shells,
    key=lambda shell: shell.Area,
    reverse=True
)

exterior = Part.makeSolid(shells[0])

if exterior.Volume < 0:
    exterior.reverse()

assert exterior.isValid()
assert len(exterior.Solids) == 1
assert len(exterior.Shells) == 1

expected = 60 * 37.8 * 26.4 + 72 * 43.547321 * 6

assert abs(exterior.Volume - expected) < 0.01

exterior.exportStl(
    str(destination / "gripper-base-collision.stl")
)

print("Native CAD volume:", shape.Volume)
print("Collision solid volume:", exterior.Volume)
print("Collision solid valid:", exterior.isValid())
print("Collision shells:", len(exterior.Shells))

App.closeDocument(doc.Name)

print("SUCCESS: Fixed gripper finalized.")
