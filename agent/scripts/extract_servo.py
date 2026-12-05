"""Extract original DS3225 manufacturer specifications."""

import sys

sys.argv.extend(["--manual-only", "--petg-only"])

from extract_gripper import extract

extract(
    "ds3225-servo-datasheet.pdf",
    [1, 2],
    """
    Extract quantities for entity Gripper.
    Use page_type Gripper.

    Extract:
    servo_mass: g
    servo_gear_ratio: 1
    servo_stall_torque: kg cm
    servo_no_load_time: s
    servo_no_load_angle: deg
    servo_stall_current: A
    servo_pulse_min: us
    servo_pulse_max: us

    Use only the 5V electrical specification column.
    The no-load time is per 60 degrees.
    The mass and gear ratio are on PDF page 1.
    Electrical and pulse specifications are on page 2.

    Use unique exact quotations.
    Use table labels when required.
    Do not derive additional quantities.
    """,
    "servo_extraction.json",
)
