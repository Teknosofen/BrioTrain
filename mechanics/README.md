# Mechanics

| Folder | Contents |
| --- | --- |
| `cad/kallkod/` | Source of the model: CadQuery scripts, start with its README |
| `cad/step/`, `cad/stl/` | Current model and files for 3D printing; `step/tag_komplett.step` is the whole train |
| `cad/bilder/` | Pictures of the current model |
| `cad/*.step` | Bought components |
| `toytrain-overlamning/` | First version, for the XIAO ESP32-S3; do not print |
| `stl/` | Not used |
| `drawings/` | Dimensioned drawings and sketches |

## Measure before designing

Take these from your own track and trains:

- [ ] Track groove width, depth and spacing
- [ ] Wheel diameter and width, and axle spacing on an existing locomotive
- [ ] Tightest curve and steepest slope
- [ ] Height and width available under bridges and in tunnels
- [ ] Magnet height and coupler size

## Requirements

- One motor per axle, both axles driven
- Room for the cell, XIAO, boost converter, motor driver and power switch
- USB-C port reachable without opening the body
- RGB LED visible from the front
- Antenna away from the motors, cell and any metal weight
- Wheels with enough grip to pull wagons uphill, for example rubber tyres
- Magnets and cell enclosed so that a child cannot get them out: both are
  dangerous if swallowed. Close the body with screws.
