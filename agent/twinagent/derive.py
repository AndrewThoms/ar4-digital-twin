"""Derive engineering quantities across kDB concept pages."""

from pathlib import Path
import math

import yaml


def load_page(path: Path) -> dict:
    """Load YAML frontmatter from a knowledge page."""

    sections = path.read_text(
        encoding="utf-8"
    ).split("---", 2)

    if len(sections) != 3 or sections[0].strip():
        raise ValueError(
            f"Invalid frontmatter: {path}"
        )

    metadata = yaml.safe_load(sections[1])

    if not isinstance(metadata, dict):
        raise ValueError(
            f"Invalid metadata: {path}"
        )

    return metadata


def positive_quantity(
    quantities: dict,
    name: str,
    unit: str,
) -> float:
    """Read and validate a positive engineering quantity."""

    if name not in quantities:
        raise ValueError(
            f"Missing quantity: {name}"
        )

    quantity = quantities[name]

    if quantity["unit"] != unit:
        raise ValueError(
            f"Incorrect unit for {name}: "
            f"expected {unit}"
        )

    value = quantity["value"]

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value <= 0
    ):
        raise ValueError(
            f"Invalid value for {name}: {value}"
        )

    return float(value)


def derive_torque(
    root: Path,
    joint: str,
) -> dict:
    """Calculate provisional holding-torque estimates."""

    joint = joint.lower()

    if joint not in {
        "j1", "j2", "j3", "j4", "j5", "j6"
    }:
        raise ValueError(
            f"Invalid joint identifier: {joint}"
        )

    if joint == "j5":
        raise ValueError(
            "J5 requires a linear-drive torque model"
        )

    motor_relative = f"motors/{joint}.md"
    gearbox_relative = f"gearboxes/{joint}.md"

    motor = load_page(root / motor_relative)
    gearbox = load_page(root / gearbox_relative)

    if motor.get("type") != "Motor":
        raise ValueError("Expected Motor page")

    if gearbox.get("type") != "Gearbox":
        raise ValueError("Expected Gearbox page")

    mq = motor["quantities"]
    gq = gearbox["quantities"]

    holding_torque = positive_quantity(
        mq, "holding_torque", "N m"
    )

    ratio = positive_quantity(
        gq, "ratio", "1"
    )

    efficiency = positive_quantity(
        gq, "efficiency", "1"
    )

    belt_ratio = positive_quantity(
        gq, "belt_ratio", "1"
    )

    max_torque = positive_quantity(
        gq, "max_permissible_torque", "N m"
    )

    if efficiency > 1:
        raise ValueError(
            "Gearbox efficiency cannot exceed 1"
        )

    gearbox_output = (
        holding_torque * ratio * efficiency
    )

    if gearbox_output > max_torque:
        raise ValueError(
            "Estimated gearbox output exceeds "
            "manufacturer permissible torque"
        )

    joint_output = gearbox_output * belt_ratio

    if not (
        math.isfinite(gearbox_output)
        and math.isfinite(joint_output)
    ):
        raise ValueError(
            "Calculated torque must be finite"
        )


    return {
        "estimated_gearbox_output_torque": {
            "value": gearbox_output,
            "unit": "N m",
            "formula": (
                f"/{motor_relative}#holding_torque * "
                f"/{gearbox_relative}#ratio * "
                f"/{gearbox_relative}#efficiency"
            ),
        },
        "estimated_joint_holding_torque": {
            "value": joint_output,
            "unit": "N m",
            "formula": (
                f"/{gearbox_relative}"
                "#estimated_gearbox_output_torque * "
                f"/{gearbox_relative}#belt_ratio"
            ),
        },
    }


def write_derived_torque(
    root: Path,
    joint: str,
) -> dict:
    """Write provisional torque estimates to a gearbox page."""

    derived = derive_torque(root, joint)

    joint = joint.lower()

    page = root / f"gearboxes/{joint}.md"

    metadata = load_page(page)

    quantities = metadata["quantities"]

    # Check all conflicts before modifying the page.
    for name, quantity in derived.items():

        if (
            name in quantities
            and quantities[name] != quantity
        ):
            raise ValueError(
                f"Conflicting derived quantity: {name}"
            )

    content = page.read_text(encoding="utf-8")

    body = content.split("---", 2)[2]

    heading = "## Derived torque estimates"

    # Avoid rewriting an identical completed page.
    if (
        all(
            quantities.get(name) == quantity
            for name, quantity in derived.items()
        )
        and heading in body
    ):
        print(f"Unchanged: {page}")
        return derived

    if heading in body:
        raise ValueError(
            "Existing torque section requires review"
        )

    quantities.update(derived)

    section = "\n" + heading + "\n\n"

    for name, quantity in derived.items():

        section += (
            f"- `{name}`: "
            f"{quantity['value']:.6g} "
            f"{quantity['unit']}\n\n"
            f"- Formula: `{quantity['formula']}`\n\n"
        )

    section += (
        "### Modeling assumptions and limitations\n\n"
        "- Status: provisional holding-torque-based estimates\n"
        "- Assumption: stated gearbox efficiency applies\n"
        "- Assumption: ideal belt transmission\n"
        "- Limitation: continuous operating torque not established\n"
        "- Limitation: joint effort limit not verified\n\n"
    )

    anchor = "## Source references"

    if anchor in body:

        body = body.replace(
            anchor,
            section + anchor,
            1,
        )

    else:

        body = body.rstrip() + "\n\n" + section

    updated = (
        "---\n"
        + yaml.safe_dump(
            metadata,
            sort_keys=False,
            allow_unicode=True,
        )
        + "---"
        + body
    )

    temporary = page.with_suffix(".md.tmp")

    temporary.write_text(
        updated,
        encoding="utf-8",
    )

    temporary.replace(page)

    print(f"Updated: {page}")

    return derived


def derive_constrained_torque(
    root: Path,
    joint: str,
) -> dict:
    """Calculate manufacturer-constrained gearbox torque."""

    joint = joint.lower()

    if joint not in {
        "j1", "j2", "j3", "j4", "j5", "j6"
    }:
        raise ValueError(
            f"Invalid joint identifier: {joint}"
        )

    if joint == "j5":
        raise ValueError(
            "J5 requires a linear-drive torque model"
        )

    motor_relative = f"motors/{joint}.md"
    gearbox_relative = f"gearboxes/{joint}.md"

    motor = load_page(root / motor_relative)
    gearbox = load_page(root / gearbox_relative)

    if motor.get("type") != "Motor":
        raise ValueError("Expected Motor page")

    if gearbox.get("type") != "Gearbox":
        raise ValueError("Expected Gearbox page")

    mq = motor["quantities"]
    gq = gearbox["quantities"]

    holding = positive_quantity(
        mq, "holding_torque", "N m"
    )

    ratio = positive_quantity(
        gq, "ratio", "1"
    )

    efficiency = positive_quantity(
        gq, "efficiency", "1"
    )

    rated = positive_quantity(
        gq, "max_permissible_torque", "N m"
    )

    if efficiency > 1:
        raise ValueError(
            "Gearbox efficiency cannot exceed 1"
        )

    theoretical = holding * ratio * efficiency

    if not math.isfinite(theoretical) or theoretical <= 0:
        raise ValueError(
            "Calculated torque must be finite and positive"
        )

    try:
        constrained = (
            theoretical
            + rated
            - ((theoretical - rated) ** 2) ** 0.5
        ) / 2
    except OverflowError as exc:
        raise ValueError(
            "Constrained torque calculation overflow"
        ) from exc

    expected = min(theoretical, rated)

    if (
        not math.isfinite(constrained)
        or constrained <= 0
        or not math.isclose(
            constrained,
            expected,
            rel_tol=1e-9,
            abs_tol=0.0,
        )
    ):
        raise ValueError(
            "Constrained torque arithmetic is inaccurate"
        )

    theoretical_formula = (
        f"/{motor_relative}#holding_torque * "
        f"/{gearbox_relative}#ratio * "
        f"/{gearbox_relative}#efficiency"
    )

    a = (
        f"/{gearbox_relative}"
        "#theoretical_gearbox_output_torque"
    )

    b = (
        f"/{gearbox_relative}"
        "#max_permissible_torque"
    )

    constrained_formula = (
        f"({a} + {b} - "
        f"(({a} - {b}) ** 2) ** 0.5) / 2"
    )

    return {
        "theoretical_gearbox_output_torque": {
            "value": theoretical,
            "unit": "N m",
            "formula": theoretical_formula,
        },
        "constrained_gearbox_output_torque": {
            "value": expected,
            "unit": "N m",
            "formula": constrained_formula,
        },
    }


def write_constrained_torque(
    root: Path,
    joint: str,
) -> dict:
    """Persist provisional constrained gearbox torque."""

    derived = derive_constrained_torque(root, joint)

    joint = joint.lower()

    page = root / f"gearboxes/{joint}.md"

    metadata = load_page(page)

    quantities = metadata["quantities"]

    # Reject conflicts before modifying the page.
    for name, quantity in derived.items():
        if (
            name in quantities
            and quantities[name] != quantity
        ):
            raise ValueError(
                f"Conflicting derived quantity: {name}"
            )

    content = page.read_text(encoding="utf-8")
    body = content.split("---", 2)[2]

    heading = "## Manufacturer-constrained torque"

    if (
        all(
            quantities.get(name) == quantity
            for name, quantity in derived.items()
        )
        and heading in body
    ):
        print(f"Unchanged: {page}")
        return derived

    if heading in body:
        raise ValueError(
            "Existing constrained torque section requires review"
        )

    quantities.update(derived)

    section = "\n" + heading + "\n\n"

    for name, quantity in derived.items():
        section += (
            f"- `{name}`: "
            f"{quantity['value']:.6g} "
            f"{quantity['unit']}\n\n"
            f"- Formula: `{quantity['formula']}`\n\n"
        )

    section += (
        "### Constrained torque modeling limitations\n\n"
        "- Status: provisional holding-torque-based estimates\n"
        "- Assumption: stated gearbox efficiency applies\n"
        "- Constraint: manufacturer maximum permissible torque\n"
        "- Scope: gearbox output before external transmission\n"
        "- Limitation: continuous operating torque not established\n"
        "- Limitation: joint effort limit not verified\n\n"
    )

    anchor = "## Source references"

    if anchor in body:
        body = body.replace(
            anchor,
            section + anchor,
            1,
        )
    else:
        body = body.rstrip() + "\n\n" + section

    updated = (
        "---\n"
        + yaml.safe_dump(
            metadata,
            sort_keys=False,
            allow_unicode=True,
        )
        + "---"
        + body
    )

    temporary = page.with_suffix(".md.tmp")

    temporary.write_text(
        updated,
        encoding="utf-8",
    )

    temporary.replace(page)

    print(f"Updated: {page}")

    return derived
