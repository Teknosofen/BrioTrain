# Software

PlatformIO project, Arduino framework, for the Seeed Studio XIAO ESP32-C3.

## Build and upload

Open this `software` folder, or `BrioTrain.code-workspace`, in VS Code with the PlatformIO extension and use
**Build** and **Upload**, or run:

```
pio run -t upload
pio device monitor
```

If the board is not found, hold **BOOT** while plugging in USB, then upload again.

## Files

| File | Purpose |
| --- | --- |
| `include/config.h` | Pins, voltages, network names and tuning |
| `src/Motor` | Speed ramp, voltage limit, timeout stop, DRV8833 control |
| `src/Headlight` | Front WS2812 RGB LED |
| `src/TrainWifi` | Train name, access point, home network, saved credentials |
| `src/Picture` | Picture at the top of the page: the original and the user's own |
| `src/WebUi` | Web server and API |
| `web/index.html` | Control page, built into the firmware |
| `web/picture.raw` | Original picture, built into the firmware. Ignored by Git, see [Picture](#picture) |
| `web/default-picture.raw` | Drawing of the train, used when `picture.raw` is missing |
| `tools/picture.py` | Runs before each build and checks `picture.raw` |
| `tools/diagnostics` | Reports signal strength and memory, see [Diagnostics](#diagnostics) |

## Adjust for your train

In `include/config.h`:

- `MOTOR_SUPPLY_VOLTAGE` and `MOTOR_MAX_VOLTAGE`: together they limit the PWM so
  the motors never average more than their rated voltage.
- `MOTOR_MIN_DUTY`: raise it if the train hums without moving at low speed.
- `MOTOR_REVERSED`: set to `true` if forward and reverse are swapped.
- `AP_PASSWORD`: set 8-63 characters to close the access point.

## More than one train

All trains can have the same firmware. Each starts with a name of its own, such as
`BrioTrain-9C10`, and the user can change it on the web page. The name becomes the
Wi-Fi network, the heading of the page and the address: `Lilla Åke` is reached at
`http://lilla-ake.local`. Give every train a different name.

## Picture

The page has one picture at the top. The original is built into the firmware, and the user can replace it
with a photo of their own on the page. That photo is kept in the flash file system (LittleFS) and survives
restarts and firmware uploads.

To build in a picture of your own, save it as `web/picture.raw` and upload the firmware. Git ignores that
file, so a private photo is not published. Without it, the build uses the drawing of the train.

### The .raw format

The file holds nothing but the pixels: no header, no size, no compression.

| Property | Value |
| --- | --- |
| Size | 240 x 240 pixels, always |
| Order | Row by row from the top, each row from left to right |
| Pixel | 2 bytes, RGB565, high byte first (big-endian) |
| File size | 240 x 240 x 2 = 115,200 bytes, exactly |

The 16 bits of a pixel are 5 bits red, 6 bits green and 5 bits blue:

| | First byte | Second byte |
| --- | --- | --- |
| Bits | `RRRRRGGG` | `GGGBBBBB` |
| Pure red | `F8` | `00` |
| Pure green | `07` | `E0` |
| Pure blue | `00` | `1F` |

From colors of 0-255: `pixel = (red >> 3) << 11 | (green >> 2) << 5 | blue >> 3`. Pixel (x, y) starts at byte
`(y * 240 + x) * 2`.

TjofiaWeatherStation uses the same format, so its `.raw` files work here and the other way around. Its
`tools/convert_image.py` converts a photo to a `.raw` file. The web page does the same in the browser when a
user chooses a photo: it takes the middle square, scales it and sends the 115,200 bytes.

## Diagnostics

A special build that works like the normal one, but also reports once a second over USB:

```
pio run -e diagnostics -t upload
pio device monitor
```

`42 s | home -61 dBm good, channel 10 | phones 1 | free memory 194292, lowest 192036`

Closer to 0 dBm is better. Around -65 is good. Below -85 the train loses the network, and the antenna is the
first thing to check: without it, one train measured -92 instead of -65. A lost connection is reported with its
reason. Go back to the normal firmware with `pio run -t upload`.

## Behaviour worth knowing

- The train stops if the phone driving it is silent for 3 seconds
  (`DRIVE_TIMEOUT_MS`), for example when its screen locks.
- The access point stays on when the train has joined a home network.
- If the home network is lost, the train retries once a minute, but only while
  nobody is connected to the access point.
- The home network password is stored unencrypted in the ESP32's flash.

## API

POST fields are form encoded. Errors return status 400 with a text message.

| Request | Fields | Result |
| --- | --- | --- |
| `GET /api/status` | `?driving=1` keeps the train running | Name, address, speed, light, picture and Wi-Fi state |
| `POST /api/name` | `name`, at most 32 bytes | Saves the name and restarts; empty gives the default name |
| `POST /api/drive` | `speed` -100 to 100 | Ramps to the speed; negative is reverse |
| `POST /api/stop` | | Stops without ramp |
| `POST /api/light` | `on` 0 or 1, `color` `#rrggbb` | Sets the front LED; the color is saved after 2 seconds |
| `GET /api/picture` | | The picture, 115,200 bytes in the [.raw format](#the-raw-format) |
| `POST /api/picture` | The body is the picture itself, not form fields | Stops the train and saves the picture |
| `POST /api/picture/reset` | | Stops the train and goes back to the original picture |
| `GET /api/wifi/scan` | | Repeat until `scanning` is false |
| `POST /api/wifi/connect` | `ssid`, `password` | Saves and connects |
| `POST /api/wifi/forget` | | Removes the saved network |

`picture.id` in the status changes when the picture does. Status 503 means that the picture could not be
saved, for example because another phone is sending one; try again.

Example: `curl -d speed=40 http://briotrain-9c10.local/api/drive` runs the train for 3 seconds.
