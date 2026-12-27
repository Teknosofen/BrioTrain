# BrioTrain design description

| | |
| --- | --- |
| Status | First draft, 2026-12-27 |
| Hardware | Concept, not built |
| Firmware | Builds, not yet run on hardware |

## 1. Purpose

BrioTrain is a battery-powered locomotive for BRIO-style wooden tracks, driven
from a web page on a phone. This document describes how it is designed and why.
For driving it, see the [user guide](user-guide.md).

### Main requirements

| No. | Requirement | Met by |
| --- | --- | --- |
| 1 | Fits wooden tracks and couples to existing wagons | Mechanics, not designed yet |
| 2 | Controlled over Wi-Fi without an app | Web page served by the train |
| 3 | Works without any other network | Own access point, no password |
| 4 | Can join a home network, set up from the phone | Wi-Fi setup on the web page |
| 5 | Reached by name | `http://briotrain.local` |
| 6 | Speed control in both directions, both axles driven | DRV8871 and two motors |
| 7 | Front light in any color | WS2812 RGB LED |
| 8 | Rechargeable over USB-C | Li-ion charger on the XIAO |
| 9 | Stops if the phone loses contact | 3 second timeout in the firmware |

## 2. Hardware overview

![Hardware block diagram](diagrams/hardware-overview.svg)

| Block | Role |
| --- | --- |
| XIAO ESP32-S3 | Runs the firmware and Wi-Fi, charges the cell, makes 3.3 V for itself |
| Li-ion cell | Single cell, 3.0-4.2 V, with built-in protection |
| Power switch | Disconnects the cell from everything |
| DC/DC boost | Raises the cell voltage to 9 V for the motor driver |
| DRV8871 | Drives both motors, connected in parallel, in either direction |
| Motors | One per axle; the firmware assumes 6 V types |
| WS2812 | Front RGB LED, one data wire |

Every cable and component value is in section 3. More background is in the
[electronics notes](../electronics/README.md).

### Design choices

**9 V boost.** The DRV8871 needs at least 6.5 V, which a single cell cannot give.
The firmware limits the PWM to 67 %, so 6 V motors get at most 6 V on average.

**One driver for both motors.** The axles run on the same track and must turn
together, so separate control would add parts without benefit.

**LED supplied from the cell.** The XIAO's 5V pin has no voltage on battery, and
9 V would destroy the LED. At cell voltage, the 3.3 V data signal also needs no
level shifter.

**Switch before everything.** The train draws nothing when off. The consequence is
that it must be switched on to charge.

**Alternative.** A DRV8833 with 3 V motors would remove the boost converter. See
[the comparison](../electronics/README.md#alternative-without-a-boost-converter).

## 3. Detailed hardware description

![Wiring diagram](diagrams/hardware-wiring.svg)

### Cable list

Colors are suggestions. The rule behind them: red is cell voltage, orange is 9 V
and black is ground, so that 9 V is never mistaken for cell voltage. Use flexible
stranded wire, preferably with silicone insulation.

| No. | From | To | Color | Size | Carries |
| --- | --- | --- | --- | --- | --- |
| W1 | Cell + | Switch S1, input | Red | 22 AWG | All battery current |
| W2 | Cell - | Common ground point | Black | 22 AWG | All battery current |
| W3 | Switch S1, output | Boost IN+ | Red | 22 AWG | Motor power |
| W4 | Switch S1, output | XIAO BAT+ | Red | 26 AWG | XIAO supply and charging |
| W5 | Switch S1, output | WS2812 VDD | Red | 26 AWG | LED supply |
| W6 | Common ground point | Boost IN- | Black | 22 AWG | Motor power return |
| W7 | Common ground point | XIAO BAT- | Black | 26 AWG | XIAO ground |
| W8 | Common ground point | WS2812 GND | Black | 26 AWG | LED ground |
| W9 | Boost OUT+ | DRV8871 VM | Orange | 24 AWG | 9 V |
| W10 | Boost OUT- | DRV8871 GND | Black | 24 AWG | 9 V return |
| W11 | XIAO D0 | DRV8871 IN1 | Yellow | 28 AWG | Motor signal |
| W12 | XIAO D1 | DRV8871 IN2 | Green | 28 AWG | Motor signal |
| W13 | XIAO D8 | WS2812 DIN, through R1 | Blue | 28 AWG | LED data |
| W14 | DRV8871 OUT1 | Motor 1 + | Brown | 24 AWG | Motor current |
| W15 | DRV8871 OUT2 | Motor 1 - | Violet | 24 AWG | Motor current |
| W16 | DRV8871 OUT1 | Motor 2 + | Brown | 24 AWG | Motor current |
| W17 | DRV8871 OUT2 | Motor 2 - | Violet | 24 AWG | Motor current |

22 AWG is about 0.33 mm², 24 AWG 0.2 mm², 26 AWG 0.13 mm² and 28 AWG 0.08 mm².

Two more connections have no number: the USB-C cable, and the antenna supplied
with the XIAO, which plugs into its antenna connector.

### Resistors

| Location | Needed? | Value and reason |
| --- | --- | --- |
| R1, in W13 close to the LED | Yes | 330 ohm, 1/8 W or more. Dampens reflections and protects the data input |
| W11 and W12, motor signals | No | The DRV8871 inputs accept 3.3 V directly, and have built-in 100 kilohm pulldowns that keep the motors off while the XIAO starts |
| WS2812 supply | No | The LED controls its own current |
| Motor cables | No | The DRV8871 limits the current; a resistor would only waste power |
| RILIM, on the DRV8871 module | Check | 62-68 kilohm gives a limit of about 1 A for both motors together. Replace the module's resistor if it is lower |

### Capacitors

| No. | Value | Location | Purpose |
| --- | --- | --- | --- |
| C1 | 470 uF, 6.3 V or higher | Boost IN+ to IN- | Supports the cell when the motors start |
| C2 | 47 uF, 16 V or higher | DRV8871 VM to GND | Supplies motor current peaks |
| C3 | 0.1 uF ceramic | DRV8871 VM to GND | Removes fast noise; skip if the module has one |
| C4 | 0.1 uF ceramic | WS2812 VDD to GND | Removes fast noise; skip if the LED board has one |
| C5, C6 | 0.1 uF ceramic | Across each motor's terminals | Reduces radio noise from the brushes |

C1 and C2 are polarized: the side marked minus goes to ground.

### Terminals to get right

- **XIAO battery pads** are on the underside. BAT- is the pad nearest the USB port.
  Reversed polarity can destroy the board.
- **WS2812** has a data input (DIN) and output (DOUT). Use DIN. Pin order differs
  between versions, so check the data sheet.
- **Boost converter:** never connect its output to the XIAO or the LED.
- **Motors:** if one turns the wrong way, swap its two wires. If both do, set
  `MOTOR_REVERSED` in `config.h` instead.

### Assembly order

1. Check the DRV8871 module's RILIM resistor.
2. Feed the boost converter alone from the cell or a lab supply, set its output to
   9.0 V, and disconnect it.
3. Program the XIAO over USB before anything else is connected to it.
4. Solder all cables with the cell disconnected and S1 off.
5. Measure for short circuits from cell voltage to ground and from 9 V to ground.
6. Connect the cell last, W2 before W1, and insulate every joint.
7. Switch on with the wheels off the ground and test at low speed.

With USB connected and S1 off, the XIAO still runs, and its charger output can
put voltage on the boost converter and the LED. Unplug USB as well before working
on the wiring, and do not drive while charging.

## 4. Software overview

![Software overview](diagrams/software-overview.svg)

The firmware uses the Arduino framework and is built with PlatformIO. Two tasks
share the work:

- The **web server task** receives requests, checks them and stores what is wanted.
- The **`loop()` task** carries it out, about 200 times a second.

This keeps slow web traffic from disturbing the motor. Values shared between the
tasks are atomic variables; network names and passwords are protected by a mutex.

The web page asks for the status once a second, which also shows changes made from
another phone. The requests are listed in the
[software notes](../software/README.md#api).

### Motor control

1. A new speed, -100 to 100 %, is stored as the target.
2. The actual speed moves towards it by at most 100 % per second. **STOP** skips
   this ramp.
3. The speed is mapped to a duty cycle between 20 %, where the motors are expected
   to start turning, and the 67 % voltage limit.
4. One DRV8871 input is held high to select the direction, and the other gets a
   20 kHz PWM signal that alternates between driving and braking.

At standstill both inputs are low and the driver sleeps.

### Safety stop

The phone that is driving marks its status requests. If neither such a request nor
a drive command arrives for 3 seconds, the train stops. Other phones that only have
the page open do not keep it running.

### Home network connection

The access point is always on. The home network link has four states:

| State | Meaning | Leaves the state when |
| --- | --- | --- |
| `NotConfigured` | No network saved | The user saves one |
| `Connecting` | Trying to join | Joined, or 15 seconds have passed |
| `Connected` | Joined | The link is lost |
| `Failed` | Could not join, or link lost | 60 seconds have passed and nobody uses the access point |

Saving or forgetting a network works in every state. Retries wait for the access
point to be free because connecting can move the radio to another channel, which
would interrupt whoever is driving.

### Security

The access point is open and the web page uses unencrypted HTTP, so anyone in range
can drive the train and could read the home Wi-Fi password while it is being
entered. The password is also stored unencrypted in the ESP32's flash. An
access point password can be set in `config.h`.

### Class diagram

![Class diagram](diagrams/class-diagram.svg)

`main.cpp` and `WebUi` are not classes but source files with functions. They are
shown as modules because they tie the classes together.

| Part | Responsibility |
| --- | --- |
| `main.cpp` | Creates the objects, starts them and calls their `update()` |
| `Motor` | Speed ramp, voltage limit, safety stop, DRV8871 signals |
| `Headlight` | Color and on/off of the front LED |
| `TrainWifi` | Access point, home network, saved credentials |
| `WebUi` | Control page, HTTP API, search for networks |
| `config.h` | All pins and settings |

## 5. Open points

| No. | Question | Affects |
| --- | --- | --- |
| 1 | Motor type and voltage | Boost or DRV8833, PWM limit, gearing |
| 2 | Cell size | Running time, charging time, body size |
| 3 | Actual current when starting and stalling | Current limit, boost rating |
| 4 | Lowest duty cycle that moves the train | `MOTOR_MIN_DUTY` |
| 5 | WS2812 behavior when the cell is nearly empty | LED version |
| 6 | Whether to measure the cell voltage | Low-battery warning, one more pin |
| 7 | Track and wagon dimensions | All mechanics |

## 6. Diagrams

Each diagram in [diagrams/](diagrams/) exists as `.drawio`, for editing, and
`.svg`, which this document shows. After editing a `.drawio` file in
[draw.io](https://app.diagrams.net), export it as SVG over the old file.

The Word version of this document is generated from the Markdown files by
`docs/tools/build_docx.py`. Edit the Markdown and run the script again; changes made
in Word are overwritten.
