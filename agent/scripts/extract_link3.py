"""Extract grounded Link 3 engineering quantities."""

from pathlib import Path
import math

import pdfplumber

from pydantic_ai import ModelRetry, RunContext
from kdb_tools.agent import Chunk
from kdb_tools import config

from twinagent import ingest


AGENT_ROOT = Path(__file__).resolve().parents[1]
ROOT = AGENT_ROOT.parent / "kdb-test"
DOCUMENT = ROOT / "documents/ar4-manual.pdf"

PAGES = [24, 154, 155]

# Independently established acceptance values.
# Format: value, unit, allowed source pages.

EXPECTED = {
    "bearing_b1616_inner_diameter":
        (1 * 25.4, "mm", [24]),

    "bearing_b1616_outer_diameter":
        (1.25 * 25.4, "mm", [24]),

    "bearing_b1616_width":
        (1 * 25.4, "mm", [24]),

    "bearing_b1616_count":
        (2, "1", [24, 154]),

    "turret_center_screw_count":
        (2, "1", [155]),

    "turret_center_screw_diameter":
        (4, "mm", [155]),

    "turret_center_screw_length":
        (14, "mm", [155]),

    "turret_outer_screw_count":
        (4, "1", [155]),

    "turret_outer_screw_diameter":
        (4, "mm", [155]),

    "turret_outer_screw_length":
        (10, "mm", [155]),
}


def extract_group(EXPECTED, PAGES):

    cfg = config.load(AGENT_ROOT / "kdb.toml")

    sections = []

    with pdfplumber.open(DOCUMENT) as pdf:

        for page in PAGES:

            text = pdf.pages[page - 1].extract_text()

            if not text:
                raise RuntimeError(
                    f"No extractable text on page {page}"
                )

            sections.append(
                f"PDF PAGE {page}\n{text}"
            )

    source_text = "\n\n".join(sections)

    print("ORIGINAL ENGINEERING SOURCE")
    print("=" * 70)
    print(source_text)

    requested = "\n".join(
        f"- {name}: unit {unit}; source pages {pages}"
        for name, (_, unit, pages) in EXPECTED.items()
    )

    prompt = f"""
Extract engineering quantities for AR4 Link 3.

Use entity "Link 3" for every quantity.
Use page_type "Link".

Extract exactly the requested quantities.

REQUESTED QUANTITIES:

{requested}

BEARING REQUIREMENTS (only if requested):

Extract the B1616 needle roller bearing dimensions.
Interpret the dimensional order as:
inner diameter, outer diameter, axial width.

The original bearing dimensions are in inches.
Convert them to millimeters using the exact
conversion factor of 25.4 mm per inch.

This unit conversion is explicitly authorized
because the kDB unit system does not support inches.

Preserve the original imperial text in the quote.

FASTENER REQUIREMENTS (only if requested):

Extract only the screws securing the J4 turret
housing to the J3 spindle.

Distinguish the center flat head screws
from the outer cap screws.

For metric fastener designations, extract
the nominal diameter and length in millimeters.

Use unit "1" for counts.

SOURCE REQUIREMENTS:

- Use exact quotations from the original PDF.
- Include enough context to identify each quantity.
- Use the correct one-based PDF page number.
- Set table_label to null.
- Do not return spreadsheet quantities.
- Do not invent dimensions.
- Do not extract unrelated components.
- Do not calculate additional derived quantities.

ORIGINAL PDF TEXT:

{source_text}
"""

    chunk = Chunk(
        document=DOCUMENT,
        pages=PAGES,
    )

    agent = ingest.make_agent(
        config.model_from(cfg),
        settings={
            **(config.settings_from(cfg) or {}),
            "max_tokens": 8192,
        },
    )

    @agent.output_validator
    def verify_quantities(
        ctx: RunContext[Chunk],
        out: ingest.Found,
    ) -> ingest.Found:

        problems = []
        seen = set()

        for item in out.from_text:

            name = item.name

            if name in seen:
                problems.append(
                    f"Duplicate quantity: {name}"
                )

            seen.add(name)

            if item.entity != "Link 3":
                problems.append(
                    f"{name}: incorrect entity"
                )

            if item.page_type != "Link":
                problems.append(
                    f"{name}: incorrect page type"
                )

            if name not in EXPECTED:
                problems.append(
                    f"Unexpected quantity: {name}"
                )
                continue

            value, unit, pages = EXPECTED[name]

            if not math.isclose(
                item.number,
                value,
                rel_tol=1e-9,
                abs_tol=1e-9,
            ):
                problems.append(
                    f"{name}: incorrect numerical value; "
                    "recheck the original source and units"
                )

            if item.unit != unit:
                problems.append(
                    f"{name}: incorrect unit"
                )

            if item.page not in pages:
                problems.append(
                    f"{name}: incorrect source page"
                )

            if item.table_label is not None:
                problems.append(
                    f"{name}: table_label must be null"
                )

        for name in sorted(set(EXPECTED) - seen):
            problems.append(
                f"Missing quantity: {name}"
            )

        if out.from_cells:
            problems.append(
                "Spreadsheet quantities are not allowed."
            )

        if problems:
            raise ModelRetry(
                "Recheck the original PDF evidence:\n"
                + "\n".join(problems)
            )

        return out

    result = agent.run_sync(
        prompt,
        deps=chunk,
    )

    found = result.output

    print("\nEXTRACTED LINK 3 QUANTITIES")
    print("=" * 70)

    for item in found.from_text:

        print(
            f"{item.name:40} "
            f"{item.number} {item.unit}"
        )

        print(f"  Quote: {item.quote}")
        print(f"  Page:  {item.page}")


    print("Model usage:", result.usage)

    return found


def main():

    bearing_expected = {
        name: value
        for name, value in EXPECTED.items()
        if name.startswith("bearing_")
    }

    fastener_expected = {
        name: value
        for name, value in EXPECTED.items()
        if name.startswith("turret_")
    }

    print("\nGROUP 1: B1616 BEARINGS")
    bearings = extract_group(
        bearing_expected,
        [24, 154],
    )

    bearing_output = (
        AGENT_ROOT / "link3_bearings_extraction.json"
    )

    bearing_output.write_text(
        bearings.model_dump_json(indent=2)
    )

    print("\nGROUP 2: TURRET FASTENERS")
    fasteners = extract_group(
        fastener_expected,
        [155],
    )

    fastener_output = (
        AGENT_ROOT / "link3_fasteners_extraction.json"
    )

    fastener_output.write_text(
        fasteners.model_dump_json(indent=2)
    )

    found = ingest.Found(
        from_text=(
            bearings.from_text
            + fasteners.from_text
        ),
        from_cells=[],
    )

    assert len(found.from_text) == 10

    output = AGENT_ROOT / "link3_extraction.json"

    output.write_text(
        found.model_dump_json(indent=2)
    )

    print("\nExtracted quantities:", len(found.from_text))
    print("Saved:", output)
    print("\nSUCCESS: Link 3 extraction verified.")


if __name__ == "__main__":
    main()
