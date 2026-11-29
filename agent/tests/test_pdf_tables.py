"""Regression tests for engineering PDF table evidence."""

import pytest

from twinagent import pdf_tables

from twinagent.pdf_tables import (
    locate_table_value,
    inverse_pdf_point,
    highlight_table_values,
)


def mock_quotes(monkeypatch, boxes):

    monkeypatch.setattr(
        pdf_tables,
        "find_quote",
        lambda page, quote: boxes.get(quote, []),
    )


def test_locate_unique_table_value(monkeypatch):

    mock_quotes(monkeypatch, {
        "GEAR RATIO": [[30, 100, 100, 108]],
        "10": [[300, 100, 310, 108]],
    })

    result = locate_table_value(
        None, "GEAR RATIO", "10"
    )

    assert result == [300, 100, 310, 108]


def test_repeated_value_on_different_rows(monkeypatch):

    mock_quotes(monkeypatch, {
        "GEAR RATIO": [[30, 100, 100, 108]],
        "10": [
            [300, 100, 310, 108],
            [300, 150, 310, 158],
        ],
    })

    result = locate_table_value(
        None, "GEAR RATIO", "10"
    )

    assert result == [300, 100, 310, 108]


def test_small_vertical_offset(monkeypatch):

    mock_quotes(monkeypatch, {
        "EFFICIENCY": [[30, 100, 100, 108]],
        "96.00%": [[300, 101, 330, 109]],
    })

    result = locate_table_value(
        None, "EFFICIENCY", "96.00%"
    )

    assert result == [300, 101, 330, 109]


def test_missing_value_is_rejected(monkeypatch):

    mock_quotes(monkeypatch, {
        "GEAR RATIO": [[30, 100, 100, 108]],
    })

    with pytest.raises(ValueError):
        locate_table_value(
            None, "GEAR RATIO", "10"
        )


def test_wrong_row_is_rejected(monkeypatch):

    mock_quotes(monkeypatch, {
        "GEAR RATIO": [[30, 100, 100, 108]],
        "10": [[300, 150, 310, 158]],
    })

    with pytest.raises(ValueError):
        locate_table_value(
            None, "GEAR RATIO", "10"
        )


def test_value_left_of_label_is_rejected(monkeypatch):

    mock_quotes(monkeypatch, {
        "GEAR RATIO": [[100, 100, 200, 108]],
        "10": [[30, 100, 40, 108]],
    })

    with pytest.raises(ValueError):
        locate_table_value(
            None, "GEAR RATIO", "10"
        )


def test_ambiguous_values_are_rejected(monkeypatch):

    mock_quotes(monkeypatch, {
        "GEAR RATIO": [[30, 100, 100, 108]],
        "10": [
            [300, 100, 310, 108],
            [350, 100, 360, 108],
        ],
    })

    with pytest.raises(ValueError):
        locate_table_value(
            None, "GEAR RATIO", "10"
        )


def test_excessive_horizontal_gap(monkeypatch):

    mock_quotes(monkeypatch, {
        "GEAR RATIO": [[30, 100, 100, 108]],
        "10": [[600, 100, 610, 108]],
    })

    with pytest.raises(ValueError):
        locate_table_value(
            None, "GEAR RATIO", "10"
        )


@pytest.mark.parametrize(
    "rotation, expected",
    [
        (0, (100, 200)),
        (90, (400, 100)),
        (180, (500, 600)),
        (270, (200, 700)),
    ],
)
def test_inverse_pdf_rotation(rotation, expected):

    result = inverse_pdf_point(
        x=100,
        y=200,
        width=600,
        height=800,
        rotation=rotation,
    )

    assert result == expected


def test_unsupported_rotation_is_rejected():

    with pytest.raises(ValueError):
        inverse_pdf_point(
            100, 200, 600, 800, 45
        )


def test_original_pdf_cannot_be_overwritten(tmp_path):

    document = tmp_path / "original.pdf"

    with pytest.raises(
        ValueError,
        match="Cannot overwrite",
    ):
        highlight_table_values(
            document,
            document,
            [],
        )

@pytest.mark.parametrize("rotation", [0, 90, 180, 270])
def test_actual_pdf_highlight_rotation(tmp_path, rotation):

    import hashlib
    import pdfplumber

    from reportlab.pdfgen import canvas
    from pypdf import PdfReader, PdfWriter
    from kdb_tools.ground import Paper, iou, MIN_IOU

    base = tmp_path / "base.pdf"
    source = tmp_path / f"source-{rotation}.pdf"
    destination = tmp_path / f"marked-{rotation}.pdf"

    # Create a standard synthetic PDF.
    c = canvas.Canvas(
        str(base),
        pagesize=(600, 800),
    )

    c.setFont("Helvetica", 12)
    c.drawString(100, 200, "96.00")
    c.showPage()
    c.save()

    # Apply the requested page rotation.
    reader = PdfReader(base)
    writer = PdfWriter()

    page = reader.pages[0]
    page.rotate(rotation)

    writer.add_page(page)

    with source.open("wb") as output:
        writer.write(output)

    # Verify the synthetic PDF.
    assert len(PdfReader(source).pages) == 1

    original_hash = hashlib.sha256(
        source.read_bytes()
    ).hexdigest()

    with pdfplumber.open(source) as pdf:

        assert len(pdf.pages) == 1

        boxes = pdf_tables.find_quote(
            pdf.pages[0],
            "96.00",
        )

    assert len(boxes) == 1

    bbox = boxes[0]

    # Generate the corrected annotation.
    results = highlight_table_values(
        source,
        destination,
        [(1, "96.00", "efficiency test", bbox)],
    )

    assert results == [True]

    # Verify annotation alignment.
    paper = Paper(destination)

    try:
        highlights = paper.highlights(1)
    finally:
        paper.close()

    assert len(highlights) == 1

    overlap = iou(bbox, highlights[0])

    assert overlap >= MIN_IOU
    assert overlap == pytest.approx(1.0, abs=0.001)

    # Confirm the original PDF was preserved.
    assert hashlib.sha256(
        source.read_bytes()
    ).hexdigest() == original_hash

    # Confirm the rotation was preserved.
    assert PdfReader(
        destination
    ).pages[0].rotation == rotation

def test_ocr_efficiency_vertical_offset(monkeypatch):

    expected = [303.46, 233.91, 325.22, 240.91]

    mock_quotes(monkeypatch, {
        "EFFICIENCY": [
            [27.9, 231.38, 68.81, 238.38]
        ],
        "94.00%": [expected],
    })

    result = locate_table_value(
        None, "EFFICIENCY", "94.00%"
    )

    assert result == expected

    # The previous tolerance rejects this OCR offset.
    with pytest.raises(ValueError, match="found 0"):

        locate_table_value(
            None,
            "EFFICIENCY",
            "94.00%",
            row_tolerance=2.0,
        )


def test_offset_beyond_new_tolerance_is_rejected(
    monkeypatch,
):

    mock_quotes(monkeypatch, {
        "EFFICIENCY": [[30, 100, 100, 108]],
        "94.00%": [[300, 103.5, 330, 111.5]],
    })

    with pytest.raises(ValueError, match="found 0"):

        locate_table_value(
            None, "EFFICIENCY", "94.00%"
        )


def test_ocr_ambiguous_candidates_are_rejected(
    monkeypatch,
):

    mock_quotes(monkeypatch, {
        "EFFICIENCY": [[30, 100, 100, 108]],
        "94.00%": [
            [300, 102.5, 330, 110.5],
            [300, 97.5, 330, 105.5],
        ],
    })

    with pytest.raises(ValueError, match="found 2"):

        locate_table_value(
            None, "EFFICIENCY", "94.00%"
        )
