# BrioTrain

A Wi-Fi controlled locomotive for BRIO-style wooden trains and tracks. It is
driven from a web page on a phone, with no app to install.

- **Controller:** Seeed Studio XIAO ESP32-S3
- **Power:** single Li-ion cell, charged over USB-C by the XIAO
- **Drive:** DC/DC boost to 9 V, DRV8871 motor driver, two motors (one per axle)
- **Light:** RGB LED at the front
- **Network:** own Wi-Fi access point, and optionally your home network

**Status:** the firmware builds but has not been run on hardware yet. Electronics
and mechanics are at the concept stage.

## Drive the train

1. Join the Wi-Fi network **BrioTrain** (no password).
2. Open **http://briotrain.local** if the page does not open by itself.

More in the [user guide](docs/user-guide.md).

## Folders

| Folder | Contents |
| --- | --- |
| [electronics/](electronics/README.md) | Wiring, power design, parts list, schematics, PCB, data sheets |
| [mechanics/](mechanics/README.md) | CAD, STL files for printing, drawings |
| [software/](software/README.md) | PlatformIO firmware project and web page |
| [docs/](docs/) | [Design description](docs/design-description.md) (also as [Word](docs/BrioTrain-design-description.docx)), [user guide](docs/user-guide.md), diagrams, images |
