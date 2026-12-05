import FreeCAD as App
import math

path = "/work/.home/out/gripper-base.FCStd"

doc = App.openDocument(path)
doc.recompute()

print("\n=== DOCUMENT OBJECTS ===")

for obj in doc.Objects:
    print(obj.Name, obj.Label, obj.TypeId)

bodies = [
    obj for obj in doc.Objects
    if obj.TypeId == "PartDesign::Body"
]

assert len(bodies) == 1, "Expected one PartDesign Body"

body = bodies[0]
shape = body.Shape

print("\n=== GEOMETRY ===")

assert not shape.isNull(), "Empty shape"

bb = shape.BoundBox

print("Valid:", shape.isValid())
print("Solids:", len(shape.Solids))
print("Shells:", len(shape.Shells))
print("Volume:", shape.Volume)

print("Size:", [
    bb.XLength,
    bb.YLength,
    bb.ZLength
])

print("Bounds:", [
    bb.XMin, bb.XMax,
    bb.YMin, bb.YMax,
    bb.ZMin, bb.ZMax
])

expected = 38505.162672

error = abs(shape.Volume - expected) / expected * 100

print("Volume error (%):", error)

print("\n=== PARAMETRIC EXPRESSIONS ===")

count = 0

for obj in doc.Objects:
    expressions = getattr(obj, "ExpressionEngine", [])

    for prop, expression in expressions:
        print(obj.Name, prop, "=", expression)
        count += 1

print("Total expressions:", count)

print("\n=== VERIFICATION ===")

checks = {
    "Valid shape": shape.isValid(),
    "Single solid": len(shape.Solids) == 1,
    "Correct volume": error < 0.1,
    "Correct X size": abs(bb.XLength - 72) < 0.01,
    "Correct Y size": abs(bb.YLength - 43.547321) < 0.01,
    "Correct Z size": abs(bb.ZLength - 32.4) < 0.01,
    "Correct origin": (
        abs(bb.XMin + 36) < 0.01
        and abs(bb.YMin + 21.7736605) < 0.01
        and abs(bb.ZMin) < 0.01
    ),
    "Expressions present": count > 0
}

for name, passed in checks.items():
    print("PASS" if passed else "FAIL", name)

print(
    "\nPassed:",
    sum(checks.values()),
    "/",
    len(checks)
)

App.closeDocument(doc.Name)
