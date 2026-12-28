# Electronics

![Hardware block diagram](../docs/diagrams/hardware-overview.svg)

The reasons behind the design are in the
[design description](../docs/design-description.md).

## Connections

| XIAO pin | GPIO | Goes to |
| --- | --- | --- |
| D1 | 3 | DRV8871 IN1 |
| D2 | 4 | DRV8871 IN2 |
| D10 | 10 | WS2812 data in (DIN), through about 330 ohm |
| GND | | Common ground for everything |
| BAT+ / BAT- | | Cell, through connector J1 and the switch. Check the + and - markings |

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

The chosen LED is the round 5 mm [Adafruit 1938](https://www.adafruit.com/product/1938).
Its legs are, in order: data in, +5V, ground (the longest leg), data out. Leave data
out unconnected. It wants red before green, unlike most WS2812 LEDs. If you use a
WS2812 on a small circuit board instead, set `LED_ORDER_RGB` to `false` in `config.h`.

The LED may contain a WS2812B or SK6812 chip. The WS2812B is specified for 3.5-5.3 V,
so 5.3 V is the limit to respect. A WS2812 on a circuit board has the same limits and
works no better from the cell.

If the colors fade too much when the cell is low, feed the LED from the 9 V boost
through a 5 V regulator (78L05, with its capacitors) followed by a 1N4148 diode. This
gives about 4.3 V. The diode is needed because the data input wants 70 % of the supply
voltage: 3.5 V at 5 V, which is more than the XIAO's 3.3 V. Never connect 9 V directly.

**Decoupling.** Fit at least 47 uF and 0.1 uF at the DRV8871 supply, a large
capacitor at the boost input, and 0.1 uF across each motor.

**Cell protection.** Use a cell with a built-in protection circuit. The XIAO
ESP32-C3 cannot measure the cell voltage by itself, so the firmware cannot
prevent over-discharge.

**Charging.** The switch must be on to charge, because the charger is on the XIAO.
Seeed lists the charge current as 380 mA. A 2500 mAh cell (18650 size) takes
roughly 8 hours. Use a cell that is rated for at least 380 mA charging.

**Pins to avoid.** Leave D0, D8 and D9 (GPIO2, 8 and 9) unconnected. The ESP32-C3
reads them at start-up to choose its boot mode. The DRV8871 pulls its inputs low,
which could keep the board from starting if IN1 or IN2 were on one of them.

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
table as the DRV8871. Join AIN1 with BIN1 to D1, and AIN2 with BIN2 to D2, and
tie nSLEEP to 3V3 unless the module already does. In `config.h` set
`MOTOR_SUPPLY_VOLTAGE = 4.2`, `DRIVER_MIN_VOLTAGE = 2.7` and
`MOTOR_MAX_VOLTAGE = 3.0`. Top speed will fall somewhat as the cell empties.

Why not the ICL7667: it is a gate driver, made for short pulses into MOSFET gates.
A motor needs two outputs, so about 15 ohm is in series with it. At 0.3 A that
loses about 4.5 V, more than the cell provides, and dissipates about 1.3 W in a
package rated for 0.5 W.
