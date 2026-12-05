import sys
import FreeCAD as App

sys.path.insert(
    0,
    "/opt/conda/Mod/Assembly"
)

import Assembly
import JointObject

doc = App.openDocument(
    "/work/cad/ar4.FCStd"
)

doc.recompute()

print("\n=== OPEN DOCUMENTS ===")

for name, source in App.listDocuments().items():
    print(name, source.FileName)

print("\n=== ASSEMBLY OBJECTS ===")

for obj in doc.Objects:

    print(obj.Name, obj.Label, obj.TypeId)

    if obj.TypeId == "App::Link":

        target = obj.LinkedObject

        print("  Target:", target)
        print("  Placement:", obj.LinkPlacement)

        assert target is not None

        shape = obj.Shape

        print("  Valid:", shape.isValid())
        print("  Solids:", len(shape.Solids))
        print("  Volume:", shape.Volume)

        assert shape.isValid()
        assert len(shape.Solids) == 1

links = [
    obj for obj in doc.Objects
    if obj.TypeId == "App::Link"
]

assert len(links) == 10

print("\nSUCCESS: All ten assembly links loaded.")
