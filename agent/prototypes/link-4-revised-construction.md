# Revised Link 4 Prototype Construction

Status: provisional structural prototype.

## Coordinate system

Construct all geometry in standard DH frame 4.

The J4 shaft axis is parallel to Y.
The J5 rotation axis is positive Z.
The J5 rotation axis passes through the origin.

All dimensions are in millimeters.

## Spreadsheet requirements

Create two spreadsheets:

- KDB, labeled kDB, for grounded quantities.
- Prototype for provisional geometry parameters.

Use exact parameter names as spreadsheet aliases.

Bind variable dimensions and placements using
FreeCAD expressions.

Do not substitute fixed numerical dimensions
for spreadsheet expressions.

## Construction sequence

Create one PartDesign Body.

### 1. HousingOuter

PartDesign AdditiveBox.

Dimensions:

- Length = housing_width
- Width = housing_length
- Height = housing_depth

Placement:

- X = -housing_width / 2
- Y = housing_ymin
- Z = -housing_depth / 2

Expected origin:
(-25, 72.13, -22.5)

Expected dimensions:
(50, 100, 45)

### 2. HousingCavity

PartDesign SubtractiveBox.

Dimensions:

- Length = housing_width - 2 * housing_wall_thickness
- Width = housing_length - 2 * housing_wall_thickness
- Height = housing_depth - 2 * housing_wall_thickness

Placement:

- X = -housing_width / 2 + housing_wall_thickness
- Y = housing_ymin + housing_wall_thickness
- Z = -housing_depth / 2 + housing_wall_thickness

Expected origin:
(-20, 77.13, -17.5)

Expected dimensions:
(40, 90, 35)

Create this cavity before adding the shaft.

### 3. ShaftOuter

PartDesign AdditiveCylinder.

Radius = KDB.shaft_outer_diameter / 2
Height = KDB.shaft_length

Rotate by 90 degrees about X.
Cylinder direction must be negative Y.

Placement:

- X = 0
- Y = shaft_ymax
- Z = 0

Expected origin:
(0, 263.13, 0)

Expected length: 116.3

The shaft extends into the housing.

### 4. PulleyOuter

PartDesign AdditiveCylinder.

Radius = pulley_outer_diameter / 2
Height = pulley_thickness

Rotate by 90 degrees about X.
Cylinder direction must be negative Y.

Placement:

- X = 0
- Y = pulley_ymax
- Z = 0

Expected origin:
(0, 187.13, 0)

Expected radius: 25
Expected length: 15

### 5. ShaftBore

PartDesign SubtractiveCylinder.

Radius = KDB.shaft_inner_diameter / 2
Height = KDB.shaft_length

Rotate by 90 degrees about X.
Cylinder direction must be negative Y.

Placement:

- X = 0
- Y = shaft_ymax
- Z = 0

Expected radius: 11.811
Expected length: 116.3

The bore must remain open throughout
the shaft length.

### 6. SupportArm

PartDesign AdditiveBox.

Dimensions:

- Length = support_width
- Width = support_length
- Height = support_thickness

Placement:

- X = -support_width / 2
- Y = 0
- Z = housing_depth / 2

Expected origin:
(-25, 0, 22.5)

Expected dimensions:
(50, 87.13, 15)

### 7. SupportNose

PartDesign AdditiveCylinder.

Radius = support_nose_diameter / 2
Height = support_thickness

Cylinder direction must be positive Z.

Placement:

- X = 0
- Y = 0
- Z = housing_depth / 2

Expected origin:
(0, 0, 22.5)

Expected radius: 25

### 8. BearingOpening

PartDesign SubtractiveCylinder.

Radius = KDB.bearing_30203_outer_diameter / 2
Height = support_thickness

Cylinder direction must be positive Z.

Placement:

- X = 0
- Y = 0
- Z = housing_depth / 2

Expected radius: 20
Expected length: 15

The bearing opening must remain centered
on the J5 rotation axis.

## Derived spreadsheet parameters

pulley_start_z3 =
    turret_end_z3 + pulley_axial_clearance

pulley_end_z3 =
    pulley_start_z3 + pulley_thickness

shaft_end_z3 =
    pulley_end_z3 + shaft_end_to_pulley_face

shaft_start_z3 =
    shaft_end_z3 - KDB.shaft_length

shaft_ymin =
    KDB.wrist_offset - shaft_end_z3

shaft_ymax =
    KDB.wrist_offset - shaft_start_z3

pulley_ymin =
    KDB.wrist_offset - pulley_end_z3

pulley_ymax =
    KDB.wrist_offset - pulley_start_z3

housing_ymax =
    pulley_ymin

housing_ymin =
    housing_ymax - housing_length

support_length =
    housing_ymin + support_housing_overlap

The support arm extends from Y=0 to support_length.

The support_housing_overlap parameter is provisional.

## Independent validation targets

Estimated volume: 187573.828 mm^3

Expected bounding box:

X: -25 to 25
Y: -25 to 263.13
Z: -25 to 37.5

Expected dimensions:

X: 50
Y: 288.13
Z: 62.5

Final shape must be valid and contain
exactly one connected solid.

## Engineering limitations

This is a simplified structural prototype.

Housing dimensions and support placement
are provisional engineering assumptions.

The timing pulley is represented by a
smooth cylindrical envelope.

The housing cavity is simplified and
does not reproduce the open-sided housing
shown in the manufacturer photographs.

Shaft drilling, motor mount, internal
transmission, lead screw bearing opening,
fasteners and bearing seating details
are omitted.

The 30203 bearing opening uses the nominal
bearing outer diameter, not a verified
machining tolerance.

Full assembly clearance remains unverified.


## Revised wrist clearance

Temporary geometry was tested against the Link 5
housing, gearbox, motor and rear cover envelopes.

All 844 sampled interference checks passed.

The complete Link 5 assembly and full robot
collision clearance remain unverified.
