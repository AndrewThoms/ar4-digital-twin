# Simplified fixed gripper body

Build one connected parametric PartDesign Body.

Use grouped execute_python MCP calls.
Do not create sketches, pads or pockets.
Use PartDesign additive and subtractive box primitives.

## Spreadsheet KDB

Internal name: KDB
Label: kDB

Column A: engineering reference
Column B: plain numeric value with alias
Column C: unit

Reference                         Value       Alias
/grippers/gripper.md#base_size_x   60          base_x
/grippers/gripper.md#base_size_y   37.8        base_y
/grippers/gripper.md#base_size_z   26.4        base_z
/grippers/gripper.md#carriage_size_x 72        carriage_x
/grippers/gripper.md#carriage_size_y 43.547321 carriage_y

All units are mm.

## Spreadsheet Prototype

Create the following aliases:

wall = 3
bottom = 3
carriage_thickness = 6

Derived formulas:

cavity_x = KDB.base_x - 2 * wall
cavity_y = KDB.base_y - 2 * wall
cavity_z = KDB.base_z - bottom

Store spreadsheet values as strings using sheet.set().
Use sheet.setAlias() for aliases.
Recompute before creating features.

## Feature 1: HousingOuter

Type: PartDesign::AdditiveBox

Length = KDB.base_x
Width = KDB.base_y
Height = KDB.base_z

Placement.Base.x = -KDB.base_x / 2
Placement.Base.y = -KDB.base_y / 2
Placement.Base.z = 0

Expected volume: 59875.2 mm^3.

## Feature 2: HousingCavity

Type: PartDesign::SubtractiveBox

Length = Prototype.cavity_x
Width = Prototype.cavity_y
Height = Prototype.cavity_z

Placement.Base.x = -Prototype.cavity_x / 2
Placement.Base.y = -Prototype.cavity_y / 2
Placement.Base.z = Prototype.bottom

Expected volume: 19692.72 mm^3.

## Feature 3: Carriage

Type: PartDesign::AdditiveBox

Length = KDB.carriage_x
Width = KDB.carriage_y
Height = Prototype.carriage_thickness

Placement.Base.x = -KDB.carriage_x / 2
Placement.Base.y = -KDB.carriage_y / 2
Placement.Base.z = KDB.base_z

Expected final volume: 38505.162672 mm^3.

## Implementation requirements

Create primitives with body.newObject().
Use setExpression() for dimensions and variable placements.
Recompute after each feature.
Check Shape.isValid() and len(Shape.Solids).
Use ExpressionEngine to inspect expressions.
Do not use getExpression() or renameObject().
Use App.ActiveDocument.
Do not use GUI-only functions.
Do not import STEP geometry.
Do not change dimensions to satisfy validation.

Save native CAD before exporting the mesh.

Expected absolute bounding box:

X: -36 to 36
Y: -21.7736605 to 21.7736605
Z: 0 to 32.4

Expected connected CAD solids: 1.

The internal cavity is intentional.
The wall and carriage thicknesses are provisional.
