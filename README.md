# BrioTrain

A Wi-Fi controlled locomotive for BRIO-style wooden trains and tracks. It is
driven from a web page on a phone, with no app to install.

![The locomotive and its battery wagon, CAD model](mechanics/cad/bilder/tag_utsida.png)

- **Controller:** Seeed Studio XIAO ESP32-C3
- **Power:** single 18650 Li-ion cell in a wagon, charged over USB-C by the XIAO
- **Drive:** DRV8833 motor driver supplied from the cell, two 3 V motors (one per axle)
- **Light:** RGB LED at the front, in any color
- **Network:** own Wi-Fi access point, and optionally your home network

**Status:** the firmware runs on the XIAO and the web page works. Motors and LED have
not been tested yet. The mechanics are drawn but not yet
printed and assembled; some parts must be measured before the body is printed.

## Drive the train

1. Join the train's Wi-Fi network, named **BrioTrain-** and four characters (no password).
2. Open **http://192.168.4.1** if the page does not open by itself.

More in the [user guide](docs/user-guide.md).

## Folders

| Folder | Contents |
| --- | --- |
| [electronics/](electronics/README.md) | Wiring, power design, parts list, schematics, PCB, data sheets |
| [mechanics/](mechanics/README.md) | CAD, STL files for printing, drawings |
| [software/](software/README.md) | PlatformIO firmware project and web page |
| [docs/](docs/) | [Design description](docs/design-description.md) (also as [Word](docs/BrioTrain-design-description.docx)), [user guide](docs/user-guide.md), diagrams, images |
