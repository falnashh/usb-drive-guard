"""Command-line entry point for USB Drive Guard."""

from __future__ import annotations

import argparse
from pathlib import Path

from usb_drive_guard.detector import list_removable_drives
from usb_drive_guard.models import DriveInfo, ScanReport
from usb_drive_guard.report import format_report
from usb_drive_guard.rules import run_all_rules


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="usb-drive-guard",
        description="Periksa removable drive secara read-only sebelum membuka file.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="Tampilkan removable drive yang terdeteksi.")
    scan = sub.add_parser("scan", help="Pindai satu drive (read-only).")
    scan.add_argument("letter", help="Huruf drive, contoh: E:")
    return parser


def _normalize_letter(raw: str) -> str:
    return raw.strip().rstrip("\\:").upper()


def _find_removable(letter: str) -> DriveInfo | None:
    for drive in list_removable_drives():
        if drive.letter.upper() == f"{letter}:":
            return drive
    return None


def _cmd_list() -> int:
    drives = list_removable_drives()
    if not drives:
        print("Tidak ada removable drive yang terdeteksi.")
        return 0
    for drive in drives:
        label = drive.label or "(tanpa label)"
        fs = drive.filesystem or "-"
        print(f"{drive.letter}  {label}  {fs}")
    return 0


def _cmd_scan(raw_letter: str) -> int:
    letter = _normalize_letter(raw_letter)
    if len(letter) != 1 or not letter.isalpha():
        print(f"Huruf drive tidak valid: {raw_letter}")
        return 2

    drive = _find_removable(letter)
    if drive is None:
        print(f"Drive {letter}: bukan removable drive yang terdeteksi.")
        return 1

    root = Path(f"{letter}:\\")
    if not root.exists():
        print(f"Drive tidak dapat diakses: {root}")
        return 1

    report = ScanReport(drive=drive, findings=run_all_rules(root))
    print(format_report(report))
    return 0 if report.risk.value != "high" else 1


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "list":
        return _cmd_list()
    if args.command == "scan":
        return _cmd_scan(args.letter)
    return 1
