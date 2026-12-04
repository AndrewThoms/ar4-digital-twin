import numpy as np

from link1_geometry import (
    a, d, g,
    spindle_diameter,
    bearing_diameter,
)

rs = spindle_diameter / 2
rp = g["platform_diameter"] / 2
rh = g["housing_outer_diameter"] / 2
rb = bearing_diameter / 2

ls = g["spindle_length"]
tp = g["platform_thickness"]

w = g["support_width"]
depth = g["support_depth"]
hw = g["housing_axial_width"]

platform_top = d - ls
platform_bottom = platform_top - tp

xmin = min(-a-rp, -a-w/2, -rh, -a-rs)
xmax = max(-a+rp, -a+w/2, rh, -a+rs)

ymin = min(-rh, -w/2)
ymax = d

zmax = max(rs, rp, depth/2, hw/2)

def calculate(step):
    x = np.arange(xmin+step/2, xmax, step)
    y = np.arange(ymin+step/2, ymax, step)
    z = np.arange(-zmax+step/2, zmax, step)

    X, Y = np.meshgrid(x, y, indexing="ij")

    count = 0

    for Z in z:

        spindle = (
            ((X+a)**2 + Z**2 <= rs**2)
            & (Y >= platform_top)
            & (Y <= d)
        )

        platform = (
            ((X+a)**2 + Z**2 <= rp**2)
            & (Y >= platform_bottom)
            & (Y <= platform_top)
        )

        vertical = (
            (abs(X+a) <= w/2)
            & (Y >= 0)
            & (Y <= platform_bottom)
            & (abs(Z) <= depth/2)
        )

        shoulder = (
            (X >= -a)
            & (X <= 0)
            & (abs(Y) <= w/2)
            & (abs(Z) <= depth/2)
        )

        housing = (
            (X**2 + Y**2 <= rh**2)
            & (abs(Z) <= hw/2)
        )

        opening = (
            (X**2 + Y**2 <= rb**2)
            & (abs(Z) <= hw/2)
        )

        occupied = (
            spindle | platform | vertical
            | shoulder | housing
        ) & ~opening

        count += np.count_nonzero(occupied)

    return count * step**3

if __name__ == "__main__":
    print("LINK 1 INDEPENDENT VOLUME")
    print("=" * 50)

    previous = None

    for step in [1.0, 0.5, 0.25]:
        volume = calculate(step)

        print(f"Grid resolution: {step} mm")
        print(f"Volume: {volume:.3f} mm^3")

        if previous is not None:
            change = abs(volume-previous)/volume*100
            print(f"Convergence difference: {change:.4f}%")

        previous = volume
        print()

    print("Expected bounding box:")
    print("X:", xmin, xmax)
    print("Y:", ymin, ymax)
    print("Z:", -zmax, zmax)

    print("Expected dimensions:")
    print([xmax-xmin, ymax-ymin, 2*zmax])

    print("\nSUCCESS: Volume calculation completed.")
