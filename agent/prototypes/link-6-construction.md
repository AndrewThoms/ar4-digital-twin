# Link 6 simplified gripper mounting flange

Construct a single connected parametric FreeCAD solid.

Coordinate system:
- Origin at DH frame 6.
- J6 rotation axis is +Z.
- Motor shaft tip is at Z = 0.
- Motor shaft extends from Z = -20 to Z = 0.

Geometry:
- Cylindrical hub diameter: 20 mm.
- Hub length: 16 mm.
- Hub extends from Z = -16 to Z = 0.
- Rectangular flange: 60 x 32 x 8 mm.
- Flange centered in X and Y.
- Flange extends from Z = 0 to Z = 8.
- Blind shaft bore diameter: 8 mm.
- Bore extends from Z = -16 to Z = 0.

Engineering basis:
- J6 DH offset: /joints/j6.md#dh_d.
- Shaft diameter and projection: J6 motor drawing.
- Flange length: measured AR4_SG1_base.STEP width.
- Other structural dimensions are provisional.
- Fasteners and keyway are omitted.

Construction:
1. Additive cylinder named Hub.
2. Additive box named Flange.
3. Subtractive cylinder named ShaftBore.

Use separate kDB and Prototype spreadsheets.
Only put formally grounded references in kDB.
Bind all feature dimensions and positions to expressions.

Use millimeters throughout.
No GUI interaction.
Do not import existing arm CAD.

Expected bounding box:
X: -30 to 30
Y: -16 to 16
Z: -16 to 8

Expected dimensions: 60 x 32 x 24 mm.
Expected connected solids: 1.
Expected through holes: 0.
