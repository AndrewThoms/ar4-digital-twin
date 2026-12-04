"""Test a provisional shaft clearance cut in Link 3."""

import FreeCAD as App
import Part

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

housing = doc3.getObject("TurretHousing")
bore = doc3.getObject("TurretBore")

housing_start = housing.Placement.Base.z
housing_length = housing.Height.Value

housing_center = (
    housing_start + housing_length / 2
)

shaft_length = shaft.BoundBox.ZLength

shaft_start = (
    housing_center - shaft_length / 2
)

shaft.translate(
    App.Vector(
        0,
        0,
        shaft_start - shaft.BoundBox.ZMin,
    )
)

clearance_radius = bore.Radius.Value

clearance_start = 60.0

clearance_length = (
    housing_start - clearance_start
)

assert clearance_length > 0

print("J4 SUPPORT CLEARANCE STUDY")
print("=" * 60)

print("Clearance radius:", clearance_radius)
print("Clearance start:", clearance_start)
print("Clearance length:", clearance_length)

cutter = Part.makeCylinder(
    clearance_radius,
    clearance_length,
    App.Vector(0, 0, clearance_start),
    App.Vector(0, 0, 1),
)

original_overlap = link3.common(shaft).Volume

revised = link3.cut(cutter).removeSplitter()

revised_overlap = revised.common(shaft).Volume

removed_volume = link3.Volume - revised.Volume

distance = revised.distToShape(shaft)[0]

print("\nGEOMETRY RESULTS")
print("=" * 60)

print("Original volume:", link3.Volume)
print("Revised volume:", revised.Volume)
print("Material removed:", removed_volume)

print(
    "Material removed (%):",
    removed_volume / link3.Volume * 100,
)

print("Valid revised shape:", revised.isValid())
print("Connected solids:", len(revised.Solids))

print("\nCLEARANCE RESULTS")
print("=" * 60)

print("Original overlap:", original_overlap)
print("Revised overlap:", revised_overlap)
print("Minimum separation:", distance)

assert revised.isValid()
assert len(revised.Solids) == 1
assert revised_overlap < 0.001
assert distance > 0

App.closeDocument(doc4.Name)
App.closeDocument(doc3.Name)

print("\nSUCCESS: Proposed clearance feature passed.")
print("Original CAD files remain unchanged.")
