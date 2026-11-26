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
from pydantic import BaseModel, Field
from pydantic_ai import Agent
from twin_tools.units import UNITS

Unit = Literal[tuple(UNITS)]


class Stated(BaseModel):
    entity: str = Field(description="the part the number belongs to, named as the document names it, such as J2")
    page_type: Literal["Joint", "Link", "Motor", "Gearbox", "Material", "Gripper"]
    name: str = Field(description="the quantity in snake_case, such as upper_limit, rated_torque, ratio or density")
    number: float = Field(description="the number the document states")
    unit: Unit = Field(description="its unit, written exactly as in the list")


class FromText(Quote, Stated):
    pass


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
- Theta corresponds to dh_theta_offset.
- Alpha corresponds to dh_alpha.
- d corresponds to dh_d.
- a corresponds to dh_a.

Extract fixed DH parameters, not example joint inputs,
calculated transformation matrices or inverse kinematics
results.

For Motor pages, extract stated speeds, torques and masses.

For Gearbox pages, extract stated gear ratios and other
relevant engineering quantities.

For Material pages, extract stated material densities.

For Gripper pages, use:
- jaw_stroke
- jaw_force
- jaw_speed

Preserve original numerical values and source units.
Do not invent missing quantities.
Do not estimate dimensions or physical properties.
Do not assume compatibility between robot versions.
Do not calculate derived quantities during extraction.

For PDF evidence:
- Copy the supporting quotation exactly.
- Provide the original PDF page number.

For spreadsheet evidence:
- Provide the exact worksheet name.
- Provide the exact cell reference.
- Preserve the original cell value as evidence.

Every extracted quantity must have supporting evidence.
Return empty lists when no relevant quantities are present.
"""



def make_agent(model, root: Path | None = None, settings: dict | None = None) -> Agent[Chunk, Found]:
    """The chunk agent. Given the kDB root, it can also call find_quote, find_value, find_cell and check_pages."""
    return extraction_agent(model, Found, INSTRUCTIONS, root=root, settings=settings)


def chunks(document: Path, pages_per_chunk: int = 3):
    if document.suffix.lower() in SHEETS:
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
    # When you write this, check the pages you wrote with kdb_tools.validate.validate(root, pages=...) and
    # kdb_tools.ground.ground(root, pages=...): the ar4 profile's rules run with the core rules.
    raise NotImplementedError("writing kDB pages is yours: one page per part with its quantities, each citing a "
                              "source on that page (a quote with its bbox from kdb_tools.locate.find_quote, or a "
                              "spreadsheet cell), highlights, index.md and log.md")
