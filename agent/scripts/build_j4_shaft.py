"""Build the undrilled J4 shaft prototype through FreeCAD MCP."""

from pathlib import Path
import math
import shutil

from pydantic_ai import ModelRetry
from kdb_tools import config

from twinagent import cad, freecad, solid
from twinagent.derive import load_page


repo = Path.cwd().parent.resolve()
root = repo / "kdb-test"

link = "links/link-4.md"
prototype_name = "j4-shaft-prototype"

q = load_page(root / link)["quantities"]

outer = q["shaft_outer_diameter"]["value"]
inner = q["shaft_inner_diameter"]["value"]
length = q["shaft_length"]["value"]

volume = math.pi / 4 * (
    outer**2 - inner**2
) * length

size = [outer, outer, length]

print("Independent kDB reference geometry:")
print(f"Volume: {volume:.3f} mm^3")
print(f"Size: {size}")

cfg = config.load(Path("kdb.toml"))

tools = freecad.toolset(
    ["docker/run.sh", "twin-blwfish"],
    cwd=str(repo),
)

agent = cad.make_agent(
    config.model_from(cfg),
    tools,
    config.settings_from(cfg),
)

agent.instructions(
    """
    Build only the undrilled J4 main shaft prototype.

    Read links/link-4.md using read_page.

    Create a Spreadsheet::Sheet named KDB
    with label kDB.

    Spreadsheet columns:
    A: full kDB quantity reference
    B: numerical value with alias
    C: unit

    Include all four shaft quantities:
    shaft_outer_diameter
    shaft_wall_thickness
    shaft_length
    shaft_inner_diameter

    Use a PartDesign Body containing a sketch
    with two concentric circles centered at
    the origin in the XY plane.

    Bind the circle diameter or radius constraints
    to the spreadsheet aliases using expressions.

    Create a PartDesign Pad along positive Z.
    Bind its Length to KDB.shaft_length.

    The result must be parametric.
    Do not create a static Part::Feature solid.

    Use spreadsheet_operations, sketch_operations
    and partdesign_operations where practical.

    If those tools cannot establish expressions,
    use execute_python through MCP to establish
    the required parametric relationships.

    Recompute the document and verify that the
    resulting shape is valid and contains one solid.

    Do not add radial holes, pulleys or other
    assembly components.

    Save:
    /work/.home/out/j4-shaft-prototype.FCStd

    Export:
    /work/.home/out/j4-shaft-prototype.stl

    Return link as:
    prototypes/j4-shaft-prototype.md

    The axial bore is one through hole.

    Measure the completed solid before returning.
    """
)


@agent.output_validator
def independent_geometry(part: cad.Part) -> cad.Part:

    if part.link != f"prototypes/{prototype_name}.md":
        raise ModelRetry(
            "Use the requested prototype link name."
        )

    if not math.isclose(
        part.expected_volume_mm3,
        volume,
        rel_tol=0.001,
    ):
        raise ModelRetry(
            f"Recalculate expected volume from kDB: "
            f"{volume:.3f} mm^3"
        )

    if any(
        abs(a - b) > 0.01
        for a, b in zip(part.expected_size_mm, size)
    ):
        raise ModelRetry(
            f"Expected XYZ dimensions are {size}"
        )

    if part.expected_through_holes != 1:
        raise ModelRetry(
            "The hollow shaft has one axial bore."
        )

    workspace = cad.Workspace(repo, root)

    mesh = cad.host_path(workspace, part.mesh)

    measured = solid.measure(mesh)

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
        abs(a - b) > cad.SIZE_TOLERANCE
        for a, b in zip(measured.size, size)
    ):
        problems.append(
            "Incorrect XYZ orientation."
        )

    if problems:
        raise ModelRetry("; ".join(problems))

    print("\nIndependent geometry verification passed.")
    print(f"Measured volume: {measured.volume:.3f}")
    print(f"Measured size: {measured.size}")

    return part


result = agent.run_sync(
    "Build the J4 shaft prototype using "
    "the engineering quantities on links/link-4.md.",
    deps=cad.Workspace(repo, root),
)

print(result.output.model_dump_json(indent=2))
print(f"Usage: {result.usage}")

destination = repo / "cad" / "prototypes"
destination.mkdir(parents=True, exist_ok=True)

for suffix in (".FCStd", ".stl"):

    source = repo / "cad" / (
        prototype_name + suffix
    )

    shutil.move(
        str(source),
        str(destination / source.name),
    )

print("\nSUCCESS: Prototype construction completed.")
print(f"Files saved in: {destination}")
