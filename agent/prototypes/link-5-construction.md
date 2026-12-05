# Link 5 Prototype Construction

## Objective

Construct one connected parametric structural solid
representing the J6 housing, main bearing post,
pulley post and bearing cap assembly.

Use standard DH frame 5.

- J5 rotation axis: positive Y.
- J6 rotation axis: positive Z.
- Preserve the DH origin.
- All dimensions are in millimeters.

## Spreadsheet requirements

Create three spreadsheets:

- KDB: grounded engineering quantities.
- MotorDrawing: visually reviewed motor dimensions.
- Prototype: provisional geometry and derived formulas.

Preserve the distinction between grounded quantities,
drawing measurements and provisional design assumptions.

Use spreadsheet aliases and expressions for all
parameter-dependent feature dimensions and placements.

## Derived parameters

housing_inner_diameter =
    MotorDrawing.gearbox_diameter
    + gearbox_diametral_clearance

housing_zmax =
    KDB.output_offset
    - MotorDrawing.output_shaft_length

housing_zmin =
    housing_zmax - housing_length

main_post_length =
    main_post_end - main_post_start

pulley_post_end =
    housing_outer_diameter / 2 + pulley_post_length

pulley_total_length =
    pulley_post_end - pulley_post_start

cap_start =
    main_post_end + KDB.thrust_stack_thickness

connector_length =
    KDB.thrust_stack_thickness + cap_connection_overlap

## Construction sequence

Create a single PartDesign Body.

### 1. HousingOuter

AdditiveCylinder.

- Radius = housing_outer_diameter / 2
- Height = housing_length
- Axis = positive Z
- Position = (0, 0, housing_zmin)

Expected:
- Radius: 22.5
- Height: 45
- Position: (0, 0, -24)

### 2. MainBearingPost

AdditiveCylinder.

- Radius = KDB.bearing_inner_diameter / 2
- Height = main_post_length
- Axis = positive Y
- Rotation = -90 degrees about X
- Position = (0, main_post_start, 0)

Expected:
- Radius: 8.5
- Height: 20.5
- Position: (0, 17, 0)

### 3. PulleyPost

AdditiveCylinder.

- Radius = pulley_post_diameter / 2
- Height = pulley_total_length
- Axis = negative Y
- Rotation = +90 degrees about X
- Position = (0, -pulley_post_start, 0)

Expected:
- Radius: 4
- Height: 20.5
- Position: (0, -17, 0)

### 4. GearboxBore

SubtractiveCylinder.

- Radius = housing_inner_diameter / 2
- Height = housing_length
- Axis = positive Z
- Position = (0, 0, housing_zmin)

Expected:
- Radius: 17.75
- Height: 45
- Position: (0, 0, -24)

Perform this cut after adding both posts to ensure
neither post protrudes into the gearbox cavity.

### 5. CapConnector

AdditiveCylinder.

- Radius = KDB.bearing_inner_diameter / 2
- Height = connector_length
- Axis = positive Y
- Rotation = -90 degrees about X
- Position = (0, main_post_end, 0)

Expected:
- Radius: 8.5
- Height: 7.95122
- Position: (0, 37.5, 0)

### 6. BearingCap

AdditiveCylinder.

- Radius = cap_outer_diameter / 2
- Height = cap_thickness
- Axis = positive Y
- Rotation = -90 degrees about X
- Position = (0, cap_start, 0)

Expected:
- Radius: 22.5
- Height: 10
- Position: (0, 43.45122, 0)

### 7. CapScrewOpening

SubtractiveCylinder.

- Radius = KDB.cap_screw_diameter / 2
- Height = cap_thickness
- Axis = positive Y
- Rotation = -90 degrees about X
- Position = (0, cap_start, 0)

Expected:
- Radius: 3
- Height: 10
- Position: (0, 43.45122, 0)

This is a simplified blind attachment opening.
Do not extend the cut through the connector.

## Independent validation targets

Numerical reference volume: 48269.758 mm^3

Temporary exact solid volume: 48256.86434757046 mm^3

Absolute bounding box:

- X: -22.5 to 22.5
- Y: -37.5 to 53.45122
- Z: -24 to 22.5

Dimensions:

- X: 45
- Y: 90.95122
- Z: 46.5

Requirements:

- Valid native geometry.
- Exactly one connected solid.
- Closed STL mesh.
- Volume error below 1 percent.
- One through hole: gearbox bore.
- All parameter-dependent placements use expressions.

## Preliminary assembly verification

The temporary geometry passed all 211 sampled
J5 positions from -105 to +105 degrees against
the permanent revised Link 4 model.

Gearbox interference was zero.

## Limitations

Housing dimensions, bearing post placements and
cap connection geometry are provisional.

Motor drawing dimensions are visually reviewed
but not yet formally grounded in the kDB.

The cap connector represents a simplified rigid
attachment rather than the actual fastener assembly.

Individual bearings, motor components, threads
and pulley geometry are omitted.

