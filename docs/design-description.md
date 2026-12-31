# BrioTrain design description

| | |
| --- | --- |
| Status | Second draft, 2026-12-28 |
| Electronics | Designed, not built |
| Mechanics | Drawn and collision-checked, but with the earlier motor driver and boost converter |
| Firmware | Runs on the XIAO, web page works; motors and LED not tested |

## 1. Purpose

BrioTrain is a battery-powered locomotive for BRIO-style wooden tracks, driven
from a web page on a phone. This document describes how it is designed and why.
For driving it, see the [user guide](user-guide.md).

### Main requirements

| No. | Requirement | Met by |
| --- | --- | --- |
| 1 | Fits wooden tracks and couples to existing wagons | Dimensions in section 4; no coupler for other wagons yet |
| 2 | Controlled over Wi-Fi without an app | Web page served by the train |
| 3 | Works without any other network | Own access point, no password |
| 4 | Can join a home network, set up from the phone | Wi-Fi setup on the web page |
| 5 | Reached by name, also with several trains | Own name for each train, such as `http://emma.local` |
| 6 | Speed control in both directions, both axles driven | DRV8833 and two motors |
| 7 | Front light in any color | Adafruit 1938 RGB LED |
| 8 | Rechargeable over USB-C | Li-ion charger on the XIAO |
| 9 | Stops if the phone loses contact | 3 second timeout in the firmware |

## 2. Hardware overview

![Hardware block diagram](diagrams/hardware-overview.svg)

| Block | Role |
| --- | --- |
| XIAO ESP32-C3 | Runs the firmware and Wi-Fi, charges the cell, makes 3.3 V for itself |
| Li-ion cell | Single 18650 cell, 3.0-4.2 V, with built-in protection, in the battery wagon |
| Power switch | Disconnects the cell from everything |
| DRV8833 | Drives the motors in either direction, one bridge for each |
| Motors | One per axle; N20 worm gear type, 3 V, 42:1, 95 rpm |
| WS2812 (Adafruit 1938) | Front RGB LED, 5 mm round, one data wire |

Every cable and component value is in section 3. More background is in the
[electronics notes](../electronics/README.md).

### Design choices

**Motors straight from the cell.** The motors are rated for 3 V and tolerate the cell's
3.0-4.2 V. The DRV8833 works from 2.7 V, so no boost converter is needed. An earlier
design with a DRV8871 needed 9 V from an XL6009 converter, which turned out to require
at least 5 V in. If the train is too weak, an MT3608 converter can be added; see the
[electronics notes](../electronics/README.md#reserve-more-motor-voltage).

**Same signals to both motors.** The axles run on the same track and must turn
together, so separate control would add wires without benefit.

**LED supplied from the cell.** The XIAO's 5V pin has no voltage on battery. At
cell voltage, the 3.3 V data signal also needs no level shifter.

**Cell in a wagon.** An 18650 cell does not fit in the locomotive with the motors and
boards. A two-pole connector, J1, joins the two vehicles.

**Switch before everything.** The train draws nothing when off. The consequence is
that it must be switched on to charge.

## 3. Detailed hardware description

![Wiring diagram](diagrams/hardware-wiring.svg)

### Cable list

Colors are suggestions. The rule behind them: red is cell voltage, orange is 3.3 V
and black is ground. Use flexible
stranded wire, preferably with silicone insulation.

| No. | From | To | Color | Size | Carries |
| --- | --- | --- | --- | --- | --- |
| W1 | Cell + | Switch S1, input, through J1 | Red | 22 AWG | All battery current |
| W2 | Cell - | Common ground point, through J1 | Black | 22 AWG | All battery current |
| W3 | Switch S1, output | DRV8833 VM | Red | 22 AWG | Motor power |
| W4 | Switch S1, output | XIAO BAT+ | Red | 26 AWG | XIAO supply and charging |
| W5 | Switch S1, output | LED, +5V leg | Red | 26 AWG | LED supply |
| W6 | Common ground point | DRV8833 GND | Black | 22 AWG | Motor power return |
| W7 | Common ground point | XIAO BAT- | Black | 26 AWG | XIAO ground |
| W8 | Common ground point | LED, ground leg | Black | 26 AWG | LED ground |
| W9 | XIAO 3V3 | DRV8833 STBY | Orange | 28 AWG | Wakes the driver |
| W10 | XIAO D1 | DRV8833 AIN1 and BIN1 | Yellow | 28 AWG | Motor signal |
| W11 | XIAO D2 | DRV8833 AIN2 and BIN2 | Green | 28 AWG | Motor signal |
| W12 | XIAO D10 | LED, data in leg, through R1 | Blue | 28 AWG | LED data |
| W13 | DRV8833 AO1 | Motor 1 + | Brown | 24 AWG | Motor current |
| W14 | DRV8833 AO2 | Motor 1 - | Violet | 24 AWG | Motor current |
| W15 | DRV8833 BO1 | Motor 2 + | Brown | 24 AWG | Motor current |
| W16 | DRV8833 BO2 | Motor 2 - | Violet | 24 AWG | Motor current |

22 AWG is about 0.33 mm², 24 AWG 0.2 mm², 26 AWG 0.13 mm² and 28 AWG 0.08 mm².

Two more connections have no number: the USB-C cable, and the antenna supplied
with the XIAO, which plugs into its antenna connector.

J1 is one two-pole connector for W1 and W2, between the wagon and the locomotive. It
must be polarized, so that it cannot be connected backwards, and rated for at least
3 A. Use the half with covered contacts on the wagon, because that side is always live.

### Resistors

| Location | Needed? | Value and reason |
| --- | --- | --- |
| R1, in W12 close to the LED | Yes | 330 ohm, 1/8 W or more. Dampens reflections and protects the data input |
| W10 and W11, motor signals | No | The DRV8833 inputs accept 3.3 V directly, and have built-in pulldowns that keep the motors off while the XIAO starts |
| LED supply | No | The LED controls its own current |
| Motor cables | No | A resistor would only waste power |

### Capacitors

| No. | Value | Location | Purpose |
| --- | --- | --- | --- |
| C1 | 470 uF, 6.3 V or higher | DRV8833 VM to GND | Supports the cell when the motors start |
| C2 | 0.1 uF ceramic | DRV8833 VM to GND | Removes fast noise |
| C3 | 0.1 uF ceramic | LED, +5V leg to ground leg | Removes fast noise |
| C4, C5 | 0.1 uF ceramic | Across each motor's terminals | Reduces radio noise from the brushes |

C1 is polarized: the longer leg goes to VM, and the side marked minus goes to ground.
Solder C2 directly on the module. C1 can sit up to about 6 cm away, on short twisted wires.

### Terminals to get right

- **XIAO battery pads** are on the underside. Find the + and - markings and check
  them against the Seeed wiki before soldering.
  Reversed polarity can destroy the board.
- **LED, Adafruit 1938:** the legs are, in order, data in, +5V, ground (the longest)
  and data out. Leave data out unconnected.
- **DRV8833:** the names are printed on the underside. The outputs are in the order AO1,
  AO2, BO2, BO1, so the last two are easily swapped. STBY must have 3.3 V or the motors
  will not run. Leave the NC pins unconnected.
- **Motors:** if one turns the wrong way, swap its two wires. If both do, set
  `MOTOR_REVERSED` in `config.h` instead.

### Assembly order

1. Program the XIAO over USB before anything else is connected to it.
2. Solder all cables with the cell out of its holder, USB unplugged and S1 off.
3. Measure for short circuits from cell voltage to ground.
4. Insulate every joint. Insert the cell and measure the polarity at J1, then connect it.
5. Switch on with the wheels off the ground and test at low speed.

With USB connected, parts of the circuit are live even with S1 off. Do not drive while
charging.

## 4. Mechanics

![The locomotive and battery wagon](../mechanics/cad/bilder/tag_utsida.png)

The train consists of a locomotive and a battery wagon, joined by a drawbar and the
cable with J1. All parts are 3D printed except wheel axles, tyres and screws. The model
is written as Python scripts; see the [model notes](../mechanics/cad/kallkod/README.md).

| Dimension | Locomotive | Battery wagon |
| --- | --- | --- |
| Length | 95 mm | 106.5 mm |
| Width | 36 mm (roof) | 34 mm |
| Height above the rail | 49.5 mm | 45 mm |
| Distance between axles | 38 mm | 38 mm |

The track is assumed to have 6 mm wide and 3 mm deep grooves with 26 mm between their
centers. In the tightest curve, 90 mm inner radius, the calculated margin for the
locomotive's wheels is only 0.11 mm.

The locomotive's tyres are O-rings, 19 mm inside and 3 mm thick. They sit slightly stretched
in a groove in the wheel, which is then 25.3 mm in diameter. The rim is 4 mm wide.

![Placement of the parts in the locomotive](../mechanics/cad/bilder/lok_genomskarning.png)

| Part | Placement |
| --- | --- |
| Motors | In the chassis, one lying at the front axle and one standing at the rear axle |
| XIAO | Upright along the left cab wall, USB port to the rear, buttons and antenna connector to the front |
| DRV8833 | Upright along the right cab wall, component side inwards, inputs up |
| S1 | In the rear cab wall, under the roof |
| C1 | Across the boiler floor, in a pocket behind the LED |
| Antenna | Flat in a pocket in the roof, above the motors and boards |
| LED | In a 5.3 mm hole at the front; bend the legs close to its base |
| Cell | In a holder in the wagon |
| TP4056 charger | Not used, but the wagon has space and a USB opening for one |

The XIAO is held at its corners by the body and by a separate part, `xiao_stod`.
There is about 2.5 mm behind it for solder joints.

The DRV8833 slides into two grooves from below. Its two upper corner holes, NC and GND,
must be left without solder to fit the grooves; use another GND hole. Solder the cables
directly to the board, without pin headers, and cut the ends to at most 2 mm.

If a TP4056 is fitted later, never charge through it and the XIAO at the same time.

### Printing and assembly

The files are in `mechanics/cad/stl`, already turned for printing. The chassis is
printed upside down. Openings that face the print bed have chamfers, 0.8 mm at the
motors and axles, so that a widened first layer does not block the parts.

1. Melt the M3 inserts into the posts under both bodies with a soldering iron, before any
   electronics are fitted: 3 in the locomotive and 4 in the wagon. They are 6 mm long and
   must end flush with the underside or just inside it. Let them cool before use.
2. Fit the motors in the chassis with two M2 screws each: M2 x 16 with a pan head, cut to
   15 mm. The heads go on the left side and the nuts in the hexagonal pockets on the right.
   Uncut screws touch the wheels. Put the O-rings on the wheels, then press the wheels on with the flat side of the hole
   against the flat side of the shaft.
3. Fit `xiao_stod`, with at most a drop of hot glue. It covers the rear axle slot,
   so the rear motor cannot be removed with it in place.
4. Fit S1 in the rear cab wall.
5. Push the XIAO and the DRV8833, with cables soldered, into the body from below.
6. Glue C1 in its pocket.
7. Lower the body onto the chassis and fasten it from below with three M3 x 8 screws.
   The wagon's body is held by four of the same kind. Tighten gently.
8. Fit the antenna in the roof as described below, connect its cable and test the train.
   Glue the roof last.

The antenna has its own adhesive tape. Fit it like this:

1. Turn the short end nearest the solder joint to the rear, with the text and cable down.
2. Peel off the backing paper and slide the front end into the closed slot in the roof.
   Only the antenna goes in there; the slot is too low for the cable as well.
3. Press the whole antenna flat against the roof, but not on the solder joint.
4. Bend the cable gently down just behind the slot, towards the connector on the XIAO.
   Do not pull on the solder joint.

The wheels, tyres and LED are small enough to swallow, so they must sit firmly. The
cell must be behind a screwed cover.

## 5. Software overview

![Software overview](diagrams/software-overview.svg)

The firmware uses the Arduino framework and is built with PlatformIO. Two tasks
share the work:

- The **web server task** receives requests, checks them and stores what is wanted.
- The **`loop()` task** carries it out. It runs without pauses and calls each
  `update()` on its own timer: motor every 5 ms, Wi-Fi every 10 ms, headlight every
  20 ms.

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
   to start turning, and the limit set by `MOTOR_MAX_VOLTAGE`.
4. One input of each DRV8833 bridge is held high to select the direction, and the other gets a
   20 kHz PWM signal that alternates between driving and braking.

At standstill both inputs are low and the motors are off.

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

### Picture

The page shows one picture of 240 x 240 pixels. The original is built into the firmware. The
user's own is a file in the flash and replaces it. The browser converts photos, so the
train only stores and sends 115,200 bytes. The
[software notes](../software/README.md#the-raw-format) describe the format.

A new picture is first saved beside the old one and takes its place only when it is
complete, so an interrupted transfer does no harm. The train stops before saving, because
writing to flash pauses the program for short moments.

### Several trains

Every train needs its own name. Until the user chooses one, it is `BrioTrain-` and the
last four characters of the chip's serial number, so all trains can have the same
firmware. The name is used for the access point, the web page and, in a simplified
form, the address on the home network. A change is saved in flash and takes effect
through a restart, which also stops the motors.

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
| `Motor` | Speed ramp, voltage limit, safety stop, DRV8833 signals |
| `Headlight` | Color and on/off of the front LED, saved color |
| `Picture` | Original picture and the user's own, receiving a new one |
| `TrainWifi` | Train name, access point, home network, saved credentials |
| `WebUi` | Control page, HTTP API, search for networks |
| `config.h` | All pins and settings |

## 6. Open points

| No. | Question | Affects |
| --- | --- | --- |
| 1 | Whether the motors are strong enough on cell voltage | Adding an MT3608 converter |
| 2 | Cell capacity | Running time, charging time |
| 3 | Actual current when starting and stalling | Switch and connector rating |
| 4 | Lowest duty cycle that moves the train | `MOTOR_MIN_DUTY` |
| 5 | LED behavior when the cell is nearly empty | Blue may fade; second choice is a WS2812 on a small PCB |
| 6 | Whether to measure the cell voltage | Low-battery warning, one more pin |
| 7 | DRV8833 module size, only measured in a photo | The holder; measure before printing `kaross` |
| 8 | Whether the worm gears lock when the motors are off | Whether a child can push the train |
| 9 | How tightly the wheels fit the D-shaped motor shaft, 3 mm and 2.5 mm across the flat | Wheels; print one and try it first |
| 10 | Coupler for ordinary wagons | Wagon rear, other wagons |

## 7. Diagrams

The pictures of the train are made by `render.py` in `mechanics/cad/kallkod`.

Each diagram in [diagrams/](diagrams/) exists as `.drawio`, for editing, and
`.svg`, which this document shows. After editing a `.drawio` file in
[draw.io](https://app.diagrams.net), export it as SVG over the old file.

The Word version of this document is generated from the Markdown files by
`docs/tools/build_docx.py`. Edit the Markdown and run the script again; changes made
in Word are overwritten.
