---
type: Link
title: Link 6
quantities:
  shaft_set_screw_count:
    value: 1.0
    unit: '1'
    source: source-shaft-set-screw-count
  shaft_set_screw_diameter:
    value: 4.0
    unit: mm
    source: source-shaft-set-screw-diameter
  shaft_set_screw_length:
    value: 10.0
    unit: mm
    source: source-shaft-set-screw-length
  limit_contact_screw_count:
    value: 2.0
    unit: '1'
    source: source-limit-contact-screw-count
  limit_contact_screw_diameter:
    value: 2.5
    unit: mm
    source: source-limit-contact-screw-diameter
  limit_contact_screw_length:
    value: 8.0
    unit: mm
    source: source-limit-contact-screw-length
sources:
- id: source-shaft-set-screw-count
  resource: /documents/ar4-manual.pdf
  page: 240
  quote: secure with (1) M4x10 set screw.
  bbox: &id001
  - 355.27
  - 91.32
  - 492.31
  - 117.72
- id: source-shaft-set-screw-diameter
  resource: /documents/ar4-manual.pdf
  page: 240
  quote: secure with (1) M4x10 set screw.
  bbox: *id001
- id: source-shaft-set-screw-length
  resource: /documents/ar4-manual.pdf
  page: 240
  quote: secure with (1) M4x10 set screw.
  bbox: *id001
- id: source-limit-contact-screw-count
  resource: /documents/ar4-manual.pdf
  page: 240
  quote: Install the J6 Limit Contact onto the J6 gripper mount using (2) M2.5x8 Pan
    Head screws as shown.
  bbox: &id002
  - 355.27
  - 623.02
  - 501.05
  - 678.24
- id: source-limit-contact-screw-diameter
  resource: /documents/ar4-manual.pdf
  page: 240
  quote: Install the J6 Limit Contact onto the J6 gripper mount using (2) M2.5x8 Pan
    Head screws as shown.
  bbox: *id002
- id: source-limit-contact-screw-length
  resource: /documents/ar4-manual.pdf
  page: 240
  quote: Install the J6 Limit Contact onto the J6 gripper mount using (2) M2.5x8 Pan
    Head screws as shown.
  bbox: *id002
material: /materials/aluminum.md
generated:
  by: twinagent
  at: '2026-12-05T00:54:34.918292+00:00'
---

# Link 6

## Verification status

- Provisional
- Engineering verification pending

## Extracted engineering quantities

- `shaft_set_screw_count`: 1.0 1 [^source-shaft-set-screw-count]
- `shaft_set_screw_diameter`: 4.0 mm [^source-shaft-set-screw-diameter]
- `shaft_set_screw_length`: 10.0 mm [^source-shaft-set-screw-length]
- `limit_contact_screw_count`: 2.0 1 [^source-limit-contact-screw-count]
- `limit_contact_screw_diameter`: 2.5 mm [^source-limit-contact-screw-diameter]
- `limit_contact_screw_length`: 8.0 mm [^source-limit-contact-screw-length]

## Source references

[^source-shaft-set-screw-count]: /documents/ar4-manual.pdf, page 240
[^source-shaft-set-screw-diameter]: /documents/ar4-manual.pdf, page 240
[^source-shaft-set-screw-length]: /documents/ar4-manual.pdf, page 240
[^source-limit-contact-screw-count]: /documents/ar4-manual.pdf, page 240
[^source-limit-contact-screw-diameter]: /documents/ar4-manual.pdf, page 240
[^source-limit-contact-screw-length]: /documents/ar4-manual.pdf, page 240
