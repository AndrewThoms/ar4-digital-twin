"""Independent numerical volume calculation for Link 4."""

import numpy as np

from link4_revised_geometry import *

rs = shaft_od / 2
ri = shaft_id / 2
rp = pulley_od / 2
rn = support_nose_od / 2
rb = support_bore / 2

xmin, xmax, ymin, ymax, zmin, zmax = bounds


def calculate(step):

    x = np.arange(xmin + step/2, xmax, step)
    y = np.arange(ymin + step/2, ymax, step)
    z = np.arange(zmin + step/2, zmax, step)

    X, Y = np.meshgrid(x, y, indexing="ij")

    count = 0

    for Z in z:

        # J4 shaft outer cylinder.
        shaft = (
            (X**2 + Z**2 <= rs**2)
            & (Y >= shaft_ymin)
            & (Y <= shaft_ymax)
        )

        # Simplified timing pulley.
        pulley = (
            (X**2 + Z**2 <= rp**2)
            & (Y >= pulley_ymin)
            & (Y <= pulley_ymax)
        )

        # J5 housing outer envelope.
        housing = (
            (X >= housing_xmin)
            & (X <= housing_xmax)
            & (Y >= housing_ymin)
            & (Y <= housing_ymax)
            & (Z >= housing_zmin)
            & (Z <= housing_zmax)
        )

        # Internal housing cavity.
        cavity = (
            (X >= housing_xmin + housing_wall)
            & (X <= housing_xmax - housing_wall)
            & (Y >= housing_ymin + housing_wall)
            & (Y <= housing_ymax - housing_wall)
            & (Z >= housing_zmin + housing_wall)
            & (Z <= housing_zmax - housing_wall)
        )

        # Main bearing support arm.
        support = (
            (X >= support_xmin)
            & (X <= support_xmax)
            & (Y >= support_ymin)
            & (Y <= support_ymax)
            & (Z >= support_zmin)
            & (Z <= support_zmax)
        )

        # Rounded bearing support nose.
        nose = (
            (X**2 + Y**2 <= rn**2)
            & (Z >= support_zmin)
            & (Z <= support_zmax)
        )

        # Continuous hollow shaft.
        shaft_bore = (
            (X**2 + Z**2 <= ri**2)
            & (Y >= shaft_ymin)
            & (Y <= shaft_ymax)
        )

        # Nominal 30203 bearing opening.
        bearing_opening = (
            (X**2 + Y**2 <= rb**2)
            & (Z >= support_zmin)
            & (Z <= support_zmax)
        )

        # Remove housing cavity while retaining
        # the inserted shaft.

        occupied = (
            shaft
            | pulley
            | (housing & ~cavity)
            | support
            | nose
        )

        occupied = (
            occupied
            & ~shaft_bore
            & ~bearing_opening
        )

        count += np.count_nonzero(occupied)

    return count * step**3


if __name__ == "__main__":

    print("LINK 4 INDEPENDENT VOLUME")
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
