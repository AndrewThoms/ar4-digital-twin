from pathlib import Path
from kdb_tools import config
from twinagent import ingest

agent_root = Path(__file__).resolve().parents[1]
root = agent_root.parent / "kdb-test"

document = root / "documents/gripper-software-specifications.csv"

cfg = config.load(agent_root / "kdb.toml")

agent = ingest.make_agent(
    config.model_from(cfg),
    settings=config.settings_from(cfg)
)

instructions = """
Extract exactly five engineering quantities.

For EVERY quantity:
    entity = Gripper
    page_type = Gripper

Use these exact quantity names, units and cells:

closed_command_angle: deg, B2
open_command_angle: deg, B3
arduino_pulse_min: us, B4
arduino_pulse_max: us, B5
driver_jaw_travel: m, B6

Use exact original cell values.
Do not rename the entity or quantities.
Do not derive additional quantities.
"""

found = ingest.Found()

for chunk, prompt in ingest.chunks(document):

    result = agent.run_sync(
        instructions + "\n\n" + prompt,
        deps=chunk
    )

    found.from_cells.extend(result.output.from_cells)

    print("Usage:", result.usage)

output = agent_root / "gripper_software_extraction.json"
output.write_text(found.model_dump_json(indent=2))

expected = {
    "closed_command_angle",
    "open_command_angle",
    "arduino_pulse_min",
    "arduino_pulse_max",
    "driver_jaw_travel"
}

assert len(found.from_cells) == 5
assert {x.name for x in found.from_cells} == expected

for item in found.from_cells:
    assert item.entity == "Gripper"
    assert item.page_type == "Gripper"

    print(
        item.entity,
        item.page_type,
        item.name,
        item.number,
        item.unit,
        item.cell
    )

ingest.write_pages(root, document, found)

print("SUCCESS: Gripper software evidence ingested.")
