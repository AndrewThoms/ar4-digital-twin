"""Locate engineering specification values in PDF tables."""

from __future__ import annotations

from kdb_tools.locate import find_quote


def locate_table_value(
    page,
    label: str,
    value: str,
    *,
    row_tolerance: float = 2.0,
    max_horizontal_gap: float = 400.0,
) -> list[float]:
    """Locate a value to the right of its specification label."""

    labels = find_quote(page, label)
    values = find_quote(page, value)

    candidates = []

    for label_box in labels:

        label_y = (
            label_box[1] + label_box[3]
        ) / 2

        for value_box in values:

            value_y = (
                value_box[1] + value_box[3]
            ) / 2

            vertical_gap = abs(value_y - label_y)

            horizontal_gap = (
                value_box[0] - label_box[2]
            )

            same_row = (
                vertical_gap <= row_tolerance
            )

            correct_column = (
                0 <= horizontal_gap
                <= max_horizontal_gap
            )

            if same_row and correct_column:
                if value_box not in candidates:
                    candidates.append(value_box)

    if len(candidates) != 1:
        raise ValueError(
            f"Expected one table value for "
            f"{label!r} = {value!r}; "
            f"found {len(candidates)}"
        )

    return candidates[0]

def inverse_pdf_point(
    x: float,
    y: float,
    width: float,
    height: float,
    rotation: int,
) -> tuple[float, float]:
    """Convert displayed PDF coordinates to original coordinates."""

    rotation = rotation % 360

    if rotation == 0:
        return x, y

    if rotation == 90:
        return width - y, x

    if rotation == 180:
        return width - x, height - y

    if rotation == 270:
        return y, height - x

    raise ValueError(
        f"Unsupported PDF rotation: {rotation}"
    )


def highlight_table_values(
    source,
    destination,
    marks,
) -> list[bool]:
    """Highlight verified numerical PDF evidence."""

    from pathlib import Path

    import pdfplumber

    from pypdf import PdfReader, PdfWriter
    from pypdf.annotations import Highlight
    from pypdf.generic import (
        ArrayObject,
        FloatObject,
        NameObject,
        TextStringObject,
    )

    source = Path(source)
    destination = Path(destination)

    if source.resolve() == destination.resolve():
        raise ValueError(
            "Cannot overwrite the original PDF"
        )

    base = destination if destination.exists() else source

    reader = PdfReader(base)
    writer = PdfWriter(clone_from=reader)

    results = []

    with pdfplumber.open(source) as pdf:

        for page_no, quote, comment, bbox in marks:

            if not 1 <= page_no <= len(pdf.pages):
                raise ValueError(
                    f"Invalid PDF page: {page_no}"
                )

            matches = find_quote(
                pdf.pages[page_no - 1],
                quote,
            )

            if not any(
                all(
                    abs(a - b) <= 0.01
                    for a, b in zip(match, bbox)
                )
                for match in matches
            ):
                raise ValueError(
                    f"Unverified bounding box: {quote}"
                )

            page = reader.pages[page_no - 1]

            if (
                float(page.mediabox.left) != 0
                or float(page.mediabox.bottom) != 0
                or tuple(page.cropbox)
                != tuple(page.mediabox)
            ):
                raise ValueError(
                    "Unsupported PDF page box geometry"
                )

            width = float(page.mediabox.width)
            height = float(page.mediabox.height)

            rotation = page.rotation

            x0, y0, x1, y1 = bbox

            corners = [
                (x0, y1),
                (x1, y1),
                (x0, y0),
                (x1, y0),
            ]

            corrected = [
                inverse_pdf_point(
                    x, y, width, height, rotation
                )
                for x, y in corners
            ]

            xs = [p[0] for p in corrected]
            ys = [p[1] for p in corrected]

            rect = (
                min(xs),
                min(ys),
                max(xs),
                max(ys),
            )

            quads = ArrayObject([
                FloatObject(v)
                for point in corrected
                for v in point
            ])

            annotation = Highlight(
                rect=rect,
                quad_points=quads,
                highlight_color="ffe066",
            )

            annotation[NameObject("/Contents")] = (
                TextStringObject(comment)
            )

            writer.add_annotation(
                page_number=page_no - 1,
                annotation=annotation,
            )

            results.append(True)

    destination.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary = destination.with_suffix(".pdf.tmp")

    with temporary.open("wb") as output:
        writer.write(output)

    temporary.replace(destination)

    return results