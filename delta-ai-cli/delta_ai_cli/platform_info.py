"""Read-only identification of the runtime environment."""
from __future__ import annotations

import os
import platform
from typing import Mapping


def detect_environment(
    env: Mapping[str, str] | None = None,
    os_release: Mapping[str, str] | None = None,
    kernel_release: str | None = None,
) -> dict:
    """Identify the current userspace without assuming host-device access.

    Inputs are injectable so platform detection can be tested on any host.
    Environment variables inherited from Termux do not override PRoot detection.
    """
    values = os.environ if env is None else env
    release = platform.release() if kernel_release is None else kernel_release

    if os_release is None:
        try:
            distro = platform.freedesktop_os_release()
        except (AttributeError, OSError, ValueError):
            distro = {}
    else:
        distro = os_release

    distro_id = str(distro.get("ID", "unknown")).strip().lower() or "unknown"
    distro_name = distro.get("PRETTY_NAME") or distro.get("NAME") or distro_id

    has_proot_marker = (
        any(key.startswith("PROOT_") for key in values)
        or "proot" in release.lower()
    )
    termux_root = "/data/data/com.termux/files/usr"
    termux_prefix = values.get("PREFIX", "").startswith(termux_root) or any(
        entry.startswith(termux_root) for entry in values.get("PATH", "").split(os.pathsep)
    )
    is_termux = bool(values.get("TERMUX_VERSION")) or termux_prefix

    if has_proot_marker:
        runtime = "ubuntu-proot" if distro_id == "ubuntu" else "proot"
    elif is_termux:
        runtime = "termux"
    elif distro_id == "ubuntu":
        runtime = "ubuntu"
    elif platform.system().lower() == "linux":
        runtime = "linux"
    else:
        runtime = platform.system().lower() or "unknown"

    effective_uid = getattr(os, "geteuid", lambda: None)()
    return {
        "runtime": runtime,
        "distribution": distro_id,
        "distribution_name": distro_name,
        "kernel_release": release or "unknown",
        "termux_prefix_visible": termux_prefix,
        "effective_uid": effective_uid,
        "uid_is_zero": effective_uid == 0 if effective_uid is not None else None,
        "uid_scope": "current userspace only; does not imply Android host privileges",
        "usb_access": "not_tested",
    }
