"""Detection rules for suspicious files on removable drives (read-only)."""

from __future__ import annotations

import os
from pathlib import Path

from usb_drive_guard.models import Finding, RiskLevel

RISKY_EXTENSIONS = {".vbs", ".ps1", ".bat", ".cmd", ".wsf", ".hta", ".exe", ".scr"}
DOUBLE_EXTENSION_SUFFIXES = RISKY_EXTENSIONS


def _iter_root_files(root: Path):
    try:
        entries = list(root.iterdir())
    except OSError:
        return
    for path in entries:
        if path.is_file():
            yield path


def check_autorun(root: Path) -> list[Finding]:
    autorun = root / "autorun.inf"
    if autorun.is_file():
        return [
            Finding(
                rule="autorun.inf",
                path=str(autorun),
                reason="File autorun.inf ditemukan di root drive.",
                risk=RiskLevel.HIGH,
            )
        ]
    return []


def check_double_extension(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for path in _iter_root_files(root):
        suffixes = [s.lower() for s in path.suffixes]
        if (
            len(suffixes) >= 2
            and suffixes[-1] in DOUBLE_EXTENSION_SUFFIXES
            and suffixes[-2] not in RISKY_EXTENSIONS
        ):
            findings.append(
                Finding(
                    rule="double-extension",
                    path=str(path),
                    reason=f"Nama file berakhiran ganda: {path.name}",
                    risk=RiskLevel.HIGH,
                )
            )
    return findings


def check_risky_extensions(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for dirpath, _dirnames, filenames in os.walk(root):
        for filename in filenames:
            path = Path(dirpath) / filename
            if path.suffix.lower() in RISKY_EXTENSIONS:
                findings.append(
                    Finding(
                        rule="risky-extension",
                        path=str(path),
                        reason=f"Ekstensi berisiko: {path.suffix.lower()}",
                        risk=RiskLevel.MEDIUM,
                    )
                )
    return findings


def check_root_shortcuts(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for path in _iter_root_files(root):
        if path.suffix.lower() == ".lnk":
            findings.append(
                Finding(
                    rule="root-shortcut",
                    path=str(path),
                    reason="Shortcut .lnk ditemukan di root drive.",
                    risk=RiskLevel.MEDIUM,
                )
            )
    return findings


def run_all_rules(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for check in (
        check_autorun,
        check_double_extension,
        check_root_shortcuts,
        check_risky_extensions,
    ):
        findings.extend(check(root))
    return findings
