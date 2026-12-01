"""Tests for the equivalent J5 transmission."""

import math

import pytest
import yaml

from twinagent.derive import derive_j5_transmission


def quantity(value, unit):
    return {
        "value": value,
        "unit": unit,
    }


def write_page(path, metadata):
    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    path.write_text(
        "---\n"
        + yaml.safe_dump(metadata, sort_keys=False)
        + "---\n\n# Test page\n",
        encoding="utf-8",
    )


@pytest.fixture
def j5_data(tmp_path):

    motor = {
        "type": "Motor",
        "title": "J5 Motor",
        "quantities": {
            "holding_torque": quantity(0.44, "N m"),
            "lead_screw_lead": quantity(8.0, "mm"),
            "step_angle": quantity(1.8, "deg"),
        },
    }

    gearbox = {
        "type": "Gearbox",
        "title": "J5 Gearbox",
        "quantities": {
            "driven_pulley_teeth": quantity(15, "1"),
            "belt_tooth_pitch": quantity(5.08, "mm"),
        },
    }

    write_page(
        tmp_path / "motors/j5.md",
        motor,
    )

    write_page(
        tmp_path / "gearboxes/j5.md",
        gearbox,
    )

    return tmp_path, motor, gearbox


def test_j5_nominal_transmission(j5_data):

    root, _, _ = j5_data

    result = derive_j5_transmission(root)

    expected = {
        "pulley_pitch_circumference": (76.2, "mm"),
        "ratio": (9.525, "1"),
        "ideal_joint_holding_torque": (4.191, "N m"),
        "joint_rotation_per_step": (1.8 / 9.525, "deg"),
    }

    assert set(result) == set(expected)

    for name, (value, unit) in expected.items():

        assert math.isclose(
            result[name]["value"],
            value,
            rel_tol=1e-9,
        )

        assert result[name]["unit"] == unit
        assert "formula" in result[name]


def test_j5_uses_actual_input_values(j5_data):

    root, motor, gearbox = j5_data

    motor["quantities"]["lead_screw_lead"]["value"] = 4

    gearbox["quantities"]["driven_pulley_teeth"]["value"] = 20

    write_page(root / "motors/j5.md", motor)
    write_page(root / "gearboxes/j5.md", gearbox)

    result = derive_j5_transmission(root)

    assert result["ratio"]["value"] == pytest.approx(25.4)

    assert result["ideal_joint_holding_torque"][
        "value"
    ] == pytest.approx(11.176)


@pytest.mark.parametrize(
    "page_name,name,value,unit",
    [
        ("motor", "lead_screw_lead", 0, "mm"),
        ("motor", "lead_screw_lead", -8, "mm"),
        ("motor", "lead_screw_lead", 8, "m"),
        ("motor", "holding_torque", 0, "N m"),
        ("motor", "holding_torque", -1, "N m"),
        ("motor", "holding_torque", 0.44, "N"),
        ("motor", "step_angle", 0, "deg"),
        ("motor", "step_angle", 361, "deg"),
        ("motor", "step_angle", 1.8, "rad"),
        ("gearbox", "driven_pulley_teeth", 0, "1"),
        ("gearbox", "driven_pulley_teeth", 15.5, "1"),
        ("gearbox", "driven_pulley_teeth", -15, "1"),
        ("gearbox", "belt_tooth_pitch", 0, "mm"),
        ("gearbox", "belt_tooth_pitch", -5, "mm"),
        ("gearbox", "belt_tooth_pitch", 5.08, "m"),
        ("gearbox", "belt_tooth_pitch", float("nan"), "mm"),
        ("gearbox", "belt_tooth_pitch", float("inf"), "mm"),
    ],
)
def test_j5_rejects_invalid_inputs(
    j5_data,
    page_name,
    name,
    value,
    unit,
):

    root, motor, gearbox = j5_data

    if page_name == "motor":
        metadata = motor
        path = root / "motors/j5.md"
    else:
        metadata = gearbox
        path = root / "gearboxes/j5.md"

    metadata["quantities"][name] = quantity(
        value,
        unit,
    )

    write_page(path, metadata)

    with pytest.raises(ValueError):
        derive_j5_transmission(root)


def test_j5_missing_pitch(j5_data):

    root, _, gearbox = j5_data

    del gearbox["quantities"]["belt_tooth_pitch"]

    write_page(
        root / "gearboxes/j5.md",
        gearbox,
    )

    with pytest.raises(ValueError):
        derive_j5_transmission(root)


@pytest.mark.parametrize(
    "page_name",
    ["motor", "gearbox"],
)
def test_j5_rejects_wrong_page_type(
    j5_data,
    page_name,
):

    root, motor, gearbox = j5_data

    if page_name == "motor":
        motor["type"] = "Link"
        write_page(root / "motors/j5.md", motor)
    else:
        gearbox["type"] = "Link"
        write_page(root / "gearboxes/j5.md", gearbox)

    with pytest.raises(ValueError):
        derive_j5_transmission(root)


def test_j5_derivation_is_read_only(j5_data):

    root, _, _ = j5_data

    motor = root / "motors/j5.md"
    gearbox = root / "gearboxes/j5.md"

    before_motor = motor.read_bytes()
    before_gearbox = gearbox.read_bytes()

    derive_j5_transmission(root)

    assert motor.read_bytes() == before_motor
    assert gearbox.read_bytes() == before_gearbox


from twinagent.derive import (
    load_page,
    write_j5_transmission,
)


def test_j5_writer_persists_quantities(j5_data):

    root, _, _ = j5_data

    expected = derive_j5_transmission(root)

    result = write_j5_transmission(root)

    metadata = load_page(
        root / "gearboxes/j5.md"
    )

    assert result == expected

    for name, quantity in expected.items():
        assert metadata["quantities"][name] == quantity


def test_j5_writer_preserves_existing_quantities(j5_data):

    root, _, gearbox = j5_data

    write_j5_transmission(root)

    metadata = load_page(
        root / "gearboxes/j5.md"
    )

    for name, quantity in gearbox["quantities"].items():
        assert metadata["quantities"][name] == quantity


def test_j5_writer_preserves_sources(j5_data):

    root, _, gearbox = j5_data

    gearbox["sources"] = [
        {
            "id": "test-source",
            "resource": "/documents/test.pdf",
            "page": 1,
            "quote": "Test evidence",
        }
    ]

    page = root / "gearboxes/j5.md"

    write_page(page, gearbox)

    write_j5_transmission(root)

    metadata = load_page(page)

    assert metadata["sources"] == gearbox["sources"]


def test_j5_writer_preserves_motor(j5_data):

    root, _, _ = j5_data

    page = root / "motors/j5.md"

    before = page.read_bytes()

    write_j5_transmission(root)

    assert page.read_bytes() == before


def test_j5_writer_is_idempotent(j5_data):

    root, _, _ = j5_data

    page = root / "gearboxes/j5.md"

    first = write_j5_transmission(root)

    before = page.read_bytes()

    second = write_j5_transmission(root)

    assert first == second

    assert page.read_bytes() == before

    assert page.read_text().count(
        "## Derived J5 transmission"
    ) == 1


def test_j5_writer_rejects_conflicts(j5_data):

    root, _, gearbox = j5_data

    gearbox["quantities"]["ratio"] = quantity(
        999,
        "1",
    )

    page = root / "gearboxes/j5.md"

    write_page(page, gearbox)

    before = page.read_bytes()

    with pytest.raises(
        ValueError,
        match="Conflicting derived quantity",
    ):
        write_j5_transmission(root)

    assert page.read_bytes() == before


def test_j5_writer_preserves_documentation(j5_data):

    root, _, _ = j5_data

    page = root / "gearboxes/j5.md"

    documentation = (
        "\n## Belt pitch unit conversion\n\n"
        "- Original value: 0.200 inches\n"
        "- Converted value: 5.08 mm\n"
    )

    with page.open("a", encoding="utf-8") as handle:
        handle.write(documentation)

    write_j5_transmission(root)

    assert documentation in page.read_text()


def test_j5_writer_rejects_incomplete_section(j5_data):

    root, _, _ = j5_data

    page = root / "gearboxes/j5.md"

    with page.open("a", encoding="utf-8") as handle:
        handle.write(
            "\n## Derived J5 transmission\n"
        )

    before = page.read_bytes()

    with pytest.raises(
        ValueError,
        match="requires review",
    ):
        write_j5_transmission(root)

    assert page.read_bytes() == before


@pytest.mark.parametrize("existing_transmission", [True, False])
@pytest.mark.parametrize("page_type", ["Motor", "Gearbox"])
def test_j5_ingestion_preserves_transmission(
    j5_data,
    existing_transmission,
    page_type,
):
    from twinagent import ingest

    root, _, _ = j5_data

    if existing_transmission:
        write_j5_transmission(root)

    page = root / "gearboxes/j5.md"

    before = load_page(page)

    if page_type == "Motor":
        name = "current_per_phase"
        number = 1.68
        unit = "A"
    else:
        name = "driven_pulley_bore"
        number = 8
        unit = "mm"

    document = (
        root / "documents"
        / f"j5-{page_type.lower()}-test.csv"
    )

    document.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    document.write_text(
        f"parameter,value\n{name},{number}\n",
        encoding="utf-8",
    )

    found = ingest.Found.model_validate({
        "from_cells": [
            {
                "entity": "J5",
                "page_type": page_type,
                "name": name,
                "number": number,
                "unit": unit,
                "cell": "B2",
                "value": str(number),
                "sheet": None,
            }
        ]
    })

    derived_names = {
        "pulley_pitch_circumference",
        "ratio",
        "ideal_joint_holding_torque",
        "joint_rotation_per_step",
    }

    # Replay the same ingestion twice.
    for _ in range(2):

        ingest.write_pages(root, document, found)

        after = load_page(page)

        for key, quantity in before["quantities"].items():
            assert after["quantities"][key] == quantity

        directory = {
            "Motor": "motors",
            "Gearbox": "gearboxes",
        }[page_type]

        target = load_page(
            root / directory / "j5.md"
        )

        assert target["quantities"][name]["value"] == number

        body = page.read_text(encoding="utf-8")

        if existing_transmission:

            assert derived_names.issubset(
                after["quantities"]
            )

            assert body.count(
                "## Derived J5 transmission"
            ) == 1

            assert body.count(
                "### J5 transmission modeling limitations"
            ) == 1

            assert after["quantities"]["ratio"][
                "value"
            ] == pytest.approx(9.525)

            assert after["quantities"][
                "ideal_joint_holding_torque"
            ]["value"] == pytest.approx(4.191)

        else:

            assert not derived_names.intersection(
                after["quantities"]
            )

            assert "## Derived J5 transmission" not in body
