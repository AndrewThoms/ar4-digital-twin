"""Build the provisional Link 3 through FreeCAD MCP."""

import math
import shutil
import json

from pydantic_ai import ModelRetry
from pydantic_ai.usage import UsageLimits
from kdb_tools import config

from twinagent import cad, freecad, solid

from link3_geometry import (
    repo, root, g, refs,
    quantity,
    size, bounds,
    housing_length,
    housing_z,
    clearance_start,
    clearance_length,
    clearance_radius,
    flange_y,
    spindle_y,
)

prototype_name = "link-3-prototype"

# Independent numerical volume estimate.
volume = 169002.750

units = {
    "spindle_diameter": "mm",
    "j3_bearing_outer_diameter": "mm",
    "j3_bearing_width": "mm",
    "shaft_diameter": "mm",
    "turret_bore_diameter": "mm",
    "turret_bearing_width": "mm",
    "turret_bearing_count": "1",
    "axis_twist": "rad",
    "wrist_offset": "mm",
}

grounded = {
    name: {
        "reference": refs[name],
        "value": quantity(name, unit),
        "unit": unit,
    }
    for name, unit in units.items()
}

construction = (
    repo / "agent/prototypes/link-3-construction.md"
).read_text()

for feature in [
    "Spindle",
    "Flange",
    "Support",
    "TurretHousing",
    "TurretBore",
    "ShaftClearance",
]:
    assert feature in construction, feature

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
Build the provisional Link 3 structural prototype.

Read links/link-3.md and relevant referenced pages.

GROUNDED ENGINEERING QUANTITIES:

{json.dumps(grounded, indent=2)}

AUTHORIZED PROVISIONAL DIMENSIONS:

{json.dumps(g, indent=2)}

These provisional dimensions are not verified
manufacturer specifications.

CONSTRUCTION SPECIFICATION:

{construction}

IMPORTANT IMPLEMENTATION REQUIREMENTS:

- Use grouped execute_python MCP calls.
- Use App.ActiveDocument.
- Create one PartDesign Body.
- Use parametric PartDesign primitives.
- Do not use static Part::Feature objects.
- Use exact spreadsheet parameter names as aliases.
- Store length values consistently in millimeters.
- Store bearing count as a dimensionless number.
- Use setExpression for dimensions.
- Use setExpression for variable placements.
- Keep fixed zero coordinates where appropriate.
- Rotate Spindle and Flange by -90 degrees about X.
- Their extrusion direction must be positive Y.
- TurretHousing, TurretBore and ShaftClearance
  extend along positive Z.
- Create all six specified PartDesign features.
- Create ShaftClearance after TurretBore.
- Bind ShaftClearance Radius, Height and
  Placement.Base.z to spreadsheet expressions.
- Use Prototype.shaft_clearance_start_z
  for the clearance starting position.
- Ensure ShaftClearance ends exactly at
  the turret housing starting position.
- Recompute after each construction stage.
- Verify that each feature remains valid.
- Verify one connected solid.
- Inspect ExpressionEngine for each feature.
- Confirm variable placement expressions are present.
- Save intermediate checkpoints.
- Do not use GUI-only functions.
- Do not change dimensions to pass validation.

EXPECTED GEOMETRY:

Flange start Y: {flange_y} mm
Spindle start Y: {spindle_y} mm
Housing start Z: {housing_z} mm
Housing length: {housing_length} mm
Clearance start Z: {clearance_start} mm
Clearance length: {clearance_length} mm
Clearance radius: {clearance_radius} mm

Expected volume: {volume:.6f} mm^3
Expected XYZ dimensions: {size} mm
Expected absolute bounding box: {bounds}
Expected through holes: 1

The volume is an independent numerical estimate.

Save:
 /work/.home/out/link-3-prototype.FCStd

Export:
 /work/.home/out/link-3-prototype.stl

Return link as:
 prototypes/link-3-prototype.md

Aim to finish within 25 model requests.

This is a simplified structural prototype,
not a manufacturer-verified Link 3 assembly.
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
        abs(x-y) > cad.SIZE_TOLERANCE
        for x, y in zip(measured.size, size)
    ):
        problems.append("Incorrect XYZ orientation.")

    if measured.through_holes != 1:
        problems.append("Expected one through hole.")

    if problems:
        raise ModelRetry("; ".join(problems))

    error = abs(measured.volume-volume)/volume*100

    print("\nIndependent geometry verification passed.")
    print(f"Measured volume: {measured.volume:.3f}")
    print(f"Measured size: {measured.size}")
    print(f"Volume difference: {error:.4f}%")

    return part


result = agent.run_sync(
    "Build the parametric Link 3 structural prototype "
    "using grounded bearing references and explicitly "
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

print("\nSUCCESS: Link 3 prototype completed.")
print(f"Files saved in: {destination}")
