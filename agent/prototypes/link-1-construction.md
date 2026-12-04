# Link 1 Prototype Construction

All dimensions are in millimeters.

This is a provisional structural prototype.
It is not verified manufacturer geometry.

## Coordinate system

- J2 origin: (0, 0, 0)
- J2 axis: positive Z
- Frame 0 origin: (-64.2, 169.77, 0)
- J1 axis: negative Y

## Parametric features

1. Spindle
   - Diameter: 45
   - Length: 40
   - Start: (-64.2, 169.77, 0)
   - Direction: negative Y

2. Platform
   - Diameter: 100
   - Thickness: 15
   - Start: (-64.2, 129.77, 0)
   - Direction: negative Y

3. Vertical support
   - X: -89.2 to -39.2
   - Y: 0 to 114.77
   - Z: -25 to 25

4. Shoulder support
   - X: -64.2 to 0
   - Y: -25 to 25
   - Z: -25 to 25

5. Shoulder housing
   - Diameter: 80
   - Length: 50
   - Start: (0, 0, -25)
   - Direction: positive Z

6. Shoulder opening
   - Diameter: 62
   - Length: 50
   - Start: (0, 0, -25)
   - Direction: positive Z
   - Subtract from the combined solid

## Construction requirements

- One PartDesign Body.
- Five additive features.
- One subtractive cylindrical feature.
- Use spreadsheet-driven expressions.
- Store grounded values in KDB spreadsheet.
- Store provisional values in Prototype spreadsheet.
- Derive feature positions using expressions.
- Do not hardcode derived positions.
- Preserve absolute DH coordinate alignment.
- Recompute and verify each feature.
- Do not use the FreeCAD GUI.

## Independent acceptance criteria

- Volume: 604897.5 mm^3
- Volume tolerance: 1 percent
- Bounding box:
  X: -114.2 to 40
  Y: -40 to 169.77
  Z: -50 to 50
- Dimensions: 154.2, 209.77, 100
- Dimension tolerance: 0.5 mm
- One valid connected solid
- One through hole
- Closed STL mesh

## Output

/work/.home/out/link-1-prototype.FCStd
/work/.home/out/link-1-prototype.stl
