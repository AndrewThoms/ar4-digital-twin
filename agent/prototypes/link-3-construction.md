# Link 3 prototype construction

## Status

Provisional structural geometry.

Grounded engineering dimensions must come from
the kDB. All other dimensions must come from
link-3.toml.

## Coordinate system

Use DH frame 3.

J3 rotation axis: positive Y.
J4 rotation axis: positive Z.

The Link 2 plate occupies Y = -6 to +6 mm.

## Spreadsheet requirements

Create a spreadsheet named KDB with label kDB.

Column A: kDB quantity reference.
Column B: numerical value with alias.
Column C: engineering unit.

Create a separate spreadsheet named Prototype
for provisional dimensions and derived geometry.

Use spreadsheet expressions for feature
dimensions and variable placements.

## Construction sequence

Create one PartDesign Body.

### 1. Spindle

PartDesign AdditiveCylinder.

Radius = KDB.spindle_diameter / 2
Height = Prototype.spindle_length

Axis: positive Y.
Rotation: -90 degrees about X.

Placement:
X = 0
Y = Prototype.flange_y - Prototype.spindle_length
Z = 0

Expected origin: (0, -18.5, 0).

### 2. Flange

PartDesign AdditiveCylinder.

Radius = Prototype.flange_diameter / 2
Height = Prototype.flange_thickness

Axis: positive Y.
Rotation: -90 degrees about X.

Placement:
X = 0
Y = Prototype.flange_y
Z = 0

Expected origin: (0, 6.5, 0).

### 3. Support

PartDesign AdditiveBox.

Length = Prototype.support_width
Width = Prototype.support_height
Height = Prototype.housing_center_z

Placement:
X = -Prototype.support_width / 2
Y = Prototype.flange_y
Z = 0

Expected origin: (-20, 6.5, 0).
Expected dimensions: 40 x 20 x 120 mm.

### 4. TurretHousing

PartDesign AdditiveCylinder.

Radius = Prototype.housing_outer_diameter / 2
Height = Prototype.housing_length

Axis: positive Z.

Placement:
X = 0
Y = 0
Z = Prototype.housing_z

Expected origin: (0, 0, 90).

### 5. TurretBore

PartDesign SubtractiveCylinder.

Radius = KDB.turret_bore_diameter / 2
Height = Prototype.housing_length

Axis: positive Z.

Placement:
X = 0
Y = 0
Z = Prototype.housing_z

Expected origin: (0, 0, 90).

### 6. ShaftClearance

PartDesign SubtractiveCylinder.

Radius = KDB.turret_bore_diameter / 2

Height = Prototype.housing_z
         - Prototype.shaft_clearance_start_z

Axis: positive Z.

Placement:
X = 0
Y = 0
Z = Prototype.shaft_clearance_start_z

Expected origin: (0, 0, 60).
Expected length: 30 mm.

The clearance removes support material that
would otherwise interfere with the J4 shaft.

## Derived spreadsheet parameters

flange_y =
    plate_interface_thickness / 2
    + flange_clearance

housing_length =
    KDB.turret_bearing_count
    * KDB.turret_bearing_width
    + housing_axial_allowance

housing_z =
    housing_center_z - housing_length / 2

## Expected final geometry

One valid connected solid.

One continuous through bore.

Expected volume: 169002.750 mm^3

Expected bounds:
X: -27.5 to 27.5 mm
Y: -26.0 to 26.5 mm
Z: -27.5 to 150.0 mm

Expected dimensions:
55.0 x 52.5 x 177.5 mm

## Limitations

The housing position and exterior geometry
are provisional.

The bearing opening is simplified as one
continuous cylindrical bore.

Individual bearings, fasteners, keyed shaft,
motor, pulley and detailed mounting features
are omitted.

The J4 DH offset must not be interpreted
as the physical turret housing length.

Use headless FreeCAD only.


## Clearance revision

The provisional housing center was increased
from 60 mm to 120 mm following assembly
interference testing.

Original configuration:
65 interfering positions out of 142.

Revised configuration:
Zero interfering positions out of 142.

J3 was tested from -89 to +52 degrees
in one-degree increments.

The grounded DH parameters remain unchanged.

The revised housing position is a provisional
engineering decision, not a manufacturer
specification.

Compatibility with the J4 shaft remains
to be verified.


## J4 shaft clearance revision

Original shaft interference: 620.573529 mm^3.
Revised shaft interference: 0 mm^3.

Minimum shaft separation: 1.85 mm.

Native revised volume: 169004.350487 mm^3.
Material removed: approximately 3.3525%.

All 142 Link 2 - Link 3 interference tests
remain successful.

The clearance starting position is provisional.
Structural strength has not been verified.
