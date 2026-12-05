"""Extract grounded Link 6 engineering quantities."""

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


# Locate the original assembly instructions.

with pdfplumber.open(DOCUMENT) as pdf:

    pages = {
        n: " ".join(
            pdf.pages[n-1].extract_text().split()
        )
        for n in range(238, 243)
    }

shaft_pages = [
    n for n, text in pages.items()
    if "M4x10 set screw" in text
]

contact_pages = [
    n for n, text in pages.items()
    if "J6 Limit Contact" in text
    and "M2.5x8" in text
]

assert len(shaft_pages) == 1
assert len(contact_pages) == 1

PAGES = sorted(set(shaft_pages + contact_pages))

EXPECTED = {
    "shaft_set_screw_count":
        (1, "1", shaft_pages),

    "shaft_set_screw_diameter":
        (4, "mm", shaft_pages),

    "shaft_set_screw_length":
        (10, "mm", shaft_pages),

    "limit_contact_screw_count":
        (2, "1", contact_pages),

    "limit_contact_screw_diameter":
        (2.5, "mm", contact_pages),

    "limit_contact_screw_length":
        (8, "mm", contact_pages),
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
Extract engineering quantities for AR4 Link 6.

Use entity "Link 6" for every quantity.
Use page_type "Link".

Extract exactly the requested quantities.

REQUESTED QUANTITIES:

{requested}


FASTENER REQUIREMENTS:

Extract only the set screw securing the gripper
mount to the J6 motor shaft and the two screws
attaching the limit contact to the gripper mount.

Do not confuse the limit contact screws with
the limit switch mounting screws.

Use nominal metric diameter and length.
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

            if item.entity != "Link 6":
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

    print("\nEXTRACTED LINK 6 QUANTITIES")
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

    found = extract_group(EXPECTED, PAGES)

    output = AGENT_ROOT / "link6_extraction.json"

    output.write_text(
        found.model_dump_json(indent=2)
    )

    ingest.write_pages(
        root=ROOT,
        document=DOCUMENT,
        found=found,
    )

    print("Extracted quantities:", len(found.from_text))
    print("Saved:", output)
    print("SUCCESS: Link 6 extraction and ingestion completed.")


if __name__ == "__main__":
    main()
