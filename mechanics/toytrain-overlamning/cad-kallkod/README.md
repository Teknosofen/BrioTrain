# Toy train for Brio-type track

CadQuery source for a two-colour, WiFi-controlled loco with two dual-shaft gear motors (4WD) and an
18650 battery wagon. All dimensions in mm. Nothing has been test printed yet.

## Setup
    python -m venv .venv && . .venv/bin/activate
    pip install -r requirements.txt

The four component models are in `components/` (to replace one, keep the end of its file name):
`MotorBody.step`, `DCDCBoost.step`, `DRV8871_module_PCB.step`, `Seeed_Studio_XIAO-ESP32-S3__Sense_.step`

## Scripts
| File | Does |
|---|---|
| `lok.py` | Builds loco, prints collisions (`KROCK`) and clearances (`spel`), exports STL/STEP to `out/` |
| `vagn.py` | Same for the wagon and drawbar, plus the complete train `tag_komplett.step` |
| `kontroll.py` | Slides the boards in, lowers the body on, checks solder space (`FRITT` = free) |
| `kurva.py` | Wheel/groove margin on curves. Edit `L` and `w` here too if they change in `lok.py` |
| `dragstang.py` | Loco/wagon gap on curves versus drawbar length |
| `render.py` | PNG previews |

After any change run `lok.py`, `vagn.py` and `kontroll.py`. There must be no `KROCK` line.
In `kontroll.py` the `antenn` line reports an overlap on purpose: the free spot is `antenn over motor`.

## Coordinates
Origin on the rear axle centreline at groove bottom. X forward, Y left, Z up. Groove depth 3, so rail top is z=3.
- Loco: deck top z=27 (body sits here). Rear axle x=0, front axle x=L. Axle height `ZA`.
- XIAO on +Y, component side towards the motor, USB to the rear. DRV8871 on -Y. Boost flat on the deck.
- Wagon: modelled around its own centre, moved by `XV`. Deck top `D`=19.

## Main parameters
`L` wheelbase, `ZA` axle height, `WW` wheel width (`lok.py`); `AX`, `ZW`, `D`, `XV` (`vagn.py`).
`P`/`PV` are printed parts, `C`/`CV` bought components. Many positions are still literal numbers.

Names: chassi=chassis, kaross=body, tak=roof, hjul=wheel, vagn=wagon, dragstang=drawbar,
xiao_stod=lower XIAO support, hallare=cell holder, laddmodul=charger.

## Constraints to keep
- Chassis prints upside down, deck on the bed: nothing may rise above the deck. That is why `xiao_stod` is separate.
- XIAO buttons sit 0.3 from the PCB edge beside the USB port; the L supports are shaped around them.
- Keep about 2.5 behind XIAO and DRV8871, 2.4 under the ends of the boost board.
- Smallest curve (90 inner radius): calculated wheel margin is only 0.04, so L and WW cannot grow.

## Wiring
| From | To |
|---|---|
| Cell + / - | TP4056 B+ / B- |
| TP4056 OUT+ / OUT- | wagon-loco connector |
| Connector + / - | boost IN+ / IN- and XIAO BAT+ / BAT- |
| Boost OUT+ / OUT- (about 7 V, set before connecting) | DRV8871 VM / GND |
| DRV8871 motor outputs | both motors in parallel |
| XIAO D0 / D1 | DRV8871 IN1 / IN2 |
| XIAO D3 / D4 / D5 | LED R / G / B through 220 / 100 / 100 ohm |
| LED common cathode | XIAO GND |

Leave D2 (GPIO3, strapping pin) free. Never join B- and OUT-. Unplug the loco while charging.
Check the boost chip's minimum input voltage against a 3.0-4.2 V cell.

## Open points
- Power switch, C1 and C2: dimensions needed, not modelled. Free space behind the rear motor: 14 x 10 x 8.
- Antenna: 20 x 17 x 6 free under the roof above the rear motor.
- Only 1 mm behind the charger module in the wagon; consider 2.5.
- Motor shaft is 2.5 round in the STEP file. Measure it and test print one wheel first.
