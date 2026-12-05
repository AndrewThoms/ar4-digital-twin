"""Independent provisional Link 5 geometry."""

from pathlib import Path
import math
import tomllib

from twinagent.derive import load_page

repo = Path(__file__).resolve().parents[2]
root = repo / "kdb-test"

cfg = tomllib.loads(
    (repo / "agent/prototypes/link-5.toml").read_text()
)

g = cfg["geometry"]
m = cfg["motor_drawing"]
refs = cfg["references"]


def quantity(name, unit):

    page, key = refs[name].split("#")

    data = load_page(root / page.lstrip("/"))
    q = data["quantities"][key]

    assert q["unit"] == unit, (name, q)

    return float(q["value"])


# Grounded dimensions.

bearing_id = quantity("bearing_inner_diameter", "mm")
bearing_od = quantity("bearing_outer_diameter", "mm")
bearing_width = quantity("bearing_width", "mm")

thrust_id = quantity("thrust_inner_diameter", "mm")
thrust_od = quantity("thrust_outer_diameter", "mm")
thrust_stack = quantity("thrust_stack_thickness", "mm")

output_offset = quantity("output_offset", "mm")
axis_twist = quantity("axis_twist", "rad")

# Visually reviewed motor drawing dimensions.

gearbox_od = m["gearbox_diameter"]
gearbox_length = m["gearbox_length"]

motor_width = m["motor_width"]
motor_height = m["motor_height"]
motor_length = m["motor_length"]

rear_length = m["rear_cover_length"]
shaft_length = m["output_shaft_length"]

# Provisional axial placement.

shaft_zmax = output_offset
shaft_zmin = shaft_zmax - shaft_length

gearbox_zmax = shaft_zmin
gearbox_zmin = gearbox_zmax - gearbox_length

motor_zmax = gearbox_zmin
motor_zmin = motor_zmax - motor_length

rear_zmax = motor_zmin
rear_zmin = rear_zmax - rear_length

# Aluminum housing.

housing_od = g["housing_outer_diameter"]

housing_id = (
    gearbox_od + g["gearbox_diametral_clearance"]
)

housing_length = g["housing_length"]

housing_zmax = gearbox_zmax
housing_zmin = housing_zmax - housing_length

housing_wall = (housing_od - housing_id) / 2

# Nominal housing volume before bearing interfaces.

housing_volume = (
    math.pi / 4
    * (housing_od**2 - housing_id**2)
    * housing_length
)

# Basic dimensional checks.

assert math.isclose(
    axis_twist, math.pi / 2, abs_tol=1e-6
)

assert housing_od > housing_id
assert housing_id > gearbox_od
assert housing_length <= gearbox_length

assert housing_zmin < 0 < housing_zmax

assert bearing_od > bearing_id
assert thrust_od > thrust_id


# Housing and gearbox bore.
rh = housing_od / 2
ri = housing_id / 2

# Main bearing post.
rm = bearing_id / 2
main_start = g["main_post_start"]
main_end = g["main_post_end"]

# Pulley post.
rp = g["pulley_post_diameter"] / 2
pulley_start = g["pulley_post_start"]

pulley_end = (
    housing_od / 2
    + g["pulley_post_length"]
)

# Bearing cap and connector.
rc = g["cap_outer_diameter"] / 2

cap_start = main_end + thrust_stack
cap_end = cap_start + g["cap_thickness"]

connector_end = (
    cap_start + g["cap_connection_overlap"]
)

screw_radius = quantity(
    "cap_screw_diameter", "mm"
) / 2

bounds = [
    -max(rh, rc),
    max(rh, rc),
    -pulley_end,
    cap_end,
    min(housing_zmin, -rc),
    max(housing_zmax, rc),
]

size = [
    bounds[1] - bounds[0],
    bounds[3] - bounds[2],
    bounds[5] - bounds[4],
]


if __name__ == "__main__":

    print("LINK 5 INITIAL GEOMETRY")
    print("=" * 65)

    print("\nMOTOR AXIAL LAYOUT")

    for name, start, end in [
        ("Rear cover", rear_zmin, rear_zmax),
        ("Motor body", motor_zmin, motor_zmax),
        ("Gearbox", gearbox_zmin, gearbox_zmax),
        ("Output shaft", shaft_zmin, shaft_zmax),
        ("Housing", housing_zmin, housing_zmax),
    ]:
        print(f"{name:20s} {start:9.3f} {end:9.3f}")

    print("\nHOUSING")
    print("Outer diameter:", housing_od)
    print("Inner diameter:", housing_id)
    print("Wall thickness:", housing_wall)
    print("Length:", housing_length)
    print("Basic volume:", housing_volume)

    print("\nBEARING INTERFACES")
    print("Main bearing ID:", bearing_id)
    print("Main bearing OD:", bearing_od)
    print("Main bearing width:", bearing_width)
    print("Thrust stack:", thrust_stack)

    print("\nSUCCESS: Initial geometry calculated.")
