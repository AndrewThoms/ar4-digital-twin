"""Independent numerical volume calculation for Link 3."""

import numpy as np

from link3_geometry import (
    spindle_diameter,
    spindle_length,
    spindle_y,
    flange_diameter,
    flange_thickness,
    flange_y,
    support_x,
    support_y,
    support_z,
    support_width,
    support_height,
    support_length,
    housing_od,
    housing_z,
    housing_length,
    bore_diameter,
    clearance_start,
    clearance_length,
    clearance_radius,
    bounds,
    size,
)

rs = spindle_diameter / 2
rf = flange_diameter / 2
rh = housing_od / 2
rb = bore_diameter / 2

xmin, xmax, ymin, ymax, zmin, zmax = bounds


def calculate(step):

    x = np.arange(xmin + step/2, xmax, step)
    y = np.arange(ymin + step/2, ymax, step)
    z = np.arange(zmin + step/2, zmax, step)

    X, Y = np.meshgrid(x, y, indexing="ij")

    count = 0

    for Z in z:

        spindle = (
            (X**2 + Z**2 <= rs**2)
            & (Y >= spindle_y)
            & (Y <= spindle_y + spindle_length)
        )

        flange = (
            (X**2 + Z**2 <= rf**2)
            & (Y >= flange_y)
            & (Y <= flange_y + flange_thickness)
        )

        support = (
            (X >= support_x)
            & (X <= support_x + support_width)
            & (Y >= support_y)
            & (Y <= support_y + support_height)
            & (Z >= support_z)
            & (Z <= support_z + support_length)
        )

        housing = (
            (X**2 + Y**2 <= rh**2)
            & (Z >= housing_z)
            & (Z <= housing_z + housing_length)
        )

        bore = (
            (X**2 + Y**2 <= rb**2)
            & (Z >= housing_z)
            & (Z <= housing_z + housing_length)
        )

        shaft_clearance = (
            (X**2 + Y**2 <= clearance_radius**2)
            & (Z >= clearance_start)
            & (Z <= clearance_start + clearance_length)
        )

        occupied = (
            spindle | flange | support | housing
        ) & ~(bore | shaft_clearance)

        count += np.count_nonzero(occupied)

    return count * step**3


if __name__ == "__main__":

    print("LINK 3 INDEPENDENT VOLUME")
    print("=" * 60)

    previous = None

    for step in [1.0, 0.5, 0.25, 0.125]:

        volume = calculate(step)

        print(f"Grid resolution: {step} mm")
        print(f"Volume: {volume:.3f} mm^3")

        if previous is not None:

            change = abs(volume-previous)/volume*100

            print(
                f"Convergence difference: {change:.4f}%"
            )

        previous = volume

        print()

    print("Expected bounding box:", bounds)
    print("Expected dimensions:", size)

    print(f"Final estimated volume: {volume:.3f} mm^3")

    print("\nSUCCESS: Volume calculation completed.")
