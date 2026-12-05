"""Reference geometry for the compact Link 3 prototype."""

from pathlib import Path
import tomllib

from twinagent.derive import load_page

agent_dir = Path(__file__).resolve().parents[1]
repo = agent_dir.parent
root = repo / "kdb-test"

config = tomllib.loads(
    (agent_dir / "prototypes/link-3-revised.toml").read_text()
)

g = config["geometry"]
refs = config["references"]


def quantity(name, unit):

    page_path, key = refs[name].split("#", 1)

    page = load_page(root / page_path.lstrip("/"))

    q = page["quantities"][key]

    assert q["unit"] == unit

    return float(q["value"])


spindle_diameter = quantity("spindle_diameter", "mm")
bore_diameter = quantity("turret_bore_diameter", "mm")

housing_length = (
    quantity("turret_bearing_width", "mm")
    * quantity("turret_bearing_count", "1")
    + g["housing_axial_allowance"]
)

housing_z = (
    g["housing_center_z"] - housing_length / 2
)

plate_near = (
    g["plate_lateral_offset"]
    - g["plate_interface_thickness"] / 2
)

plate_far = (
    g["plate_lateral_offset"]
    + g["plate_interface_thickness"] / 2
)

flange_y = (
    plate_near
    - g["flange_clearance"]
    - g["flange_thickness"]
)

spindle_y = (
    plate_far
    - g["spindle_end_clearance"]
    - g["spindle_length"]
)

bore_z = housing_z - g["bore_axial_extension"]

bore_length = (
    housing_length + 2 * g["bore_axial_extension"]
)

housing_radius = g["housing_outer_diameter"] / 2
flange_radius = g["flange_diameter"] / 2

bounds = [
    -max(housing_radius, flange_radius),
    max(housing_radius, flange_radius),
    -housing_radius,
    spindle_y + g["spindle_length"],
    min(housing_z, -flange_radius),
    max(housing_z + housing_length, flange_radius),
]

size = [
    bounds[1] - bounds[0],
    bounds[3] - bounds[2],
    bounds[5] - bounds[4],
]

# Reference from the previously verified temporary solid.
volume = 93716.83795465485

if __name__ == "__main__":

    print("REVISED LINK 3 REFERENCE GEOMETRY")
    print("=" * 65)

    print("Spindle diameter:", spindle_diameter)
    print("Spindle start Y:", spindle_y)
    print("Flange start Y:", flange_y)
    print("Housing length:", housing_length)
    print("Housing start Z:", housing_z)
    print("Bore diameter:", bore_diameter)
    print("Bore start Z:", bore_z)
    print("Bore length:", bore_length)
    print("Reference volume:", volume)
    print("Bounding box:", bounds)
    print("XYZ size:", size)

    print("SUCCESS: Revised reference geometry calculated.")
