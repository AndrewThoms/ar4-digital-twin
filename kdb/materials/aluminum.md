---
type: Material
title: Aluminum
generated:
  by: twinagent
  at: '2026-12-01T22:44:13.987780+00:00'
quantities:
  density:
    value: 2.7
    unit: g/cm^3
    source: source-density
sources:
- id: source-density
  resource: /documents/aluminum-material-properties.pdf
  page: 13
  quote: 2.70 g/cm3
  bbox:
  - 456.31
  - 389.37
  - 492.38
  - 399.28
---

# Aluminum

## Verification status

- Provisional
- Engineering verification pending

## Extracted engineering quantities

- `density`: 2.7 g/cm^3 [^source-density]

## Source references

[^source-density]: /documents/aluminum-material-properties.pdf, page 13

## Material modeling assumption

The AR4 MK4 manual identifies aluminum as a structural
material but does not specify the aluminum alloy grade.

The nominal density of alloy 6061, published by Kaiser
Aluminum on PDF page 13, is used as a representative
aluminum density for structural mass calculations.

This does not establish that the actual AR4 components
are manufactured from alloy 6061.

The density applies to aluminum structural geometry,
not to bearings, motors, electronics, or polymer covers.
