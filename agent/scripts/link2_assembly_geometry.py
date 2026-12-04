"""Independent reference geometry for revised Link 2."""

import math
import tomllib

from twinagent.derive import load_page

from link2_geometry import (
    repo, root, g, length, volume, size
)

config = tomllib.loads(
    (repo / "agent/prototypes/link-2.toml").read_text()
)


def quantity(name):

    reference = config["references"][name]

    page_path, key = reference.split("#", 1)

    page = load_page(root / page_path.lstrip("/"))

    q = page["quantities"][key]

    assert q["unit"] == "mm"

    return float(q["value"])


offset = g["plate_lateral_offset"]
thickness = g["plate_thickness"]

plate_near = offset - thickness / 2
plate_far = offset + thickness / 2

spindle_radius = quantity("spindle_diameter") / 2
bore_radius = quantity("gearbox_shaft_diameter") / 2

spindle_length = plate_far - g["spindle_start_z"]

flange_radius = g["flange_diameter"] / 2
flange_thickness = g["flange_thickness"]
overlap = g["flange_plate_overlap"]

ring_radius = g["tension_ring_diameter"] / 2
ring_thickness = g["tension_ring_thickness"]

# Preconditions for the simplified analytical model.

assert math.isclose(
    spindle_radius * 2,
    g["shoulder_hole_diameter"]
)

assert 0 < overlap < flange_thickness
assert overlap <= thickness
assert bore_radius < spindle_radius
assert flange_radius >= spindle_radius
assert flange_radius <= g["shoulder_diameter"] / 2

assert (
    flange_radius + g["motor_hole_diameter"] / 2
    <= g["motor_hole_offset"]
)

spindle_volume = (
    math.pi * spindle_radius**2 * spindle_length
)

flange_added_volume = (
    math.pi
    * (flange_radius**2 - spindle_radius**2)
    * (flange_thickness - overlap)
)

ring_volume = (
    math.pi * ring_radius**2 * ring_thickness
)

bore_volume = (
    math.pi * bore_radius**2
    * (spindle_length + ring_thickness)
)

assembly_volume = (
    volume
    + spindle_volume
    + flange_added_volume
    + ring_volume
    - bore_volume
)

zmin = g["spindle_start_z"] - ring_thickness
zmax = plate_far

assembly_size = [
    size[0],
    size[1],
    zmax - zmin,
]

if __name__ == "__main__":

    print("LINK 2 ASSEMBLY REFERENCE GEOMETRY")
    print("=" * 65)

    print(f"Plate volume: {volume:.6f}")
    print(f"Spindle volume: {spindle_volume:.6f}")
    print(f"Flange addition: {flange_added_volume:.6f}")
    print(f"Tension ring: {ring_volume:.6f}")
    print(f"Bore removal: {bore_volume:.6f}")

    print(f"Assembly volume: {assembly_volume:.6f}")
    print("Assembly size:", assembly_size)
    print("Z minimum:", zmin)
    print("Z maximum:", zmax)
    print("Expected through holes: 3")
