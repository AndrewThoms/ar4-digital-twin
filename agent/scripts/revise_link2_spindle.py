"""Add the provisional J2 spindle assembly to Link 2."""

from pathlib import Path
import math
import tomllib

import FreeCAD as App
import Mesh

repo = Path("/work")

config = tomllib.loads(
    (repo / "agent/prototypes/link-2.toml").read_text()
)

g = config["geometry"]

source = (
    repo / "cad/prototypes/link-2-offset-prototype.FCStd"
)

destination = (
    repo / "cad/prototypes/link-2-assembly-prototype.FCStd"
)

doc = App.openDocument(str(source))

body = doc.getObject("Body")
prototype = doc.getObject("Prototype")
kdb = doc.getObject("KDB")

assert body is not None
assert prototype is not None
assert kdb is not None


def add_quantity(sheet, name, value, reference=None):

    row = 1

    while any(
        sheet.getContents(f"{column}{row}")
        for column in ["A", "B", "C"]
    ):
        row += 1

    sheet.set(f"A{row}", reference or name)
    sheet.set(f"B{row}", str(value))
    sheet.setAlias(f"B{row}", name)
    sheet.set(f"C{row}", "mm")


# Load grounded engineering quantities directly from kDB.

import yaml

def read_quantity(reference):

    page_path, name = reference.split("#", 1)

    path = repo / "kdb-test" / page_path.lstrip("/")

    frontmatter = path.read_text().split("---", 2)[1]

    page = yaml.safe_load(frontmatter)

    quantity = page["quantities"][name]

    assert quantity["unit"] == "mm"

    return float(quantity["value"])


for name in [
    "spindle_diameter",
    "gearbox_shaft_diameter",
]:

    reference = config["references"][name]
    value = read_quantity(reference)

    add_quantity(kdb, name, value, reference)

    print(f"kDB: {name} = {value} mm")
    print(f"     {reference}")

# Provisional engineering dimensions.

for name in [
    "spindle_start_z",
    "flange_diameter",
    "flange_thickness",
    "flange_plate_overlap",
    "tension_ring_diameter",
    "tension_ring_thickness",
]:
    add_quantity(prototype, name, g[name])


# Derived geometry in the Body's local coordinates.

add_quantity(
    prototype,
    "spindle_local_z",
    "=spindle_start_z-plate_lateral_offset"
)

add_quantity(
    prototype,
    "spindle_length",
    "=plate_thickness/2-spindle_local_z"
)

add_quantity(
    prototype,
    "flange_local_z",
    "=-plate_thickness/2+flange_plate_overlap-flange_thickness"
)

add_quantity(
    prototype,
    "ring_local_z",
    "=spindle_local_z-tension_ring_thickness"
)

add_quantity(
    prototype,
    "bore_length",
    "=spindle_length+tension_ring_thickness"
)

doc.recompute()


def cylinder(name, kind, radius, height, z):

    feature = body.newObject(kind, name)

    feature.setExpression("Radius", radius)
    feature.setExpression("Height", height)

    feature.setExpression(
        "Placement.Base.x",
        "-KDB.arm_length"
    )

    feature.setExpression(
        "Placement.Base.z",
        z
    )

    doc.recompute()

    assert not feature.Shape.isNull(), name
    assert feature.Shape.isValid(), name

    print(
        f"{name}: "
        f"volume={feature.Shape.Volume:.3f}, "
        f"solids={len(feature.Shape.Solids)}"
    )

    return feature


print("PARAMETRIC LINK 2 SPINDLE CONSTRUCTION")
print("=" * 65)

spindle = cylinder(
    "J2Spindle",
    "PartDesign::AdditiveCylinder",
    "KDB.spindle_diameter / 2",
    "Prototype.spindle_length",
    "Prototype.spindle_local_z"
)

flange = cylinder(
    "J2Flange",
    "PartDesign::AdditiveCylinder",
    "Prototype.flange_diameter / 2",
    "Prototype.flange_thickness",
    "Prototype.flange_local_z"
)

ring = cylinder(
    "J2TensionRing",
    "PartDesign::AdditiveCylinder",
    "Prototype.tension_ring_diameter / 2",
    "Prototype.tension_ring_thickness",
    "Prototype.ring_local_z"
)

bore = cylinder(
    "J2MotorBore",
    "PartDesign::SubtractiveCylinder",
    "KDB.gearbox_shaft_diameter / 2",
    "Prototype.bore_length",
    "Prototype.ring_local_z"
)

doc.recompute()

shape = body.Shape
bb = shape.BoundBox

print("\nFINAL GEOMETRY")
print("=" * 65)

print("Volume:", shape.Volume)
print("Valid:", shape.isValid())
print("Solids:", len(shape.Solids))

print("X:", bb.XMin, bb.XMax)
print("Y:", bb.YMin, bb.YMax)
print("Z:", bb.ZMin, bb.ZMax)

assert shape.isValid()
assert len(shape.Solids) == 1

assert math.isclose(
    shape.Volume,
    300365.163,
    abs_tol=0.1
)

assert abs(bb.ZMin - (-30.0)) < 0.001
assert abs(bb.ZMax - 41.0) < 0.001

doc.saveAs(str(destination))

Mesh.export(
    [body],
    str(destination.with_suffix(".stl"))
)

print("\nSaved:", destination)
print("Saved:", destination.with_suffix(".stl"))

App.closeDocument(doc.Name)

print("SUCCESS: Parametric spindle assembly created.")
