"""Build the provisional Link 2 arm through FreeCAD MCP."""

from pathlib import Path
import math
import shutil
import json

from pydantic_ai import ModelRetry
from pydantic_ai.usage import UsageLimits
from kdb_tools import config

from twinagent import cad, freecad, solid

from link2_geometry import (
    repo, root, g, length, volume, size
)

prototype_name = "link-2-prototype"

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
Build a provisional Link 2 structural arm plate.

Read links/link-2.md and joints/j2.md.

The verified joint separation is {length} mm.

The following dimensions are explicitly authorized
prototype assumptions, not manufacturer specifications:

{json.dumps(g, indent=2)}

Use millimeters throughout.

Coordinate system:
- J3 center is at (0, 0, 0).
- J2 center is at (-{length}, 0, 0).
- Both joint axes are parallel to Z.
- The plate is centered about Z=0.

Create a Spreadsheet::Sheet named KDB
with label kDB.

Record the verified DH length reference in column A,
its value and alias in column B, and unit in column C.

Keep provisional dimensions in a separate spreadsheet
named Prototype, with aliases.

Do not label provisional dimensions as kDB quantities.


IMPORTANT: Use a simple multi-feature construction.

Use grouped execute_python MCP calls instead of
individual spreadsheet and sketch constraint calls.

Create spreadsheets and populate all cells in one call.

Use a single PartDesign Body.

Stage 1:
Create a rectangular sketch extending from
X=-arm_length to X=0 and
Y=-arm_width/2 to Y=arm_width/2.

Pad symmetrically about Z=0 using plate_thickness.

Stage 2:
Create a circular shoulder sketch on the XY plane.
Center X=-arm_length, Y=0.
Diameter=shoulder_diameter.

Create a symmetric additive Pad.
It must overlap and fuse with the rectangular pad.

Stage 3:
Create a circular elbow sketch on the XY plane.
Center X=0, Y=0.
Diameter=elbow_diameter.

Create a symmetric additive Pad.
It must overlap and fuse with the existing solid.

Stage 4:
Create a separate sketch containing the three holes.

Shoulder center: X=-arm_length, Y=0.
Motor center: X=-arm_length+motor_hole_offset, Y=0.
Elbow center: X=0, Y=0.

Bind circle diameters and positions to spreadsheet
expressions.

Create a symmetric pocket through the entire plate.

Requirements:
- Use parametric PartDesign features.
- Do not create a static Part::Feature.
- Use spreadsheet expressions for dimensions.
- Avoid redundant sketch constraints.
- Use simple circle and rectangle constraints.
- Use App.ActiveDocument.
- Recompute after each construction stage.
- Verify one valid solid after each additive pad.
- Save an intermediate checkpoint after each stage.
- Do not use GUI-only functions in headless FreeCAD.
- Do not attempt to rename internal object names.
- Use Constraints[index] for constraint expressions.
- Batch related Python operations into MCP calls.
- Aim to finish within 20 model requests.

Expected volume: {volume:.6f} mm^3.
Expected XYZ dimensions: {size} mm.
Expected through holes: 3.

Save:
 /work/.home/out/link-2-prototype.FCStd

Export:
 /work/.home/out/link-2-prototype.stl

Return link as:
 prototypes/link-2-prototype.md

This is an arm plate prototype, not a complete
Link 2 assembly.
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

    if any(
        abs(a - b) > 0.01
        for a, b in zip(part.expected_size_mm, size)
    ):
        raise ModelRetry(
            f"Expected XYZ dimensions are {size}."
        )

    if part.expected_through_holes != 3:
        raise ModelRetry("Three through holes required.")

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
        expected_through_holes=3,
    )

    problems = cad.mismatches(measured, reference)

    if any(
        abs(a - b) > cad.SIZE_TOLERANCE
        for a, b in zip(measured.size, size)
    ):
        problems.append("Incorrect XYZ orientation.")

    if problems:
        raise ModelRetry("; ".join(problems))

    print("\nIndependent geometry verification passed.")
    print(f"Measured volume: {measured.volume:.3f}")
    print(f"Measured size: {measured.size}")

    return part


result = agent.run_sync(
    "Build the parametric Link 2 arm prototype "
    "using the verified DH length and explicitly "
    "authorized provisional dimensions.",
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

print("\nSUCCESS: Link 2 prototype completed.")
print(f"Files saved in: {destination}")
