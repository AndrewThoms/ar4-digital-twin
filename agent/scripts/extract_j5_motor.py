"""Extract grounded J5 linear-drive motor specifications."""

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
    / "j5-motor-datasheet-ocr.pdf"
)

EXPECTED = {
    ("Motor", "holding_torque"):
        "HOLDING TORQUE(Nm)[Ib-in]",

    ("Motor", "current_per_phase"):
        "AMPS/PHASE",

    ("Motor", "step_angle"):
        "STEP ANGLE",

    ("Motor", "linear_travel_per_step"):
        "LINEAR TRAVEL/STEP(mm)",

    ("Motor", "rotor_inertia"):
        "ROTOR INERTIA",
}


def main():

    cfg = config.load(AGENT_ROOT / "kdb.toml")

    with pdfplumber.open(DOCUMENT) as pdf:
        text = pdf.pages[0].extract_text()

    # Select the relevant specification table.
    start = text.index("SPECIFICATION")
    end = text.index("WEIGHT(Kg)[Ib]", start)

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
the AR4 J5 linear-drive stepper motor.

Use entity J5 and page_type Motor for every quantity.

Extract exactly these five quantities:

holding_torque:
    Unit: N m
    Label: HOLDING TORQUE(Nm)[Ib-in]

current_per_phase:
    Unit: A
    Label: AMPS/PHASE

step_angle:
    Unit: deg
    Label: STEP ANGLE

linear_travel_per_step:
    Unit: mm
    Label: LINEAR TRAVEL/STEP(mm)

rotor_inertia:
    Unit: g cm^2
    Label: ROTOR INERTIA

Use the exact table labels specified above.

The document contains an OCR text layer.
The degree and squared symbols contain known
OCR recognition errors. The units specified above
have been visually verified against the original
manufacturer engineering drawing.

For holding torque, use the numerical value in Nm,
not the alternative bracketed unit.

For each quantity, provide the exact value quote
from the supplied document and page number 1.

Do not extract gearbox quantities.
Do not calculate derived quantities.
Do not invent missing specifications.

SOURCE SPECIFICATION TABLE:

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

            if item.entity != "J5":
                problems.append(
                    f"{key}: entity must be J5"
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
                "Return all five requested quantities:\n"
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

    output = AGENT_ROOT / "j5_motor_extraction.json"

    output.write_text(
        found.model_dump_json(indent=2)
    )

    print("\nSaved:", output)
    print("\nModel usage:", result.usage)


if __name__ == "__main__":
    main()
