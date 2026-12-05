import sys
import FreeCAD as App

sys.path.insert(
    0,
    "/opt/conda/Mod/Assembly"
)

import Assembly
import JointObject

doc = App.newDocument("AssemblyTest")

assembly = doc.addObject(
    "Assembly::AssemblyObject",
    "Assembly"
)

assembly.Type = "Assembly"

group = assembly.newObject(
    "Assembly::JointGroup",
    "Joints"
)

joint = group.newObject(
    "App::FeaturePython",
    "Joint"
)

JointObject.Joint(joint, 1)

joint.Label = "J1"

print("GUI active:", App.GuiUp)
print("Assembly type:", assembly.TypeId)
print("Joint group:", group.TypeId)
print("Joint type:", joint.JointType)
print("Joint properties:", joint.PropertiesList)

App.closeDocument(doc.Name)

print("\nSUCCESS: Native assembly API available.")
