"""Independent reference geometry for Link 2."""

from pathlib import Path
import math
import tomllib

from twinagent.derive import load_page

agent_dir = Path(__file__).resolve().parents[1]
repo = agent_dir.parent
root = repo / "kdb-test"

with open(agent_dir / "prototypes/link-2.toml", "rb") as f:
    g = tomllib.load(f)["geometry"]

joint = load_page(root / "joints/j2.md")

length = joint["quantities"]["dh_a"]["value"]

assert joint["quantities"]["dh_a"]["unit"] == "mm"

width = g["arm_width"]
thickness = g["plate_thickness"]

r1 = g["shoulder_diameter"] / 2
r2 = g["elbow_diameter"] / 2

h = width / 2

assert r1 > h
assert math.isclose(r2, h)

# Shoulder circle intersection with straight sides.
s = math.sqrt(r1**2 - h**2)

# Remove the right circular cap.
cap = r1**2 * math.acos(s / r1) - s * h

shoulder_area = math.pi * r1**2 - cap

straight_area = (length - s) * width

elbow_area = math.pi * r2**2 / 2

outer_area = (
    shoulder_area
    + straight_area
    + elbow_area
)

hole_area = sum(
    math.pi * (g[name] / 2)**2
    for name in [
        "shoulder_hole_diameter",
        "motor_hole_diameter",
        "elbow_hole_diameter",
    ]
)

net_area = outer_area - hole_area

volume = net_area * thickness

size = [
    length + r1 + r2,
    2 * r1,
    thickness,
]

if __name__ == "__main__":

    print("Link 2 prototype reference geometry")
    print(f"Joint separation: {length:.3f} mm")
    print(f"Outer area: {outer_area:.3f} mm^2")
    print(f"Hole area: {hole_area:.3f} mm^2")
    print(f"Net area: {net_area:.3f} mm^2")
    print(f"Volume: {volume:.3f} mm^3")
    print(f"Bounding box: {size} mm")
    print("Through holes: 3")
    print("J2 center:", [-length, 0, 0])
    print("J3 center:", [0, 0, 0])
    print("SUCCESS: Reference geometry calculated.")
