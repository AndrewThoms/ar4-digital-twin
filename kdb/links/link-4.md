---
type: Link
title: Link 4
generated:
  by: twinagent
  at: '2026-12-01T23:57:59.716347+00:00'
quantities:
  shaft_outer_diameter:
    value: 25.4
    unit: mm
    source: source-shaft-outer-diameter
  shaft_wall_thickness:
    value: 0.889
    unit: mm
    source: source-shaft-wall-thickness
  shaft_length:
    value: 116.3
    unit: mm
    source: source-shaft-length
  shaft_inner_diameter:
    value: 23.622
    unit: mm
    formula: /links/link-4.md#shaft_outer_diameter - 2 * /links/link-4.md#shaft_wall_thickness
  bearing_hk1612_inner_diameter:
    value: 16.0
    unit: mm
    source: source-bearing-hk1612-inner-diameter
  bearing_hk1612_outer_diameter:
    value: 22.0
    unit: mm
    source: source-bearing-hk1612-outer-diameter
  bearing_hk1612_width:
    value: 12.0
    unit: mm
    source: source-bearing-hk1612-width
  bearing_688z_inner_diameter:
    value: 8.0
    unit: mm
    source: source-bearing-688z-inner-diameter
  bearing_688z_outer_diameter:
    value: 16.0
    unit: mm
    source: source-bearing-688z-outer-diameter
  bearing_688z_width:
    value: 5.0
    unit: mm
    source: source-bearing-688z-width
  bearing_30203_inner_diameter:
    value: 17.0
    unit: mm
    source: source-bearing-30203-inner-diameter
  bearing_30203_outer_diameter:
    value: 40.0
    unit: mm
    source: source-bearing-30203-outer-diameter
  bearing_30203_width:
    value: 13.25
    unit: mm
    source: source-bearing-30203-width
sources:
- id: source-shaft-outer-diameter
  resource: /documents/ar4-manual.pdf
  page: 27
  quote: Qty.(1) 1” OD aluminum tube
  bbox:
  - 64.99
  - 169.65
  - 218.08
  - 181.65
- id: source-shaft-wall-thickness
  resource: /documents/ar4-manual.pdf
  page: 27
  quote: .035” wall thickness tubing
  bbox:
  - 82.11
  - 584.92
  - 254.3
  - 600.88
- id: source-shaft-length
  resource: /documents/ar4-manual.pdf
  page: 27
  quote: need a length that is 116.3mm long
  bbox:
  - 64.99
  - 159.5
  - 251.03
  - 171.5
- id: source-bearing-hk1612-inner-diameter
  resource: /documents/ar4-manual.pdf
  page: 24
  quote: Qty. (1) HK1612 (16x22x12mm) needle roller bearing.
  bbox: &id001
  - 25.2
  - 309.77
  - 233.45
  - 336.17
- id: source-bearing-hk1612-outer-diameter
  resource: /documents/ar4-manual.pdf
  page: 24
  quote: Qty. (1) HK1612 (16x22x12mm) needle roller bearing.
  bbox: *id001
- id: source-bearing-hk1612-width
  resource: /documents/ar4-manual.pdf
  page: 24
  quote: Qty. (1) HK1612 (16x22x12mm) needle roller bearing.
  bbox: *id001
- id: source-bearing-688z-inner-diameter
  resource: /documents/ar4-manual.pdf
  page: 24
  quote: Qty.(1) 688Z (8x16x5mm) groove ball bearing.
  bbox: &id002
  - 277.25
  - 59.71
  - 475.48
  - 86.11
- id: source-bearing-688z-outer-diameter
  resource: /documents/ar4-manual.pdf
  page: 24
  quote: Qty.(1) 688Z (8x16x5mm) groove ball bearing.
  bbox: *id002
- id: source-bearing-688z-width
  resource: /documents/ar4-manual.pdf
  page: 24
  quote: Qty.(1) 688Z (8x16x5mm) groove ball bearing.
  bbox: *id002
- id: source-bearing-30203-inner-diameter
  resource: /documents/ar4-manual.pdf
  page: 25
  quote: Qty.(1) 30203 (17x40x13.25mm) taper roller bearing.
  bbox: &id003
  - 25.2
  - 513.91
  - 228.04
  - 540.24
- id: source-bearing-30203-outer-diameter
  resource: /documents/ar4-manual.pdf
  page: 25
  quote: Qty.(1) 30203 (17x40x13.25mm) taper roller bearing.
  bbox: *id003
- id: source-bearing-30203-width
  resource: /documents/ar4-manual.pdf
  page: 25
  quote: Qty.(1) 30203 (17x40x13.25mm) taper roller bearing.
  bbox: *id003
material: /materials/aluminum.md
---

# Link 4

## Verification status

- Provisional
- Engineering verification pending

## Extracted engineering quantities

- `shaft_outer_diameter`: 25.4 mm [^source-shaft-outer-diameter]
- `shaft_wall_thickness`: 0.889 mm [^source-shaft-wall-thickness]
- `shaft_length`: 116.3 mm [^source-shaft-length]
- `bearing_hk1612_inner_diameter`: 16.0 mm [^source-bearing-hk1612-inner-diameter]
- `bearing_hk1612_outer_diameter`: 22.0 mm [^source-bearing-hk1612-outer-diameter]
- `bearing_hk1612_width`: 12.0 mm [^source-bearing-hk1612-width]
- `bearing_688z_inner_diameter`: 8.0 mm [^source-bearing-688z-inner-diameter]
- `bearing_688z_outer_diameter`: 16.0 mm [^source-bearing-688z-outer-diameter]
- `bearing_688z_width`: 5.0 mm [^source-bearing-688z-width]
- `bearing_30203_inner_diameter`: 17.0 mm [^source-bearing-30203-inner-diameter]
- `bearing_30203_outer_diameter`: 40.0 mm [^source-bearing-30203-outer-diameter]
- `bearing_30203_width`: 13.25 mm [^source-bearing-30203-width]

## Source references

[^source-shaft-outer-diameter]: /documents/ar4-manual.pdf, page 27
[^source-shaft-wall-thickness]: /documents/ar4-manual.pdf, page 27
[^source-shaft-length]: /documents/ar4-manual.pdf, page 27
[^source-bearing-hk1612-inner-diameter]: /documents/ar4-manual.pdf, page 24
[^source-bearing-hk1612-outer-diameter]: /documents/ar4-manual.pdf, page 24
[^source-bearing-hk1612-width]: /documents/ar4-manual.pdf, page 24
[^source-bearing-688z-inner-diameter]: /documents/ar4-manual.pdf, page 24
[^source-bearing-688z-outer-diameter]: /documents/ar4-manual.pdf, page 24
[^source-bearing-688z-width]: /documents/ar4-manual.pdf, page 24
[^source-bearing-30203-inner-diameter]: /documents/ar4-manual.pdf, page 25
[^source-bearing-30203-outer-diameter]: /documents/ar4-manual.pdf, page 25
[^source-bearing-30203-width]: /documents/ar4-manual.pdf, page 25
