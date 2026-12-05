---
type: Link
title: Link 5
quantities:
  bearing_nta1625_inner_diameter:
    value: 25.4
    unit: mm
    source: source-bearing-nta1625-inner-diameter
  bearing_nta1625_outer_diameter:
    value: 39.6875
    unit: mm
    source: source-bearing-nta1625-outer-diameter
  bearing_nta1625_width:
    value: 1.98374
    unit: mm
    source: source-bearing-nta1625-width
  washer_tra1625_inner_diameter:
    value: 25.4
    unit: mm
    source: source-washer-tra1625-inner-diameter
  washer_tra1625_outer_diameter:
    value: 39.6875
    unit: mm
    source: source-washer-tra1625-outer-diameter
  washer_tra1625_thickness:
    value: 0.79248
    unit: mm
    source: source-washer-tra1625-thickness
  washer_trd1625_inner_diameter:
    value: 25.4
    unit: mm
    source: source-washer-trd1625-inner-diameter
  washer_trd1625_outer_diameter:
    value: 39.6875
    unit: mm
    source: source-washer-trd1625-outer-diameter
  washer_trd1625_thickness:
    value: 3.175
    unit: mm
    source: source-washer-trd1625-thickness
  cap_attachment_screw_count:
    value: 1.0
    unit: '1'
    source: source-cap-attachment-screw-count
  cap_attachment_screw_diameter:
    value: 6.0
    unit: mm
    source: source-cap-attachment-screw-diameter
  cap_attachment_screw_length:
    value: 14.0
    unit: mm
    source: source-cap-attachment-screw-length
  cap_tension_screw_count:
    value: 6.0
    unit: '1'
    source: source-cap-tension-screw-count
  cap_tension_screw_diameter:
    value: 4.0
    unit: mm
    source: source-cap-tension-screw-diameter
  cap_tension_screw_length:
    value: 5.0
    unit: mm
    source: source-cap-tension-screw-length
  motor_mount_screw_count:
    value: 4.0
    unit: '1'
    source: source-motor-mount-screw-count
  motor_mount_screw_diameter:
    value: 3.0
    unit: mm
    source: source-motor-mount-screw-diameter
  motor_mount_screw_length:
    value: 3.0
    unit: mm
    source: source-motor-mount-screw-length
  thrust_bearing_stack_thickness:
    value: 5.95122
    unit: mm
    formula: /links/link-5.md#bearing_nta1625_width + /links/link-5.md#washer_tra1625_thickness
      + /links/link-5.md#washer_trd1625_thickness
sources:
- id: source-bearing-nta1625-inner-diameter
  resource: /documents/ar4-manual.pdf
  page: 23
  quote: Qty.(3) NTA1625 (1.00x1.5625x0.0781 inch) thrust bearing.
  bbox: &id001
  - 25.2
  - 47.71
  - 229.94
  - 74.11
- id: source-bearing-nta1625-outer-diameter
  resource: /documents/ar4-manual.pdf
  page: 23
  quote: Qty.(3) NTA1625 (1.00x1.5625x0.0781 inch) thrust bearing.
  bbox: *id001
- id: source-bearing-nta1625-width
  resource: /documents/ar4-manual.pdf
  page: 23
  quote: Qty.(3) NTA1625 (1.00x1.5625x0.0781 inch) thrust bearing.
  bbox: *id001
- id: source-washer-tra1625-inner-diameter
  resource: /documents/ar4-manual.pdf
  page: 23
  quote: Qty.(4) TRA1625 (1.000x1.5625x0.0312 inch) thrust washers.
  bbox: &id002
  - 277.25
  - 47.71
  - 489.31
  - 74.11
- id: source-washer-tra1625-outer-diameter
  resource: /documents/ar4-manual.pdf
  page: 23
  quote: Qty.(4) TRA1625 (1.000x1.5625x0.0312 inch) thrust washers.
  bbox: *id002
- id: source-washer-tra1625-thickness
  resource: /documents/ar4-manual.pdf
  page: 23
  quote: Qty.(4) TRA1625 (1.000x1.5625x0.0312 inch) thrust washers.
  bbox: *id002
- id: source-washer-trd1625-inner-diameter
  resource: /documents/ar4-manual.pdf
  page: 24
  quote: Qty.(2) TRD1625 (1.000x1.5625x0.125 inch) thrust washers.
  bbox: &id003
  - 25.2
  - 525.82
  - 231.26
  - 552.22
- id: source-washer-trd1625-outer-diameter
  resource: /documents/ar4-manual.pdf
  page: 24
  quote: Qty.(2) TRD1625 (1.000x1.5625x0.125 inch) thrust washers.
  bbox: *id003
- id: source-washer-trd1625-thickness
  resource: /documents/ar4-manual.pdf
  page: 24
  quote: Qty.(2) TRD1625 (1.000x1.5625x0.125 inch) thrust washers.
  bbox: *id003
- id: source-cap-attachment-screw-count
  resource: /documents/ar4-manual.pdf
  page: 177
  quote: Secure bearing Cap to J6 housing using (1) M6x14 socket head cap screw.
  bbox: &id004
  - 355.27
  - 565.42
  - 494.88
  - 620.62
- id: source-cap-attachment-screw-diameter
  resource: /documents/ar4-manual.pdf
  page: 177
  quote: Secure bearing Cap to J6 housing using (1) M6x14 socket head cap screw.
  bbox: *id004
- id: source-cap-attachment-screw-length
  resource: /documents/ar4-manual.pdf
  page: 177
  quote: Secure bearing Cap to J6 housing using (1) M6x14 socket head cap screw.
  bbox: *id004
- id: source-cap-tension-screw-count
  resource: /documents/ar4-manual.pdf
  page: 177
  quote: Install (6) M4x5 set screws in perimeter of bearing cap.
  bbox: &id005
  - 355.27
  - 315.77
  - 500.89
  - 342.17
- id: source-cap-tension-screw-diameter
  resource: /documents/ar4-manual.pdf
  page: 177
  quote: Install (6) M4x5 set screws in perimeter of bearing cap.
  bbox: *id005
- id: source-cap-tension-screw-length
  resource: /documents/ar4-manual.pdf
  page: 177
  quote: Install (6) M4x5 set screws in perimeter of bearing cap.
  bbox: *id005
- id: source-motor-mount-screw-count
  resource: /documents/ar4-manual.pdf
  page: 192
  quote: Secure motor to housing using (4) M3x3 set screws.
  bbox: &id006
  - 355.27
  - 231.74
  - 497.63
  - 258.14
- id: source-motor-mount-screw-diameter
  resource: /documents/ar4-manual.pdf
  page: 192
  quote: Secure motor to housing using (4) M3x3 set screws.
  bbox: *id006
- id: source-motor-mount-screw-length
  resource: /documents/ar4-manual.pdf
  page: 192
  quote: Secure motor to housing using (4) M3x3 set screws.
  bbox: *id006
material: /materials/aluminum.md
generated:
  by: twinagent
  at: '2026-12-04T22:27:01.943023+00:00'
---

# Link 5

## Verification status

- Provisional
- Engineering verification pending

## Extracted engineering quantities

- `bearing_nta1625_inner_diameter`: 25.4 mm [^source-bearing-nta1625-inner-diameter]
- `bearing_nta1625_outer_diameter`: 39.6875 mm [^source-bearing-nta1625-outer-diameter]
- `bearing_nta1625_width`: 1.98374 mm [^source-bearing-nta1625-width]
- `washer_tra1625_inner_diameter`: 25.4 mm [^source-washer-tra1625-inner-diameter]
- `washer_tra1625_outer_diameter`: 39.6875 mm [^source-washer-tra1625-outer-diameter]
- `washer_tra1625_thickness`: 0.79248 mm [^source-washer-tra1625-thickness]
- `washer_trd1625_inner_diameter`: 25.4 mm [^source-washer-trd1625-inner-diameter]
- `washer_trd1625_outer_diameter`: 39.6875 mm [^source-washer-trd1625-outer-diameter]
- `washer_trd1625_thickness`: 3.175 mm [^source-washer-trd1625-thickness]
- `cap_attachment_screw_count`: 1.0 1 [^source-cap-attachment-screw-count]
- `cap_attachment_screw_diameter`: 6.0 mm [^source-cap-attachment-screw-diameter]
- `cap_attachment_screw_length`: 14.0 mm [^source-cap-attachment-screw-length]
- `cap_tension_screw_count`: 6.0 1 [^source-cap-tension-screw-count]
- `cap_tension_screw_diameter`: 4.0 mm [^source-cap-tension-screw-diameter]
- `cap_tension_screw_length`: 5.0 mm [^source-cap-tension-screw-length]
- `motor_mount_screw_count`: 4.0 1 [^source-motor-mount-screw-count]
- `motor_mount_screw_diameter`: 3.0 mm [^source-motor-mount-screw-diameter]
- `motor_mount_screw_length`: 3.0 mm [^source-motor-mount-screw-length]

## Source references

[^source-bearing-nta1625-inner-diameter]: /documents/ar4-manual.pdf, page 23
[^source-bearing-nta1625-outer-diameter]: /documents/ar4-manual.pdf, page 23
[^source-bearing-nta1625-width]: /documents/ar4-manual.pdf, page 23
[^source-washer-tra1625-inner-diameter]: /documents/ar4-manual.pdf, page 23
[^source-washer-tra1625-outer-diameter]: /documents/ar4-manual.pdf, page 23
[^source-washer-tra1625-thickness]: /documents/ar4-manual.pdf, page 23
[^source-washer-trd1625-inner-diameter]: /documents/ar4-manual.pdf, page 24
[^source-washer-trd1625-outer-diameter]: /documents/ar4-manual.pdf, page 24
[^source-washer-trd1625-thickness]: /documents/ar4-manual.pdf, page 24
[^source-cap-attachment-screw-count]: /documents/ar4-manual.pdf, page 177
[^source-cap-attachment-screw-diameter]: /documents/ar4-manual.pdf, page 177
[^source-cap-attachment-screw-length]: /documents/ar4-manual.pdf, page 177
[^source-cap-tension-screw-count]: /documents/ar4-manual.pdf, page 177
[^source-cap-tension-screw-diameter]: /documents/ar4-manual.pdf, page 177
[^source-cap-tension-screw-length]: /documents/ar4-manual.pdf, page 177
[^source-motor-mount-screw-count]: /documents/ar4-manual.pdf, page 192
[^source-motor-mount-screw-diameter]: /documents/ar4-manual.pdf, page 192
[^source-motor-mount-screw-length]: /documents/ar4-manual.pdf, page 192


## Derived thrust bearing stack

- `thrust_bearing_stack_thickness`: 5.95122 mm
- Calculated from the three nominal hardware list thicknesses.
- Represents one bearing and two thrust washers.
- Does not represent the complete bearing cap thickness.
- Assembly instructions specify slightly different washer thicknesses.
- Hardware list dimensions are used for this provisional model.
