"""Independent Link 4 prototype geometry."""

from pathlib import Path
import math
import tomllib

from twinagent.derive import load_page


repo = Path(__file__).resolve().parents[2]
root = repo / "kdb-test"

cfg = tomllib.loads(
    (repo / "agent/prototypes/link-4-revised.toml").read_text()
)

g = cfg["geometry"]
refs = cfg["references"]


def quantity(name, unit):

    page, key = refs[name].split("#")

    data = load_page(root / page.lstrip("/"))

    q = data["quantities"][key]

    assert q["unit"] == unit, (name, q)

    return float(q["value"])


# Grounded engineering dimensions.

shaft_od = quantity("shaft_outer_diameter", "mm")
shaft_id = quantity("shaft_inner_diameter", "mm")
shaft_wall = quantity("shaft_wall_thickness", "mm")
shaft_length = quantity("shaft_length", "mm")

wrist_offset = quantity("wrist_offset", "mm")
axis_twist = quantity("axis_twist", "rad")

bearing_od = quantity(
    "bearing_30203_outer_diameter", "mm"
)

bearing_width = quantity(
    "bearing_30203_width", "mm"
)

end_bearing_od = quantity(
    "bearing_688z_outer_diameter", "mm"
)

# Pulley dimensions.

pulley_od = g["pulley_outer_diameter"]
pulley_thickness = g["pulley_thickness"]

# Axial layout in frame 3.

pulley_start_z3 = (
    g["turret_end_z3"]
    + g["pulley_axial_clearance"]
)

pulley_end_z3 = (
    pulley_start_z3 + pulley_thickness
)

shaft_end_z3 = (
    pulley_end_z3
    + g["shaft_end_to_pulley_face"]
)

shaft_start_z3 = (
    shaft_end_z3 - shaft_length
)

# Convert frame 3 positions to frame 4.

shaft_ymin = wrist_offset - shaft_end_z3
shaft_ymax = wrist_offset - shaft_start_z3

pulley_ymin = wrist_offset - pulley_end_z3
pulley_ymax = wrist_offset - pulley_start_z3

# J5 housing envelope.

housing_length = g["housing_length"]
housing_width = g["housing_width"]
housing_depth = g["housing_depth"]
housing_wall = g["housing_wall_thickness"]

housing_xmin = -housing_width / 2
housing_xmax = housing_width / 2

housing_ymax = pulley_ymin
housing_ymin = housing_ymax - housing_length

housing_zmin = -housing_depth / 2
housing_zmax = housing_depth / 2

# Internal cavity dimensions.

cavity_width = housing_width - 2 * housing_wall
cavity_length = housing_length - 2 * housing_wall
cavity_depth = housing_depth - 2 * housing_wall

# Bearing support arm.
# Positioned on positive Z side of housing.
# Circular nose centered on J5 axis.

support_width = g["support_width"]
support_thickness = g["support_thickness"]
support_nose_od = g["support_nose_diameter"]

support_xmin = -support_width / 2
support_xmax = support_width / 2

support_ymin = 0.0
support_ymax = (
    housing_ymin + g["support_housing_overlap"]
)

support_length = support_ymax - support_ymin

support_zmin = housing_zmax
support_zmax = support_zmin + support_thickness

# Nominal bearing opening.

support_bore = bearing_od

# Basic dimensional checks.

assert math.isclose(
    shaft_id,
    shaft_od - 2 * shaft_wall,
    abs_tol=1e-6,
)

assert math.isclose(
    shaft_ymax - shaft_ymin,
    shaft_length,
    abs_tol=1e-6,
)

assert math.isclose(
    axis_twist,
    -math.pi / 2,
    abs_tol=1e-6,
)

assert shaft_ymin > housing_ymin
assert shaft_ymin < housing_ymax
assert pulley_od > shaft_od

assert cavity_width > 0
assert cavity_length > 0
assert cavity_depth > 0

assert support_nose_od > support_bore
assert support_thickness >= bearing_width

# Expected absolute bounding box.

bounds = [
    min(
        -shaft_od / 2,
        -pulley_od / 2,
        housing_xmin,
        support_xmin,
        -support_nose_od / 2,
    ),
    max(
        shaft_od / 2,
        pulley_od / 2,
        housing_xmax,
        support_xmax,
        support_nose_od / 2,
    ),
    min(
        shaft_ymin,
        housing_ymin,
        -support_nose_od / 2,
    ),
    shaft_ymax,
    min(
        -shaft_od / 2,
        -pulley_od / 2,
        housing_zmin,
    ),
    max(
        shaft_od / 2,
        pulley_od / 2,
        housing_zmax,
        support_zmax,
    ),
]

size = [
    bounds[1] - bounds[0],
    bounds[3] - bounds[2],
    bounds[5] - bounds[4],
]


if __name__ == "__main__":

    print("REVISED LINK 4 PROTOTYPE GEOMETRY")
    print("=" * 60)

    print("\nSHAFT")
    print("Outer diameter:", shaft_od)
    print("Inner diameter:", shaft_id)
    print("Length:", shaft_length)
    print("Y range:", shaft_ymin, shaft_ymax)

    print("\nPULLEY")
    print("Outer diameter:", pulley_od)
    print("Thickness:", pulley_thickness)
    print("Y range:", pulley_ymin, pulley_ymax)

    print("\nJ5 HOUSING")
    print("X range:", housing_xmin, housing_xmax)
    print("Y range:", housing_ymin, housing_ymax)
    print("Z range:", housing_zmin, housing_zmax)

    print("\nHOUSING CAVITY")
    print("Width:", cavity_width)
    print("Length:", cavity_length)
    print("Depth:", cavity_depth)

    print("\nBEARING SUPPORT")
    print("Length:", support_length)
    print("Width:", support_width)
    print("Thickness:", support_thickness)
    print("Z range:", support_zmin, support_zmax)
    print("Nose diameter:", support_nose_od)
    print("Bearing opening:", support_bore)

    print("\nEXPECTED GEOMETRY")
    print("Bounding box:", bounds)
    print("Dimensions:", size)

    print("\nSUCCESS: Geometry calculation completed.")
