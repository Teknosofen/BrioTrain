# Electronics

![Hardware block diagram](../docs/diagrams/hardware-overview.svg)

The reasons behind the design are in the
[design description](../docs/design-description.md).

## Connections

| XIAO pin | GPIO | Goes to |
| --- | --- | --- |
| D0 | 1 | DRV8871 IN1 |
| D1 | 2 | DRV8871 IN2 |
| D8 | 7 | WS2812 data in (DIN), through about 330 ohm |
| GND | | Common ground for everything |
| BAT+ / BAT- | | Cell, through the switch. BAT- is the pad nearest the USB port |

Every cable, with color and size, is in the
[detailed hardware description](../docs/design-description.md#3-detailed-hardware-description).

Both motors connect in parallel to the DRV8871 output. If one runs the wrong
way, swap its two wires.

## Design notes

**Motor control.** The DRV8871 has no PWM and direction pins. Its inputs are:

| IN1 | IN2 | Motor |
| --- | --- | --- |
| 0 | 0 | Coast, driver sleeps after 1 ms |
| 1 | 0 | Forward |
| 0 | 1 | Reverse |
| 1 | 1 | Brake |

It still needs only two pins. The firmware holds one input high for direction and
pulses the other for speed.

**Supply.** The DRV8871 needs at least 6.5 V, so a 5 V boost will not work. The
boost is set to 9 V. Set the output **before** connecting the driver. The firmware
limits the PWM to 67 %, which averages 6 V at the motors; change
`MOTOR_MAX_VOLTAGE` in `config.h` for other motors.

**Boost input.** Take it from the cell, not from the XIAO's 5V pin, which has no
voltage when running on battery.

**Current.** The cell supplies far more current than the motors draw at 9 V. A 3 W
motor load is about 1 A from a 3.5 V cell at 85 % efficiency. The driver's
current limit is `64 / RILIM` (A, with RILIM in kilohm). Around 1 A (62-68 kilohm)
is a sensible start; many modules come with 30 kilohm, which is about 2.1 A and may
pull the cell low enough to reset the XIAO when the train stalls.

**Front LED.** Power the WS2812 from the cell, after the switch, with 0.1 uF
close to it. Do not use the 9 V boost, which would destroy it, or the XIAO's 5V
pin, which is dead on battery. At cell voltage the XIAO's 3.3 V data signal is
high enough without a level shifter. Many WS2812 versions are specified from about
3.5 V, so colors may shift, blue first, when the cell is nearly empty. Check the
data sheet of the exact version you buy.

**Decoupling.** Fit at least 47 uF and 0.1 uF at the DRV8871 supply, a large
capacitor at the boost input, and 0.1 uF across each motor.

**Cell protection.** Use a cell with a built-in protection circuit. The XIAO
ESP32-S3 cannot measure the cell voltage by itself, so the firmware cannot
prevent over-discharge.

**Charging.** The switch must be on to charge, because the charger is on the XIAO.
Seeed lists the charge current as 50 or 100 mA depending on the board; check
yours. At 100 mA, a 500 mAh cell takes more than 5 hours.

**Antenna.** Fit the supplied antenna and keep it away from the motors and cell.

## Alternative without a boost converter

The motors can run directly from the cell (3.0-4.2 V) if they are rated for about
3 V and the driver works at low voltage. All limits below are from the data
sheets in [datasheets/](datasheets/).

| Driver | Motor supply | Suitable without boost? |
| --- | --- | --- |
| DRV8871 | 6.5-45 V | No, supply too low |
| ICL7667 | 4.5-15 V | No, supply too low, and about 7 ohm per output |
| DRV8833 | 2.7-10.8 V | **Yes.** Two bridges, 1.5 A RMS each (PWP package) |
| DRV8837 | 0-11 V, plus 1.8-7 V logic | Yes. One bridge, 1.8 A |

**Recommended: a DRV8833 module**, one bridge per motor. It uses the same input
table as the DRV8871. Join AIN1 with BIN1 to D0, and AIN2 with BIN2 to D1, and
tie nSLEEP to 3V3 unless the module already does. In `config.h` set
`MOTOR_SUPPLY_VOLTAGE = 4.2`, `DRIVER_MIN_VOLTAGE = 2.7` and
`MOTOR_MAX_VOLTAGE = 3.0`. Top speed will fall somewhat as the cell empties.

Why not the ICL7667: it is a gate driver, made for short pulses into MOSFET gates.
A motor needs two outputs, so about 15 ohm is in series with it. At 0.3 A that
loses about 4.5 V, more than the cell provides, and dissipates about 1.3 W in a
package rated for 0.5 W.
