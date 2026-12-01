"""Regression tests for cross-page engineering formulas."""

import pytest
import yaml

from twinagent.derive import derive_torque


def write_page(path, page_type, quantities):

    path.parent.mkdir(parents=True, exist_ok=True)

    metadata = {
        "type": page_type,
        "title": f"J1 {page_type}",
        "quantities": quantities,
    }

    path.write_text(
        "---\n"
        + yaml.safe_dump(metadata, sort_keys=False)
        + "---\n"
    )


@pytest.fixture
def torque_fixture(tmp_path):

    motor = {
        "holding_torque": {
            "value": 0.39,
            "unit": "N m",
        },
    }

    gearbox = {
        "ratio": {
            "value": 10,
            "unit": "1",
        },
        "efficiency": {
            "value": 0.96,
            "unit": "1",
        },
        "belt_ratio": {
            "value": 4,
            "unit": "1",
        },
        "max_permissible_torque": {
            "value": 5,
            "unit": "N m",
        },
    }

    return tmp_path, motor, gearbox


def prepare_pages(root, motor, gearbox):

    write_page(
        root / "motors/j1.md",
        "Motor",
        motor,
    )

    write_page(
        root / "gearboxes/j1.md",
        "Gearbox",
        gearbox,
    )


def test_valid_torque(torque_fixture):

    root, motor, gearbox = torque_fixture

    prepare_pages(root, motor, gearbox)

    result = derive_torque(root, "j1")

    output = result["estimated_gearbox_output_torque"]
    joint = result["estimated_joint_holding_torque"]

    assert output["value"] == pytest.approx(3.744)
    assert joint["value"] == pytest.approx(14.976)

    assert output["unit"] == "N m"
    assert joint["unit"] == "N m"

    assert output["formula"] == (
        "/motors/j1.md#holding_torque * "
        "/gearboxes/j1.md#ratio * "
        "/gearboxes/j1.md#efficiency"
    )

    assert joint["formula"] == (
        "/gearboxes/j1.md"
        "#estimated_gearbox_output_torque * "
        "/gearboxes/j1.md#belt_ratio"
    )


@pytest.mark.parametrize(
    "name",
    [
        "ratio",
        "efficiency",
        "belt_ratio",
        "max_permissible_torque",
    ],
)
def test_missing_gearbox_quantity(
    torque_fixture, name
):

    root, motor, gearbox = torque_fixture

    del gearbox[name]

    prepare_pages(root, motor, gearbox)

    with pytest.raises(
        ValueError,
        match="Missing quantity",
    ):
        derive_torque(root, "j1")


def test_missing_motor_torque(torque_fixture):

    root, motor, gearbox = torque_fixture

    del motor["holding_torque"]

    prepare_pages(root, motor, gearbox)

    with pytest.raises(
        ValueError,
        match="Missing quantity",
    ):
        derive_torque(root, "j1")


def test_wrong_torque_unit(torque_fixture):

    root, motor, gearbox = torque_fixture

    motor["holding_torque"]["unit"] = "A"

    prepare_pages(root, motor, gearbox)

    with pytest.raises(
        ValueError,
        match="Incorrect unit",
    ):
        derive_torque(root, "j1")


@pytest.mark.parametrize(
    "value",
    [0, -1, float("inf"), float("nan"), True],
)
def test_invalid_ratio(torque_fixture, value):

    root, motor, gearbox = torque_fixture

    gearbox["ratio"]["value"] = value

    prepare_pages(root, motor, gearbox)

    with pytest.raises(
        ValueError,
        match="Invalid value",
    ):
        derive_torque(root, "j1")


def test_efficiency_above_one(torque_fixture):

    root, motor, gearbox = torque_fixture

    gearbox["efficiency"]["value"] = 1.1

    prepare_pages(root, motor, gearbox)

    with pytest.raises(
        ValueError,
        match="efficiency cannot exceed 1",
    ):
        derive_torque(root, "j1")


def test_excessive_gearbox_torque(torque_fixture):

    root, motor, gearbox = torque_fixture

    motor["holding_torque"]["value"] = 1.0

    prepare_pages(root, motor, gearbox)

    with pytest.raises(
        ValueError,
        match="exceeds",
    ):
        derive_torque(root, "j1")


def test_invalid_joint(torque_fixture):

    root, _, _ = torque_fixture

    with pytest.raises(
        ValueError,
        match="Invalid joint identifier",
    ):
        derive_torque(root, "j7")


def test_j5_requires_linear_model(torque_fixture):

    root, _, _ = torque_fixture

    with pytest.raises(
        ValueError,
        match="linear-drive torque model",
    ):
        derive_torque(root, "j5")


def test_nonfinite_joint_output(torque_fixture):

    root, motor, gearbox = torque_fixture

    gearbox["belt_ratio"]["value"] = 1e308

    prepare_pages(root, motor, gearbox)

    with pytest.raises(
        ValueError,
        match="Calculated torque must be finite",
    ):
        derive_torque(root, "j1")


def test_calculation_does_not_modify_pages(
    torque_fixture,
):

    root, motor, gearbox = torque_fixture

    prepare_pages(root, motor, gearbox)

    motor_path = root / "motors/j1.md"
    gearbox_path = root / "gearboxes/j1.md"

    motor_before = motor_path.read_bytes()
    gearbox_before = gearbox_path.read_bytes()

    first = derive_torque(root, "j1")
    second = derive_torque(root, "j1")

    assert first == second

    assert motor_path.read_bytes() == motor_before
    assert gearbox_path.read_bytes() == gearbox_before


# Derived torque writer regression tests.

def test_write_derived_torque(torque_fixture):

    from twinagent.derive import (
        load_page,
        write_derived_torque,
    )

    root, motor, gearbox = torque_fixture

    prepare_pages(root, motor, gearbox)

    page = root / "gearboxes/j1.md"

    before = load_page(page)

    result = write_derived_torque(root, "j1")

    after = load_page(page)

    for name, quantity in before["quantities"].items():
        assert after["quantities"][name] == quantity

    for name, quantity in result.items():
        assert after["quantities"][name] == quantity

    assert len(after["quantities"]) == 6

    assert "effort_limit" not in after["quantities"]

    assert "## Derived torque estimates" in page.read_text()


def test_write_torque_preserves_sources(torque_fixture):

    from twinagent.derive import (
        load_page,
        write_derived_torque,
    )

    root, motor, gearbox = torque_fixture

    prepare_pages(root, motor, gearbox)

    page = root / "gearboxes/j1.md"

    metadata = load_page(page)

    metadata["sources"] = [
        {
            "id": "source-ratio",
            "resource": "/documents/test.csv",
            "cell": "B2",
            "value": "10",
        },
    ]

    page.write_text(
        "---\n"
        + yaml.safe_dump(metadata, sort_keys=False)
        + "---\n"
    )

    write_derived_torque(root, "j1")

    after = load_page(page)

    assert after["sources"] == metadata["sources"]


def test_write_torque_repeated(torque_fixture):

    from twinagent.derive import write_derived_torque

    root, motor, gearbox = torque_fixture

    prepare_pages(root, motor, gearbox)

    page = root / "gearboxes/j1.md"

    first = write_derived_torque(root, "j1")

    before = page.read_bytes()

    second = write_derived_torque(root, "j1")

    assert first == second
    assert page.read_bytes() == before


def test_write_torque_conflict(torque_fixture):

    from twinagent.derive import (
        load_page,
        write_derived_torque,
    )

    root, motor, gearbox = torque_fixture

    prepare_pages(root, motor, gearbox)

    page = root / "gearboxes/j1.md"

    write_derived_torque(root, "j1")

    metadata = load_page(page)

    metadata["quantities"][
        "estimated_joint_holding_torque"
    ]["value"] = 20.0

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
        match="Conflicting derived quantity",
    ):
        write_derived_torque(root, "j1")

    assert page.read_bytes() == before


def test_write_torque_invalid_input(torque_fixture):

    from twinagent.derive import write_derived_torque

    root, motor, gearbox = torque_fixture

    motor["holding_torque"]["value"] = 1.0

    prepare_pages(root, motor, gearbox)

    page = root / "gearboxes/j1.md"

    before = page.read_bytes()

    with pytest.raises(
        ValueError,
        match="exceeds",
    ):
        write_derived_torque(root, "j1")

    assert page.read_bytes() == before


def test_torque_documentation_has_no_uncited_prose(
    torque_fixture,
):

    from kdb_tools.validate import prose_sentences
    from twinagent.derive import write_derived_torque

    root, motor, gearbox = torque_fixture

    prepare_pages(root, motor, gearbox)

    write_derived_torque(root, "j1")

    page = root / "gearboxes/j1.md"

    body = page.read_text().split("---", 2)[2]

    assert list(prose_sentences(body)) == []

    assert "### Modeling assumptions and limitations" in body

    assert "- Assumption: ideal belt transmission" in body

    assert "- Limitation: joint effort limit not verified" in body


@pytest.mark.parametrize("existing_torque", [True, False])
def test_ingestion_preserves_torque_state(
    torque_fixture,
    existing_torque,
):
    from twinagent import ingest
    from twinagent.derive import (
        load_page,
        write_derived_torque,
    )

    root, motor, gearbox = torque_fixture

    prepare_pages(root, motor, gearbox)

    if existing_torque:
        write_derived_torque(root, "j1")

    page = root / "gearboxes/j1.md"

    before = load_page(page)

    # Create synthetic spreadsheet evidence.
    document = root / "documents" / "gearbox-test.csv"

    document.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    document.write_text(
        "parameter,value\n"
        "manufacturer_ratio,10\n",
        encoding="utf-8",
    )

    found = ingest.Found.model_validate({
        "from_cells": [
            {
                "entity": "J1",
                "page_type": "Gearbox",
                "name": "manufacturer_ratio",
                "number": 10,
                "unit": "1",
                "cell": "B2",
                "value": "10",
                "sheet": None,
            }
        ]
    })

    # Replay ingestion twice.
    for _ in range(2):

        ingest.write_pages(root, document, found)

        after = load_page(page)

        for name, quantity in before["quantities"].items():
            assert after["quantities"][name] == quantity

        assert (
            after["quantities"]["manufacturer_ratio"]["value"]
            == 10
        )

        body = page.read_text()

        if existing_torque:

            assert body.count(
                "## Derived torque estimates"
            ) == 1

            assert body.count(
                "### Modeling assumptions and limitations"
            ) == 1

            assert "- Assumption: ideal belt transmission" in body

            assert (
                after["quantities"]
                ["estimated_joint_holding_torque"]["value"]
                == pytest.approx(14.976)
            )

        else:

            assert "## Derived torque estimates" not in body

            assert (
                "estimated_joint_holding_torque"
                not in after["quantities"]
            )

            assert (
                "estimated_gearbox_output_torque"
                not in after["quantities"]
            )


# Manufacturer-constrained torque regression tests.

from twinagent.derive import derive_constrained_torque


@pytest.mark.parametrize(
    "holding, ratio, efficiency, rated, theoretical, constrained",
    [
        (0.39, 10, 0.96, 5, 3.744, 3.744),
        (1.02, 50, 0.94, 25, 47.94, 25),
        (0.39, 50, 0.94, 10, 18.33, 10),
        (0.14, 16, 0.94, 4, 2.1056, 2.1056),
        (0.125, 20, 0.94, 8.5, 2.35, 2.35),
        (1.0, 10, 1.0, 10, 10, 10),
    ],
)
def test_constrained_torque_values(
    torque_fixture,
    holding,
    ratio,
    efficiency,
    rated,
    theoretical,
    constrained,
):
    root, motor, gearbox = torque_fixture

    motor["holding_torque"]["value"] = holding
    gearbox["ratio"]["value"] = ratio
    gearbox["efficiency"]["value"] = efficiency
    gearbox["max_permissible_torque"]["value"] = rated

    prepare_pages(root, motor, gearbox)

    result = derive_constrained_torque(root, "j1")

    assert result[
        "theoretical_gearbox_output_torque"
    ]["value"] == pytest.approx(theoretical)

    assert result[
        "constrained_gearbox_output_torque"
    ]["value"] == pytest.approx(constrained)

    for quantity in result.values():
        assert quantity["unit"] == "N m"
        assert "formula" in quantity


def test_constrained_torque_without_belt(torque_fixture):

    root, motor, gearbox = torque_fixture

    del gearbox["belt_ratio"]

    prepare_pages(root, motor, gearbox)

    result = derive_constrained_torque(root, "j1")

    assert result[
        "constrained_gearbox_output_torque"
    ]["value"] == pytest.approx(3.744)


@pytest.mark.parametrize(
    "name",
    ["ratio", "efficiency", "max_permissible_torque"],
)
def test_constrained_torque_missing_quantity(
    torque_fixture, name
):
    root, motor, gearbox = torque_fixture

    del gearbox[name]

    prepare_pages(root, motor, gearbox)

    with pytest.raises(
        ValueError, match="Missing quantity"
    ):
        derive_constrained_torque(root, "j1")


@pytest.mark.parametrize(
    "value",
    [0, -1, float("inf"), float("nan"), True],
)
def test_constrained_torque_invalid_rating(
    torque_fixture, value
):
    root, motor, gearbox = torque_fixture

    gearbox["max_permissible_torque"]["value"] = value

    prepare_pages(root, motor, gearbox)

    with pytest.raises(
        ValueError, match="Invalid value"
    ):
        derive_constrained_torque(root, "j1")


def test_constrained_torque_invalid_efficiency(
    torque_fixture,
):
    root, motor, gearbox = torque_fixture

    gearbox["efficiency"]["value"] = 1.1

    prepare_pages(root, motor, gearbox)

    with pytest.raises(
        ValueError, match="efficiency cannot exceed 1"
    ):
        derive_constrained_torque(root, "j1")


def test_constrained_torque_wrong_unit(torque_fixture):

    root, motor, gearbox = torque_fixture

    gearbox["max_permissible_torque"]["unit"] = "A"

    prepare_pages(root, motor, gearbox)

    with pytest.raises(
        ValueError, match="Incorrect unit"
    ):
        derive_constrained_torque(root, "j1")


def test_constrained_torque_j5_excluded(torque_fixture):

    root, _, _ = torque_fixture

    with pytest.raises(
        ValueError, match="linear-drive torque model"
    ):
        derive_constrained_torque(root, "j5")


def test_constrained_torque_invalid_joint(torque_fixture):

    root, _, _ = torque_fixture

    with pytest.raises(
        ValueError, match="Invalid joint identifier"
    ):
        derive_constrained_torque(root, "j7")


def test_constrained_torque_overflow(torque_fixture):

    root, motor, gearbox = torque_fixture

    motor["holding_torque"]["value"] = 1e308

    prepare_pages(root, motor, gearbox)

    with pytest.raises(
        ValueError, match="finite and positive"
    ):
        derive_constrained_torque(root, "j1")


def test_constrained_torque_cancellation(torque_fixture):

    root, motor, gearbox = torque_fixture

    gearbox["max_permissible_torque"]["value"] = 1e-20

    prepare_pages(root, motor, gearbox)

    with pytest.raises(
        ValueError, match="arithmetic is inaccurate"
    ):
        derive_constrained_torque(root, "j1")


def test_constrained_torque_read_only(torque_fixture):

    root, motor, gearbox = torque_fixture

    prepare_pages(root, motor, gearbox)

    paths = [
        root / "motors/j1.md",
        root / "gearboxes/j1.md",
    ]

    before = {
        path: path.read_bytes()
        for path in paths
    }

    first = derive_constrained_torque(root, "j1")
    second = derive_constrained_torque(root, "j1")

    assert first == second

    for path in paths:
        assert path.read_bytes() == before[path]


@pytest.mark.parametrize("holding", [0.39, 1.0])
def test_constrained_torque_official_formula(
    torque_fixture, holding
):
    from types import SimpleNamespace
    from kdb_tools.formula import evaluate

    root, motor, gearbox = torque_fixture

    motor["holding_torque"]["value"] = holding

    prepare_pages(root, motor, gearbox)

    result = derive_constrained_torque(root, "j1")

    pages = {
        "motors/j1.md": motor,
        "gearboxes/j1.md": {**gearbox, **result},
    }

    bundle = SimpleNamespace(
        concepts=[
            SimpleNamespace(rel=relative)
            for relative in pages
        ]
    )

    def lookup(page_rel, name):
        return pages[page_rel][name]["value"]

    for quantity in result.values():

        calculated = evaluate(
            bundle,
            quantity["formula"],
            lookup,
        )

        assert calculated == pytest.approx(
            quantity["value"]
        )


# Constrained torque writer regression tests.

from twinagent.derive import (
    load_page,
    write_constrained_torque,
)


def test_write_constrained_torque(torque_fixture):

    root, motor, gearbox = torque_fixture

    prepare_pages(root, motor, gearbox)

    page = root / "gearboxes/j1.md"

    before = load_page(page)

    result = write_constrained_torque(root, "j1")

    after = load_page(page)

    for name, quantity in before["quantities"].items():
        assert after["quantities"][name] == quantity

    for name, quantity in result.items():
        assert after["quantities"][name] == quantity

    assert len(after["quantities"]) == 6

    assert "effort_limit" not in after["quantities"]

    assert (
        "## Manufacturer-constrained torque"
        in page.read_text()
    )


def test_write_constrained_torque_preserves_sources(
    torque_fixture,
):
    root, motor, gearbox = torque_fixture

    prepare_pages(root, motor, gearbox)

    page = root / "gearboxes/j1.md"
    metadata = load_page(page)

    metadata["sources"] = [
        {
            "id": "source-ratio",
            "resource": "/documents/test.csv",
            "cell": "B2",
            "value": "10",
        }
    ]

    page.write_text(
        "---\n"
        + yaml.safe_dump(metadata, sort_keys=False)
        + "---\n"
    )

    write_constrained_torque(root, "j1")

    after = load_page(page)

    assert after["sources"] == metadata["sources"]


def test_write_constrained_torque_repeated(
    torque_fixture,
):
    root, motor, gearbox = torque_fixture

    prepare_pages(root, motor, gearbox)

    page = root / "gearboxes/j1.md"

    first = write_constrained_torque(root, "j1")
    before = page.read_bytes()

    second = write_constrained_torque(root, "j1")

    assert first == second
    assert page.read_bytes() == before

    assert page.read_text().count(
        "## Manufacturer-constrained torque"
    ) == 1


@pytest.mark.parametrize(
    "name",
    [
        "theoretical_gearbox_output_torque",
        "constrained_gearbox_output_torque",
    ],
)
def test_write_constrained_torque_conflict(
    torque_fixture, name
):
    root, motor, gearbox = torque_fixture

    prepare_pages(root, motor, gearbox)

    page = root / "gearboxes/j1.md"

    write_constrained_torque(root, "j1")

    metadata = load_page(page)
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
        match="Conflicting derived quantity",
    ):
        write_constrained_torque(root, "j1")

    assert page.read_bytes() == before


def test_write_constrained_torque_invalid_input(
    torque_fixture,
):
    root, motor, gearbox = torque_fixture

    gearbox["efficiency"]["value"] = 1.1

    prepare_pages(root, motor, gearbox)

    page = root / "gearboxes/j1.md"
    before = page.read_bytes()

    with pytest.raises(
        ValueError,
        match="efficiency cannot exceed 1",
    ):
        write_constrained_torque(root, "j1")

    assert page.read_bytes() == before


def test_write_constrained_torque_preserves_legacy(
    torque_fixture,
):
    from twinagent.derive import write_derived_torque

    root, motor, gearbox = torque_fixture

    prepare_pages(root, motor, gearbox)

    page = root / "gearboxes/j1.md"

    legacy = write_derived_torque(root, "j1")

    write_constrained_torque(root, "j1")

    after = load_page(page)

    for name, quantity in legacy.items():
        assert after["quantities"][name] == quantity

    body = page.read_text()

    assert body.count(
        "## Derived torque estimates"
    ) == 1

    assert body.count(
        "## Manufacturer-constrained torque"
    ) == 1

    assert len(after["quantities"]) == 8


def test_constrained_torque_documentation(
    torque_fixture,
):
    from kdb_tools.validate import prose_sentences

    root, motor, gearbox = torque_fixture

    prepare_pages(root, motor, gearbox)

    write_constrained_torque(root, "j1")

    page = root / "gearboxes/j1.md"

    body = page.read_text().split("---", 2)[2]

    assert list(prose_sentences(body)) == []

    assert (
        "### Constrained torque modeling limitations"
        in body
    )

    assert (
        "- Limitation: continuous operating torque not established"
        in body
    )

    assert (
        "- Limitation: joint effort limit not verified"
        in body
    )


@pytest.mark.parametrize("legacy", [False, True])
@pytest.mark.parametrize("constrained", [False, True])
@pytest.mark.parametrize("page_type", ["Motor", "Gearbox"])
def test_ingestion_preserves_constrained_torque(
    torque_fixture,
    legacy,
    constrained,
    page_type,
):
    from twinagent import ingest
    from twinagent.derive import (
        load_page,
        write_derived_torque,
        write_constrained_torque,
    )

    root, motor, gearbox = torque_fixture

    prepare_pages(root, motor, gearbox)

    if legacy:
        write_derived_torque(root, "j1")

    if constrained:
        write_constrained_torque(root, "j1")

    page = root / "gearboxes/j1.md"

    before = load_page(page)

    document = root / "documents" / "replay-test.csv"

    document.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    if page_type == "Gearbox":
        name = "manufacturer_ratio"
        number = 10
        unit = "1"
    else:
        name = "current_per_phase"
        number = 1.68
        unit = "A"

    document.write_text(
        f"parameter,value\n{name},{number}\n",
        encoding="utf-8",
    )

    found = ingest.Found.model_validate({
        "from_cells": [
            {
                "entity": "J1",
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

    legacy_names = {
        "estimated_gearbox_output_torque",
        "estimated_joint_holding_torque",
    }

    constrained_names = {
        "theoretical_gearbox_output_torque",
        "constrained_gearbox_output_torque",
    }

    for _ in range(2):

        ingest.write_pages(root, document, found)

        after = load_page(page)
        quantities = after["quantities"]
        body = page.read_text()

        for key, quantity in before["quantities"].items():
            assert quantities[key] == quantity

        for key in legacy_names:
            assert (key in quantities) == legacy

        for key in constrained_names:
            assert (key in quantities) == constrained

        assert body.count(
            "## Derived torque estimates"
        ) == int(legacy)

        assert body.count(
            "## Manufacturer-constrained torque"
        ) == int(constrained)

        assert body.count(
            "### Constrained torque modeling limitations"
        ) == int(constrained)

        if constrained:
            assert quantities[
                "constrained_gearbox_output_torque"
            ]["value"] == pytest.approx(3.744)

        assert "effort_limit" not in quantities

        folder = (
            "motors"
            if page_type == "Motor"
            else "gearboxes"
        )

        updated = load_page(
            root / folder / "j1.md"
        )

        assert updated["quantities"][name][
            "value"
        ] == pytest.approx(number)
