from pathlib import Path
import math
import yaml

root = Path(__file__).resolve().parents[2] / "kdb-test"
path = root / "grippers/gripper.md"

_, metadata, body = path.read_text().split("---", 2)

data = yaml.safe_load(metadata)
q = data["quantities"]

def value(name):
    return q[name]["value"]

def ref(name):
    return "/grippers/gripper.md#" + name

def derived(name, number, unit, formula):
    q[name] = {
        "value": number,
        "unit": unit,
        "formula": formula
    }
    print(name, number, unit)

# STEP-derived mechanical stroke.
source_id = "source-jaw-stroke"

data["sources"] = [
    s for s in data["sources"]
    if s["id"] != source_id
]

data["sources"].append({
    "id": source_id,
    "resource": "/documents/gripper-stroke-measurements.csv",
    "cell": "B3",
    "value": "14.5"
})

q["jaw_stroke"] = {
    "value": 14.5,
    "unit": "mm",
    "source": source_id
}

# Nominal physical servo rotation.
angle = (
    (value("open_command_angle") -
     value("closed_command_angle")) *
    (value("arduino_pulse_max") -
     value("arduino_pulse_min")) /
    (value("servo_pulse_max") -
     value("servo_pulse_min"))
)

derived(
    "physical_servo_rotation", angle, "deg",
    f"({ref('open_command_angle')} - "
    f"{ref('closed_command_angle')}) * "
    f"({ref('arduino_pulse_max')} - "
    f"{ref('arduino_pulse_min')}) / "
    f"({ref('servo_pulse_max')} - "
    f"{ref('servo_pulse_min')})"
)

radius = value("driver_jaw_travel") / math.radians(angle)

derived(
    "effective_transmission_radius", radius, "m",
    f"{ref('driver_jaw_travel')} / "
    f"({ref('physical_servo_rotation')} * "
    "3.141592653589793 / 180)"
)

torque = value("servo_stall_torque") * 0.0980665

derived(
    "servo_output_torque", torque, "N m",
    f"{ref('servo_stall_torque')} * 0.0980665"
)

omega = (
    math.radians(value("servo_no_load_angle")) /
    value("servo_no_load_time")
)

derived(
    "servo_angular_speed", omega, "rad/s",
    f"{ref('servo_no_load_angle')} * "
    "3.141592653589793 / 180 / "
    f"{ref('servo_no_load_time')}"
)

derived(
    "jaw_force", torque / (2 * radius), "N",
    f"{ref('servo_output_torque')} / "
    f"(2 * {ref('effective_transmission_radius')})"
)

derived(
    "jaw_speed", omega * radius, "m/s",
    f"{ref('servo_angular_speed')} * "
    f"{ref('effective_transmission_radius')}"
)

heading = "## Derived gripper parameters"

body = body.split(heading)[0].rstrip()

body += """

## Derived gripper parameters

- Mechanical jaw stroke: 14.5 mm [^source-jaw-stroke]
- Jaw force and speed are idealized actuator estimates.
- Transmission assumes the 180-degree servo variant.
- Driver travel is used only for actuator calculations.
- Mechanical stroke is independently derived from STEP geometry.
- Gear engagement and continuous force are not verified.

[^source-jaw-stroke]: /documents/gripper-stroke-measurements.csv, B3
"""

content = (
    "---\n"
    + yaml.safe_dump(data, sort_keys=False)
    + "---\n"
    + body
)

temporary = path.with_suffix(".tmp")
temporary.write_text(content)
temporary.replace(path)

print("SUCCESS: Gripper quantities updated.")
