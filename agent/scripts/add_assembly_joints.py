"""Add native FreeCAD joints using DH coordinate frames."""

import sys
import FreeCAD as App

sys.path.insert(0, "/opt/conda/Mod/Assembly")

import Assembly
import JointObject

doc = App.openDocument("/work/cad/ar4.FCStd")

assembly = doc.getObject("Assembly")
group = doc.getObject("Joints")

components = [doc.getObject("base")] + [
    doc.getObject(f"link_{n}")
    for n in range(1, 7)
]

gripper = doc.getObject("gripper_base")

jaws = [
    doc.getObject("gripper_jaw_1"),
    doc.getObject("gripper_jaw_2")
]

assert all(components)
assert gripper is not None
assert all(jaws)

doc.recompute()

before = {
    obj.Name: App.Placement(obj.LinkPlacement)
    for obj in components + [gripper] + jaws
}


def add_joint(name, kind, parent, child, world):

    assert doc.getObject(name) is None

    joint = group.newObject(
        "App::FeaturePython",
        name
    )

    JointObject.Joint(joint, kind)

    joint.Label = name

    # Preserve explicitly calculated connector placements.
    joint.Detach1 = True
    joint.Detach2 = True

    joint.Reference1 = (parent, [""])
    joint.Reference2 = (child, [""])

    joint.Placement1 = (
        parent.LinkPlacement.inverse() * world
    )

    joint.Placement2 = (
        child.LinkPlacement.inverse() * world
    )

    print("\nCreated:", name)
    print("Type:", joint.JointType)
    print("Parent:", parent.Label)
    print("Child:", child.Label)
    print("World origin:", world.Base)
    print(
        "World axis:",
        world.Rotation.multVec(App.Vector(0, 0, 1))
    )

    return joint


# Revolute joints: standard DH joint n rotates
# around the Z axis of frame n-1.

for n in range(1, 7):

    parent = components[n - 1]
    child = components[n]

    world = App.Placement(parent.LinkPlacement)

    add_joint(
        f"J{n}",
        1,
        parent,
        child,
        world
    )


# Fixed connection between Link 6 and gripper.

add_joint(
    "GripperFixed",
    0,
    components[6],
    gripper,
    App.Placement(gripper.LinkPlacement)
)


# Slider joints along opposing gripper-local X axes.

for n, direction in ((1, -1), (2, 1)):

    jaw = jaws[n - 1]

    axis = gripper.LinkPlacement.Rotation.multVec(
        App.Vector(direction, 0, 0)
    )

    rotation = App.Rotation(
        App.Vector(0, 0, 1),
        axis
    )

    world = App.Placement(
        jaw.LinkPlacement.Base,
        rotation
    )

    add_joint(
        f"JAW{n}",
        3,
        gripper,
        jaw,
        world
    )


doc.recompute()

print("\n=== VERIFY JOINTS ===")

names = [f"J{n}" for n in range(1, 7)]
names += ["GripperFixed", "JAW1", "JAW2"]

for name in names:

    joint = doc.getObject(name)

    assert joint is not None
    assert joint.isValid(), name

    print(name, joint.JointType, "VALID")


print("\n=== VERIFY COMPONENT PLACEMENTS ===")

for obj in components + [gripper] + jaws:

    previous = before[obj.Name]
    current = obj.LinkPlacement

    distance = (
        previous.Base - current.Base
    ).Length

    angle = (
        previous.Rotation.inverted()
        * current.Rotation
    ).Angle

    assert distance < 1e-6, obj.Label
    assert min(angle, abs(angle - 6.283185307179586)) < 1e-8

    print(obj.Label, "UNCHANGED")


doc.save()

print("\nSUCCESS: Nine articulated connections saved.")
