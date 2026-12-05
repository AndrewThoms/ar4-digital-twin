"""Build the provisional Link 5 through FreeCAD MCP."""

import math
import shutil
import json

from pydantic_ai import ModelRetry
from pydantic_ai.usage import UsageLimits
from kdb_tools import config

from twinagent import cad, freecad, solid

from link5_geometry import (
    repo, root, g, m, refs, quantity,
)

from link5_geometry import size, bounds

prototype_name = "link-5-prototype"

# Independent numerical volume estimate.
volume = 48269.758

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
    repo / "agent/prototypes/link-5-construction.md"
).read_text()

features = [
    "HousingOuter",
    "MainBearingPost",
    "PulleyPost",
    "GearboxBore",
    "CapConnector",
    "BearingCap",
    "CapScrewOpening",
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
Build the provisional Link 5 structural prototype.

Read links/link-5.md and relevant referenced pages.

GROUNDED ENGINEERING QUANTITIES:

{json.dumps(grounded, indent=2)}

VISUALLY REVIEWED MOTOR DRAWING DIMENSIONS:

{json.dumps(m, indent=2)}

These motor dimensions are not yet formally
grounded in the kDB.

AUTHORIZED PROVISIONAL DIMENSIONS:

{json.dumps(g, indent=2)}

These are not verified manufacturer specifications.

CONSTRUCTION SPECIFICATION:

{construction}

IMPORTANT IMPLEMENTATION REQUIREMENTS:

- Use grouped execute_python MCP calls.
- Use App.ActiveDocument.
- Create one PartDesign Body.
- Create all seven specified features.
- Follow the exact construction sequence.
- Use parametric PartDesign primitives.
- Do not use static Part::Feature objects.
- Create KDB, MotorDrawing and Prototype spreadsheets.
- Keep grounded and provisional quantities separate.
- Use exact parameter names as spreadsheet aliases.
- Store length values consistently in millimeters.
- Bind dimensions using setExpression.
- Bind variable placements using setExpression.
- Create derived spreadsheet parameters as formulas.
- Do not hardcode derived feature positions.

- HousingOuter and GearboxBore extend along positive Z.
- MainBearingPost extends along positive Y.
- PulleyPost extends along negative Y.
- CapConnector, BearingCap and CapScrewOpening
  extend along positive Y.
- Positive Y requires rotation of -90 degrees about X.
- Negative Y requires rotation of +90 degrees about X.

- Cut GearboxBore after creating both bearing posts.
- CapConnector must overlap BearingCap by 2 mm.
- CapScrewOpening must not extend through the connector.
- Keep the J5 axis centered at X=0 and Z=0.
- Keep the J6 axis centered at X=0 and Y=0.
- Preserve the standard DH frame 5 origin.

- Recompute after each construction stage.
- Verify each feature remains valid.
- Verify one connected solid.
- Inspect ExpressionEngine for each feature.
- Confirm variable placement expressions exist.
- Save intermediate checkpoints.
- Do not use GUI-only functions.
- Do not change dimensions to pass validation.

EXPECTED GEOMETRY:

Expected volume: {volume:.6f} mm^3
Expected XYZ dimensions: {size} mm
Expected absolute bounding box: {bounds}

The volume is an independent numerical estimate.

The gearbox bore is one through hole.
The cap screw opening is blind.

Determine the actual mesh through-hole count.

Save:
 /work/.home/out/link-5-prototype.FCStd

Export:
 /work/.home/out/link-5-prototype.stl

Return link as:
 prototypes/link-5-prototype.md

Aim to finish within 35 model requests.

This is a simplified structural prototype,
not a manufacturer-verified Link 5 assembly.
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
    "Build the parametric Link 5 structural prototype "
    "using grounded bearing and DH references and "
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

print("\nSUCCESS: Link 5 prototype completed.")
print(f"Files saved in: {destination}")
