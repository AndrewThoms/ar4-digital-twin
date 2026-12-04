"""Extract grounded Link 2 engineering quantities."""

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

PAGES = [103, 105, 106, 116]

# Independently established acceptance values.
# Format: value, unit, allowed source pages.

EXPECTED = {
    "gearbox_shaft_diameter":
        (14, "mm", [116]),

    "spindle_attachment_screw_count":
        (8, "1", [103]),

    "spindle_attachment_screw_diameter":
        (4, "mm", [103]),

    "spindle_attachment_screw_length":
        (10, "mm", [103]),

    "tension_ring_screw_count":
        (6, "1", [105]),

    "tension_ring_screw_diameter":
        (3, "mm", [105]),

    "tension_ring_screw_length":
        (10, "mm", [105]),

    "bearing_adjustment_screw_count":
        (4, "1", [106]),

    "bearing_adjustment_screw_diameter":
        (4, "mm", [106]),

    "bearing_adjustment_screw_length":
        (5, "mm", [106]),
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
Extract engineering quantities for AR4 Link 2.

Use entity "Link 2" for every quantity.
Use page_type "Link".

Extract exactly the requested quantities.

REQUESTED QUANTITIES:

{requested}

J2 SPINDLE REQUIREMENTS:

Extract the nominal diameter of the keyed
J2 motor gearbox output shaft.

Do not confuse the gearbox shaft diameter
with the spindle outside diameter.

Do not infer spindle bore depth, flange dimensions,
spindle length or manufacturing tolerances.

FASTENER REQUIREMENTS:

Distinguish the screws attaching the J2 spindle
to the arm from the tension ring screws and
bearing adjustment set screws.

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

            if item.entity != "Link 2":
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

    print("\nEXTRACTED LINK 2 QUANTITIES")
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
            "spindle",
            ("gearbox_", "spindle_"),
            [103, 116],
        ),
        (
            "tension_ring",
            ("tension_ring_", "bearing_adjustment_"),
            [105, 106],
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
            f"link2_{label}_extraction.json"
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
    assert len(found.from_text) == 10

    output = AGENT_ROOT / "link2_extraction.json"

    output.write_text(
        found.model_dump_json(indent=2)
    )

    print("\\nExtracted quantities:", len(found.from_text))
    print("Saved:", output)
    print("SUCCESS: Link 2 extraction verified.")


if __name__ == "__main__":
    main()
