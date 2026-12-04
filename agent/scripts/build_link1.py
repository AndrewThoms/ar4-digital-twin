"""Build the provisional Link 1 through FreeCAD MCP."""

import math
import shutil
import json

from pydantic_ai import ModelRetry
from pydantic_ai.usage import UsageLimits
from kdb_tools import config

from twinagent import cad, freecad, solid

from link1_geometry import (
    repo, root, g, refs,
    a, d, alpha,
    spindle_diameter,
    bearing_diameter,
)

prototype_name = "link-1-prototype"

volume = 604897.5
size = [154.2, 209.77, 100.0]

specification = (
    repo / "agent/prototypes/link-1-construction.md"
).read_text()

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
Build the provisional Link 1 structural prototype.

Read:
- links/link-0.md
- links/link-1.md
- joints/j1.md

Construction specification:

{specification}

Grounded references:

{json.dumps(refs, indent=2)}

Grounded values:
- horizontal_offset = {a} mm
- vertical_offset = {d} mm
- axis_twist = {alpha} rad
- spindle_bearing_id = {spindle_diameter} mm
- shoulder_bearing_od = {bearing_diameter} mm

Provisional dimensions:

{json.dumps(g, indent=2)}

IMPORTANT CONSTRUCTION STRATEGY:

Use grouped execute_python MCP calls.

Create one Spreadsheet::Sheet named KDB
with label kDB.

Record grounded references in column A,
values and aliases in column B,
and units in column C.

Create a separate spreadsheet named Prototype
for provisional geometry.

Use the exact parameter names as aliases.

Create one PartDesign Body.

Use these six parametric features in order:

1. PartDesign::AdditiveCylinder
   named Spindle.

   Radius = KDB.spindle_bearing_id / 2
   Height = Prototype.spindle_length

   Rotate 90 degrees about X so the cylinder
   extends along negative Y.

   Placement:
   X = -KDB.horizontal_offset
   Y = KDB.vertical_offset
   Z = 0

2. PartDesign::AdditiveCylinder
   named Platform.

   Radius = Prototype.platform_diameter / 2
   Height = Prototype.platform_thickness

   Same rotation as Spindle.

   Placement:
   X = -KDB.horizontal_offset
   Y = KDB.vertical_offset -
       Prototype.spindle_length
   Z = 0

3. PartDesign::AdditiveBox
   named VerticalSupport.

   Length = Prototype.support_width
   Width = KDB.vertical_offset -
           Prototype.spindle_length -
           Prototype.platform_thickness
   Height = Prototype.support_depth

   Placement:
   X = -KDB.horizontal_offset -
       Prototype.support_width / 2
   Y = 0
   Z = -Prototype.support_depth / 2

4. PartDesign::AdditiveBox
   named ShoulderSupport.

   Length = KDB.horizontal_offset
   Width = Prototype.support_width
   Height = Prototype.support_depth

   Placement:
   X = -KDB.horizontal_offset
   Y = -Prototype.support_width / 2
   Z = -Prototype.support_depth / 2

5. PartDesign::AdditiveCylinder
   named ShoulderHousing.

   Radius = Prototype.housing_outer_diameter / 2
   Height = Prototype.housing_axial_width

   Default positive Z orientation.

   Placement:
   X = 0
   Y = 0
   Z = -Prototype.housing_axial_width / 2

6. PartDesign::SubtractiveCylinder
   named ShoulderOpening.

   Radius = KDB.shoulder_bearing_od / 2
   Height = Prototype.housing_axial_width

   Default positive Z orientation.

   Placement:
   X = 0
   Y = 0
   Z = -Prototype.housing_axial_width / 2

Use setExpression for dimensions and
placement coordinates.

Use the FreeCAD API to inspect properties
if necessary.

Do not replace parametric features with
static Part::Feature objects.

Recompute and verify that every stage
produces one valid connected solid.

Do not modify the specified dimensions
to make validation pass.

Use App.ActiveDocument.

Batch related operations into MCP calls.

Save intermediate checkpoints.

Do not use GUI-only functions.

Expected volume: {volume} mm^3.
Expected XYZ dimensions: {size} mm.
Expected through holes: 1.

The expected volume is an independent
numerical approximation.

Save:
 /work/.home/out/link-1-prototype.FCStd

Export:
 /work/.home/out/link-1-prototype.stl

Return link as:
 prototypes/link-1-prototype.md

Aim to finish within 20 model requests.

This is provisional geometry, not a complete
manufacturer-verified Link 1 assembly.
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
            f"Expected volume is {volume} mm^3."
        )

    if len(part.expected_size_mm) != 3 or any(
        abs(x - y) > 0.01
        for x, y in zip(part.expected_size_mm, size)
    ):
        raise ModelRetry(
            f"Expected XYZ dimensions are {size}."
        )

    if part.expected_through_holes != 1:
        raise ModelRetry("One through hole required.")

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
        expected_through_holes=1,
    )

    problems = cad.mismatches(measured, reference)

    if any(
        abs(x - y) > cad.SIZE_TOLERANCE
        for x, y in zip(measured.size, size)
    ):
        problems.append("Incorrect XYZ orientation.")

    if problems:
        raise ModelRetry("; ".join(problems))

    print("\nIndependent geometry verification passed.")
    print(f"Measured volume: {measured.volume:.3f}")
    print(f"Measured size: {measured.size}")

    return part


result = agent.run_sync(
    "Build the parametric Link 1 prototype "
    "using the grounded joint references and "
    "authorized provisional geometry.",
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

print("\nSUCCESS: Link 1 prototype completed.")
print(f"Files saved in: {destination}")
