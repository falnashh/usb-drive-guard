"""Detect removable drives on Windows in read-only mode."""

from __future__ import annotations

import string

from usb_drive_guard.models import DriveInfo


def list_removable_drives() -> list[DriveInfo]:
    """Return removable drives currently present. Read-only, uses no writes."""
    try:
        import ctypes
    except ImportError:
        return []

    kernel32 = ctypes.windll.kernel32
    drives: list[DriveInfo] = []
    bitmask = kernel32.GetLogicalDrives()
    for index, letter in enumerate(string.ascii_uppercase):
        if not bitmask & (1 << index):
            continue
        root = f"{letter}:\\"
        drive_type = kernel32.GetDriveTypeW(root)
        if drive_type != 2:  # DRIVE_REMOVABLE
            continue
        drives.append(
            DriveInfo(letter=f"{letter}:", label="", filesystem="", is_removable=True)
        )
    return drives
