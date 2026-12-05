"""Build the provisional Link 4 through FreeCAD MCP."""

import math
import shutil
import json

from pydantic_ai import ModelRetry
from pydantic_ai.usage import UsageLimits
from kdb_tools import config

from twinagent import cad, freecad, solid

from link4_revised_geometry import (
    repo, root, g, refs,
    quantity,
    size, bounds,
    shaft_ymin, shaft_ymax,
    pulley_ymin, pulley_ymax,
    housing_ymin, housing_ymax,
    support_zmin, support_zmax,
)

prototype_name = "link-4-revised-prototype"

# Independent numerical volume estimate.
volume = 187573.828

units = {
    name: "rad" if name == "axis_twist" else "mm"
    for name in refs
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
    repo / "agent/prototypes/link-4-revised-construction.md"
).read_text()

features = [
    "HousingOuter",
    "HousingCavity",
    "ShaftOuter",
    "PulleyOuter",
    "ShaftBore",
    "SupportArm",
    "SupportNose",
    "BearingOpening",
]

for feature in features:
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
Build the provisional Link 4 structural prototype.

Read links/link-4.md and relevant referenced pages.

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
- Create all eight specified features.
- Follow the exact construction sequence.
- Use parametric PartDesign primitives.
- Do not use static Part::Feature objects.
- Use exact spreadsheet parameter names as aliases.
- Store length values consistently in millimeters.
- Bind dimensions using setExpression.
- Bind variable placements using setExpression.
- Create derived spreadsheet parameters as formulas.
- Do not hardcode derived feature positions.
- Define Prototype.support_length as a formula:
  housing_ymin + support_housing_overlap.
- Bind SupportArm.Width to Prototype.support_length.
- SupportArm must start at Y=0.
- The expected support length is 87.13 mm.
- Do not extend SupportArm to housing_ymax.
- Explicitly bind Placement.Base.x, y and z
  wherever the coordinate depends on a parameter.
- Inspect all placement expressions before saving.
- Expected housing Y range is 72.13 to 172.13 mm.
- Expected shaft Y range is 146.83 to 263.13 mm.

- Rotate ShaftOuter, PulleyOuter and ShaftBore
  by positive 90 degrees about X.
- Their extrusion direction must be negative Y.
- SupportNose and BearingOpening extend along
  positive Z.
- Create HousingCavity before ShaftOuter.
- Preserve the shaft material inside the cavity.
- Keep BearingOpening centered on the J5 axis.
- Recompute after each construction stage.
- Verify each feature remains valid.
- Verify one connected solid.
- Inspect ExpressionEngine for each feature.
- Confirm variable placement expressions exist.
- Save intermediate checkpoints.
- Do not use GUI-only functions.
- Do not change dimensions to pass validation.

EXPECTED GEOMETRY:

Shaft Y range: {shaft_ymin} to {shaft_ymax}
Pulley Y range: {pulley_ymin} to {pulley_ymax}
Housing Y range: {housing_ymin} to {housing_ymax}
Support Z range: {support_zmin} to {support_zmax}

Expected volume: {volume:.6f} mm^3
Expected XYZ dimensions: {size} mm
Expected absolute bounding box: {bounds}

The volume is an independent numerical estimate.

Determine the actual mesh through-hole count.
Do not assume that the shaft cavity is classified
as a conventional through hole.

Save:
 /work/.home/out/link-4-revised-prototype.FCStd

Export:
 /work/.home/out/link-4-revised-prototype.stl

Return link as:
 prototypes/link-4-revised-prototype.md

Aim to finish within 35 model requests.

This is a simplified structural prototype,
not a manufacturer-verified Link 4 assembly.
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

    workspace = cad.Workspace(repo, root)

    measured = solid.measure(
        cad.host_path(workspace, part.mesh)
    )

    problems = []

    if not measured.closed:
        problems.append("Mesh is not closed.")

    if measured.pieces != 1:
        problems.append("Expected one connected mesh.")

    error = abs(measured.volume-volume)/volume*100

    if error > cad.VOLUME_TOLERANCE * 100:
        problems.append(
            f"Volume difference too large: {error:.4f}%"
        )

    if any(
        abs(x-y) > cad.SIZE_TOLERANCE
        for x, y in zip(measured.size, size)
    ):
        problems.append("Incorrect XYZ dimensions.")

    if problems:
        raise ModelRetry("; ".join(problems))

    print("\nIndependent geometry verification passed.")
    print(f"Measured volume: {measured.volume:.3f}")
    print(f"Measured size: {measured.size}")
    print(f"Volume difference: {error:.4f}%")
    print(f"Closed mesh: {measured.closed}")
    print(f"Connected pieces: {measured.pieces}")
    print(f"Detected through holes: {measured.through_holes}")

    return part


result = agent.run_sync(
    "Build the parametric Link 4 structural prototype "
    "using grounded shaft and bearing references and "
    "explicitly authorized provisional geometry.",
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

print("\nSUCCESS: Link 4 prototype completed.")
print(f"Files saved in: {destination}")
