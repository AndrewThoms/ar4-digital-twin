"""Build simplified Link 6 using the Pydantic AI CAD agent."""

from pathlib import Path
import math
import shutil

from pydantic_ai import UsageLimits
from kdb_tools import config
from twinagent import cad, freecad

repo = Path(__file__).resolve().parents[2]
root = repo / "kdb-test"

name = "link-6-prototype"

volume = (
    60 * 32 * 8
    + math.pi * (10**2 - 4**2) * 16
)

size = [60.0, 32.0, 24.0]

construction = (
    repo / "agent/prototypes/link-6-construction.md"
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

prompt = f"""
Build the Link 6 prototype.

{construction}

Read links/link-6.md and joints/j6.md.

Expected volume: {volume:.9f} mm^3.
Expected size: {size} mm.
Expected through holes: 0.

Use grouped Python execution through FreeCAD MCP
to minimize requests and tool calls.

Create:
    /work/.home/out/{name}.FCStd
    /work/.home/out/{name}.stl

Return the Part output with:
    link = prototypes/{name}.md

Aim to complete within 20 model requests.
"""

result = agent.run_sync(
    prompt,
    deps=cad.Workspace(repo, root),
    usage_limits=UsageLimits(request_limit=80),
)

print(result.output.model_dump_json(indent=2))
print("Usage:", result.usage)

part = result.output

assert math.isclose(
    part.expected_volume_mm3,
    volume,
    rel_tol=0.001,
)

assert all(
    abs(a-b) < 0.01
    for a, b in zip(
        sorted(part.expected_size_mm),
        sorted(size),
    )
)

destination = repo / "cad/prototypes"
destination.mkdir(parents=True, exist_ok=True)

for extension in (".FCStd", ".stl"):

    source = repo / "cad" / (name + extension)

    assert source.exists(), source

    shutil.move(
        str(source),
        str(destination / source.name),
    )

print("SUCCESS: Link 6 prototype completed.")
