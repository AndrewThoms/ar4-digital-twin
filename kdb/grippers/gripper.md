---
type: Gripper
title: Gripper
generated:
  by: twinagent
  at: '2026-12-05T01:48:20.572501+00:00'
quantities:
  infill_percentage:
    value: 50.0
    unit: '1'
    source: source-infill-percentage
  jaw_wall_layers:
    value: 5.0
    unit: '1'
    source: source-jaw-wall-layers
  guide_rod_diameter:
    value: 3.0
    unit: mm
    source: source-guide-rod-diameter
  guide_rod_length:
    value: 70.0
    unit: mm
    source: source-guide-rod-length
  guide_rod_count:
    value: 2.0
    unit: '1'
    source: source-guide-rod-count
  supply_voltage:
    value: 5.0
    unit: V
    source: source-supply-voltage
  supply_current:
    value: 3.0
    unit: A
    source: source-supply-current
  servo_mass:
    value: 60.0
    unit: g
    source: source-servo-mass
  servo_gear_ratio:
    value: 275.0
    unit: '1'
    source: source-servo-gear-ratio
  servo_stall_torque:
    value: 21.0
    unit: kg cm
    source: source-servo-stall-torque
  servo_no_load_time:
    value: 0.15
    unit: s
    source: source-servo-no-load-time
  servo_no_load_angle:
    value: 60.0
    unit: deg
    source: source-servo-no-load-angle
  servo_stall_current:
    value: 1.9
    unit: A
    source: source-servo-stall-current
  servo_pulse_min:
    value: 500.0
    unit: us
    source: source-servo-pulse-min
  servo_pulse_max:
    value: 2500.0
    unit: us
    source: source-servo-pulse-max
  closed_command_angle:
    value: 0.0
    unit: deg
    source: source-closed-command-angle
  open_command_angle:
    value: 35.0
    unit: deg
    source: source-open-command-angle
  arduino_pulse_min:
    value: 544.0
    unit: us
    source: source-arduino-pulse-min
  arduino_pulse_max:
    value: 2400.0
    unit: us
    source: source-arduino-pulse-max
  driver_jaw_travel:
    value: 0.014
    unit: m
    source: source-driver-jaw-travel
  jaw_stroke:
    value: 14.5
    unit: mm
    source: source-jaw-stroke
  physical_servo_rotation:
    value: 32.48
    unit: deg
    formula: (/grippers/gripper.md#open_command_angle - /grippers/gripper.md#closed_command_angle)
      * (/grippers/gripper.md#arduino_pulse_max - /grippers/gripper.md#arduino_pulse_min)
      / (/grippers/gripper.md#servo_pulse_max - /grippers/gripper.md#servo_pulse_min)
  effective_transmission_radius:
    value: 0.024696456686673418
    unit: m
    formula: /grippers/gripper.md#driver_jaw_travel / (/grippers/gripper.md#physical_servo_rotation
      * 3.141592653589793 / 180)
  servo_output_torque:
    value: 2.0593965
    unit: N m
    formula: /grippers/gripper.md#servo_stall_torque * 0.0980665
  servo_angular_speed:
    value: 6.981317007977318
    unit: rad/s
    formula: /grippers/gripper.md#servo_no_load_angle * 3.141592653589793 / 180 /
      /grippers/gripper.md#servo_no_load_time
  jaw_force:
    value: 41.69416945369498
    unit: N
    formula: /grippers/gripper.md#servo_output_torque / (2 * /grippers/gripper.md#effective_transmission_radius)
  jaw_speed:
    value: 0.1724137931034483
    unit: m/s
    formula: /grippers/gripper.md#servo_angular_speed * /grippers/gripper.md#effective_transmission_radius
  base_size_x:
    value: 60.0
    unit: mm
    source: source-base-size-x
  base_size_y:
    value: 37.8
    unit: mm
    source: source-base-size-y
  base_size_z:
    value: 26.4
    unit: mm
    source: source-base-size-z
  base_volume:
    value: 19960.740814
    unit: mm^3
    source: source-base-volume
  carriage_size_x:
    value: 72.0
    unit: mm
    source: source-carriage-size-x
  carriage_size_y:
    value: 43.547321
    unit: mm
    source: source-carriage-size-y
  carriage_size_z:
    value: 20.35
    unit: mm
    source: source-carriage-size-z
  carriage_volume:
    value: 23628.822425
    unit: mm^3
    source: source-carriage-volume
  center_bar_size_x:
    value: 72.0
    unit: mm
    source: source-center-bar-size-x
  center_bar_size_y:
    value: 12.0
    unit: mm
    source: source-center-bar-size-y
  center_bar_size_z:
    value: 8.017896
    unit: mm
    source: source-center-bar-size-z
  center_bar_volume:
    value: 3645.867123
    unit: mm^3
    source: source-center-bar-volume
  gear_size_x:
    value: 6.0
    unit: mm
    source: source-gear-size-x
  gear_size_y:
    value: 21.082
    unit: mm
    source: source-gear-size-y
  gear_size_z:
    value: 20.95916
    unit: mm
    source: source-gear-size-z
  gear_volume:
    value: 1669.074371
    unit: mm^3
    source: source-gear-volume
  jaw1_size_x:
    value: 30.861
    unit: mm
    source: source-jaw1-size-x
  jaw1_size_y:
    value: 34.3
    unit: mm
    source: source-jaw1-size-y
  jaw1_size_z:
    value: 31.35
    unit: mm
    source: source-jaw1-size-z
  jaw1_volume:
    value: 6547.489727
    unit: mm^3
    source: source-jaw1-volume
  jaw2_size_x:
    value: 30.861
    unit: mm
    source: source-jaw2-size-x
  jaw2_size_y:
    value: 31.5
    unit: mm
    source: source-jaw2-size-y
  jaw2_size_z:
    value: 31.35
    unit: mm
    source: source-jaw2-size-z
  jaw2_volume:
    value: 6513.986716
    unit: mm^3
    source: source-jaw2-volume
sources:
- id: source-infill-percentage
  resource: /documents/ar4-manual.pdf
  page: 283
  quote: AR4_SG1_base (3D print – PETG 50% infill)
  bbox:
  - 31.19
  - 122.35
  - 178.57
  - 156.14
- id: source-jaw-wall-layers
  resource: /documents/ar4-manual.pdf
  page: 284
  quote: AR4_SG1_jaw1 (3D print – PETG 50% infill – 5 layer walls)
  bbox:
  - 31.19
  - 109.32
  - 223.73
  - 156.14
- id: source-guide-rod-diameter
  resource: /documents/ar4-manual.pdf
  page: 285
  quote: (x2) 3mm stainless rod cut to length of 70mm
  bbox: &id001
  - 31.2
  - 129.72
  - 234.18
  - 156.14
- id: source-guide-rod-length
  resource: /documents/ar4-manual.pdf
  page: 285
  quote: (x2) 3mm stainless rod cut to length of 70mm
  bbox: *id001
- id: source-guide-rod-count
  resource: /documents/ar4-manual.pdf
  page: 285
  quote: (x2) 3mm stainless rod cut to length of 70mm
  bbox: *id001
- id: source-supply-voltage
  resource: /documents/ar4-manual.pdf
  page: 283
  quote: 5V 3A Power Supply Adapter
  bbox: &id002
  - 31.2
  - 456.19
  - 185.47
  - 468.19
- id: source-supply-current
  resource: /documents/ar4-manual.pdf
  page: 283
  quote: 5V 3A Power Supply Adapter
  bbox: *id002
- id: source-servo-mass
  resource: /documents/ds3225-servo-datasheet.pdf
  page: 1
  quote: 60g
  bbox:
  - 310.85
  - 197.11
  - 328.85
  - 209.11
- id: source-servo-gear-ratio
  resource: /documents/ds3225-servo-datasheet.pdf
  page: 1
  quote: '275'
  bbox:
  - 310.85
  - 180.31
  - 328.85
  - 192.31
- id: source-servo-stall-torque
  resource: /documents/ds3225-servo-datasheet.pdf
  page: 2
  quote: 21 kg-cm
  bbox:
  - 349.27
  - 622.3
  - 389.0
  - 632.26
- id: source-servo-no-load-time
  resource: /documents/ds3225-servo-datasheet.pdf
  page: 2
  quote: 0.15 sec/60°
  bbox: &id003
  - 341.23
  - 639.7
  - 397.09
  - 649.84
- id: source-servo-no-load-angle
  resource: /documents/ds3225-servo-datasheet.pdf
  page: 2
  quote: 0.15 sec/60°
  bbox: *id003
- id: source-servo-stall-current
  resource: /documents/ds3225-servo-datasheet.pdf
  page: 2
  quote: 1.9A
  bbox:
  - 357.43
  - 604.35
  - 381.09
  - 616.35
- id: source-servo-pulse-min
  resource: /documents/ds3225-servo-datasheet.pdf
  page: 2
  quote: 500～2500µsec
  bbox: &id004
  - 310.85
  - 537.72
  - 387.12
  - 549.92
- id: source-servo-pulse-max
  resource: /documents/ds3225-servo-datasheet.pdf
  page: 2
  quote: 500～2500µsec
  bbox: *id004
- id: source-closed-command-angle
  resource: /documents/gripper-software-specifications.csv
  cell: B2
  value: '0'
- id: source-open-command-angle
  resource: /documents/gripper-software-specifications.csv
  cell: B3
  value: '35'
- id: source-arduino-pulse-min
  resource: /documents/gripper-software-specifications.csv
  cell: B4
  value: '544'
- id: source-arduino-pulse-max
  resource: /documents/gripper-software-specifications.csv
  cell: B5
  value: '2400'
- id: source-driver-jaw-travel
  resource: /documents/gripper-software-specifications.csv
  cell: B6
  value: '0.014'
- id: source-jaw-stroke
  resource: /documents/gripper-stroke-measurements.csv
  cell: B3
  value: '14.5'
- id: source-base-size-x
  resource: /documents/gripper-step-measurements.csv
  cell: C2
  value: '60.0'
- id: source-base-size-y
  resource: /documents/gripper-step-measurements.csv
  cell: C3
  value: '37.8'
- id: source-base-size-z
  resource: /documents/gripper-step-measurements.csv
  cell: C4
  value: '26.4'
- id: source-base-volume
  resource: /documents/gripper-step-measurements.csv
  cell: C5
  value: '19960.740814'
- id: source-carriage-size-x
  resource: /documents/gripper-step-measurements.csv
  cell: C6
  value: '72.0'
- id: source-carriage-size-y
  resource: /documents/gripper-step-measurements.csv
  cell: C7
  value: '43.547321'
- id: source-carriage-size-z
  resource: /documents/gripper-step-measurements.csv
  cell: C8
  value: '20.35'
- id: source-carriage-volume
  resource: /documents/gripper-step-measurements.csv
  cell: C9
  value: '23628.822425'
- id: source-center-bar-size-x
  resource: /documents/gripper-step-measurements.csv
  cell: C10
  value: '72.0'
- id: source-center-bar-size-y
  resource: /documents/gripper-step-measurements.csv
  cell: C11
  value: '12.0'
- id: source-center-bar-size-z
  resource: /documents/gripper-step-measurements.csv
  cell: C12
  value: '8.017896'
- id: source-center-bar-volume
  resource: /documents/gripper-step-measurements.csv
  cell: C13
  value: '3645.867123'
- id: source-gear-size-x
  resource: /documents/gripper-step-measurements.csv
  cell: C14
  value: '6.0'
- id: source-gear-size-y
  resource: /documents/gripper-step-measurements.csv
  cell: C15
  value: '21.082'
- id: source-gear-size-z
  resource: /documents/gripper-step-measurements.csv
  cell: C16
  value: '20.95916'
- id: source-gear-volume
  resource: /documents/gripper-step-measurements.csv
  cell: C17
  value: '1669.074371'
- id: source-jaw1-size-x
  resource: /documents/gripper-step-measurements.csv
  cell: C18
  value: '30.861'
- id: source-jaw1-size-y
  resource: /documents/gripper-step-measurements.csv
  cell: C19
  value: '34.3'
- id: source-jaw1-size-z
  resource: /documents/gripper-step-measurements.csv
  cell: C20
  value: '31.35'
- id: source-jaw1-volume
  resource: /documents/gripper-step-measurements.csv
  cell: C21
  value: '6547.489727'
- id: source-jaw2-size-x
  resource: /documents/gripper-step-measurements.csv
  cell: C22
  value: '30.861'
- id: source-jaw2-size-y
  resource: /documents/gripper-step-measurements.csv
  cell: C23
  value: '31.5'
- id: source-jaw2-size-z
  resource: /documents/gripper-step-measurements.csv
  cell: C24
  value: '31.35'
- id: source-jaw2-volume
  resource: /documents/gripper-step-measurements.csv
  cell: C25
  value: '6513.986716'
material: /materials/petg.md
---

# Gripper

## Verification status

- Provisional
- Engineering verification pending

## Extracted engineering quantities

- `infill_percentage`: 50.0 1 [^source-infill-percentage]
- `jaw_wall_layers`: 5.0 1 [^source-jaw-wall-layers]
- `guide_rod_diameter`: 3.0 mm [^source-guide-rod-diameter]
- `guide_rod_length`: 70.0 mm [^source-guide-rod-length]
- `guide_rod_count`: 2.0 1 [^source-guide-rod-count]
- `supply_voltage`: 5.0 V [^source-supply-voltage]
- `supply_current`: 3.0 A [^source-supply-current]
- `servo_mass`: 60.0 g [^source-servo-mass]
- `servo_gear_ratio`: 275.0 1 [^source-servo-gear-ratio]
- `servo_stall_torque`: 21.0 kg cm [^source-servo-stall-torque]
- `servo_no_load_time`: 0.15 s [^source-servo-no-load-time]
- `servo_no_load_angle`: 60.0 deg [^source-servo-no-load-angle]
- `servo_stall_current`: 1.9 A [^source-servo-stall-current]
- `servo_pulse_min`: 500.0 us [^source-servo-pulse-min]
- `servo_pulse_max`: 2500.0 us [^source-servo-pulse-max]
- `closed_command_angle`: 0.0 deg [^source-closed-command-angle]
- `open_command_angle`: 35.0 deg [^source-open-command-angle]
- `arduino_pulse_min`: 544.0 us [^source-arduino-pulse-min]
- `arduino_pulse_max`: 2400.0 us [^source-arduino-pulse-max]
- `driver_jaw_travel`: 0.014 m [^source-driver-jaw-travel]
- `jaw_stroke`: 14.5 mm [^source-jaw-stroke]
- `base_size_x`: 60.0 mm [^source-base-size-x]
- `base_size_y`: 37.8 mm [^source-base-size-y]
- `base_size_z`: 26.4 mm [^source-base-size-z]
- `base_volume`: 19960.740814 mm^3 [^source-base-volume]
- `carriage_size_x`: 72.0 mm [^source-carriage-size-x]
- `carriage_size_y`: 43.547321 mm [^source-carriage-size-y]
- `carriage_size_z`: 20.35 mm [^source-carriage-size-z]
- `carriage_volume`: 23628.822425 mm^3 [^source-carriage-volume]
- `center_bar_size_x`: 72.0 mm [^source-center-bar-size-x]
- `center_bar_size_y`: 12.0 mm [^source-center-bar-size-y]
- `center_bar_size_z`: 8.017896 mm [^source-center-bar-size-z]
- `center_bar_volume`: 3645.867123 mm^3 [^source-center-bar-volume]
- `gear_size_x`: 6.0 mm [^source-gear-size-x]
- `gear_size_y`: 21.082 mm [^source-gear-size-y]
- `gear_size_z`: 20.95916 mm [^source-gear-size-z]
- `gear_volume`: 1669.074371 mm^3 [^source-gear-volume]
- `jaw1_size_x`: 30.861 mm [^source-jaw1-size-x]
- `jaw1_size_y`: 34.3 mm [^source-jaw1-size-y]
- `jaw1_size_z`: 31.35 mm [^source-jaw1-size-z]
- `jaw1_volume`: 6547.489727 mm^3 [^source-jaw1-volume]
- `jaw2_size_x`: 30.861 mm [^source-jaw2-size-x]
- `jaw2_size_y`: 31.5 mm [^source-jaw2-size-y]
- `jaw2_size_z`: 31.35 mm [^source-jaw2-size-z]
- `jaw2_volume`: 6513.986716 mm^3 [^source-jaw2-volume]

## Source references

[^source-infill-percentage]: /documents/ar4-manual.pdf, page 283
[^source-jaw-wall-layers]: /documents/ar4-manual.pdf, page 284
[^source-guide-rod-diameter]: /documents/ar4-manual.pdf, page 285
[^source-guide-rod-length]: /documents/ar4-manual.pdf, page 285
[^source-guide-rod-count]: /documents/ar4-manual.pdf, page 285
[^source-supply-voltage]: /documents/ar4-manual.pdf, page 283
[^source-supply-current]: /documents/ar4-manual.pdf, page 283
[^source-servo-mass]: /documents/ds3225-servo-datasheet.pdf, page 1
[^source-servo-gear-ratio]: /documents/ds3225-servo-datasheet.pdf, page 1
[^source-servo-stall-torque]: /documents/ds3225-servo-datasheet.pdf, page 2
[^source-servo-no-load-time]: /documents/ds3225-servo-datasheet.pdf, page 2
[^source-servo-no-load-angle]: /documents/ds3225-servo-datasheet.pdf, page 2
[^source-servo-stall-current]: /documents/ds3225-servo-datasheet.pdf, page 2
[^source-servo-pulse-min]: /documents/ds3225-servo-datasheet.pdf, page 2
[^source-servo-pulse-max]: /documents/ds3225-servo-datasheet.pdf, page 2
[^source-closed-command-angle]: /documents/gripper-software-specifications.csv, cell B2
[^source-open-command-angle]: /documents/gripper-software-specifications.csv, cell B3
[^source-arduino-pulse-min]: /documents/gripper-software-specifications.csv, cell B4
[^source-arduino-pulse-max]: /documents/gripper-software-specifications.csv, cell B5
[^source-driver-jaw-travel]: /documents/gripper-software-specifications.csv, cell B6
[^source-jaw-stroke]: /documents/gripper-stroke-measurements.csv, cell B3
[^source-base-size-x]: /documents/gripper-step-measurements.csv, cell C2
[^source-base-size-y]: /documents/gripper-step-measurements.csv, cell C3
[^source-base-size-z]: /documents/gripper-step-measurements.csv, cell C4
[^source-base-volume]: /documents/gripper-step-measurements.csv, cell C5
[^source-carriage-size-x]: /documents/gripper-step-measurements.csv, cell C6
[^source-carriage-size-y]: /documents/gripper-step-measurements.csv, cell C7
[^source-carriage-size-z]: /documents/gripper-step-measurements.csv, cell C8
[^source-carriage-volume]: /documents/gripper-step-measurements.csv, cell C9
[^source-center-bar-size-x]: /documents/gripper-step-measurements.csv, cell C10
[^source-center-bar-size-y]: /documents/gripper-step-measurements.csv, cell C11
[^source-center-bar-size-z]: /documents/gripper-step-measurements.csv, cell C12
[^source-center-bar-volume]: /documents/gripper-step-measurements.csv, cell C13
[^source-gear-size-x]: /documents/gripper-step-measurements.csv, cell C14
[^source-gear-size-y]: /documents/gripper-step-measurements.csv, cell C15
[^source-gear-size-z]: /documents/gripper-step-measurements.csv, cell C16
[^source-gear-volume]: /documents/gripper-step-measurements.csv, cell C17
[^source-jaw1-size-x]: /documents/gripper-step-measurements.csv, cell C18
[^source-jaw1-size-y]: /documents/gripper-step-measurements.csv, cell C19
[^source-jaw1-size-z]: /documents/gripper-step-measurements.csv, cell C20
[^source-jaw1-volume]: /documents/gripper-step-measurements.csv, cell C21
[^source-jaw2-size-x]: /documents/gripper-step-measurements.csv, cell C22
[^source-jaw2-size-y]: /documents/gripper-step-measurements.csv, cell C23
[^source-jaw2-size-z]: /documents/gripper-step-measurements.csv, cell C24
[^source-jaw2-volume]: /documents/gripper-step-measurements.csv, cell C25
