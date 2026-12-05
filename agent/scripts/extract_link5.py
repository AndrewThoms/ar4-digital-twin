"""Extract grounded Link 5 engineering quantities."""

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

PAGES = [23, 24, 177, 192]

# Independently established acceptance values.
# Format: value, unit, allowed source pages.

EXPECTED = {
    "bearing_nta1625_inner_diameter":
        (1.00 * 25.4, "mm", [23]),

    "bearing_nta1625_outer_diameter":
        (1.5625 * 25.4, "mm", [23]),

    "bearing_nta1625_width":
        (0.0781 * 25.4, "mm", [23]),

    "washer_tra1625_inner_diameter":
        (1.000 * 25.4, "mm", [23]),

    "washer_tra1625_outer_diameter":
        (1.5625 * 25.4, "mm", [23]),

    "washer_tra1625_thickness":
        (0.0312 * 25.4, "mm", [23]),

    "washer_trd1625_inner_diameter":
        (1.000 * 25.4, "mm", [24]),

    "washer_trd1625_outer_diameter":
        (1.5625 * 25.4, "mm", [24]),

    "washer_trd1625_thickness":
        (0.125 * 25.4, "mm", [24]),

    "cap_attachment_screw_count":
        (1, "1", [177]),

    "cap_attachment_screw_diameter":
        (6, "mm", [177]),

    "cap_attachment_screw_length":
        (14, "mm", [177]),

    "cap_tension_screw_count":
        (6, "1", [177]),

    "cap_tension_screw_diameter":
        (4, "mm", [177]),

    "cap_tension_screw_length":
        (5, "mm", [177]),

    "motor_mount_screw_count":
        (4, "1", [192]),

    "motor_mount_screw_diameter":
        (3, "mm", [192]),

    "motor_mount_screw_length":
        (3, "mm", [192]),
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
Extract engineering quantities for AR4 Link 5.

Use entity "Link 5" for every quantity.
Use page_type "Link".

Extract exactly the requested quantities.

REQUESTED QUANTITIES:

{requested}

BEARING REQUIREMENTS (only if requested):

Extract dimensions for NTA1625, TRA1625,
and TRD1625 from the hardware component list.

Interpret dimensional order as:
inner diameter, outer diameter, axial thickness.

Convert inches to millimeters using the exact
conversion factor 25.4 mm per inch.

This conversion is explicitly authorized because
the kDB unit system does not support inches.

Preserve the original imperial text in the quote.

Use the hardware list on pages 23 and 24.
Do not substitute the rounded thicknesses
from the assembly instructions.

Do not confuse total hardware quantities
with the quantities installed in Link 5.

FASTENER REQUIREMENTS (only if requested):

Distinguish the central bearing cap attachment
screw from the perimeter tension set screws.

Separately identify the screws securing the
J6 motor gearbox to the J6 housing.

For metric fastener designations, extract
nominal diameter and length in millimeters.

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

            if item.entity != "Link 5":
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

    print("\nEXTRACTED LINK 5 QUANTITIES")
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

    groups = [
        (
            "bearings",
            ("bearing_", "washer_"),
            [23, 24],
        ),
        (
            "cap_fasteners",
            ("cap_",),
            [177],
        ),
        (
            "motor_fasteners",
            ("motor_mount_",),
            [192],
        ),
    ]

    extracted = []

    for label, prefixes, pages in groups:

        expected = {
            name: value
            for name, value in EXPECTED.items()
            if name.startswith(prefixes)
        }

        print("\\nGROUP:", label.upper())

        found = extract_group(expected, pages)

        output = (
            AGENT_ROOT /
            f"link5_{label}_extraction.json"
        )

        output.write_text(
            found.model_dump_json(indent=2)
        )

        extracted.extend(found.from_text)

    found = ingest.Found(
        from_text=extracted,
        from_cells=[],
    )

    assert len(found.from_text) == len(EXPECTED)
    assert len(found.from_text) == 18

    output = AGENT_ROOT / "link5_extraction.json"

    output.write_text(
        found.model_dump_json(indent=2)
    )

    print("\\nExtracted quantities:", len(found.from_text))
    print("Saved:", output)
    print("SUCCESS: Link 5 extraction verified.")


if __name__ == "__main__":
    main()
