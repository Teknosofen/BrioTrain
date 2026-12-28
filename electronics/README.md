# Electronics

![Hardware block diagram](../docs/diagrams/hardware-overview.svg)

The reasons behind the design are in the
[design description](../docs/design-description.md).

## Connections

| XIAO pin | GPIO | Goes to |
| --- | --- | --- |
| D1 | 3 | DRV8833 AIN1 and BIN1 |
| D2 | 4 | DRV8833 AIN2 and BIN2 |
| D10 | 10 | WS2812 data in (DIN), through about 330 ohm |
| 3V3 | | DRV8833 STBY, always connected; see below |
| GND | | Common ground for everything |
| BAT+ / BAT- | | Cell, through connector J1 and the switch. Check the + and - markings |

Every cable, with color and size, is in the
[detailed hardware description](../docs/design-description.md#3-detailed-hardware-description).

Each motor has its own output pair on the DRV8833. If one runs the wrong way, swap
its two wires.

## Design notes

**Motor control.** The DRV8833 has no PWM and direction pins. Each bridge has two inputs:

| AIN1, BIN1 | AIN2, BIN2 | Motor |
| --- | --- | --- |
| 0 | 0 | Coast |
| 1 | 0 | Forward |
| 0 | 1 | Reverse |
| 1 | 1 | Brake |

Both bridges share the same two XIAO pins. The firmware holds one input high for direction and
pulses the other for speed.

**Supply.** The motors are rated for 3 V but tolerate more, and run straight from the
cell. The DRV8833 works from 2.7 V. The top speed falls somewhat as the cell empties.
To limit the motor voltage, lower `MOTOR_MAX_VOLTAGE` in `config.h`.

**Driver module.** The red 16-pin DRV8833 board has the same layout as a TB6612FNG
board. The names are printed on the underside. The pins in each row, starting at the VM end:

| Row | Pins |
| --- | --- |
| Outputs | VM, NC, GND, AO1, AO2, BO2, BO1, GND |
| Inputs | NC, AIN2, AIN1, STBY, BIN1, BIN2, NC, GND |

NC pins are not connected. Smaller DRV8833 boards call the same signals IN1-IN4,
OUT1-OUT4, EEP (STBY) and VCC (VM).

**Waking the driver.** STBY is the chip's nSLEEP pin. The chip pulls it low by itself,
which turns the motors off, and no pull-up resistor is visible on the board. It is therefore always connected
to 3V3 (cable W9). It needs at least 2.5 V.

**Current.** A seller of motors with the same ratings lists 0.15 A each when stalled,
and similar types up to 0.75 A. Both are within the 1.5 A per bridge of the DRV8833.
Measure on the real motors.

**Speed and pull.** With 24 mm wheels, 95 rpm gives about 12 cm/s at 3 V and 15 cm/s at
3.7 V, unloaded. The same seller lists 9 gf cm rated and 31.5 gf cm stall torque, which
gives both motors together a pull of only about 15 g, and 50 g just before stalling.
Slopes and extra wagons may be too much.

**Worm gears** often lock when the motor is off, so the train may not roll when pushed.
Forcing it can damage the gears.

**Front LED.** Power the WS2812 from the cell, after the switch, with 0.1 uF
close to it. Do not use the XIAO's 5V pin, which is dead on battery. At cell voltage the XIAO's 3.3 V data signal is
high enough without a level shifter. Many WS2812 versions are specified from about
3.5 V, so colors may shift, blue first, when the cell is nearly empty. Check the
data sheet of the exact version you buy.

The chosen LED is the round 5 mm [Adafruit 1938](https://www.adafruit.com/product/1938).
Its legs are, in order: data in, +5V, ground (the longest leg), data out. Leave data
out unconnected. It wants red before green, unlike most WS2812 LEDs. If you use a
WS2812 on a small circuit board instead, set `LED_ORDER_RGB` to `false` in `config.h`.

The LED may contain a WS2812B or SK6812 chip. The WS2812B is specified for 3.5-5.3 V,
so 5.3 V is the limit to respect. A WS2812 on a circuit board has the same limits and
works no better from the cell.

If the colors fade too much when the cell is low, use an MT3608 boost converter set to
5.0 V, followed by a 1N4148 diode. This gives about 4.3 V. The diode is needed because
the data input wants 70 % of the supply voltage: 3.5 V at 5 V, which is more than the
XIAO's 3.3 V.

**Decoupling.** Fit 470 uF and 0.1 uF at the DRV8833 supply, and 0.1 uF across
each motor. The large capacitor keeps the XIAO from resetting when the motors start.

**Cell protection.** Use a cell with a built-in protection circuit. The XIAO
ESP32-C3 cannot measure the cell voltage by itself, so the firmware cannot
prevent over-discharge.

**Charging.** The switch must be on to charge, because the charger is on the XIAO.
Seeed lists the charge current as 380 mA. A 2500 mAh cell (18650 size) takes
roughly 8 hours. Use a cell that is rated for at least 380 mA charging.

**Pins to avoid.** Leave D0, D8 and D9 (GPIO2, 8 and 9) unconnected. The ESP32-C3
reads them at start-up to choose its boot mode. The DRV8833 pulls its inputs low,
which could keep the board from starting if a motor signal were on one of them.

**Antenna.** Fit the supplied antenna and keep it away from the motors and cell.

## Reserve: more motor voltage

If the train is too weak, put an MT3608 boost module between the switch and the DRV8833
supply. It accepts a single cell, and there is room for it in the boiler, behind C1.

1. Set its output to 5.0 V with a multimeter before connecting the driver. The
   trimmer may need about ten turns counterclockwise before anything happens.
2. Set `MOTOR_SUPPLY_VOLTAGE` and `MOTOR_MAX_VOLTAGE` to 5.0 in `config.h`.

The motors get hotter and wear faster. Never exceed the DRV8833's 10.8 V. Avoid modules
with a USB socket: it is an input, and 5 V there could reach the cell.

## Parts that were rejected

Limits are from the data sheets, most of them in [datasheets/](datasheets/).

| Part | Supply | Why not |
| --- | --- | --- |
| XL6009E1 boost module | 5-32 V | A cell gives 3.0-4.2 V; users report lock-ups and far too high output |
| DRV8871 driver | 6.5-45 V | Needs a boost converter |
| DRV8837 driver | 0-11 V, plus 1.8-7 V logic | Works, but one bridge only, so two are needed |
| ICL7667 | 4.5-15 V | Gate driver with about 7 ohm per output, not made for motors |
