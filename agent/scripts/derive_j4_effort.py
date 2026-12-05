"""Set provisional J4 simulation effort from grounded gearbox data."""

from pathlib import Path
import yaml

from twinagent.derive import (
    load_page,
    derive_constrained_torque,
)

repo = Path(__file__).resolve().parents[2]
root = repo / "kdb-test"

derived = derive_constrained_torque(root, "j4")

gearbox = load_page(root / "gearboxes/j4.md")

stored = gearbox["quantities"][
    "constrained_gearbox_output_torque"
]

calculated = derived[
    "constrained_gearbox_output_torque"
]

assert stored == calculated

page = root / "joints/j4.md"

metadata = load_page(page)
body = page.read_text().split("---", 2)[2]

quantity = {
    "value": calculated["value"],
    "unit": "N m",
    "formula": (
        "/gearboxes/j4.md"
        "#constrained_gearbox_output_torque"
    ),
}

existing = metadata["quantities"].get("effort_limit")

if existing is not None:
    assert existing == quantity

metadata["quantities"]["effort_limit"] = quantity

heading = "## Provisional simulation effort limit"

section = """
## Provisional simulation effort limit

- Effort limit: 2.1056 N m
- Basis: manufacturer-constrained gearbox output torque
- Formula: `/gearboxes/j4.md#constrained_gearbox_output_torque`
- Modeling assumption: external belt transmission omitted
- Limitation: driven pulley tooth count unresolved
- Limitation: actual joint output torque unverified
- Limitation: continuous operating torque unverified
- Intended use: provisional Newton simulation parameter

"""

if heading not in body:
    body = body.replace(
        "## Source references",
        section + "## Source references",
        1,
    )

updated = (
    "---\n"
    + yaml.safe_dump(metadata, sort_keys=False)
    + "---"
    + body
)

temporary = page.with_suffix(".md.tmp")
temporary.write_text(updated)
temporary.replace(page)

print("J4 effort_limit:", quantity["value"], "N m")
print("SUCCESS: Provisional J4 effort limit recorded.")
