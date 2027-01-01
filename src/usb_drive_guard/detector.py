"""Detect removable drives on Windows in read-only mode."""

from __future__ import annotations

import ctypes
import string
import sys
from usb_drive_guard.models import DriveInfo

DRIVE_REMOVABLE = 2
_MAX_PATH = 261


def _is_windows() -> bool:
    return sys.platform == "win32"


def _logical_drive_letters() -> list[str]:
    """Return letters of drives currently present (e.g. ['C', 'E'])."""
    if _is_windows():
        bitmask = ctypes.windll.kernel32.GetLogicalDrives()
        return [
            letter
            for index, letter in enumerate(string.ascii_uppercase)
            if bitmask & (1 << index)
        ]
    return []


def _drive_type(letter: str) -> int:
    if _is_windows():
        return ctypes.windll.kernel32.GetDriveTypeW(f"{letter}:\\")
    return 0


def _volume_label_and_filesystem(letter: str) -> tuple[str, str]:
    """Query volume label and filesystem without writing anything."""
    if not _is_windows():
        return "", ""
    label_buf = ctypes.create_unicode_buffer(_MAX_PATH)
    fs_buf = ctypes.create_unicode_buffer(_MAX_PATH)
    ok = ctypes.windll.kernel32.GetVolumeInformationW(
        ctypes.c_wchar_p(f"{letter}:\\"),
        label_buf,
        _MAX_PATH,
        None,
        None,
        None,
        fs_buf,
        _MAX_PATH,
    )
    if not ok:
        return "", ""
    return label_buf.value, fs_buf.value


def list_removable_drives() -> list[DriveInfo]:
    """Return removable drives currently present. Read-only, uses no writes."""
    drives: list[DriveInfo] = []
    for letter in _logical_drive_letters():
        if _drive_type(letter) != DRIVE_REMOVABLE:
            continue
        label, filesystem = _volume_label_and_filesystem(letter)
        drives.append(
            DriveInfo(
                letter=f"{letter}:",
                label=label,
                filesystem=filesystem,
                is_removable=True,
            )
        )
    return sorted(drives, key=lambda d: d.letter)
