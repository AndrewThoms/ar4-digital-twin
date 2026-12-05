from pathlib import Path
import csv
import subprocess

root = Path.home() / "ar4-reference-sources"
driver = root / "gripper-driver"
servo = root / "arduino-servo"

output = Path(
    "kdb-test/documents/gripper-software-specifications.csv"
)

rows = []

def collect(repo, url, file, key, quantity, value, unit):
    commit = subprocess.check_output(
        ["git", "-C", str(repo), "rev-parse", "HEAD"],
        text=True
    ).strip()

    lines = (repo / file).read_text().splitlines()

    matches = [
        (i, line.strip())
        for i, line in enumerate(lines, 1)
        if key in line
    ]

    if len(matches) != 1:
        raise ValueError((key, matches))

    line_number, text = matches[0]

    rows.append([
        quantity, value, unit, url, commit,
        file, line_number, text
    ])

driver_url = "https://github.com/ycheng517/ar4_ros_driver"
servo_url = "https://github.com/arduino-libraries/Servo"

config = "annin_ar4_driver/config/gripper_driver.yaml"

collect(driver, driver_url, config,
        "closed_servo_angle:", "closed_command_angle", 0, "deg")

collect(driver, driver_url, config,
        "open_servo_angle:", "open_command_angle", 35, "deg")

collect(servo, servo_url, "src/Servo.h",
        "#define MIN_PULSE_WIDTH", "arduino_pulse_min", 544, "us")

collect(servo, servo_url, "src/Servo.h",
        "#define MAX_PULSE_WIDTH", "arduino_pulse_max", 2400, "us")

with output.open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "quantity", "value", "unit", "repository",
        "commit", "file", "line", "source_text"
    ])
    writer.writerows(rows)

print("Saved:", output)
print("Rows:", len(rows))
