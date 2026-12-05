"""AR4 digital twin constructed from our FreeCAD geometry and kDB."""

from pathlib import Path

import numpy as np
import trimesh
import warp as wp
import newton

from twin_tools import dh
from twin_tools.kdb import si


ROOT = Path(__file__).resolve().parents[1]
CAD = ROOT / "cad"

ALUMINUM = "materials/aluminum.md"
PETG = "materials/petg.md"
GRIPPER = "grippers/gripper.md"

# Dimensions from our simplified CAD construction.
# These are provisional geometric design parameters, in metres.
GRIPPER_MOUNT_Z = 0.008
JAW_REST_X = 0.006
JAW_REST_Z = 0.0324
FINGER_START_Z = 0.006
FINGER_HEIGHT = 0.02535


def pose(matrix):
    """Convert a homogeneous matrix to a Warp transform."""

    rotation = wp.quat_from_matrix(
        wp.mat33(
            *[float(x) for x in matrix[:3, :3].flatten()]
        )
    )

    position = tuple(
        float(x) for x in matrix[:3, 3]
    )

    return wp.transform(position, rotation)


def translation(x=0.0, y=0.0, z=0.0):
    """Create a translation-only transform."""

    return wp.transform(
        (x, y, z),
        wp.quat_identity()
    )


def load_mesh(relative_path):
    """Load our STL geometry and convert mm to m."""

    path = CAD / relative_path

    if not path.is_file():
        raise FileNotFoundError(path)

    mesh = trimesh.load(
        str(path),
        force="mesh",
        process=True
    )

    if not mesh.is_watertight:
        raise ValueError(f"Non-watertight mesh: {path}")

    vertices = np.asarray(
        mesh.vertices * 0.001,
        dtype=np.float32
    )

    indices = np.asarray(
        mesh.faces,
        dtype=np.int32
    ).flatten()

    return newton.Mesh(
        vertices=vertices,
        indices=indices,
        compute_inertia=True,
        is_solid=True
    )


def add_mesh_body(
    builder,
    label,
    relative_path,
    xform,
    material
):
    """Create a rigid body using CAD geometry and kDB density."""

    body = builder.add_link(
        xform=xform,
        label=label
    )

    cfg = newton.ModelBuilder.ShapeConfig(
        density=si(material, "density"),
        mu=0.8
    )

    builder.add_shape_mesh(
        body,
        mesh=load_mesh(relative_path),
        cfg=cfg,
        label=f"{label}_mesh"
    )

    return body


def add_gripper(builder, parent, mount):
    """Add the same gripper to the arm or to the world."""

    parent_world = (
        builder.body_q[parent]
        if parent >= 0
        else wp.transform_identity()
    )

    base_world = wp.transform_multiply(
        parent_world,
        mount
    )

    base = add_mesh_body(
        builder,
        "gripper_base",
        "gripper/gripper-base.stl",
        base_world,
        PETG
    )

    builder.add_joint_fixed(
        parent,
        base,
        parent_xform=mount,
        label="gripper_mount"
    )

    for n, side in ((1, -1.0), (2, 1.0)):

        rest = translation(
            x=side * JAW_REST_X,
            z=JAW_REST_Z
        )

        jaw_world = wp.transform_multiply(
            base_world,
            rest
        )

        jaw = add_mesh_body(
            builder,
            f"jaw{n}",
            f"gripper/gripper-jaw-{n}.stl",
            jaw_world,
            PETG
        )

        builder.add_joint_prismatic(
            base,
            jaw,
            parent_xform=rest,
            axis=(side, 0.0, 0.0),
            limit_lower=0.0,
            limit_upper=si(GRIPPER, "jaw_stroke"),
            effort_limit=si(GRIPPER, "jaw_force"),
            velocity_limit=si(GRIPPER, "jaw_speed"),
            label=f"JAW{n}"
        )

    # Midpoint of the opposing finger contact surfaces.
    grasp_z = (
        JAW_REST_Z
        + FINGER_START_Z
        + FINGER_HEIGHT / 2
    )

    return wp.transform_multiply(
        base_world,
        translation(z=grasp_z)
    )


def build(builder: newton.ModelBuilder) -> None:
    """Construct the complete six-axis AR4 digital twin."""

    pages = [
        f"joints/j{n}.md"
        for n in range(1, 7)
    ]

    rows = [
        dh.row(page)
        for page in pages
    ]

    frames = dh.frames(
        rows,
        [0.0] * 6
    )

    base = add_mesh_body(
        builder,
        "base",
        "base.stl",
        pose(frames[0]),
        ALUMINUM
    )

    builder.add_joint_fixed(
        -1,
        base,
        label="base_fixed"
    )

    parent = base

    for n in range(1, 7):

        page = pages[n - 1]

        child = add_mesh_body(
            builder,
            f"link-{n}",
            f"link-{n}.stl",
            pose(frames[n]),
            ALUMINUM
        )

        child_connector = (
            np.linalg.inv(frames[n])
            @ frames[n - 1]
        )

        builder.add_joint_revolute(
            parent,
            child,
            parent_xform=wp.transform_identity(),
            child_xform=pose(child_connector),
            axis=(0.0, 0.0, 1.0),
            limit_lower=si(page, "lower_limit"),
            limit_upper=si(page, "upper_limit"),
            effort_limit=si(page, "effort_limit"),
            velocity_limit=si(page, "velocity_limit"),
            label=f"J{n}"
        )

        parent = child

    add_gripper(
        builder,
        parent,
        translation(z=GRIPPER_MOUNT_Z)
    )

    builder.add_articulation(
        list(range(builder.joint_count)),
        label="AR4"
    )


def build_gripper(builder: newton.ModelBuilder):
    """Construct the standalone gripper for twin-check."""

    grasp = add_gripper(
        builder,
        -1,
        wp.transform_identity()
    )

    builder.add_articulation(
        list(range(builder.joint_count)),
        label="AR4_gripper"
    )

    return grasp
