"""The starter's plumbing works offline: a scripted model stands in for the server, and no FreeCAD runs."""

from pathlib import Path

import anyio
import pytest
from kdb_tools.agent import Chunk, sheet_chunks
from kdb_tools.testing import make_xlsx
from pydantic_ai import ModelRetry
from pydantic_ai.mcp import MCPToolset
from pydantic_ai.messages import ModelResponse, RetryPromptPart, ToolCallPart, ToolReturnPart
from pydantic_ai.models.function import AgentInfo, FunctionModel
from pydantic_ai.toolsets import FunctionToolset

from meshes import box, frame, write

from twinagent import cad, cli, freecad, ingest


def scripted(*outputs):
    """A model that returns each output in turn as its final answer, and records the retry prompts it saw."""
    seen, calls = [], [0]

    def respond(messages, info: AgentInfo) -> ModelResponse:
        seen.extend(p.content for m in messages for p in m.parts if isinstance(p, (RetryPromptPart, ToolReturnPart)))
        out = outputs[min(calls[0], len(outputs) - 1)]
        calls[0] += 1
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, out)])

    return FunctionModel(respond), seen


@pytest.fixture
def gears(tmp_path):
    path = tmp_path / "ar4-gears.xlsx"
    make_xlsx(path, {"Gears": [["joint", "ratio"], ["J1", 40], ["J2", 50]]})
    return path


def ratio(**kw):
    out = {"entity": "J1", "page_type": "Gearbox", "name": "ratio", "number": 40, "unit": "1",
           "value": "40", "cell": "B2", "sheet": "Gears"}
    out.update(kw)
    return out


def test_the_ingest_agent_sends_back_a_cell_that_does_not_hold_its_number(gears):
    model, seen = scripted({"from_cells": [ratio(), ratio(entity="J2", cell="B2", value="50", number=50)]},
                           {"from_cells": [ratio()]})
    chunk, prompt = next(iter(sheet_chunks(gears)))
    out = ingest.make_agent(model).run_sync(prompt, deps=chunk).output
    assert [c.entity for c in out.from_cells] == ["J1"]
    assert any("Gears!B2" in str(s) and "50" in str(s) for s in seen)


def test_a_unit_outside_the_list_is_sent_back(gears):
    model, seen = scripted({"from_cells": [ratio(unit="ratio")]}, {"from_cells": [ratio()]})
    chunk, prompt = next(iter(sheet_chunks(gears)))
    assert ingest.make_agent(model).run_sync(prompt, deps=chunk).output.from_cells[0].unit == "1"
    assert any("unit" in str(s) for s in seen)


def test_ingest_reads_a_spreadsheet_by_sheet_and_a_pdf_by_pages(gears, tmp_path):
    assert [c.sheet for c, _ in ingest.chunks(gears)] == ["Gears"]
    assert isinstance(next(iter(ingest.chunks(gears)))[0], Chunk)


def test_a_freecad_result_that_carries_an_error_is_sent_back():
    async def call(result):
        async def call_tool(name, args):
            return result
        return await freecad.flag_errors(None, call_tool, "pocket", {})

    assert anyio.run(call, '{"result": "ok"}') == '{"result": "ok"}'
    with pytest.raises(ModelRetry, match="pocket failed: no sketch"):
        anyio.run(call, '{"error": "no sketch"}')
    with pytest.raises(ModelRetry):
        anyio.run(call, {"error": "no sketch"})


def test_the_freecad_toolset_starts_the_configured_server(tmp_path):
    (tmp_path / "kdb.toml").write_text('base_url = "x"\nmodel = "m"\n')
    assert cli.freecad_command(tmp_path / "kdb.toml") == ["docker/run.sh", "twin-blwfish"]
    assert isinstance(freecad.toolset(["docker/run.sh", "twin-blwfish"]), MCPToolset)


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "kdb" / "links").mkdir(parents=True)
    (tmp_path / "kdb" / "links" / "link-2.md").write_text(
        "---\ntype: Link\ntitle: Link 2\nquantities:\n  length: {value: 280, unit: mm, source: s1}\n---\n\nLink 2.\n")
    return tmp_path


PART = {"link": "links/link-2.md", "fcstd": "/work/.home/out/link-2.FCStd", "mesh": "/work/.home/out/link-2.stl",
        "expected_volume_mm3": 32000, "expected_size_mm": [60, 60, 10], "expected_through_holes": 1}


def sent_back(messages, words):
    return [str(p.content) for m in messages for p in m.parts
            if isinstance(p, (RetryPromptPart, ToolReturnPart)) and words in str(p.content)]


def test_the_cad_agent_sends_back_files_it_did_not_write_and_copies_the_ones_it_did(repo):
    out_dir = repo / ".home" / "out"

    def respond(messages, info: AgentInfo) -> ModelResponse:
        if sent_back(messages, "do not exist"):  # the "FreeCAD" run writes the files only after being sent back
            (out_dir / "link-2.FCStd").parent.mkdir(parents=True, exist_ok=True)
            (out_dir / "link-2.FCStd").write_bytes(b"fcstd")
            write(out_dir / "link-2.stl", frame(60, 20, 10))
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, PART)])

    agent = cad.make_agent(FunctionModel(respond), FunctionToolset([]))
    out = cad.build_part(agent, repo, repo / "kdb", "links/link-2.md")
    assert out.link == "links/link-2.md"
    assert (repo / "cad" / "link-2.FCStd").read_bytes() == b"fcstd" and (repo / "cad" / "link-2.stl").is_file()


def test_the_cad_agent_sends_back_a_part_whose_mesh_differs_from_what_it_expected(repo):
    out_dir = repo / ".home" / "out"
    (out_dir / "link-2.FCStd").parent.mkdir(parents=True, exist_ok=True)
    (out_dir / "link-2.FCStd").write_bytes(b"fcstd")
    write(out_dir / "link-2.stl", box(60, 60, 10))  # the cut was lost: no hole
    seen = []

    def respond(messages, info: AgentInfo) -> ModelResponse:
        seen[:] = sent_back(messages, "does not match")
        if seen:  # fixed in "FreeCAD" after being sent back
            write(out_dir / "link-2.stl", frame(60, 20, 10))
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, PART)])

    cad.build_part(cad.make_agent(FunctionModel(respond), FunctionToolset([])), repo, repo / "kdb", "links/link-2.md")
    assert "36000.0 mm^3, not 32000.0" in seen[0] and "0 through holes, not 1" in seen[0]
    assert cad.solid.measure(repo / "cad" / "link-2.stl").through_holes == 1


def test_the_cad_agent_reads_quantities_from_the_kdb(repo):
    agent = cad.make_agent(scripted({})[0], FunctionToolset([]))
    tool = agent._function_toolset.tools["read_page"].function
    ctx = type("Ctx", (), {"deps": cad.Workspace(repo, repo / "kdb")})()
    got = tool(ctx, "links/link-2.md")
    assert got["title"] == "Link 2" and got["text"].startswith("Link 2.") and got["quantities"]["length"]["value"] == 280
    with pytest.raises(ModelRetry, match="no page"):
        tool(ctx, "links/link-9.md")


def test_ingest_handles_empty_extraction(
    tmp_path, gears, capsys, monkeypatch
):
    (tmp_path / "kdb.toml").write_text(
        'base_url = "http://localhost:1/v1"\nmodel = "m"\n'
    )

    monkeypatch.setattr(
        ingest,
        "extraction_agent",
        lambda *a, **k: type("A", (), {
            "output_validator": lambda self, func: func,
            "run_sync": lambda self, prompt, deps: type(
                "R", (), {"output": ingest.Found()}
            )()
        })()
    )

    root = tmp_path / "kdb"

    assert cli.main([
        "--config", str(tmp_path / "kdb.toml"),
        "--kdb", str(root),
        "ingest", str(gears)
    ]) == 0

    assert "No engineering quantities extracted." in (
        capsys.readouterr().out
    )

    assert not list(root.rglob("*.md"))

def test_write_pages_creates_grounded_joint_page(tmp_path):
    import yaml
    from openpyxl import Workbook

    root = tmp_path / "kdb"
    documents = root / "documents"
    documents.mkdir(parents=True)

    document = documents / "test-dh.xlsx"

    # Synthetic spreadsheet for offline testing.
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "DH"
    sheet["B2"] = 1.5
    sheet["C2"] = 0.5
    workbook.save(document)
    workbook.close()

    found = ingest.Found(
        from_cells=[
            ingest.FromCell(
                entity="J1",
                page_type="Joint",
                name="example_theta",
                number=1.5,
                unit="rad",
                value="1.5",
                cell="B2",
                sheet="DH",
            ),
            ingest.FromCell(
                entity="J1",
                page_type="Joint",
                name="example_joint_position",
                number=0.5,
                unit="rad",
                value="0.5",
                cell="C2",
                sheet="DH",
            ),
        ]
    )

    ingest.write_pages(root, document, found)

    page = root / "joints" / "j1.md"

    assert page.is_file()
    assert (root / "index.md").is_file()
    assert (root / "log.md").is_file()

    content = page.read_text()
    frontmatter = yaml.safe_load(
        content.split("---", 2)[1]
    )

    assert frontmatter["type"] == "Joint"
    assert frontmatter["title"] == "J1"

    quantities = frontmatter["quantities"]

    assert quantities["example_theta"]["value"] == 1.5

    assert quantities["dh_theta_offset"]["value"] == 1.0

    assert quantities["dh_theta_offset"]["unit"] == "rad"

    assert quantities["dh_theta_offset"]["formula"] == (
        "/joints/j1.md#example_theta - "
        "/joints/j1.md#example_joint_position"
    )

    assert len(frontmatter["sources"]) == 2

    assert frontmatter["sources"][0]["resource"] == (
        "/documents/test-dh.xlsx"
    )

    assert frontmatter["sources"][0]["cell"] == "B2"

    assert "joints/j1.md" in (
        root / "index.md"
    ).read_text()

def test_the_cad_agent_carries_the_workflow_and_the_servers_advice():
    class FakeServer(FunctionToolset):
        async def direct_call_tool(self, name, args):
            assert name == "get_usage_guidance"
            return f"advice for {args.get('topic', args['operation'])}"

    agent = cad.make_agent(scripted({})[0], FakeServer([]))
    assert anyio.run(cad.server_guidance, FakeServer([])) == "advice for strategy\n\nadvice for document\n\nadvice for measurement"
    seen = []

    def respond(messages, info: AgentInfo) -> ModelResponse:
        seen.append(messages[0].instructions)
        raise RuntimeError("stop")

    agent = cad.make_agent(FunctionModel(respond), FakeServer([]))
    with pytest.raises(RuntimeError):
        agent.run_sync("go", deps=cad.Workspace(Path("."), Path("kdb")))
    assert "spawn_freecad_instance(gui=false) once" in seen[0] and "advice for measurement" in seen[0]


def test_the_same_freecad_call_made_too_often_in_a_row_is_refused():
    guarded, made = freecad.loop_guard(repeats=3), []

    async def call_tool(name, args):
        made.append(args)
        return '{"result": "Added rectangle"}'

    async def call(args):
        return await guarded(None, call_tool, "sketch_operations", args)

    rect = {"operation": "add_rectangle", "width": 365}
    for _ in range(3):
        anyio.run(call, rect)
    with pytest.raises(ModelRetry, match="3 times in a row"):
        anyio.run(call, rect)
    anyio.run(call, dict(rect, height=60))  # a changed call goes through
    assert len(made) == 4


def test_write_pages_merges_quantities(tmp_path):
    import yaml
    from openpyxl import Workbook

    root = tmp_path / "kdb"
    documents = root / "documents"
    documents.mkdir(parents=True)

    document = documents / "test-merge.xlsx"

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "DH"
    sheet["B2"] = 100
    sheet["C2"] = 90
    workbook.save(document)
    workbook.close()

    first = ingest.Found(
        from_cells=[
            ingest.FromCell(
                entity="J1",
                page_type="Joint",
                name="dh_d",
                number=100,
                unit="mm",
                value="100",
                cell="B2",
                sheet="DH",
            )
        ]
    )

    second = ingest.Found(
        from_cells=[
            ingest.FromCell(
                entity="J1",
                page_type="Joint",
                name="upper_limit",
                number=90,
                unit="deg",
                value="90",
                cell="C2",
                sheet="DH",
            )
        ]
    )

    ingest.write_pages(root, document, first)
    ingest.write_pages(root, document, second)

    page = root / "joints" / "j1.md"

    frontmatter = yaml.safe_load(
        page.read_text().split("---", 2)[1]
    )

    quantities = frontmatter["quantities"]

    assert quantities["dh_d"]["value"] == 100
    assert quantities["upper_limit"]["value"] == 90
    assert len(frontmatter["sources"]) == 2

    assert "[^source-dh-d]" in page.read_text()
    assert "[^source-upper-limit]" in page.read_text()

def test_write_pages_rejects_conflicts(tmp_path):
    from openpyxl import Workbook

    root = tmp_path / "kdb"
    documents = root / "documents"
    documents.mkdir(parents=True)

    document = documents / "test-conflict.xlsx"

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "DH"
    sheet["B2"] = 100
    sheet["C2"] = 200
    workbook.save(document)
    workbook.close()

    first = ingest.Found(
        from_cells=[
            ingest.FromCell(
                entity="J1",
                page_type="Joint",
                name="dh_d",
                number=100,
                unit="mm",
                value="100",
                cell="B2",
                sheet="DH",
            )
        ]
    )

    conflict = ingest.Found(
        from_cells=[
            ingest.FromCell(
                entity="J1",
                page_type="Joint",
                name="dh_d",
                number=200,
                unit="mm",
                value="200",
                cell="C2",
                sheet="DH",
            )
        ]
    )

    ingest.write_pages(root, document, first)

    page = root / "joints" / "j1.md"
    original = page.read_text()

    with pytest.raises(
        ValueError,
        match="Conflicting quantity",
    ):
        ingest.write_pages(root, document, conflict)

    assert page.read_text() == original


def test_write_pages_skips_identical_quantities(tmp_path):
    import yaml
    from openpyxl import Workbook

    root = tmp_path / "kdb"
    documents = root / "documents"
    documents.mkdir(parents=True)

    document = documents / "test-duplicate.xlsx"

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "DH"
    sheet["B2"] = 100
    workbook.save(document)
    workbook.close()

    found = ingest.Found(
        from_cells=[
            ingest.FromCell(
                entity="J1",
                page_type="Joint",
                name="dh_d",
                number=100,
                unit="mm",
                value="100",
                cell="B2",
                sheet="DH",
            )
        ]
    )

    ingest.write_pages(root, document, found)
    ingest.write_pages(root, document, found)

    page = root / "joints" / "j1.md"

    frontmatter = yaml.safe_load(
        page.read_text().split("---", 2)[1]
    )

    assert len(frontmatter["quantities"]) == 1
    assert len(frontmatter["sources"]) == 1

    index = (root / "index.md").read_text()

    assert index.count("joints/j1.md") == 1        

def test_write_pages_pdf_evidence(tmp_path):

    import yaml
    from reportlab.pdfgen import canvas
    from kdb_tools.ground import ground
    from twinagent.ingest import Found, FromText, write_pages

    root = tmp_path / "kdb"

    documents = root / "documents"
    documents.mkdir(parents=True)

    document = documents / "gearbox.pdf"

    quote = "The gearbox has a reduction ratio of 10:1."

    pdf = canvas.Canvas(str(document))
    pdf.drawString(72, 720, quote)
    pdf.save()

    found = Found(
        from_text=[
            FromText(
                entity="J1",
                page_type="Gearbox",
                name="ratio",
                number=10.0,
                unit="1",
                page=1,
                quote=quote,
            )
        ],
        from_cells=[],
    )

    write_pages(root, document, found)

    page = root / "gearboxes" / "j1.md"
    annotated = root / "annotated" / "gearbox.pdf"

    assert page.exists()
    assert annotated.exists()

    content = page.read_text(encoding="utf-8")
    metadata = yaml.safe_load(content.split("---", 2)[1])

    assert metadata["type"] == "Gearbox"
    assert metadata["title"] == "J1 Gearbox"

    quantity = metadata["quantities"]["ratio"]

    assert quantity["value"] == 10.0
    assert quantity["unit"] == "1"

    source = metadata["sources"][0]

    assert source["page"] == 1
    assert source["quote"] == quote
    assert len(source["bbox"]) == 4
    assert source["resource"] == "/documents/gearbox.pdf"

    report = ground(root)

    assert report.exit_code() == 0
    assert report.extra["checked"] == 1

def test_write_pages_rejects_missing_pdf_quote(tmp_path):

    import pytest
    from reportlab.pdfgen import canvas
    from twinagent.ingest import Found, FromText, write_pages

    root = tmp_path / "kdb"

    documents = root / "documents"
    documents.mkdir(parents=True)

    document = documents / "gearbox.pdf"

    pdf = canvas.Canvas(str(document))
    pdf.drawString(72, 720, "The gearbox ratio is 10:1.")
    pdf.save()

    found = Found(
        from_text=[
            FromText(
                entity="J1",
                page_type="Gearbox",
                name="ratio",
                number=50.0,
                unit="1",
                page=1,
                quote="The gearbox ratio is 50:1.",
            )
        ],
        from_cells=[],
    )

    with pytest.raises(
        ValueError,
        match="Expected one unique quotation",
    ):
        write_pages(root, document, found)

    assert not (root / "gearboxes" / "j1.md").exists()
    assert not (root / "annotated" / "gearbox.pdf").exists()

def test_write_pages_avoids_duplicate_pdf_highlights(tmp_path):

    import yaml
    from reportlab.pdfgen import canvas
    from kdb_tools.ground import Paper, ground
    from twinagent.ingest import Found, FromText, write_pages

    root = tmp_path / "kdb"

    documents = root / "documents"
    documents.mkdir(parents=True)

    document = documents / "gearbox.pdf"

    quote = "The gearbox ratio is 10:1."

    pdf = canvas.Canvas(str(document))
    pdf.drawString(72, 720, quote)
    pdf.save()

    found = Found(
        from_text=[
            FromText(
                entity="J1",
                page_type="Gearbox",
                name="ratio",
                number=10.0,
                unit="1",
                page=1,
                quote=quote,
            )
        ],
        from_cells=[],
    )

    write_pages(root, document, found)
    write_pages(root, document, found)

    annotated = root / "annotated" / "gearbox.pdf"

    paper = Paper(annotated)

    try:
        assert len(paper.highlights(1)) == 1
    finally:
        paper.close()

    page = root / "gearboxes" / "j1.md"

    metadata = yaml.safe_load(
        page.read_text(encoding="utf-8").split("---", 2)[1]
    )

    assert len(metadata["quantities"]) == 1
    assert len(metadata["sources"]) == 1

    report = ground(root)

    assert report.exit_code() == 0
    assert report.extra["checked"] == 1    

def test_write_pages_rejects_conflicting_pdf_quantities(tmp_path):

    import pytest
    from reportlab.pdfgen import canvas
    from twinagent.ingest import Found, FromText, write_pages

    root = tmp_path / "kdb"
    documents = root / "documents"
    documents.mkdir(parents=True)

    document = documents / "gearbox.pdf"

    quote1 = "Gearbox reduction ratio is 10:1."
    quote2 = "Gearbox reduction ratio is 50:1."

    pdf = canvas.Canvas(str(document))
    pdf.drawString(72, 720, quote1)
    pdf.drawString(72, 680, quote2)
    pdf.save()

    first = Found(
        from_text=[
            FromText(
                entity="J1",
                page_type="Gearbox",
                name="ratio",
                number=10.0,
                unit="1",
                page=1,
                quote=quote1,
            )
        ],
        from_cells=[],
    )

    second = Found(
        from_text=[
            FromText(
                entity="J1",
                page_type="Gearbox",
                name="ratio",
                number=50.0,
                unit="1",
                page=1,
                quote=quote2,
            )
        ],
        from_cells=[],
    )

    write_pages(root, document, first)

    page = root / "gearboxes" / "j1.md"
    annotated = root / "annotated" / "gearbox.pdf"

    original_page = page.read_bytes()
    original_pdf = annotated.read_bytes()

    with pytest.raises(
        ValueError,
        match="Conflicting quantity",
    ):
        write_pages(root, document, second)

    assert page.read_bytes() == original_page
    assert annotated.read_bytes() == original_pdf  

def test_write_pages_rejects_ambiguous_pdf_quote(tmp_path):

    import pytest
    from reportlab.pdfgen import canvas
    from twinagent.ingest import Found, FromText, write_pages

    root = tmp_path / "kdb"
    documents = root / "documents"
    documents.mkdir(parents=True)

    document = documents / "gearbox.pdf"

    quote = "The gearbox ratio is 10:1."

    pdf = canvas.Canvas(str(document))
    pdf.drawString(72, 720, quote)
    pdf.drawString(72, 680, quote)
    pdf.save()

    found = Found(
        from_text=[
            FromText(
                entity="J1",
                page_type="Gearbox",
                name="ratio",
                number=10.0,
                unit="1",
                page=1,
                quote=quote,
            )
        ],
        from_cells=[],
    )

    with pytest.raises(
        ValueError,
        match="Expected one unique quotation",
    ):
        write_pages(root, document, found)

    assert not (root / "gearboxes" / "j1.md").exists()
    assert not (root / "annotated" / "gearbox.pdf").exists()  

def test_write_pages_unique_component_titles(tmp_path):

    import yaml
    from openpyxl import Workbook
    from twinagent.ingest import Found, FromCell, write_pages

    root = tmp_path / "kdb"
    documents = root / "documents"
    documents.mkdir(parents=True)

    document = documents / "components.xlsx"

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Components"

    sheet["A1"] = 60
    sheet["A2"] = 10
    sheet["A3"] = 0.5

    workbook.save(document)
    workbook.close()

    found = Found(
        from_text=[],
        from_cells=[
            FromCell(
                entity="J1",
                page_type="Joint",
                name="velocity_limit",
                number=60.0,
                unit="deg/s",
                sheet="Components",
                cell="A1",
                value="60",
            ),
            FromCell(
                entity="J1",
                page_type="Gearbox",
                name="ratio",
                number=10.0,
                unit="1",
                sheet="Components",
                cell="A2",
                value="10",
            ),
            FromCell(
                entity="J1",
                page_type="Motor",
                name="holding_torque",
                number=0.5,
                unit="N m",
                sheet="Components",
                cell="A3",
                value="0.5",
            ),
        ],
    )

    write_pages(root, document, found)

    expected = {
        "joints/j1.md": "J1",
        "gearboxes/j1.md": "J1 Gearbox",
        "motors/j1.md": "J1 Motor",
    }

    titles = []

    for relative, expected_title in expected.items():

        page = root / relative

        assert page.exists()

        metadata = yaml.safe_load(
            page.read_text().split("---", 2)[1]
        )

        assert metadata["title"] == expected_title

        titles.append(metadata["title"])

    assert len(set(titles)) == 3   

def transmission_fixture(tmp_path, values):
    from openpyxl import Workbook
    from twinagent.ingest import Found, FromCell

    root = tmp_path / "kdb"
    documents = root / "documents"
    documents.mkdir(parents=True)

    document = documents / "transmission.xlsx"

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Transmission"

    items = []

    for row, (name, value) in enumerate(
        values.items(), start=1
    ):
        sheet.cell(row=row, column=1, value=value)

        items.append(
            FromCell(
                entity="J1",
                page_type="Gearbox",
                name=name,
                number=float(value),
                unit="1",
                sheet="Transmission",
                cell=f"A{row}",
                value=str(value),
            )
        )

    workbook.save(document)
    workbook.close()

    found = Found(
        from_text=[],
        from_cells=items,
    )

    return root, document, found


def transmission_metadata(root):
    import yaml

    page = root / "gearboxes/j1.md"

    return yaml.safe_load(
        page.read_text().split("---", 2)[1]
    )


def test_write_pages_complete_transmission(tmp_path):
    from twinagent.ingest import write_pages

    root, document, found = transmission_fixture(
        tmp_path,
        {
            "ratio": 10,
            "drive_pulley_teeth": 15,
            "driven_pulley_teeth": 60,
        },
    )

    write_pages(root, document, found)

    quantities = transmission_metadata(root)["quantities"]

    assert quantities["belt_ratio"]["value"] == 4.0
    assert quantities["total_ratio"]["value"] == 40.0

    assert quantities["belt_ratio"]["unit"] == "1"
    assert quantities["total_ratio"]["unit"] == "1"

    assert quantities["belt_ratio"]["formula"] == (
        "/gearboxes/j1.md#driven_pulley_teeth / "
        "/gearboxes/j1.md#drive_pulley_teeth"
    )

    assert quantities["total_ratio"]["formula"] == (
        "/gearboxes/j1.md#ratio * "
        "/gearboxes/j1.md#belt_ratio"
    )


def test_write_pages_incomplete_transmission(tmp_path):
    from twinagent.ingest import write_pages

    root, document, found = transmission_fixture(
        tmp_path,
        {
            "drive_pulley_teeth": 20,
            "driven_pulley_teeth": 20,
        },
    )

    write_pages(root, document, found)

    quantities = transmission_metadata(root)["quantities"]

    assert quantities["belt_ratio"]["value"] == 1.0
    assert "total_ratio" not in quantities


def test_write_pages_invalid_pulley_count(tmp_path):
    import pytest
    from twinagent.ingest import write_pages

    root, document, found = transmission_fixture(
        tmp_path,
        {
            "ratio": 10,
            "drive_pulley_teeth": 0,
            "driven_pulley_teeth": 60,
        },
    )

    with pytest.raises(
        ValueError,
        match="Invalid pulley tooth count",
    ):
        write_pages(root, document, found)

    assert not (root / "gearboxes/j1.md").exists()


def test_write_pages_conflicting_derived_ratio(tmp_path):
    import pytest
    import yaml
    from twinagent.ingest import write_pages

    root, document, found = transmission_fixture(
        tmp_path,
        {
            "ratio": 10,
            "drive_pulley_teeth": 15,
            "driven_pulley_teeth": 60,
        },
    )

    write_pages(root, document, found)

    page = root / "gearboxes/j1.md"

    metadata = transmission_metadata(root)

    metadata["quantities"]["belt_ratio"]["value"] = 5.0

    body = page.read_text().split("---", 2)[2]

    page.write_text(
        "---\n"
        + yaml.safe_dump(metadata, sort_keys=False)
        + "---"
        + body
    )

    before = page.read_bytes()

    with pytest.raises(
        ValueError,
        match="Conflicting derived belt ratio",
    ):
        write_pages(root, document, found)

    assert page.read_bytes() == before


def test_write_pages_repeated_transmission(tmp_path):
    from twinagent.ingest import write_pages

    root, document, found = transmission_fixture(
        tmp_path,
        {
            "ratio": 10,
            "drive_pulley_teeth": 15,
            "driven_pulley_teeth": 60,
        },
    )

    write_pages(root, document, found)

    before = transmission_metadata(root)

    write_pages(root, document, found)

    after = transmission_metadata(root)

    assert before["quantities"] == after["quantities"]
    assert before["sources"] == after["sources"]

    assert len(after["quantities"]) == 5
    assert len(after["sources"]) == 3



# PDF engineering table integration tests.

@pytest.fixture
def engineering_table(tmp_path):
    """Create a synthetic engineering specification PDF."""

    from reportlab.pdfgen import canvas

    document = tmp_path / "documents" / "specifications.pdf"
    document.parent.mkdir(parents=True, exist_ok=True)

    c = canvas.Canvas(
        str(document),
        pagesize=(600, 800),
    )

    c.setFont("Helvetica", 12)

    rows = [
        ("GEAR RATIO", "10"),
        ("MAX TORQUE", "5"),
        ("MOMENT TORQUE", "10"),
        ("EFFICIENCY", "96.00%"),
    ]

    for index, (label, value) in enumerate(rows):
        y = 700 - index * 40
        c.drawString(30, y, label)
        c.drawString(300, y, value)

    c.showPage()
    c.save()

    return document


def table_quantity(**kw):
    """Create a simulated AI table extraction."""

    out = {
        "entity": "J1",
        "page_type": "Gearbox",
        "name": "ratio",
        "number": 10,
        "unit": "1",
        "page": 1,
        "quote": "10",
        "table_label": "GEAR RATIO",
    }

    out.update(kw)
    return out


def test_agent_accepts_valid_table_evidence(
    engineering_table,
):
    model, seen = scripted({
        "from_text": [table_quantity()]
    })

    chunk, prompt = next(
        iter(ingest.chunks(engineering_table))
    )

    out = ingest.make_agent(model).run_sync(
        prompt,
        deps=chunk,
    ).output

    assert len(out.from_text) == 1
    assert out.from_text[0].number == 10
    assert out.from_text[0].table_label == "GEAR RATIO"
    assert not seen


def test_agent_retries_wrong_table_row(
    engineering_table,
):
    model, seen = scripted(
        {
            "from_text": [
                table_quantity(
                    quote="5",
                    number=5,
                )
            ]
        },
        {
            "from_text": [table_quantity()]
        },
    )

    chunk, prompt = next(
        iter(ingest.chunks(engineering_table))
    )

    out = ingest.make_agent(model).run_sync(
        prompt,
        deps=chunk,
    ).output

    assert out.from_text[0].number == 10

    assert any(
        "PDF table evidence could not be verified"
        in str(message)
        for message in seen
    )


def test_agent_retries_missing_table_label(
    engineering_table,
):
    model, seen = scripted(
        {
            "from_text": [
                table_quantity(
                    table_label="UNKNOWN LABEL"
                )
            ]
        },
        {
            "from_text": [table_quantity()]
        },
    )

    chunk, prompt = next(
        iter(ingest.chunks(engineering_table))
    )

    out = ingest.make_agent(model).run_sync(
        prompt,
        deps=chunk,
    ).output

    assert out.from_text[0].table_label == "GEAR RATIO"

    assert any(
        "UNKNOWN LABEL" in str(message)
        for message in seen
    )


def test_writer_distinguishes_repeated_table_values(
    tmp_path,
    engineering_table,
):
    import yaml

    found = ingest.Found.model_validate({
        "from_text": [
            table_quantity(),
            table_quantity(
                name="momentary_permissible_torque",
                unit="N m",
                table_label="MOMENT TORQUE",
            ),
        ]
    })

    ingest.write_pages(
        tmp_path,
        engineering_table,
        found,
    )

    page = tmp_path / "gearboxes" / "j1.md"

    metadata = yaml.safe_load(
        page.read_text().split("---", 2)[1]
    )

    sources = {
        source["id"]: source
        for source in metadata["sources"]
    }

    ratio = sources["source-ratio"]

    torque = sources[
        "source-momentary-permissible-torque"
    ]

    assert ratio["quote"] == "10"
    assert torque["quote"] == "10"
    assert ratio["bbox"] != torque["bbox"]


def test_writer_highlights_rotated_table(
    tmp_path,
):
    import hashlib
    import yaml

    from reportlab.pdfgen import canvas
    from pypdf import PdfReader, PdfWriter
    from kdb_tools.ground import Paper, iou

    base = tmp_path / "base.pdf"

    document = (
        tmp_path / "documents" / "rotated.pdf"
    )

    document.parent.mkdir(parents=True)

    # Draw a horizontal table in displayed coordinates
    # after the PDF receives its 270-degree rotation.

    c = canvas.Canvas(
        str(base),
        pagesize=(600, 800),
    )

    c.translate(0, 800)
    c.rotate(-90)

    c.setFont("Helvetica", 12)
    c.drawString(30, 500, "GEAR RATIO")
    c.drawString(300, 500, "10")

    c.showPage()
    c.save()

    reader = PdfReader(base)
    writer = PdfWriter()

    page = reader.pages[0]
    page.rotate(270)
    writer.add_page(page)

    with document.open("wb") as output:
        writer.write(output)

    original_hash = hashlib.sha256(
        document.read_bytes()
    ).hexdigest()

    found = ingest.Found.model_validate({
        "from_text": [table_quantity()]
    })

    ingest.write_pages(
        tmp_path,
        document,
        found,
    )

    concept = tmp_path / "gearboxes" / "j1.md"

    metadata = yaml.safe_load(
        concept.read_text().split("---", 2)[1]
    )

    bbox = metadata["sources"][0]["bbox"]

    annotated = (
        tmp_path / "annotated" / document.name
    )

    paper = Paper(annotated)

    try:
        highlights = paper.highlights(1)
    finally:
        paper.close()

    assert len(highlights) == 1

    assert iou(
        bbox,
        highlights[0],
    ) == pytest.approx(1.0, abs=0.001)

    assert hashlib.sha256(
        document.read_bytes()
    ).hexdigest() == original_hash

    assert PdfReader(
        annotated
    ).pages[0].rotation == 270


def test_writer_does_not_duplicate_table_highlights(
    tmp_path,
    engineering_table,
):
    from kdb_tools.ground import Paper

    found = ingest.Found.model_validate({
        "from_text": [table_quantity()]
    })

    ingest.write_pages(
        tmp_path,
        engineering_table,
        found,
    )

    annotated = (
        tmp_path
        / "annotated"
        / engineering_table.name
    )

    original_annotations = annotated.read_bytes()

    # Replay exactly the same extraction.
    ingest.write_pages(
        tmp_path,
        engineering_table,
        found,
    )

    assert annotated.read_bytes() == original_annotations

    paper = Paper(annotated)

    try:
        assert len(paper.highlights(1)) == 1
    finally:
        paper.close()


# Gearbox efficiency regression tests.

@pytest.mark.parametrize(
    "percent, expected",
    [
        (96, 0.96),
        (100, 1.0),
    ],
)
def test_write_pages_valid_efficiency(
    tmp_path, percent, expected
):
    root, document, found = transmission_fixture(
        tmp_path,
        {"efficiency_percent": percent},
    )

    ingest.write_pages(root, document, found)

    quantities = transmission_metadata(root)["quantities"]

    assert quantities["efficiency"]["value"] == expected
    assert quantities["efficiency"]["unit"] == "1"

    assert quantities["efficiency"]["formula"] == (
        "/gearboxes/j1.md#efficiency_percent / 100"
    )

    body = (root / "gearboxes/j1.md").read_text()

    assert "## Derived gearbox efficiency" in body
    assert "efficiency = efficiency_percent / 100" in body


@pytest.mark.parametrize("percent", [0, -10, 101])
def test_write_pages_invalid_efficiency(
    tmp_path, percent
):
    root, document, found = transmission_fixture(
        tmp_path,
        {"efficiency_percent": percent},
    )

    with pytest.raises(
        ValueError,
        match="Invalid gearbox efficiency",
    ):
        ingest.write_pages(root, document, found)

    assert not (root / "gearboxes/j1.md").exists()


def test_write_pages_efficiency_wrong_unit(tmp_path):

    root, document, found = transmission_fixture(
        tmp_path,
        {"efficiency_percent": 96},
    )

    item = next(
        item
        for item in [*found.from_cells, *found.from_text]
        if item.name == "efficiency_percent"
    )

    item.unit = "N m"

    with pytest.raises(
        ValueError,
        match="Expected efficiency percentage points",
    ):
        ingest.write_pages(root, document, found)

    assert not (root / "gearboxes/j1.md").exists()


def test_write_pages_conflicting_efficiency(tmp_path):

    import yaml

    root, document, found = transmission_fixture(
        tmp_path,
        {"efficiency_percent": 96},
    )

    ingest.write_pages(root, document, found)

    page = root / "gearboxes/j1.md"

    metadata = transmission_metadata(root)

    metadata["quantities"]["efficiency"]["value"] = 0.90

    body = page.read_text().split("---", 2)[2]

    page.write_text(
        "---\n"
        + yaml.safe_dump(metadata, sort_keys=False)
        + "---"
        + body
    )

    before = page.read_bytes()

    with pytest.raises(
        ValueError,
        match="Conflicting derived efficiency",
    ):
        ingest.write_pages(root, document, found)

    assert page.read_bytes() == before


def test_write_pages_repeated_efficiency(tmp_path):

    root, document, found = transmission_fixture(
        tmp_path,
        {"efficiency_percent": 96},
    )

    ingest.write_pages(root, document, found)

    before = transmission_metadata(root)

    ingest.write_pages(root, document, found)

    after = transmission_metadata(root)

    assert before["quantities"] == after["quantities"]
    assert before["sources"] == after["sources"]

    assert len(after["quantities"]) == 2
    assert len(after["sources"]) == 1


def test_write_pages_missing_efficiency(tmp_path):

    root, document, found = transmission_fixture(
        tmp_path,
        {"ratio": 10},
    )

    ingest.write_pages(root, document, found)

    quantities = transmission_metadata(root)["quantities"]

    assert "efficiency_percent" not in quantities
    assert "efficiency" not in quantities


def linear_drive_fixture(tmp_path, values):
    root, document, found = transmission_fixture(
        tmp_path, values
    )

    units = {
        "step_angle": "deg",
        "linear_travel_per_step": "mm",
    }

    for item in found.from_cells:
        item.entity = "J5"
        item.page_type = "Motor"
        item.unit = units.get(item.name, "1")

    return root, document, found


def linear_drive_metadata(root):
    import yaml

    page = root / "motors/j5.md"

    return yaml.safe_load(
        page.read_text().split("---", 2)[1]
    )


def test_write_pages_valid_linear_drive(tmp_path):
    root, document, found = linear_drive_fixture(
        tmp_path,
        {
            "step_angle": 1.8,
            "linear_travel_per_step": 0.04,
        },
    )

    ingest.write_pages(root, document, found)

    quantities = linear_drive_metadata(root)["quantities"]

    assert quantities["steps_per_revolution"] == {
        "value": 200.0,
        "unit": "1",
        "formula": "360 / /motors/j5.md#step_angle",
    }

    assert quantities["lead_screw_lead"] == {
        "value": 8.0,
        "unit": "mm",
        "formula": (
            "/motors/j5.md#steps_per_revolution * "
            "/motors/j5.md#linear_travel_per_step"
        ),
    }

    body = (root / "motors/j5.md").read_text()

    assert "## Derived linear-drive quantities" in body


@pytest.mark.parametrize(
    "values",
    [
        {"step_angle": 1.8},
        {"linear_travel_per_step": 0.04},
    ],
)
def test_write_pages_incomplete_linear_drive(
    tmp_path, values
):
    root, document, found = linear_drive_fixture(
        tmp_path, values
    )

    ingest.write_pages(root, document, found)

    quantities = linear_drive_metadata(root)["quantities"]

    assert "steps_per_revolution" not in quantities
    assert "lead_screw_lead" not in quantities


@pytest.mark.parametrize("angle", [0, -1.8, 361])
def test_write_pages_invalid_step_angle(
    tmp_path, angle
):
    root, document, found = linear_drive_fixture(
        tmp_path,
        {
            "step_angle": angle,
            "linear_travel_per_step": 0.04,
        },
    )

    with pytest.raises(
        ValueError, match="Invalid step angle"
    ):
        ingest.write_pages(root, document, found)

    assert not (root / "motors/j5.md").exists()


@pytest.mark.parametrize("travel", [0, -0.04])
def test_write_pages_invalid_linear_travel(
    tmp_path, travel
):
    root, document, found = linear_drive_fixture(
        tmp_path,
        {
            "step_angle": 1.8,
            "linear_travel_per_step": travel,
        },
    )

    with pytest.raises(
        ValueError, match="Invalid linear travel"
    ):
        ingest.write_pages(root, document, found)

    assert not (root / "motors/j5.md").exists()


@pytest.mark.parametrize(
    "name, unit, message",
    [
        (
            "step_angle",
            "rad",
            "Expected step angle in degrees",
        ),
        (
            "linear_travel_per_step",
            "m",
            "Expected linear travel in mm",
        ),
    ],
)
def test_write_pages_linear_drive_wrong_unit(
    tmp_path, name, unit, message
):
    root, document, found = linear_drive_fixture(
        tmp_path,
        {
            "step_angle": 1.8,
            "linear_travel_per_step": 0.04,
        },
    )

    item = next(
        item for item in found.from_cells
        if item.name == name
    )

    item.unit = unit

    with pytest.raises(ValueError, match=message):
        ingest.write_pages(root, document, found)

    assert not (root / "motors/j5.md").exists()


@pytest.mark.parametrize(
    "name",
    [
        "steps_per_revolution",
        "lead_screw_lead",
    ],
)
def test_write_pages_conflicting_linear_drive(
    tmp_path, name
):
    import yaml

    root, document, found = linear_drive_fixture(
        tmp_path,
        {
            "step_angle": 1.8,
            "linear_travel_per_step": 0.04,
        },
    )

    ingest.write_pages(root, document, found)

    page = root / "motors/j5.md"
    metadata = linear_drive_metadata(root)

    metadata["quantities"][name]["value"] = 999

    body = page.read_text().split("---", 2)[2]

    page.write_text(
        "---\n"
        + yaml.safe_dump(metadata, sort_keys=False)
        + "---"
        + body
    )

    before = page.read_bytes()

    with pytest.raises(
        ValueError,
        match=f"Conflicting derived {name}",
    ):
        ingest.write_pages(root, document, found)

    assert page.read_bytes() == before


def test_write_pages_repeated_linear_drive(tmp_path):
    root, document, found = linear_drive_fixture(
        tmp_path,
        {
            "step_angle": 1.8,
            "linear_travel_per_step": 0.04,
        },
    )

    ingest.write_pages(root, document, found)

    before = linear_drive_metadata(root)

    ingest.write_pages(root, document, found)

    after = linear_drive_metadata(root)

    assert before["quantities"] == after["quantities"]
    assert before["sources"] == after["sources"]

    assert len(after["quantities"]) == 4
    assert len(after["sources"]) == 2

    body = (root / "motors/j5.md").read_text()

    assert body.count(
        "## Derived linear-drive quantities"
    ) == 1
