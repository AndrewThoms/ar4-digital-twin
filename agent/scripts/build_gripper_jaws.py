"""Build both simplified gripper jaws through FreeCAD MCP."""

from pathlib import Path
import math
import shutil

from pydantic_ai import UsageLimits
from kdb_tools import config
from twinagent import cad, freecad, solid

repo = Path(__file__).resolve().parents[2]
root = repo / "kdb-test"

cfg = config.load(repo / "agent/kdb.toml")

volume = 12 * 20 * 6 + 8 * 20 * 25.35
size = [12.0, 20.0, 31.35]

destination = repo / "cad/prototypes"
destination.mkdir(parents=True, exist_ok=True)

for jaw in (1, 2):

    name = f"gripper-jaw-{jaw}"

    finger_x = (
        "-Prototype.block_x / 2"
        if jaw == 1 else
        "Prototype.block_x / 2 - Prototype.finger_x"
    )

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
Build simplified gripper Jaw {jaw}.

Read grippers/gripper.md.

Use grouped execute_python MCP calls.
Do not use sketches, pads or pockets.
Create one PartDesign Body with two AdditiveBox
primitives using body.newObject().

Create spreadsheet KDB labeled kDB.

A1 = /grippers/gripper.md#jaw{jaw}_size_z
B1 = 31.35
B1 alias = jaw_height
C1 = mm

A2 = /grippers/gripper.md#jaw_stroke
B2 = 14.5
B2 alias = jaw_stroke
C2 = mm

Create spreadsheet Prototype with aliases:

block_x = 12
block_y = 20
block_z = 6
finger_x = 8
finger_height = KDB.jaw_height - block_z

Use sheet.set() and sheet.setAlias().
Use a spreadsheet formula for finger_height.

Feature 1: MountingBlock
Type: PartDesign::AdditiveBox

Length = Prototype.block_x
Width = Prototype.block_y
Height = Prototype.block_z

Placement.Base.x = -Prototype.block_x / 2
Placement.Base.y = -Prototype.block_y / 2
Placement.Base.z = 0

Feature 2: Finger
Type: PartDesign::AdditiveBox

Length = Prototype.finger_x
Width = Prototype.block_y
Height = Prototype.finger_height

Placement.Base.x = {finger_x}
Placement.Base.y = -Prototype.block_y / 2
Placement.Base.z = Prototype.block_z

Use setExpression() for dimensions and placements.

Recompute after each feature.
Verify valid shape and one connected solid.

Expected volume: {volume} mm^3.
Expected XYZ size: {size} mm.
Expected through holes: 0.

Expected bounds:
X: -6 to 6
Y: -10 to 10
Z: 0 to 31.35

Save native CAD immediately after verification.

Save:
    /work/.home/out/{name}.FCStd

Export only the final Body:
    /work/.home/out/{name}.stl

Return Part output with:
    link = prototypes/{name}.md

Do not import STEP geometry.
Do not use GUI functions.
Do not create temporary mesh objects.
Do not change dimensions to pass validation.

Aim to finish within 15 model requests.
"""

    print("\nBuilding:", name)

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

    mesh = repo / "cad" / (name + ".stl")
    measured = solid.measure(mesh)

    assert measured.closed
    assert measured.pieces == 1

    assert math.isclose(
        measured.volume,
        volume,
        rel_tol=0.01
    )

    for suffix in (".FCStd", ".stl"):
        source = repo / "cad" / (name + suffix)
        assert source.exists(), source
        shutil.move(
            str(source),
            str(destination / source.name)
        )

    print("SUCCESS:", name)

print("\nSUCCESS: Both gripper jaws completed.")
