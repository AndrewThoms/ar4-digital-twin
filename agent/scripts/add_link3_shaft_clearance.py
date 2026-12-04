"""Add parametric J4 shaft clearance to Link 3."""

import FreeCAD as App
import Mesh
import tomllib

base = "/work/cad/prototypes/link-3-prototype"

with open(
    "/work/agent/prototypes/link-3.toml", "rb"
) as f:
    config = tomllib.load(f)

clearance_start = config["geometry"][
    "shaft_clearance_start_z"
]

doc = App.openDocument(base + ".FCStd")

body = doc.getObject("Body")
prototype = doc.getObject("Prototype")

doc.recompute()

assert doc.getObject("ShaftClearance") is None

original_volume = body.Shape.Volume

# Add the provisional parameter.

prototype.set("A14", "Shaft clearance start Z")
prototype.set("B14", str(clearance_start))
prototype.setAlias("B14", "shaft_clearance_start_z")
prototype.set("C14", "mm")

doc.recompute()

# Create the parametric subtractive feature.

clearance = body.newObject(
    "PartDesign::SubtractiveCylinder",
    "ShaftClearance",
)

clearance.Label = "J4 Shaft Clearance"

clearance.setExpression(
    "Radius",
    "KDB.turret_bore_diameter / 2",
)

clearance.setExpression(
    "Height",
    "Prototype.housing_z - "
    "Prototype.shaft_clearance_start_z",
)

clearance.setExpression(
    "Placement.Base.z",
    "Prototype.shaft_clearance_start_z",
)

doc.recompute()

body.Tip = clearance

doc.recompute()

shape = body.Shape
bb = shape.BoundBox

print("PERMANENT SHAFT CLEARANCE")
print("=" * 60)

print("Clearance radius:", clearance.Radius.Value)
print("Clearance length:", clearance.Height.Value)
print("Clearance start:", clearance.Placement.Base.z)

print("Original volume:", original_volume)
print("Revised volume:", shape.Volume)
print("Material removed:", original_volume - shape.Volume)

print("Valid shape:", shape.isValid())
print("Connected solids:", len(shape.Solids))

bounds = [
    bb.XMin, bb.XMax,
    bb.YMin, bb.YMax,
    bb.ZMin, bb.ZMax,
]

print("Bounding box:", bounds)

assert shape.isValid()
assert len(shape.Solids) == 1

assert abs(
    shape.Volume - 169004.35043090806
) < 0.01

expected_bounds = [
    -27.5, 27.5,
    -26.0, 26.5,
    -27.5, 150.0,
]

assert all(
    abs(a-b) < 0.001
    for a, b in zip(bounds, expected_bounds)
)

print("\nFeature expressions:")

for prop, expression in clearance.ExpressionEngine:
    print(prop, "=", expression)

assert len(clearance.ExpressionEngine) == 3

doc.TurretBore.Visibility = False
clearance.Visibility = True

doc.recompute()
doc.save()

Mesh.export([body], base + ".stl")

App.closeDocument(doc.Name)

print("\nSUCCESS: Parametric clearance feature saved.")
print("Updated FCStd and STL files.")
