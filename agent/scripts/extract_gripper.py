import sys
"""Extract PETG and gripper engineering quantities."""

from pathlib import Path
import pdfplumber

from kdb_tools import config
from kdb_tools.agent import Chunk
from twinagent import ingest

AGENT_ROOT = Path(__file__).resolve().parents[1]
ROOT = AGENT_ROOT.parent / "kdb-test"

cfg = config.load(AGENT_ROOT / "kdb.toml")

def extract(filename, pages, instructions, output):

    document = ROOT / "documents" / filename

    with pdfplumber.open(document) as pdf:
        source = "\n\n".join(
            f"PDF PAGE {n}\n"
            + (pdf.pages[n-1].extract_text() or "")
            for n in pages
        )

    print(source)

    agent = ingest.make_agent(
        config.model_from(cfg),
        settings=config.settings_from(cfg),
    )

    prompt = f"""
{instructions}

Use exact quotations and one-based PDF page numbers.
Allowed PDF page numbers: {pages}.
Use the page number shown in the PDF PAGE heading.
Never cite a page outside the allowed list.
If only one page is supplied, every citation must use that page.
Do not invent values or calculate derived quantities.
Return only the requested engineering quantities.

ORIGINAL SOURCE:

{source}
"""

    result = agent.run_sync(
        prompt,
        deps=Chunk(document=document, pages=pages),
    )

    found = result.output

    (AGENT_ROOT / output).write_text(
        found.model_dump_json(indent=2)
    )

    for item in found.from_text:
        print(item.entity, item.name, item.number,
              item.unit, item.page, item.quote)

    ingest.write_pages(
        root=ROOT,
        document=document,
        found=found,
    )

    print("Usage:", result.usage)


if "--manual-only" not in sys.argv:
 extract(
    "petg-material-properties.pdf",
    [1],
    """
    Entity: PETG
    Page type: Material

    Extract density in g/cm^3.
    The density is located on PDF page 1.
Set page to 1.
Use the exact quote: 1.30
Set table_label to Density.
The expected density is 1.30 g/cm^3.
    Extract no other quantities.
    """,
    "petg_extraction.json",
)

if "--petg-only" not in sys.argv:
 extract(
    "ar4-manual.pdf",
    list(range(280, 286)),
    """
    Entity: Gripper
    Page type: Gripper

    Extract exactly these quantities:

    infill_percentage: unit 1, percentage as printed
    jaw_wall_layers: unit 1
    guide_rod_diameter: mm
    guide_rod_length: mm
    guide_rod_count: unit 1
    supply_voltage: V
    supply_current: A

    Use the two 70 mm guide rods.
    Do not confuse them with the 16.5 mm rod.
    Do not extract the advertised servo torque class.
    """,
    "gripper_manual_extraction.json",
)

print("SUCCESS: Gripper engineering extraction completed.")
