"""Build the simplified fixed gripper using FreeCAD MCP."""

from pathlib import Path
import math
import shutil

from pydantic_ai import UsageLimits
from kdb_tools import config
from twinagent import cad, freecad

repo = Path(__file__).resolve().parents[2]
root = repo / "kdb-test"

name = "gripper-base"

volume = (
    60 * 37.8 * 26.4
    - 54 * 31.8 * 23.4
    + 72 * 43.547321 * 6
)

size = [72, 43.547321, 32.4]

construction = (
    repo / "agent/prototypes/gripper-base-construction.md"
).read_text()

cfg = config.load(repo / "agent/kdb.toml")

tools = freecad.toolset(
    ["docker/run.sh", "twin-blwfish"],
    cwd=str(repo)
)

agent = cad.make_agent(
    config.model_from(cfg),
    tools,
    config.settings_from(cfg)
)

prompt = f"""
Build the fixed gripper prototype.

{construction}

Expected volume: {volume:.9f} mm^3.
Expected size: {size} mm.
Expected through holes: 0.


MANDATORY IMPLEMENTATION:

Use grouped execute_python MCP calls.

Create the two spreadsheets in one Python call.

Create the three PartDesign primitives using:
    body.newObject("PartDesign::AdditiveBox", name)
    body.newObject("PartDesign::SubtractiveBox", name)

Do not use sketches, pads or pockets.

Bind Length, Width, Height and variable placements
using setExpression().

Recompute and verify each feature before proceeding.

Use Shape.isValid() and Shape.Solids.
Use BoundBox.XMin and BoundBox.XMax.
Use ExpressionEngine to inspect expressions.

Save the native document immediately after
the final solid passes geometry verification.

Export only the final Body, not intermediate features.

An enclosed internal cavity is intentional.
Do not remove it to satisfy mesh validation.

Avoid unnecessary introspection and repeated
spreadsheet operations.

Aim to finish within 15 model requests.


Create:
    /work/.home/out/{name}.FCStd
    /work/.home/out/{name}.stl

Return Part output with:
    link = prototypes/{name}.md
"""

print("Expected volume:", volume)
print("Expected size:", size)

result = agent.run_sync(
    prompt,
    deps=cad.Workspace(repo, root),
    usage_limits=UsageLimits(request_limit=35)
)

print(result.output.model_dump_json(indent=2))
print("Usage:", result.usage)

assert math.isclose(
    result.output.expected_volume_mm3,
    volume,
    rel_tol=0.001
)

destination = repo / "cad/prototypes"
destination.mkdir(parents=True, exist_ok=True)

for extension in (".FCStd", ".stl"):
    source = repo / "cad" / (name + extension)
    assert source.exists(), source
    shutil.move(str(source), str(destination / source.name))

print("SUCCESS: Fixed gripper prototype completed.")
