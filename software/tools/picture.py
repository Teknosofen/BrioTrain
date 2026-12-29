# picture.py - run by PlatformIO before every build, see extra_scripts in platformio.ini
#
# web/picture.raw is the picture built into the firmware. Git ignores it, so that it can
# be a private photo. If it is missing, for example in a fresh copy of the project, the
# drawing of the train in web/default-picture.raw is used instead.
#
# Format: 240 x 240 pixels, 2 bytes each (RGB565, high byte first).

import shutil
from pathlib import Path

Import("env")  # noqa: F821 - provided by PlatformIO

web = Path(env.subst("$PROJECT_DIR")) / "web"  # noqa: F821
picture = web / "picture.raw"
if not picture.exists():
    shutil.copyfile(web / "default-picture.raw", picture)
    print("web/picture.raw is missing, using the drawing of the train")
if picture.stat().st_size != 240 * 240 * 2:
    raise SystemExit("web/picture.raw must be exactly 115200 bytes: 240 x 240 pixels, RGB565")
