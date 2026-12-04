# Link 2 Revised Prototype

## Status

Provisional engineering prototype.

## Construction workflow

1. build_link2.py
   - Agent-driven FreeCAD MCP construction.
   - Creates the original parametric arm plate.

2. revise_link2_offset.py
   - Introduces a spreadsheet-controlled lateral offset.
   - Preserves the original plate geometry.

3. revise_link2_spindle.py
   - Adds the J2 spindle, flange, tension ring and bore.
   - Loads nominal spindle and gearbox shaft dimensions
     directly from the kDB.

## Current assembly

cad/prototypes/link-2-assembly-prototype.FCStd
cad/prototypes/link-2-assembly-prototype.stl

## Grounded dimensions

- Joint separation: 305 mm.
- Nominal spindle diameter: 30 mm.
- Nominal gearbox shaft diameter: 14 mm.

## Provisional dimensions

- Plate lateral offset: 35 mm.
- Spindle length: 66 mm.
- Flange diameter: 50 mm.
- Flange thickness: 8 mm.
- Tension ring diameter: 50 mm.
- Tension ring thickness: 5 mm.

## Verification results

- Native volume: 300365.163239 mm^3.
- Bounding box: 380 x 85 x 71 mm.
- Valid connected solid: 1.
- Closed STL mesh: True.
- Through holes: 3.
- STL volume error: 0.010017 percent.
- Dynamic parameter tests: 8/8 passed.
- J2 collision checks: 133/133 passed.
- Minimum Link 1 separation: 4 mm.
- OKF grounding: zero errors.

## Limitations

Bearing fits, preload, spindle engagement, keyways,
fastener geometry and manufacturing tolerances are
not verified.

The revised assembly combines separate physical
components into one simplified simulation solid.

The spindle revision is deterministic rather than
a new agent-driven MCP construction.

The redesigned Link 3 connection remains pending.
