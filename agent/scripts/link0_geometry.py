"""Independent analytical geometry for Link 0."""

from pathlib import Path
import math
import tomllib

from twinagent.derive import load_page

repo = Path(__file__).resolve().parents[2]
root = repo / "kdb-test"

with open(
    repo / "agent/prototypes/link-0.toml", "rb"
) as f:
    config = tomllib.load(f)

g = config["geometry"]
refs = config["references"]

def quantity(reference, unit):
    page, name = reference.split("#")
    data = load_page(root / page.lstrip("/"))
    q = data["quantities"][name]

    assert q["unit"] == unit
    return float(q["value"])

bearing_id = quantity(
    refs["bearing_inner_diameter"], "mm"
)

bearing_od = quantity(
    refs["bearing_outer_diameter"], "mm"
)

bearing_width = quantity(
    refs["bearing_width"], "mm"
)

bearing_count = quantity(
    refs["bearing_count"], "1"
)

hole_count = quantity(
    refs["mounting_hole_count"], "1"
)

fastener_diameter = quantity(
    refs["mounting_fastener_diameter"], "mm"
)

length = g["base_length"]
width = g["base_width"]
thickness = g["base_thickness"]

turret_od = g["turret_outer_diameter"]

turret_height = (
    bearing_count * bearing_width
    - g["platform_clearance"]
)

hole_diameter = (
    fastener_diameter
    + g["mounting_diametral_clearance"]
)

hole_x = length/2 - g["mounting_edge_offset"]
hole_y = width/2 - g["mounting_edge_offset"]

hole_centers = [
    (-hole_x, -hole_y),
    (-hole_x, hole_y),
    (hole_x, -hole_y),
    (hole_x, hole_y),
]

assert hole_count == len(hole_centers)
assert turret_od > bearing_od > bearing_id
assert turret_height > 0

# Verify turret fits entirely on base plate.

cx = g["turret_center_x"]
cy = g["turret_center_y"]

assert abs(cx) + turret_od/2 <= length/2
assert abs(cy) + turret_od/2 <= width/2

# Verify mounting holes do not intersect turret.

for x, y in hole_centers:
    assert math.hypot(x-cx, y-cy) > (
        turret_od/2 + hole_diameter/2
    )

    assert abs(x) + hole_diameter/2 < length/2
    assert abs(y) + hole_diameter/2 < width/2

base_volume = length * width * thickness

turret_volume = (
    math.pi / 4
    * (turret_od**2 - bearing_od**2)
    * turret_height
)

holes_volume = (
    hole_count
    * math.pi / 4
    * hole_diameter**2
    * thickness
)

volume = base_volume + turret_volume - holes_volume

size = [
    length,
    width,
    thickness + turret_height,
]

bounds = [
    -length/2, length/2,
    -width/2, width/2,
    -thickness, turret_height,
]

if __name__ == "__main__":

    print("LINK 0 INDEPENDENT GEOMETRY")
    print("=" * 60)

    print("\nGrounded parameters:")
    print("Bearing ID:", bearing_id)
    print("Bearing OD:", bearing_od)
    print("Bearing width:", bearing_width)
    print("Bearing count:", bearing_count)
    print("Mounting hole count:", hole_count)
    print("Fastener diameter:", fastener_diameter)

    print("\nDerived prototype dimensions:")
    print("Turret height:", turret_height)
    print("Mounting hole diameter:", hole_diameter)
    print("Mounting hole centers:", hole_centers)
    print("Turret wall thickness:",
          (turret_od-bearing_od)/2)

    print("\nFeature volumes (mm^3):")
    print(f"Base plate: {base_volume:.3f}")
    print(f"Turret housing: {turret_volume:.3f}")
    print(f"Mounting holes: -{holes_volume:.3f}")

    print(f"\nExpected total volume: {volume:.6f}")
    print("Expected dimensions:", size)
    print("Expected bounding box:", bounds)
    print("Expected through holes: 4")

    print("\nSUCCESS: Link 0 geometry calculated.")
