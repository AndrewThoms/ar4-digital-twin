"""Extract grounded J3 motor and gearbox specifications."""

from pathlib import Path

import pdfplumber

from pydantic_ai import ModelRetry, RunContext

from kdb_tools.agent import Chunk
from kdb_tools import config

from twinagent import ingest


AGENT_ROOT = Path(__file__).resolve().parents[1]

DOCUMENT = (
    AGENT_ROOT.parent
    / "kdb-test"
    / "documents"
    / "j3-motor-datasheet-ocr.pdf"
)

EXPECTED = {
    ("Motor", "holding_torque"):
        "HOLDING TORQUE w/o GEARBOX(Nm)[Ib-in]",

    ("Motor", "current_per_phase"):
        "AMPS/PHASE",

    ("Motor", "step_angle"):
        "STEP ANGLE w/o GEARBOX",

    ("Gearbox", "ratio"):
        "GEAR RATIO",

    ("Gearbox", "efficiency_percent"):
        "EFFICIENCY",

    ("Gearbox", "max_permissible_torque"):
        "MAX.PERMISSIBLE TORQUE(Nm)",

    ("Gearbox", "momentary_permissible_torque"):
        "MOMENT PERMISSIBLE TORQUE(Nm)",
}


def main():

    cfg = config.load(AGENT_ROOT / "kdb.toml")

    with pdfplumber.open(DOCUMENT) as pdf:
        text = pdf.pages[0].extract_text()

    # Select the relevant specification table.
    start = text.index("SPECIFICATION")
    end = text.index("WEIGHT (kg)", start)

    table = text[start:end]

    print("SOURCE SPECIFICATION TABLE")
    print("=" * 70)
    print(table)

    requested = "\n".join(
        f"- {kind}: {name}; row label: {label}"
        for (kind, name), label in EXPECTED.items()
    )

    prompt = f"""
The supplied manufacturer datasheet belongs to
the AR4 J3 motor and its integrated gearbox.

Use entity J3 for every extracted quantity.

The supplied text comes from an OCR derivative
of the original manufacturer engineering drawing.

Some unrelated drawing symbols and labels may
contain OCR recognition errors.

Extract only the seven requested specification
values. Do not correct or invent quoted evidence.

For step_angle, use unit "deg" and the exact
requested table label without the trailing symbol.

Extract all seven requested quantities from
the supplied specification table.

Requested quantities and exact source row labels:

{requested}

For every quantity:
- Use page 1.
- Use the exact row label as table_label.
- Use only the exact value text as quote.
- Preserve all symbols in the quoted value.
- Use the appropriate supported engineering unit.

For efficiency_percent, use percentage points
with unit "1".

For ratio, use unit "1".

For holding torque, use the numerical value in Nm
rather than the alternative bracketed unit.

The momentary_permissible_torque quantity refers
to the manufacturer's MOMENT PERMISSIBLE TORQUE row.

Do not calculate derived quantities.
Do not return unrelated specifications.
Do not invent values.

All seven requested rows are present.

OCR-DERIVED PDF SPECIFICATION TABLE:

{table}
"""

    chunk = Chunk(
        document=DOCUMENT,
        pages=[1],
    )

    agent = ingest.make_agent(
        config.model_from(cfg),
        settings=config.settings_from(cfg),
    )

    @agent.output_validator
    def require_requested_quantities(
        ctx: RunContext[Chunk],
        out: ingest.Found,
    ) -> ingest.Found:

        problems = []

        actual = {}

        for item in out.from_text:

            key = (item.page_type, item.name)

            if key in actual:
                problems.append(
                    f"Duplicate quantity: {key}"
                )

            actual[key] = item

            if item.entity != "J3":
                problems.append(
                    f"{key}: entity must be J3"
                )

            if key not in EXPECTED:
                problems.append(
                    f"Unexpected quantity: {key}"
                )

            elif item.table_label != EXPECTED[key]:
                problems.append(
                    f"{key}: incorrect table label"
                )

        missing = set(EXPECTED) - set(actual)

        for key in sorted(missing):
            problems.append(
                f"Missing requested quantity: {key}"
            )

        if out.from_cells:
            problems.append(
                "This is a PDF, not a spreadsheet."
            )

        if problems:
            raise ModelRetry(
                "Correct the extraction using the "
                "supplied specification table. "
                "Return all seven requested quantities:\n"
                + "\n".join(problems)
            )

        return out

    result = agent.run_sync(
        prompt,
        deps=chunk,
    )

    found = result.output

    print("\nEXTRACTED QUANTITIES")
    print("=" * 70)

    for item in found.from_text:

        print(
            f"{item.page_type:8} "
            f"{item.entity:4} "
            f"{item.name:32} "
            f"{item.number} {item.unit}"
        )

        print(f"  Label: {item.table_label}")
        print(f"  Quote: {item.quote}")
        print(f"  Page:  {item.page}")

    print(
        "\nPDF quantities:",
        len(found.from_text),
    )

    print(
        "Spreadsheet quantities:",
        len(found.from_cells),
    )

    output = AGENT_ROOT / "j3_motor_extraction.json"

    output.write_text(
        found.model_dump_json(indent=2)
    )

    print("\nSaved:", output)
    print("\nModel usage:", result.usage)


if __name__ == "__main__":
    main()
