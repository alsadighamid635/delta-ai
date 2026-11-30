"""Read-only host diagnostics. This module never executes discovered tools."""
from __future__ import annotations

import platform
import shutil
import struct

from .platform_info import detect_environment

TOOLS = ("adb", "fastboot", "nmap", "git", "curl")


def collect() -> dict:
    return {
        "os": platform.system() or "unknown",
        "release": platform.release() or "unknown",
        "machine": platform.machine() or "unknown",
        "python": platform.python_version(),
        "python_bits": "{0}-bit".format(struct.calcsize("P") * 8),
        "environment": detect_environment(),
        "available_tools": {name: shutil.which(name) for name in TOOLS},
        "usb_note": (
            "USB/OTG access is not tested by this report. Android host permissions "
            "and the Termux/PRoot boundary require a separate device-side test."
        ),
    }
