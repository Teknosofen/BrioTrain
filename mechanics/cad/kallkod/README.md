# Toy train for Brio-type track

CadQuery source for a two-colour, WiFi-controlled loco with two dual-shaft gear motors (4WD) and an
18650 battery wagon. All dimensions in mm. This is the current
version, for the XIAO ESP32-C3. The first version (ESP32-S3) is kept in `../../toytrain-overlamning/`; do not
mix printed parts from the two.

## Setup
    python -m venv .venv && . .venv/bin/activate
    pip install -r requirements.txt

The four component models are read from the folder above: `MotorBody.step`, `DCDCBoost.step`,
`DRV8871_module_PCB.step` and `Seeed Studio XIAO ESP32C3.step`. Results are written to `../step`, `../stl` and
`../bilder`, and replace the files there.

## Scripts
| File | Does |
|---|---|
| `lok.py` | Builds loco, prints collisions (`KROCK`) and clearances (`spel`), exports STL/STEP |
| `vagn.py` | Same for the wagon and drawbar, plus the complete train `tag_komplett.step` |
| `kontroll.py` | Slides the boards in, lowers the body on, puts the motors in, checks chamfers and solder space (`FRITT` = free) |
| `kurva.py` | Wheel/groove margin on curves. Edit `L` and `w` here too if they change in `lok.py` |
| `dragstang.py` | Loco/wagon gap on curves versus drawbar length |
| `render.py` | PNG previews |

After any change run `lok.py`, `vagn.py` and `kontroll.py`. There must be no `KROCK` line.
In `kontroll.py` two lines report an overlap on purpose: `antennkontakt med kabel` contains the connector itself,
and `antennkabel under taket` contains the antenna's solder joint.

## Coordinates
Origin on the rear axle centreline at groove bottom. X forward, Y left, Z up. Groove depth 3, so rail top is z=3.
- Loco: deck top z=27 (body sits here). Rear axle x=0, front axle x=L. Axle height `ZA`.
- XIAO on +Y, component side towards the motor, USB to the rear, buttons and antenna connector to the front. DRV8871 on -Y. Boost flat on the deck.
- Wagon: modelled around its own centre, moved by `XV`. Deck top `D`=19.

## Main parameters
`L` wheelbase, `ZA` axle height, `WW` wheel width (`lok.py`); `AX`, `ZW`, `D`, `XV` (`vagn.py`).
`P`/`PV` are printed parts, `C`/`CV` bought components. Many positions are still literal numbers.

Names: chassi=chassis, kaross=body, tak=roof, hjul=wheel, vagn=wagon, dragstang=drawbar,
xiao_stod=lower XIAO support, antenn=antenna, hallare=cell holder, laddmodul=charger.

## Constraints to keep
- Chassis prints upside down, deck on the bed: nothing may rise above the deck. That is why `xiao_stod` is separate.
- The XIAO buttons reach 0.2 from the front edge of the board. The body can only have a lip above the upper button,
  because the board is pushed up from below. `xiao_stod` holds the lower corner.
- Openings on the print bed have chamfers against elephant foot: 0.8 at motors and axles (`CF`), 0.4-0.5 elsewhere.
- Keep about 2.5 behind XIAO and DRV8871, 2.4 under the ends of the boost board.
- Smallest curve (90 inner radius): calculated wheel margin is only 0.04, so L and WW cannot grow.

## Antenna
The antenna supplied with the C3 (40 x 20 mm, 80 mm cable) lies flat in the roof. Turn the end nearest the solder joint
to the rear, push the other end into the slot and stick it to the ceiling. Connect the cable before gluing the roof.

## Assembly order that matters
Motors first, then `xiao_stod`: its bar crosses the axle slot of the rear motor. Fix it with a drop of hot glue or
leave it loose (the body holds it down), so that the motor can still be taken out.

## Wiring
See `electronics/README.md` and `docs/` in this repository. The wagon keeps its place for a TP4056 charger.
Never charge through the TP4056 and the XIAO at the same time.

## Open points
- The electronics now use a DRV8833 module without a boost converter. The model still shows the DRV8871 and the XL6009
  boost board. The new module is about 20.5 x 17.7 mm, measured in a photo, with no screw holes; the holder waits for
  its height and a check of the size. A reserve MT3608 boost board is 37.5 x 17 mm according to the shop. This will change `kaross` and perhaps `chassi`.
- Power switch, C1 and C2: dimensions needed, not modelled. Free space behind the rear motor: 14 x 10 x 8.
- The front LED is a round 5 mm Adafruit 1938, which suits the 5.3 hole. Its legs must be bent within 3 mm of the
  base to clear the boost board. The second choice, a WS2812 on a small board, would need a new mount.
- Only 1 mm behind the charger module in the wagon; consider 2.5.
- Motor shaft is 2.5 round in the STEP file. Measure it and test print one wheel first.
