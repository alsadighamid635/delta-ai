"""Read-only host diagnostics and versioned report export."""
from __future__ import annotations

import json
import platform
import shutil
import struct
from pathlib import Path

from .platform_info import detect_environment

TOOLS = ("adb", "fastboot", "nmap", "git", "curl")
DIAGNOSTICS_SCHEMA_VERSION = 1


def collect() -> dict:
    return {
        "schema_version": DIAGNOSTICS_SCHEMA_VERSION,
        "os": platform.system() or "unknown",
        "release": platform.release() or "unknown",
        "machine": platform.machine() or "unknown",
        "python": platform.python_version(),
        "python_bits": "{0}-bit".format(struct.calcsize("P") * 8),
        "environment": detect_environment(),
        "capabilities": {
            "platform_detection": "available",
            "sqlite_storage": "available",
            "external_tool_execution": "disabled",
            "usb_access": "not_tested",
        },
        "available_tools": {name: shutil.which(name) for name in TOOLS},
        "usb_note": (
            "USB/OTG access is not tested by this report. Android host permissions "
            "and the Termux/PRoot boundary require a separate device-side test."
        ),
    }


def export_report(destination: str, report: dict | None = None) -> Path:
    """Create a JSON report without overwriting an existing path or creating folders."""
    target = Path(destination).expanduser()
    payload = collect() if report is None else report
    with target.open("x", encoding="utf-8") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2)
        stream.write("\\n")
    return target
