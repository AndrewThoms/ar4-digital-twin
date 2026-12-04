from pathlib import Path
import math
import tomllib

from twinagent.derive import load_page

repo = Path(__file__).resolve().parents[2]
root = repo / "kdb-test"

with open(repo / "agent/prototypes/link-1.toml", "rb") as f:
    config = tomllib.load(f)

g = config["geometry"]

def quantity(reference, unit):
    page, name = reference.split("#")
    data = load_page(root / page.lstrip("/"))
    q = data["quantities"][name]

    assert q["unit"] == unit
    return float(q["value"])

refs = config["references"]

a = quantity(refs["horizontal_offset"], "mm")
d = quantity(refs["vertical_offset"], "mm")
alpha = quantity(refs["axis_twist"], "rad")

spindle_diameter = quantity(
    refs["spindle_bearing_id"], "mm"
)

bearing_diameter = quantity(
    refs["shoulder_bearing_od"], "mm"
)

assert math.isclose(alpha, -math.pi/2)

spindle_volume = (
    math.pi / 4
    * spindle_diameter**2
    * g["spindle_length"]
)

platform_volume = (
    math.pi / 4
    * g["platform_diameter"]**2
    * g["platform_thickness"]
)

housing_volume = (
    math.pi / 4
    * (
        g["housing_outer_diameter"]**2
        - bearing_diameter**2
    )
    * g["housing_axial_width"]
)

housing_wall = (
    g["housing_outer_diameter"]
    - bearing_diameter
) / 2

if __name__ == "__main__":
    print("LINK 1 GEOMETRY")
    print("=" * 50)

    print("Grounded parameters:")
    print("Horizontal offset:", a)
    print("Vertical offset:", d)
    print("Axis twist:", math.degrees(alpha))
    print("Spindle nominal diameter:", spindle_diameter)
    print("Bearing nominal diameter:", bearing_diameter)

    print("\nProvisional parameters:")
    for name, value in g.items():
        print(f"{name}: {value}")

    print("\nIndividual feature volumes (mm^3):")
    print(f"Spindle: {spindle_volume:.3f}")
    print(f"Platform: {platform_volume:.3f}")
    print(f"Housing: {housing_volume:.3f}")

    print(f"\nHousing wall thickness: {housing_wall:.3f} mm")

    print("\nJ1 reference point:", [-a, d, 0])
    print("J1 axis:", [0, -1, 0])
    print("J2 reference point:", [0, 0, 0])
    print("J2 axis:", [0, 0, 1])

    print("\nSUCCESS: Geometry inputs loaded.")
