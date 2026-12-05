"""Build the AR4 assembly using grounded DH placements."""

import sys
from pathlib import Path

import FreeCAD as App
import numpy as np

sys.path.insert(0, "/opt/conda/Mod/Assembly")

import Assembly
import JointObject

from twin_tools import dh

root = Path("/work/cad")

rows = [
    dh.row(f"joints/j{n}.md")
    for n in range(1, 7)
]

frames = dh.frames(rows, [0.0] * 6)


def placement(transform):

    matrix = App.Matrix()

    transform = transform.copy()
    transform[:3, 3] *= 1000

    for i in range(4):
        for j in range(4):
            setattr(
                matrix,
                f"A{i+1}{j+1}",
                float(transform[i, j])
            )

    return App.Placement(matrix)


doc = App.newDocument("AR4")

# Save before creating external component links.
doc.saveAs(str(root / "ar4.FCStd"))

assembly = doc.addObject(
    "Assembly::AssemblyObject",
    "Assembly"
)

assembly.Type = "Assembly"

group = assembly.newObject(
    "Assembly::JointGroup",
    "Joints"
)

components = []
sources = []


def add_component(name, path, position):

    source = App.openDocument(str(path))
    sources.append(source)

    source.recompute()

    body = next(
        obj for obj in source.Objects
        if obj.TypeId == "PartDesign::Body"
    )

    assert body.Shape.isValid()

    link = assembly.newObject(
        "App::Link",
        name.replace("-", "_")
    )

    link.setLink(body)
    link.Label = name
    link.LinkPlacement = position

    print("Added:", name, position.Base)

    return link


for n in range(7):

    name = "base" if n == 0 else f"link-{n}"

    component = add_component(
        name,
        root / f"{name}.FCStd",
        placement(frames[n])
    )

    components.append(component)


# Fixed gripper housing at Link 6 flange face.

gripper_frame = frames[6].copy()

gripper_frame[:3, 3] += (
    frames[6][:3, :3]
    @ np.array([0.0, 0.0, 0.008])
)

gripper = add_component(
    "gripper-base",
    root / "gripper/gripper-base.FCStd",
    placement(gripper_frame)
)


# Jaws in the fully closed reference configuration.

jaws = []

for n, x in ((1, -0.006), (2, 0.006)):

    jaw_frame = gripper_frame.copy()

    jaw_frame[:3, 3] += (
        gripper_frame[:3, :3]
        @ np.array([x, 0.0, 0.0324])
    )

    name = f"gripper-jaw-{n}"

    jaw = add_component(
        name,
        root / f"gripper/{name}.FCStd",
        placement(jaw_frame)
    )

    jaws.append(jaw)


# Ground the base.

ground = group.newObject(
    "App::FeaturePython",
    "GroundedJoint"
)

JointObject.GroundedJoint(
    ground,
    components[0]
)

ground.Label = "Grounded base"

doc.recompute()

doc.saveAs(str(root / "ar4.FCStd"))

print("\nStructural links:", len(components))
print("Gripper components:", 1 + len(jaws))
print("Assembly saved:", root / "ar4.FCStd")

print("\nSUCCESS: Initial AR4 assembly created.")
