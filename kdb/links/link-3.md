---
type: Link
title: Link 3
quantities:
  bearing_b1616_inner_diameter:
    value: 25.4
    unit: mm
    source: source-bearing-b1616-inner-diameter
  bearing_b1616_outer_diameter:
    value: 31.75
    unit: mm
    source: source-bearing-b1616-outer-diameter
  bearing_b1616_width:
    value: 25.4
    unit: mm
    source: source-bearing-b1616-width
  bearing_b1616_count:
    value: 2.0
    unit: '1'
    source: source-bearing-b1616-count
  turret_center_screw_count:
    value: 2.0
    unit: '1'
    source: source-turret-center-screw-count
  turret_center_screw_diameter:
    value: 4.0
    unit: mm
    source: source-turret-center-screw-diameter
  turret_center_screw_length:
    value: 14.0
    unit: mm
    source: source-turret-center-screw-length
  turret_outer_screw_count:
    value: 4.0
    unit: '1'
    source: source-turret-outer-screw-count
  turret_outer_screw_diameter:
    value: 4.0
    unit: mm
    source: source-turret-outer-screw-diameter
  turret_outer_screw_length:
    value: 10.0
    unit: mm
    source: source-turret-outer-screw-length
sources:
- id: source-bearing-b1616-inner-diameter
  resource: /documents/ar4-manual.pdf
  page: 24
  quote: Qty.(2) B1616 (1x1-1/4x1 inch) needle roller bearing.
  bbox: &id001
  - 277.25
  - 525.82
  - 479.6
  - 552.22
- id: source-bearing-b1616-outer-diameter
  resource: /documents/ar4-manual.pdf
  page: 24
  quote: Qty.(2) B1616 (1x1-1/4x1 inch) needle roller bearing.
  bbox: *id001
- id: source-bearing-b1616-width
  resource: /documents/ar4-manual.pdf
  page: 24
  quote: Qty.(2) B1616 (1x1-1/4x1 inch) needle roller bearing.
  bbox: *id001
- id: source-bearing-b1616-count
  resource: /documents/ar4-manual.pdf
  page: 24
  quote: Qty.(2) B1616 (1x1-1/4x1 inch) needle roller bearing.
  bbox: *id001
- id: source-turret-center-screw-count
  resource: /documents/ar4-manual.pdf
  page: 155
  quote: (2) M4x14 flat head screws (center)
  bbox: &id002
  - 355.27
  - 637.42
  - 498.19
  - 663.82
- id: source-turret-center-screw-diameter
  resource: /documents/ar4-manual.pdf
  page: 155
  quote: (2) M4x14 flat head screws (center)
  bbox: *id002
- id: source-turret-center-screw-length
  resource: /documents/ar4-manual.pdf
  page: 155
  quote: (2) M4x14 flat head screws (center)
  bbox: *id002
- id: source-turret-outer-screw-count
  resource: /documents/ar4-manual.pdf
  page: 155
  quote: (4) M4x10 cap screws (outer)
  bbox: &id003
  - 355.27
  - 608.62
  - 495.45
  - 635.02
- id: source-turret-outer-screw-diameter
  resource: /documents/ar4-manual.pdf
  page: 155
  quote: (4) M4x10 cap screws (outer)
  bbox: *id003
- id: source-turret-outer-screw-length
  resource: /documents/ar4-manual.pdf
  page: 155
  quote: (4) M4x10 cap screws (outer)
  bbox: *id003
material: /materials/aluminum.md
generated:
  by: twinagent
  at: '2026-12-04T20:30:58.024799+00:00'
---

# Link 3

## Verification status

- Provisional
- Engineering verification pending

## Extracted engineering quantities

- `bearing_b1616_inner_diameter`: 25.4 mm [^source-bearing-b1616-inner-diameter]
- `bearing_b1616_outer_diameter`: 31.75 mm [^source-bearing-b1616-outer-diameter]
- `bearing_b1616_width`: 25.4 mm [^source-bearing-b1616-width]
- `bearing_b1616_count`: 2.0 1 [^source-bearing-b1616-count]
- `turret_center_screw_count`: 2.0 1 [^source-turret-center-screw-count]
- `turret_center_screw_diameter`: 4.0 mm [^source-turret-center-screw-diameter]
- `turret_center_screw_length`: 14.0 mm [^source-turret-center-screw-length]
- `turret_outer_screw_count`: 4.0 1 [^source-turret-outer-screw-count]
- `turret_outer_screw_diameter`: 4.0 mm [^source-turret-outer-screw-diameter]
- `turret_outer_screw_length`: 10.0 mm [^source-turret-outer-screw-length]


## Bearing unit conversions

- Original inner diameter: 1 inch [^source-bearing-b1616-inner-diameter]
- Original outer diameter: 1-1/4 inches [^source-bearing-b1616-outer-diameter]
- Original axial width: 1 inch [^source-bearing-b1616-width]
- Exact conversion factor: 25.4 mm per inch
- Inner diameter: 1 x 25.4 = 25.4 mm [^source-bearing-b1616-inner-diameter]
- Outer diameter: 1.25 x 25.4 = 31.75 mm [^source-bearing-b1616-outer-diameter]
- Axial width: 1 x 25.4 = 25.4 mm [^source-bearing-b1616-width]
- Combined nominal bearing width: 2 x 25.4 = 50.8 mm [^source-bearing-b1616-count][^source-bearing-b1616-width]

## Engineering limitations

- Bearing dimensions describe nominal bearing envelopes.
- Housing exterior dimensions remain provisional.
- Bearing separation and machining tolerances remain unverified.
- Fastener specifications do not establish hole positions or clearance diameters.

## Source references

[^source-bearing-b1616-inner-diameter]: /documents/ar4-manual.pdf, page 24
[^source-bearing-b1616-outer-diameter]: /documents/ar4-manual.pdf, page 24
[^source-bearing-b1616-width]: /documents/ar4-manual.pdf, page 24
[^source-bearing-b1616-count]: /documents/ar4-manual.pdf, page 24
[^source-turret-center-screw-count]: /documents/ar4-manual.pdf, page 155
[^source-turret-center-screw-diameter]: /documents/ar4-manual.pdf, page 155
[^source-turret-center-screw-length]: /documents/ar4-manual.pdf, page 155
[^source-turret-outer-screw-count]: /documents/ar4-manual.pdf, page 155
[^source-turret-outer-screw-diameter]: /documents/ar4-manual.pdf, page 155
[^source-turret-outer-screw-length]: /documents/ar4-manual.pdf, page 155
