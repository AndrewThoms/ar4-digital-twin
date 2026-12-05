"""Independent numerical volume calculation for Link 5."""

import numpy as np

from link5_geometry import *

def calculate(step):

    xmin, xmax, ymin, ymax, zmin, zmax = bounds

    x = np.arange(xmin + step/2, xmax, step)
    y = np.arange(ymin + step/2, ymax, step)
    z = np.arange(zmin + step/2, zmax, step)

    X, Y = np.meshgrid(x, y, indexing="ij")

    count = 0

    for Z in z:

        housing_outer = (
            (X**2 + Y**2 <= rh**2)
            & (Z >= housing_zmin)
            & (Z <= housing_zmax)
        )

        gearbox_bore = (
            (X**2 + Y**2 <= ri**2)
            & (Z >= housing_zmin)
            & (Z <= housing_zmax)
        )

        main_post = (
            (X**2 + Z**2 <= rm**2)
            & (Y >= main_start)
            & (Y <= main_end)
        )

        pulley_post = (
            (X**2 + Z**2 <= rp**2)
            & (Y >= -pulley_end)
            & (Y <= -pulley_start)
        )

        connector = (
            (X**2 + Z**2 <= rm**2)
            & (Y >= main_end)
            & (Y <= connector_end)
        )

        cap = (
            (X**2 + Z**2 <= rc**2)
            & (Y >= cap_start)
            & (Y <= cap_end)
        )

        screw_hole = (
            (X**2 + Z**2 <= screw_radius**2)
            & (Y >= cap_start)
            & (Y <= cap_end)
        )

        occupied = (
            housing_outer
            | main_post
            | pulley_post
        )

        occupied = occupied & ~gearbox_bore

        occupied = (
            occupied | connector | cap
        )

        occupied = occupied & ~screw_hole

        count += np.count_nonzero(occupied)

    return count * step**3


if __name__ == "__main__":

    print("LINK 5 INDEPENDENT VOLUME")
    print("=" * 65)

    previous = None

    for step in [1.0, 0.5, 0.25, 0.125]:

        volume = calculate(step)

        print(f"\nGrid resolution: {step} mm")
        print(f"Volume: {volume:.3f} mm^3")

        if previous is not None:

            change = abs(volume-previous)/volume*100

            print(f"Convergence difference: {change:.4f}%")

        previous = volume

    reference = 48256.86434757046

    error = abs(volume-reference)/reference*100

    print("\nExpected bounds:", bounds)
    print("Expected dimensions:", size)

    print(f"Independent volume: {volume:.3f}")
    print(f"Temporary solid volume: {reference:.3f}")
    print(f"Volume difference: {error:.4f}%")

    assert error < 1.0

    print("\nSUCCESS: Independent volume validation passed.")
