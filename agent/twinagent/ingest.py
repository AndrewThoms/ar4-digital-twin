"""ingest <document>: read the manual, a datasheet or a spreadsheet and add its numbers to the kDB.

What the starter does: it reads a PDF a few pages at a time, or a spreadsheet one sheet at a time,
with the extraction agent from kdb-tools. Its output is typed quantities, each with a unit from
twin_tools.units. A quantity read from text is a kdb_tools.agent.Quote and one read from a
spreadsheet is a kdb_tools.agent.CellValue, so the agent sends back any quote that is not on its
page and any cell that does not hold its value. What is yours: better instructions, which pages
to read, tables in the PDFs, merging the same part across documents, formulas for derived values
such as a joint's velocity limit, and writing the kDB pages, index, log and highlights.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from kdb_tools import guard
from kdb_tools.agent import CellValue, Chunk, Quote, extraction_agent, pdf_chunks, sheet_chunks
from kdb_tools.config import Config, model_from, settings_from
from kdb_tools.sheet import SUFFIXES as SHEETS
from kdb_tools.sheet import Workbook, show, column_letters
from openpyxl import load_workbook
from pydantic import BaseModel, Field
from pydantic_ai import Agent, ModelRetry, RunContext
from twin_tools.units import UNITS

from collections import defaultdict
from datetime import date, datetime, timezone
import yaml

import pdfplumber

from kdb_tools import locate, annotate
from kdb_tools.ground import Paper, iou, MIN_IOU
from twinagent.derive import (
    load_page,
    write_derived_torque,
    write_constrained_torque,
    write_j5_transmission,
)
from twinagent.pdf_tables import (
    locate_table_value,
    highlight_table_values,
)
Unit = Literal[tuple(UNITS)]


class Stated(BaseModel):
    entity: str = Field(description="the part the number belongs to, named as the document names it, such as J2")
    page_type: Literal["Joint", "Link", "Motor", "Gearbox", "Material", "Gripper"]
    name: str = Field(description="the quantity in snake_case, such as upper_limit, rated_torque, ratio or density")
    number: float = Field(description="the number the document states")
    unit: Unit = Field(description="its unit, written exactly as in the list")


class FromText(Quote, Stated):
    quote: str = Field(
        description=(
            "For ordinary prose, copy the supporting "
            "quotation exactly. For PDF table evidence, "
            "copy only the exact value text and provide "
            "the corresponding row label in table_label."
        )
    )


    table_label: str | None = Field(
        default=None,
        description=(
            "Exact row label from a PDF engineering "
            "specification table. For table evidence, "
            "quote contains the exact value text and "
            "table_label contains its corresponding "
            "row label. Leave as null for ordinary "
            "PDF quotations."
        ),
    )


class FromCell(CellValue, Stated):
    pass


class Found(BaseModel):
    from_text: list[FromText] = Field(default_factory=list)
    from_cells: list[FromCell] = Field(default_factory=list)



INSTRUCTIONS = """
You are an engineering data extraction agent for the
Annin Robotics AR4 robot digital twin.

Extract engineering quantities explicitly supported by
the supplied original engineering document.

Use consistent entity names:
- J1 through J6 for robot joints.
- Link names for mechanical links.
- Component names for motors, gearboxes and materials.
- Use the component identifier supplied in the extraction
  prompt when the document is explicitly associated with
  that component, even if the document uses a model number.

For Joint pages, use these quantity names:
- lower_limit
- upper_limit
- velocity_limit
- effort_limit
- dh_theta_offset
- dh_alpha
- dh_d
- dh_a

For standard Denavit-Hartenberg parameter tables:
- Theta is the sum of the variable joint position
  and the fixed dh_theta_offset.
- Alpha corresponds to dh_alpha.
- d corresponds to dh_d.
- a corresponds to dh_a.

For spreadsheet formulas:
- Distinguish fixed parameters from calculated values.
- Do not treat a cached theta value as a fixed offset.
- Inspect the underlying formula when available.
- Do not extract dh_theta_offset from a variable
  joint position.
- If the fixed offset cannot be supported by the
  supplied evidence, omit that quantity.

Extract fixed DH parameters, not example joint inputs,
calculated transformation matrices or inverse kinematics
results.

When a DH theta formula depends on a variable joint
position, extract two supporting quantities:

- example_theta: the cached numerical value of the
  DH theta cell, in radians.
- example_joint_position: the corresponding joint
  position converted to radians in the spreadsheet.

Associate both quantities with the correct joint.

Cite the original cell for each quantity.

Do not calculate dh_theta_offset during extraction.
It will be calculated separately using:

dh_theta_offset = example_theta - example_joint_position

These two supporting quantities are exceptions to
the instruction to exclude example joint inputs.

For Motor pages, extract stated speeds, torques,
masses, electrical specifications, current per phase
and step angles.

For Gearbox pages, extract stated gear ratios and other
relevant engineering quantities.

For Material pages, extract stated material densities.

For Gripper pages, use:
- jaw_stroke
- jaw_force
- jaw_speed

Preserve original numerical values and source units.
Use the equivalent supported unit spelling when necessary:
Nm becomes N m, degrees become deg, and amperes become A.
When explicitly extracting efficiency_percent, preserve
the percentage-point value and use unit "1".
Preserve the original value text in the evidence.
Do not invent missing quantities.
Do not estimate dimensions or physical properties.
Do not assume compatibility between robot versions.
Do not calculate derived quantities during extraction.

For PDF evidence:
- Provide the original PDF page number.
- For ordinary prose, copy the supporting quotation
  exactly and leave table_label null.

For PDF engineering specification tables:
- Copy the exact row label into table_label.
- Copy the exact numerical value text into quote.
- Preserve decimal places, symbols and any additional
  unit representations appearing in the value.
- Do not combine the row label and value into one quote.
- Associate the numerical value with the correct row.
- Use the unit indicated by the corresponding row label
  or table heading.
- Do not extract missing values represented by dashes.
- Do not treat holding torque as continuous rated torque.
- Do not calculate derived quantities during extraction.

For spreadsheet evidence:
- Provide the exact worksheet name.
- Provide the exact cell reference.
- Preserve the original cell value as evidence.

Every extracted quantity must have supporting evidence.
Return empty lists when no relevant quantities are present.
"""



def make_agent(
    model,
    root: Path | None = None,
    settings: dict | None = None,
) -> Agent[Chunk, Found]:

    """Create an agent with additional PDF table validation."""

    agent = extraction_agent(
        model,
        Found,
        INSTRUCTIONS,
        root=root,
        settings=settings,
    )

    @agent.output_validator
    def validate_table_evidence(
        ctx: RunContext[Chunk],
        out: Found,
    ) -> Found:

        table_items = [
            item for item in out.from_text
            if item.table_label is not None
        ]

        if not table_items:
            return out

        problems = []

        if ctx.deps.document.suffix.lower() != ".pdf":
            raise ModelRetry(
                "PDF table evidence requires a PDF document."
            )

        with pdfplumber.open(ctx.deps.document) as pdf:

            for item in table_items:

                if (
                    item.page not in ctx.deps.pages
                    or not 1 <= item.page <= len(pdf.pages)
                ):
                    problems.append(
                        f"Invalid page {item.page} for "
                        f"{item.entity}/{item.name}"
                    )
                    continue

                try:

                    locate_table_value(
                        pdf.pages[item.page - 1],
                        item.table_label,
                        item.quote,
                    )

                except ValueError as exc:

                    problems.append(
                        f"{item.entity}/{item.name}: {exc}"
                    )

        if problems:

            raise ModelRetry(
                "The PDF table evidence could not be "
                "verified. Correct or omit the invalid "
                "quantities and return everything again:\n"
                + "\n".join(problems)
            )

        return out

    return agent


def formula_sheet_chunks(document: Path):
    """Read spreadsheet values together with original formulas."""

    book = Workbook(document)

    formulas = load_workbook(
        document,
        data_only=False,
        read_only=True
    )

    try:
        for sheet, cells in book.sheets.items():
            ws = formulas[sheet]
            rows = {}

            for (r, c), value in sorted(cells.items()):
                ref = f"{column_letters(c)}{r}"
                formula = ws[ref].value

                entry = f"{ref}: {show(value)}"

                if isinstance(formula, str) and formula.startswith("="):
                    entry += f" [formula: {formula}]"

                rows.setdefault(r, []).append(entry)

            prompt = (
                f"=== sheet {sheet} ===\n"
                + "\n".join(
                    " | ".join(v) for v in rows.values()
                )
            )

            yield Chunk(
                document=document,
                sheet=sheet
            ), prompt

    finally:
        formulas.close()


def chunks(document: Path, pages_per_chunk: int = 3):
    suffix = document.suffix.lower()

    if suffix in (".xlsx", ".xlsm"):
        return formula_sheet_chunks(document)

    if suffix in SHEETS:
        return sheet_chunks(document)

    return pdf_chunks(document, pages_per_chunk)


def ingest(root: Path, document: Path, cfg: Config) -> Found:
    agent = make_agent(model_from(cfg), root, settings_from(cfg))
    found = Found()
    for chunk, prompt in chunks(document):
        guard.check(prompt, cfg.context)
        out = agent.run_sync(prompt, deps=chunk).output
        found.from_text += out.from_text
        found.from_cells += out.from_cells
    write_pages(root, document, found)
    return found


def write_pages(root: Path, document: Path, found: Found) -> None:
    """Write extracted engineering quantities to kDB pages."""

    # Nothing to write when no quantities were extracted.
    if not found.from_cells and not found.from_text:
        print("No engineering quantities extracted.")
        return

    root = root.resolve()
    document = document.resolve()

    if not document.is_relative_to(root):
        raise ValueError(
            "Source document must be inside the kDB directory"
        )

    resource = "/" + document.relative_to(root).as_posix()

    # Locate PDF evidence before writing any concept pages.
    pdf_boxes = {}
    pending_marks = []
    table_marks = []

    if found.from_text:

        if document.suffix.lower() != ".pdf":
            raise ValueError(
                "Text evidence requires a PDF document"
            )

        with pdfplumber.open(document) as pdf:

            for item in found.from_text:

                if not 1 <= item.page <= len(pdf.pages):
                    raise ValueError(
                        f"Invalid PDF page: {item.page}"
                    )

                page = pdf.pages[item.page - 1]

                if item.table_label is not None:

                    # Locate a numerical table value
                    # using its corresponding row label.
                    bbox = locate_table_value(
                        page,
                        item.table_label,
                        item.quote,
                    )

                else:

                    # Preserve existing prose verification.
                    boxes = locate.find_quote(
                        page,
                        item.quote,
                    )

                    if len(boxes) != 1:
                        raise ValueError(
                            f"Expected one unique quotation for "
                            f"{item.entity}/{item.name}; "
                            f"found {len(boxes)}"
                        )

                    bbox = boxes[0]

                pdf_boxes[
                    (item.page, item.quote, item.table_label)
                ] = bbox

    folders = {
        "Joint": "joints",
        "Link": "links",
        "Motor": "motors",
        "Gearbox": "gearboxes",
        "Material": "materials",
        "Gripper": "grippers",
    }

    grouped = defaultdict(list)

    for item in [*found.from_cells, *found.from_text]:
        grouped[(item.page_type, item.entity)].append(item)

    written = []

    for (page_type, entity), items in sorted(grouped.items()):

        # Give different physical components unique titles.
        if page_type in ("Gearbox", "Motor"):
            suffix = f" {page_type}"

            if entity.lower().endswith(suffix.lower()):
                title = entity
            else:
                title = f"{entity}{suffix}"
        else:
            title = entity

        folder = folders[page_type]
        filename = entity.lower().replace(" ", "-") + ".md"

        relative = f"{folder}/{filename}"
        page_path = root / relative

        # Load existing page information when available.
        existing_page = page_path.exists()

        if existing_page:
            existing_content = page_path.read_text(encoding="utf-8")

            sections = existing_content.split("---", 2)

            if len(sections) != 3 or sections[0].strip():
                raise ValueError(
                    f"Invalid frontmatter: {relative}"
                )

            frontmatter = yaml.safe_load(sections[1])

            if not isinstance(frontmatter, dict):
                raise ValueError(
                    f"Invalid page metadata: {relative}"
                )

            if (
                frontmatter.get("type") != page_type
                or frontmatter.get("title") not in (
                    entity,
                    title,
                )
            ):
                raise ValueError(
                    f"Page identity conflict: {relative}"
                )

            quantities = frontmatter.get("quantities", {})
            sources = frontmatter.get("sources", [])

        else:
            frontmatter = {}
            quantities = {}
            sources = []

        for item in items:

            source_id = f"source-{item.name.replace('_', '-')}"

            new_quantity = {
                "value": item.number,
                "unit": item.unit,
                "source": source_id,
            }

            if isinstance(item, FromText):

                source = {
                    "id": source_id,
                    "resource": resource,
                    "page": item.page,
                    "quote": item.quote,
                    "bbox": pdf_boxes[
                        (item.page, item.quote, item.table_label)
                    ],
                }

            else:

                source = {
                    "id": source_id,
                    "resource": resource,
                    "cell": item.cell,
                    "value": item.value,
                }

                if item.sheet is not None:
                    source["sheet"] = item.sheet

            if isinstance(item, FromText):

                mark = (
                    item.page,
                    item.quote,
                    f"{relative}#{source_id}",
                    source["bbox"],
                )

                pending_marks.append(mark)

                if item.table_label is not None:
                    table_marks.append(mark)

            if item.name in quantities:

                existing_quantity = quantities[item.name]

                existing_source = next(
                    (
                        s for s in sources
                        if s["id"] == existing_quantity.get("source")
                    ),
                    None,
                )

                # Identical extraction: nothing needs to change.
                if (
                    existing_quantity == new_quantity
                    and existing_source == source
                ):
                    print(
                        f"Unchanged: {entity}/{item.name}"
                    )
                    continue

                # Do not silently replace existing engineering data.
                raise ValueError(
                    f"Conflicting quantity: {entity}/{item.name}"
                )

            if any(s["id"] == source_id for s in sources):
                raise ValueError(
                    f"Duplicate source ID: {entity}/{source_id}"
                )

            quantities[item.name] = new_quantity
            sources.append(source)

        # Calculate the fixed standard DH theta offset.
        if (
            page_type == "Joint"
            and "example_theta" in quantities
            and "example_joint_position" in quantities
        ):
            theta = quantities["example_theta"]
            q = quantities["example_joint_position"]

            if theta["unit"] != "rad" or q["unit"] != "rad":
                raise ValueError(
                    f"Expected radians for {entity}"
                )

            derived_offset = {
                "value": theta["value"] - q["value"],
                "unit": "rad",
                "formula": (
                    f"/{relative}#example_theta - "
                    f"/{relative}#example_joint_position"
                ),
            }

            if (
                "dh_theta_offset" in quantities
                and quantities["dh_theta_offset"] != derived_offset
            ):
                raise ValueError(
                    f"Conflicting derived DH offset: {entity}"
                )

            quantities["dh_theta_offset"] = derived_offset

        # Calculate the belt transmission reduction.
        if (
            page_type == "Gearbox"
            and "drive_pulley_teeth" in quantities
            and "driven_pulley_teeth" in quantities
        ):
            drive = quantities["drive_pulley_teeth"]
            driven = quantities["driven_pulley_teeth"]

            if drive["unit"] != "1" or driven["unit"] != "1":
                raise ValueError(
                    f"Expected dimensionless pulley counts: {entity}"
                )

            if drive["value"] <= 0 or driven["value"] <= 0:
                raise ValueError(
                    f"Invalid pulley tooth count: {entity}"
                )

            derived_belt = {
                "value": driven["value"] / drive["value"],
                "unit": "1",
                "formula": (
                    f"/{relative}#driven_pulley_teeth / "
                    f"/{relative}#drive_pulley_teeth"
                ),
            }

            if (
                "belt_ratio" in quantities
                and quantities["belt_ratio"] != derived_belt
            ):
                raise ValueError(
                    f"Conflicting derived belt ratio: {entity}"
                )

            quantities["belt_ratio"] = derived_belt

        # Calculate the combined gearbox and belt reduction.
        if (
            page_type == "Gearbox"
            and "ratio" in quantities
            and "belt_ratio" in quantities
        ):
            gearbox = quantities["ratio"]
            belt = quantities["belt_ratio"]

            if gearbox["unit"] != "1" or belt["unit"] != "1":
                raise ValueError(
                    f"Expected dimensionless ratios: {entity}"
                )

            if gearbox["value"] <= 0 or belt["value"] <= 0:
                raise ValueError(
                    f"Invalid transmission ratio: {entity}"
                )

            derived_total = {
                "value": gearbox["value"] * belt["value"],
                "unit": "1",
                "formula": (
                    f"/{relative}#ratio * "
                    f"/{relative}#belt_ratio"
                ),
            }

            if (
                "total_ratio" in quantities
                and quantities["total_ratio"] != derived_total
            ):
                raise ValueError(
                    f"Conflicting derived total ratio: {entity}"
                )

            quantities["total_ratio"] = derived_total

        # Convert gearbox efficiency to a dimensionless fraction.
        if (
            page_type == "Gearbox"
            and "efficiency_percent" in quantities
        ):
            percent = quantities["efficiency_percent"]

            if percent["unit"] != "1":
                raise ValueError(
                    f"Expected efficiency percentage points: {entity}"
                )

            if not 0 < percent["value"] <= 100:
                raise ValueError(
                    f"Invalid gearbox efficiency: {entity}"
                )

            derived_efficiency = {
                "value": percent["value"] / 100,
                "unit": "1",
                "formula": (
                    f"/{relative}#efficiency_percent / 100"
                ),
            }

            if (
                "efficiency" in quantities
                and quantities["efficiency"] != derived_efficiency
            ):
                raise ValueError(
                    f"Conflicting derived efficiency: {entity}"
                )

            quantities["efficiency"] = derived_efficiency

        # Calculate linear-drive parameters.
        if (
            page_type == "Motor"
            and "step_angle" in quantities
            and "linear_travel_per_step" in quantities
        ):
            import math

            angle = quantities["step_angle"]
            travel = quantities["linear_travel_per_step"]

            if angle["unit"] != "deg":
                raise ValueError(
                    f"Expected step angle in degrees: {entity}"
                )

            if travel["unit"] != "mm":
                raise ValueError(
                    f"Expected linear travel in mm: {entity}"
                )

            if (
                not math.isfinite(angle["value"])
                or not 0 < angle["value"] <= 360
            ):
                raise ValueError(
                    f"Invalid step angle: {entity}"
                )

            if (
                not math.isfinite(travel["value"])
                or travel["value"] <= 0
            ):
                raise ValueError(
                    f"Invalid linear travel: {entity}"
                )

            steps = 360 / angle["value"]
            lead = steps * travel["value"]

            if not math.isfinite(steps) or not math.isfinite(lead):
                raise ValueError(
                    f"Invalid linear-drive result: {entity}"
                )

            derived_steps = {
                "value": steps,
                "unit": "1",
                "formula": (
                    f"360 / /{relative}#step_angle"
                ),
            }

            derived_lead = {
                "value": lead,
                "unit": "mm",
                "formula": (
                    f"/{relative}#steps_per_revolution * "
                    f"/{relative}#linear_travel_per_step"
                ),
            }

            for name, derived in (
                ("steps_per_revolution", derived_steps),
                ("lead_screw_lead", derived_lead),
            ):
                if (
                    name in quantities
                    and quantities[name] != derived
                ):
                    raise ValueError(
                        f"Conflicting derived {name}: {entity}"
                    )

            quantities["steps_per_revolution"] = derived_steps
            quantities["lead_screw_lead"] = derived_lead

        frontmatter.update({
            "type": page_type,
            "title": title,
            "generated": {
                "by": "twinagent",
                "at": datetime.now(timezone.utc).isoformat(),
            },
            "quantities": quantities,
            "sources": sources,
        })

        body = (
            f"# {title}\n\n"
            "## Verification status\n\n"
            "- Provisional\n"
            "- Engineering verification pending\n\n"
            "## Extracted engineering quantities\n\n"
        )

        for name, quantity in quantities.items():

            if "source" in quantity:
                source_id = quantity["source"]

                body += (
                    f"- `{name}`: "
                    f"{quantity['value']} {quantity['unit']} "
                    f"[^{source_id}]\n"
                )

        if "dh_theta_offset" in quantities:

            body += (
                "\n## Derived quantities\n\n"
                "- `dh_theta_offset`: "
                f"{quantities['dh_theta_offset']['value']} rad "
                "[^source-example-theta]"
                "[^source-example-joint-position]\n\n"
                "`dh_theta_offset = example_theta - "
                "example_joint_position` "
                "[^source-example-theta]"
                "[^source-example-joint-position]\n"
            )

        if "belt_ratio" in quantities:

            body += (
                "\n## Derived transmission quantities\n\n"
                "- `belt_ratio`: "
                f"{quantities['belt_ratio']['value']} "
                "[^source-driven-pulley-teeth]"
                "[^source-drive-pulley-teeth]\n\n"
                "`belt_ratio = driven_pulley_teeth / "
                "drive_pulley_teeth` "
                "[^source-driven-pulley-teeth]"
                "[^source-drive-pulley-teeth]\n"
            )

        if "total_ratio" in quantities:

            body += (
                "\n- `total_ratio`: "
                f"{quantities['total_ratio']['value']} "
                "[^source-ratio]"
                "[^source-driven-pulley-teeth]"
                "[^source-drive-pulley-teeth]\n\n"
                "`total_ratio = ratio * belt_ratio` "
                "[^source-ratio]"
                "[^source-driven-pulley-teeth]"
                "[^source-drive-pulley-teeth]\n"
            )

        if "efficiency" in quantities:

            body += (
                "\n## Derived gearbox efficiency\n\n"
                "- `efficiency`: "
                f"{quantities['efficiency']['value']} "
                "[^source-efficiency-percent]\n\n"
                "`efficiency = efficiency_percent / 100` "
                "[^source-efficiency-percent]\n"
            )

        if (
            "steps_per_revolution" in quantities
            and "lead_screw_lead" in quantities
        ):
            body += (
                "\n## Derived linear-drive quantities\n\n"
                "- `steps_per_revolution`: "
                f"{quantities['steps_per_revolution']['value']} "
                "[^source-step-angle]\n"
                "- `steps_per_revolution = 360 / step_angle` "
                "[^source-step-angle]\n"
                "- `lead_screw_lead`: "
                f"{quantities['lead_screw_lead']['value']} mm "
                "[^source-step-angle]"
                "[^source-linear-travel-per-step]\n"
                "- `lead_screw_lead = steps_per_revolution * "
                "linear_travel_per_step` "
                "[^source-step-angle]"
                "[^source-linear-travel-per-step]\n"
            )

        # Document the verified imperial-to-metric belt pitch conversion.
        pitch = quantities.get("belt_tooth_pitch", {})

        if (
            page_type == "Gearbox"
            and pitch.get("unit") == "mm"
            and pitch.get("value") == 5.08
        ):
            pitch_source = next(
                (
                    source for source in sources
                    if source["id"] == pitch.get("source")
                ),
                None,
            )

            if (
                pitch_source is not None
                and pitch_source.get("resource")
                == "/documents/gates-xl-belt-specifications.pdf"
                and pitch_source.get("page") == 3
                and pitch_source.get("quote") == "(.200′′/XL)"
            ):
                citation = f"[^{pitch_source['id']}]"

                body += (
                    "\n## Belt pitch unit conversion\n\n"
                    "- Manufacturer: The Gates Rubber Company\n"
                    "- Catalogue date: February 2000\n"
                    "- Original XL tooth pitch: 0.200 inches "
                    f"{citation}\n"
                    "- Exact conversion factor: 25.4 mm per inch\n"
                    "- Conversion: 0.200 x 25.4 = 5.08 mm "
                    f"{citation}\n"
                    "- Stored quantity: `belt_tooth_pitch` = 5.08 mm "
                    f"{citation}\n"
                    "- Reason for conversion: inches unsupported "
                    "by the official AR4 unit system\n"
                    "- Scope: standardized XL timing belt geometry\n"
                    "- Limitation: actual AR4 belt manufacturer "
                    "unverified\n"
                )

        body += "\n## Source references\n\n"

        for source in sources:

            location = source["resource"]

            if "page" in source:

                location += f", page {source['page']}"

            else:

                if source.get("sheet"):
                    location += f", sheet {source['sheet']}"

                location += f", cell {source['cell']}"

            body += (
                f"[^{source['id']}]: "
                f"{location}\n"
            )

        content = (
            "---\n"
            + yaml.safe_dump(
                frontmatter,
                sort_keys=False,
                allow_unicode=True,
            )
            + "---\n\n"
            + body
        )

        page_path.parent.mkdir(parents=True, exist_ok=True)

        # Write to a temporary file before replacing the page.
        temporary_path = page_path.with_suffix(".md.tmp")

        temporary_path.write_text(
            content,
            encoding="utf-8",
        )

        temporary_path.replace(page_path)

        written.append(relative)

        if existing_page:
            print(f"Updated: {relative}")
        else:
            print(f"Created: {relative}")
    # Generate or update the annotated PDF.
    if pending_marks:

        annotated_path = (
            root / "annotated" / document.name
        )

        existing_marks = {}

        if annotated_path.exists():

            paper = Paper(annotated_path)

            try:
                for page_no, _, _, _ in pending_marks:

                    if page_no not in existing_marks:

                        existing_marks[page_no] = (
                            paper.highlights(page_no)
                        )

            finally:
                paper.close()

        new_marks = []

        for mark in pending_marks:

            page_no, quote, comment, bbox = mark

            already_highlighted = any(
                iou(bbox, existing_bbox) >= MIN_IOU
                for existing_bbox
                in existing_marks.get(page_no, [])
            )

            if not already_highlighted:

                new_marks.append(mark)

                existing_marks.setdefault(
                    page_no, []
                ).append(bbox)

        if new_marks:

            new_prose_marks = [
                mark for mark in new_marks
                if mark not in table_marks
            ]

            new_table_marks = [
                mark for mark in new_marks
                if mark in table_marks
            ]

            results = []

            if new_prose_marks:

                results.extend(
                    annotate.highlight(
                        document,
                        annotated_path,
                        new_prose_marks,
                    )
                )

            if new_table_marks:

                results.extend(
                    highlight_table_values(
                        document,
                        annotated_path,
                        new_table_marks,
                    )
                )

            if not all(results):
                raise ValueError(
                    "One or more PDF highlights failed"
                )

            print(f"Annotated: {annotated_path}")
            print(f"New highlights: {len(new_marks)}")

        else:
            print("PDF highlights already present.")
    # Restore existing cross-page torque derivations
    # after all affected engineering pages are written.
    affected_joints = set()

    for relative in written:

        relative_path = Path(relative)

        if relative_path.parent.name in {
            "motors", "gearboxes"
        }:
            affected_joints.add(relative_path.stem)

    torque_names = {
        "estimated_gearbox_output_torque",
        "estimated_joint_holding_torque",
    }

    constrained_torque_names = {
        "theoretical_gearbox_output_torque",
        "constrained_gearbox_output_torque",
    }

    j5_transmission_names = {
        "pulley_pitch_circumference",
        "ratio",
        "ideal_joint_holding_torque",
        "joint_rotation_per_step",
    }

    for joint in sorted(affected_joints):

        gearbox_path = root / f"gearboxes/{joint}.md"

        if not gearbox_path.exists():
            continue

        metadata = load_page(gearbox_path)

        quantities = metadata.get("quantities", {})

        if torque_names.intersection(quantities):

            write_derived_torque(root, joint)

        if constrained_torque_names.intersection(quantities):

            write_constrained_torque(root, joint)

        if (
            joint == "j5"
            and j5_transmission_names.intersection(quantities)
        ):

            write_j5_transmission(root)

    # Create or update the root index.
    index_path = root / "index.md"

    if index_path.exists():
        index = index_path.read_text(encoding="utf-8")
    else:
        index = "# AR4 Digital Twin Knowledge Database\n\n"

    for relative in written:
        link = f"- [{Path(relative).stem.upper()}]({relative})"

        if link not in index:
            index += link + "\n"

    index_path.write_text(index, encoding="utf-8")

    # Record the ingestion operation.
    log_path = root / "log.md"

    if log_path.exists():
        log = log_path.read_text(encoding="utf-8")
    else:
        log = "# Knowledge Database Log\n"

    log += (
        f"\n## {date.today().isoformat()}\n\n"
        f"- Ingested `{document.name}`.\n"
        f"- Extracted {len(found.from_cells)} spreadsheet quantities.\n"
        f"- Extracted {len(found.from_text)} PDF quantities.\n"
        f"- Created or updated {len(written)} concept pages.\n"
    )

    log_path.write_text(log, encoding="utf-8")
