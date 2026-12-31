# Toy train for Brio-type track

CadQuery source for a two-colour, WiFi-controlled loco with two dual-shaft gear motors (4WD) and an
18650 battery wagon. All dimensions in mm. This is the current
version, for the XIAO ESP32-C3. The first version (ESP32-S3) is kept in `../../toytrain-overlamning/`; do not
mix printed parts from the two.

## Setup
    python -m venv .venv && . .venv/bin/activate
    pip install -r requirements.txt

Two component models are read from the folder above: `MotorBody.step` and
`Seeed Studio XIAO ESP32C3.step`. The driver, switch and capacitor are drawn in `lok.py`. Results are written to `../step`, `../stl` and
`../bilder`, and replace the files there.

## Scripts
| File | Does |
|---|---|
| `lok.py` | Builds loco, prints collisions (`KROCK`) and clearances (`spel`), exports STL/STEP |
| `vagn.py` | Same for the wagon and drawbar, plus the complete train `tag_komplett.step` |
| `kontroll.py` | Slides the boards in, lowers the body on, puts the motors in, checks chamfers and solder space (`FRITT` = free) |
| `kurva.py` | Wheel/groove margin on curves. Edit the numbers here too if they change in `lok.py` |
| `dragstang.py` | Loco/wagon gap on curves versus drawbar length |
| `hjulprov.py` | Fit gauge `hjulprov.stl`: six shaft holes, to find the right `HC` for your printer |
| `insatsprov.py` | Fit gauge `insatsprov.stl`: five insert holes, 3.5 to 3.9, to find the right `IR` for your inserts and filament |
| `render.py` | PNG previews |

After any change run `lok.py`, `vagn.py` and `kontroll.py`. There must be no `KROCK` line.
In `kontroll.py` two lines report an overlap on purpose: `antennkontakt med kabel` contains the connector itself,
and `antennkabel under taket` contains the antenna's solder joint.

## Coordinates
Origin on the rear axle centreline. X forward, Y left, Z up. The groove bottom is at z=`GB`=-0.57, because the tyres are
larger than the ones the loco was first drawn for. Groove depth 3, so rail top is z=2.43.
- Loco: deck top z=27 (body sits here). Rear axle x=0, front axle x=L. Axle height `ZA`.
- XIAO on +Y, component side towards the motor, USB to the rear, buttons and antenna connector to the front. 
- DRV8833 on -Y, component side towards the motor, inputs up, VM at the lower front corner. S1 in the rear wall,
  C1 across the deck in the front pocket.
- Wagon: modelled around its own centre with the groove bottom at 0, moved by `XV` and `GB`. Deck top `D`=19.

## Main parameters
`L` wheelbase, `ZA` axle height, `WW` wheel width, `RS`, `TW` and `RR` tyre seat, tyre thickness and rim, `SH` motor shaft diameter, `SF` shaft across the flat, `HC` extra size of the wheel holes, `HM` chamfer at their mouth, `HI` and `HR` length and radius of the inner wheel hub (`lok.py`); `AX`, `ZW`, `D`, `XV` (`vagn.py`).
`P`/`PV` are printed parts, `C`/`CV` bought components. Many positions are still literal numbers.

Names: chassi=chassis, kaross=body, tak=roof, hjul=wheel, vagn=wagon, dragstang=drawbar,
xiao_stod=lower XIAO support, antenn=antenna, hallare=cell holder, laddmodul=charger.

## Constraints to keep
- Chassis prints upside down, deck on the bed: nothing may rise above the deck. That is why `xiao_stod` is separate.
- The XIAO buttons reach 0.2 from the front edge of the board. The body can only have a lip above the upper button,
  because the board is pushed up from below. `xiao_stod` holds the lower corner.
- Openings on the print bed have chamfers against elephant foot: 0.8 at motors and axles (`CF`), 0.4-0.5 elsewhere.
- Keep about 2.5 behind XIAO and DRV8833 for solder joints.
- The DRV8833 is held only by its short edges, because the solder holes sit right at the long ones. The front lip at the
  VM end starts above the yellow capacitor, and the posts are open around the two lowest corner holes. The two upper
  corner holes (NC and GND) slide through the grooves and must not be soldered.
- The inner wheel hub (`HR` 6) turns 3.7 above the wood between the grooves. A radius over 9.7 would touch it.
- The loco wheel is printed with the inner hub on the bed, so the rim starts 2 mm up and needs support from the bed.
- Motor screws: M2 x 16 cut to 15 (`ML`), with a pan head and a nut at most 1.6 high. The end is then 0.6 from the wheel
  hub. An uncut M2 x 16 reaches the hub, and an M2 x 14 only gets half way through the nut.
- Both bodies are held by M3 x 8 socket head screws in heat-set inserts, 4 in outer diameter and 6 long (`IL`, `BL`).
  The insert hole is 3.9 (`IR`), the only one of 3.5 to 3.9 that worked well in a printed `insatsprov.stl`. In the
  wagon the plastic towards the cell holder is only 0.75 thick.
- The decks take their outline from the body (`deck()`), so change the body and the chassis follows.
- Tyres: O-rings 19 x 3 (25 outside). They are stretched 2 % on the seat, which makes the wheel 25.3 in diameter.
  The deck has hollows above them (`TF`); without those only 0.34 would be free. At the rear left wheel the hollow
  leaves about 0.5 of deck under the bar of `xiao_stod`, so do not make it deeper.
- Smallest curve (90 inner radius): calculated wheel margin is only 0.11, so L and WW cannot grow.

## Antenna
The antenna supplied with the C3 (40 x 20 mm, 80 mm cable) lies flat in the roof. Turn the end nearest the solder joint
to the rear, push the other end into the slot and stick it to the ceiling with its own tape. The cable runs forward from
the joint and must bend down before the slot (x = `AM`), which is only 1.2 high. Connect it before gluing the roof.

## Assembly order that matters
Motors first, then `xiao_stod`: its bar crosses the axle slot of the rear motor. Fix it with a drop of hot glue or
leave it loose (the body holds it down), so that the motor can still be taken out.

## Wiring
See `electronics/README.md` and `docs/` in this repository. The wagon keeps its place for a TP4056 charger.
Never charge through the TP4056 and the XIAO at the same time.

## Open points
- DRV8833 module: 20.5 x 17.7 was measured in a photo and 1.6 thickness is assumed. The holder accepts about 0.5 more
  or less in length and height, and a thickness up to 1.8. Measure the module before printing `kaross`.
- S1 is an SMTS-102: 8 x 5 x 7 body from the shop, lugs and lever estimated. Bend the lugs if they touch the motor.
- C1 is drawn as 8 x 11.5. Fix it in the pocket with a drop of hot glue.
- Reserve: an MT3608 board, 37.5 x 17 according to the shop, fits behind C1 with 1 of tape under it and 10 above
  the board's underside for its parts. It has no holder.
- The front LED is a round 5 mm Adafruit 1938, which suits the 5.3 hole. Its legs must be bent within 3 mm of the
  base to clear C1. The second choice, a WS2812 on a small board, would need a new mount.
- Only 1 mm behind the charger module in the wagon; consider 2.5.
- The motor shaft is D-shaped, 3.0 in diameter and 2.5 across the flat, measured. `MotorBody.step` has a round 2.5
  shaft, so `lok.py` replaces it. A wheel hole of exactly the shaft size was too tight when printed. `HC` = 0.10
  suited the shaft in a printed `hjulprov.stl`; print it again for another printer or filament. The wagon wheels use
  `HC` too, but are not tried on their axles yet.
