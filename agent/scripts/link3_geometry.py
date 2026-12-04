"""Independent Link 3 prototype geometry."""

from pathlib import Path
import math
import tomllib

from twinagent.derive import load_page


repo = Path(__file__).resolve().parents[2]
root = repo / "kdb-test"

cfg = tomllib.loads(
    (repo / "agent/prototypes/link-3.toml").read_text()
)

g = cfg["geometry"]
refs = cfg["references"]


def quantity(name, unit):

    reference = refs[name]

    page, key = reference.split("#")

    data = load_page(root / page.lstrip("/"))

    q = data["quantities"][key]

    assert q["unit"] == unit, (name, q)

    return float(q["value"])


spindle_diameter = quantity(
    "spindle_diameter", "mm"
)

shaft_diameter = quantity(
    "shaft_diameter", "mm"
)

bore_diameter = quantity(
    "turret_bore_diameter", "mm"
)

bearing_width = quantity(
    "turret_bearing_width", "mm"
)

bearing_count = quantity(
    "turret_bearing_count", "1"
)

spindle_length = g["spindle_length"]

flange_diameter = g["flange_diameter"]
flange_thickness = g["flange_thickness"]

housing_od = g["housing_outer_diameter"]

housing_length = (
    bearing_count * bearing_width
    + g["housing_axial_allowance"]
)

housing_center_z = g["housing_center_z"]

housing_z = (
    housing_center_z - housing_length / 2
)

flange_y = (
    g["plate_interface_thickness"] / 2
    + g["flange_clearance"]
)

spindle_y = flange_y - spindle_length

support_width = g["support_width"]
support_height = g["support_height"]

# Support lies outside the Link 2 plate.
# It overlaps both flange and turret.

support_x = -support_width / 2
support_y = flange_y
support_z = 0.0

support_length = housing_center_z

housing_wall = (
    housing_od - bore_diameter
) / 2

# J4 shaft support clearance.

clearance_start = g["shaft_clearance_start_z"]
clearance_length = housing_z - clearance_start
clearance_radius = bore_diameter / 2

assert clearance_start >= 0
assert clearance_length > 0

assert housing_wall > 0
assert bore_diameter > shaft_diameter
assert spindle_y < 0
assert flange_y > g["plate_interface_thickness"] / 2

bounds = [
    -max(flange_diameter / 2, housing_od / 2),
    max(flange_diameter / 2, housing_od / 2),

    min(spindle_y, -housing_od / 2),
    max(
        flange_y + flange_thickness,
        support_y + support_height,
        housing_od / 2,
    ),

    -flange_diameter / 2,
    housing_z + housing_length,
]

size = [
    bounds[1] - bounds[0],
    bounds[3] - bounds[2],
    bounds[5] - bounds[4],
]


if __name__ == "__main__":

    print("LINK 3 PROTOTYPE GEOMETRY")
    print("=" * 60)

    print("Spindle diameter:", spindle_diameter)
    print("Spindle start Y:", spindle_y)
    print("Spindle end Y:", flange_y)

    print("Flange start Y:", flange_y)
    print("Flange end Y:", flange_y + flange_thickness)

    print("Support origin:",
          (support_x, support_y, support_z))

    print("Support dimensions:",
          (support_width, support_height, support_length))

    print("Housing outer diameter:", housing_od)
    print("Housing bore diameter:", bore_diameter)
    print("Housing length:", housing_length)
    print("Housing start Z:", housing_z)
    print("Housing wall thickness:", housing_wall)

    print("Clearance start Z:", clearance_start)
    print("Clearance length:", clearance_length)
    print("Clearance radius:", clearance_radius)

    print("Expected bounds:", bounds)
    print("Expected size:", size)
