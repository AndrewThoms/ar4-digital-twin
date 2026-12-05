"""Bind revised Link 3 placements to spreadsheet expressions."""

import FreeCAD as App
import Mesh

path = "/work/cad/prototypes/link-3-revised-prototype"

doc = App.openDocument(path + ".FCStd")

body = doc.getObject("Body")

original_volume = body.Shape.Volume

bindings = [
    (
        "TurretHousing",
        "Placement.Base.z",
        "Prototype.housing_z"
    ),
    (
        "J3Flange",
        "Placement.Base.y",
        "Prototype.flange_y"
    ),
    (
        "J3Spindle",
        "Placement.Base.y",
        "Prototype.spindle_y"
    ),
    (
        "TurretBore",
        "Placement.Base.z",
        "Prototype.bore_z"
    ),
]

print("REPAIRING PLACEMENT EXPRESSIONS")
print("=" * 65)

for name, prop, expression in bindings:

    obj = doc.getObject(name)

    assert obj is not None, name

    obj.setExpression(prop, expression)

    print(f"{name}.{prop} = {expression}")

doc.recompute()

shape = body.Shape

assert shape.isValid()
assert len(shape.Solids) == 1

assert abs(shape.Volume - original_volume) < 0.1

print("\nGEOMETRY AFTER REPAIR")
print("=" * 65)

print("Original volume:", original_volume)
print("Revised volume:", shape.Volume)
print("Valid:", shape.isValid())
print("Solids:", len(shape.Solids))

doc.save()

Mesh.export([body], path + ".stl")

print("\nSUCCESS: Placement expressions repaired.")
print("FCStd and STL files updated.")

App.closeDocument(doc.Name)
