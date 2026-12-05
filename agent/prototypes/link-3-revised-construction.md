# Compact Link 3 Prototype

## Status

Provisional structural geometry.

## Coordinate system

- Origin remains at the standard DH frame 3 origin.
- J3 rotation axis is parallel to Y.
- J4 rotation axis is parallel to Z.
- No DH parameters are modified.

## Spreadsheet requirements

Create KDB with label kDB for grounded quantities.
Create Prototype for provisional geometry.

Use aliases matching the supplied parameter names.

Derived Prototype spreadsheet aliases:

housing_length:
=KDB.turret_bearing_width*KDB.turret_bearing_count+housing_axial_allowance

housing_z:
=housing_center_z-housing_length/2

flange_y:
=plate_lateral_offset-plate_interface_thickness/2-flange_clearance-flange_thickness

spindle_y:
=plate_lateral_offset+plate_interface_thickness/2-spindle_end_clearance-spindle_length

bore_z:
=housing_z-bore_axial_extension

bore_length:
=housing_length+2*bore_axial_extension

## Feature 1: TurretHousing

PartDesign::AdditiveCylinder

Radius = Prototype.housing_outer_diameter / 2
Height = Prototype.housing_length

Placement:
X = 0
Y = 0
Z = Prototype.housing_z

Direction: positive Z.

## Feature 2: J3Flange

PartDesign::AdditiveCylinder

Radius = Prototype.flange_diameter / 2
Height = Prototype.flange_thickness

Placement:
X = 0
Y = Prototype.flange_y
Z = 0

Rotate -90 degrees about X.
Direction: positive Y.

## Feature 3: J3Spindle

PartDesign::AdditiveCylinder

Radius = KDB.spindle_diameter / 2
Height = Prototype.spindle_length

Placement:
X = 0
Y = Prototype.spindle_y
Z = 0

Rotate -90 degrees about X.
Direction: positive Y.

## Feature 4: TurretBore

PartDesign::SubtractiveCylinder

Radius = KDB.turret_bore_diameter / 2
Height = Prototype.bore_length

Placement:
X = 0
Y = 0
Z = Prototype.bore_z

Direction: positive Z.

Create the bore last so that it removes any
interference introduced by the spindle and flange.

## Requirements

- One PartDesign Body.
- Four parametric features.
- One valid connected solid.
- Spreadsheet expressions for dimensions and placements.
- No static Part::Feature geometry.
- No GUI-only operations.
- Preserve the original Link 3 prototype.

## Limitations

Bearing fits and manufacturing tolerances are unverified.
Fasteners, keyways and motor transmission details are omitted.
The turret position is a provisional drawing-based estimate.
