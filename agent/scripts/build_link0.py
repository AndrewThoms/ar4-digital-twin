"""Build the provisional Link 0 through FreeCAD MCP."""

import math
import shutil
import json

from pydantic_ai import ModelRetry
from pydantic_ai.usage import UsageLimits
from kdb_tools import config

from twinagent import cad, freecad, solid

from link0_geometry import (
    repo, root, g, refs,
    bearing_id, bearing_od,
    bearing_width, bearing_count,
    hole_count, fastener_diameter,
    turret_height, hole_diameter,
    hole_centers, volume, size, bounds,
)

prototype_name = "link-0-prototype"

cfg = config.load(repo / "agent/kdb.toml")

tools = freecad.toolset(
    ["docker/run.sh", "twin-blwfish"],
    cwd=str(repo),
)

agent = cad.make_agent(
    config.model_from(cfg),
    tools,
    config.settings_from(cfg),
)

agent.instructions(f"""
Build the provisional Link 0 stationary base.

Read links/link-0.md.

Grounded references:

{json.dumps(refs, indent=2)}

Grounded values:

bearing_inner_diameter = {bearing_id} mm
bearing_outer_diameter = {bearing_od} mm
bearing_width = {bearing_width} mm
bearing_count = {bearing_count}
mounting_hole_count = {hole_count}
mounting_fastener_diameter = {fastener_diameter} mm

Authorized provisional dimensions:

{json.dumps(g, indent=2)}

These provisional dimensions are not verified
manufacturer specifications.

COORDINATE SYSTEM:

Use stationary DH frame 0.
J1 rotation axis is positive Z.
The top of the base plate is Z=0.
The turret is centered on the J1 axis.

SPREADSHEETS:

Create Spreadsheet::Sheet named KDB
with label kDB.

Column A: grounded reference.
Column B: numeric value with alias.
Column C: unit.

Use exact reference parameter names as aliases.

Store counts as dimensionless numeric values.

Create a separate spreadsheet named Prototype
for provisional geometry.

Use exact geometry parameter names as aliases.

Create additional formula cells in Prototype:

turret_height =
KDB.bearing_count * KDB.bearing_width
- platform_clearance

mounting_hole_diameter =
KDB.mounting_fastener_diameter
+ mounting_diametral_clearance

hole_x =
base_length / 2 - mounting_edge_offset

hole_y =
base_width / 2 - mounting_edge_offset

CONSTRUCTION:

Create one PartDesign Body.

Feature 1:
PartDesign::AdditiveBox named BasePlate.

Length = Prototype.base_length
Width = Prototype.base_width
Height = Prototype.base_thickness

Placement.Base.x = -Prototype.base_length / 2
Placement.Base.y = -Prototype.base_width / 2
Placement.Base.z = -Prototype.base_thickness

Feature 2:
PartDesign::AdditiveCylinder named Turret.

Radius = Prototype.turret_outer_diameter / 2
Height = Prototype.turret_height

Placement.Base.x = Prototype.turret_center_x
Placement.Base.y = Prototype.turret_center_y
Placement.Base.z = 0

Cylinder direction is positive Z.

Feature 3:
PartDesign::SubtractiveCylinder named TurretBore.

Radius = KDB.bearing_outer_diameter / 2
Height = Prototype.turret_height

Placement.Base.x = Prototype.turret_center_x
Placement.Base.y = Prototype.turret_center_y
Placement.Base.z = 0

Cylinder direction is positive Z.

The turret bore must not cut through
the base plate.

Features 4 through 7:
Four PartDesign::SubtractiveCylinder features
named MountingHole1 through MountingHole4.

Each cylinder has:

Radius = Prototype.mounting_hole_diameter / 2
Height = Prototype.base_thickness

Placement.Base.z = -Prototype.base_thickness

Use the following X and Y expressions:

MountingHole1:
X = -Prototype.hole_x
Y = -Prototype.hole_y

MountingHole2:
X = -Prototype.hole_x
Y = Prototype.hole_y

MountingHole3:
X = Prototype.hole_x
Y = -Prototype.hole_y

MountingHole4:
X = Prototype.hole_x
Y = Prototype.hole_y

All four cylinders extend along positive Z.

IMPORTANT REQUIREMENTS:

- Use grouped execute_python MCP calls.
- Use App.ActiveDocument.
- Use parametric PartDesign features.
- Do not use static Part::Feature objects.
- Use setExpression for dimensions.
- Use setExpression for placement coordinates.
- Do not merely assign numeric Placement values.
- Keep fixed zero coordinates where appropriate.
- Recompute after each construction stage.
- Verify one valid connected solid.
- Inspect ExpressionEngine for each feature.
- Confirm placement expressions are present.
- Save intermediate checkpoints.
- Do not use GUI-only functions.
- Do not modify specified dimensions to pass validation.

EXPECTED GEOMETRY:

Turret height: {turret_height} mm
Mounting hole diameter: {hole_diameter} mm
Mounting hole centers: {hole_centers}

Expected volume: {volume:.6f} mm^3
Expected XYZ dimensions: {size} mm
Expected absolute bounding box: {bounds}
Expected through holes: 4

The central turret bore is blind.
It is not a fifth through hole.

Save:
 /work/.home/out/link-0-prototype.FCStd

Export:
 /work/.home/out/link-0-prototype.stl

Return link as:
 prototypes/link-0-prototype.md

Aim to finish within 20 model requests.

This is a simplified stationary structural
prototype, not a complete manufacturer-verified
base assembly.
""")


@agent.output_validator
def independent_geometry(part: cad.Part) -> cad.Part:

    if part.link != f"prototypes/{prototype_name}.md":
        raise ModelRetry("Incorrect prototype name.")

    if not math.isclose(
        part.expected_volume_mm3,
        volume,
        rel_tol=0.001,
    ):
        raise ModelRetry(
            f"Expected volume is {volume:.6f} mm^3."
        )

    if len(part.expected_size_mm) != 3 or any(
        abs(x-y) > 0.01
        for x, y in zip(part.expected_size_mm, size)
    ):
        raise ModelRetry(
            f"Expected XYZ dimensions are {size}."
        )

    if part.expected_through_holes != 4:
        raise ModelRetry("Four through holes required.")

    workspace = cad.Workspace(repo, root)

    measured = solid.measure(
        cad.host_path(workspace, part.mesh)
    )

    reference = cad.Part(
        link=part.link,
        fcstd=part.fcstd,
        mesh=part.mesh,
        expected_volume_mm3=volume,
        expected_size_mm=size,
        expected_through_holes=4,
    )

    problems = cad.mismatches(measured, reference)

    if any(
        abs(x-y) > cad.SIZE_TOLERANCE
        for x, y in zip(measured.size, size)
    ):
        problems.append("Incorrect XYZ orientation.")

    if measured.through_holes != 4:
        problems.append("Expected four through holes.")

    if problems:
        raise ModelRetry("; ".join(problems))

    print("\nIndependent geometry verification passed.")
    print(f"Measured volume: {measured.volume:.3f}")
    print(f"Measured size: {measured.size}")

    return part


result = agent.run_sync(
    "Build the parametric Link 0 stationary base "
    "using grounded bearing and mounting references "
    "and explicitly authorized provisional geometry.",
    deps=cad.Workspace(repo, root),
    usage_limits=UsageLimits(request_limit=150),
)

print(result.output.model_dump_json(indent=2))
print(f"Usage: {result.usage}")

destination = repo / "cad/prototypes"
destination.mkdir(parents=True, exist_ok=True)

for suffix in (".FCStd", ".stl"):

    source = repo / "cad" / (
        prototype_name + suffix
    )

    shutil.move(
        str(source),
        str(destination / source.name),
    )

print("\nSUCCESS: Link 0 prototype completed.")
print(f"Files saved in: {destination}")
