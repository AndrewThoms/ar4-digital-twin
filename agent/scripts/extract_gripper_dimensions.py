from pathlib import Path
from kdb_tools import config
from twinagent import ingest

agent_root = Path(__file__).resolve().parents[1]
root = agent_root.parent / "kdb-test"

document = root / "documents/gripper-step-measurements.csv"

cfg = config.load(agent_root / "kdb.toml")

agent = ingest.make_agent(
    config.model_from(cfg),
    settings=config.settings_from(cfg)
)

instructions = """
Extract all 24 measured component quantities.

For every quantity:
    entity = Gripper
    page_type = Gripper

Prefix each quantity name with its component name.

Use these component prefixes:
base
carriage
center_bar
gear
jaw1
jaw2

For example:
base_size_x
base_size_y
base_size_z
base_volume

Use the exact CSV values and units.
Cite the numerical value cell in column C.
Do not calculate additional quantities.
"""

found = ingest.Found()

for chunk, prompt in ingest.chunks(document):
    result = agent.run_sync(
        instructions + "\n\n" + prompt,
        deps=chunk
    )

    found.from_cells.extend(result.output.from_cells)
    print("Usage:", result.usage)

output = agent_root / "gripper_dimensions_extraction.json"
output.write_text(found.model_dump_json(indent=2))

assert len(found.from_cells) == 24
assert len({x.name for x in found.from_cells}) == 24

for item in found.from_cells:
    assert item.entity == "Gripper"
    assert item.page_type == "Gripper"

    print(item.name, item.number, item.unit, item.cell)

ingest.write_pages(root, document, found)

print("SUCCESS: Gripper dimensions ingested.")
