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
| `src/WebUi` | Web server and API |
| `web/index.html` | Control page, built into the firmware |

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
| `GET /api/status` | `?driving=1` keeps the train running | Name, address, speed, light and Wi-Fi state |
| `POST /api/name` | `name`, at most 32 bytes | Saves the name and restarts; empty gives the default name |
| `POST /api/drive` | `speed` -100 to 100 | Ramps to the speed; negative is reverse |
| `POST /api/stop` | | Stops without ramp |
| `POST /api/light` | `on` 0 or 1, `color` `#rrggbb` | Sets the front LED; the color is saved after 2 seconds |
| `GET /api/wifi/scan` | | Repeat until `scanning` is false |
| `POST /api/wifi/connect` | `ssid`, `password` | Saves and connects |
| `POST /api/wifi/forget` | | Removes the saved network |

Example: `curl -d speed=40 http://briotrain-9c10.local/api/drive` runs the train for 3 seconds.
