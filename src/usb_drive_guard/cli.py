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


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "list":
        for drive in list_removable_drives():
            print(f"{drive.letter} (removable)")
        return 0

    if args.command == "scan":
        letter = args.letter.rstrip("\\:")
        drive = DriveInfo(letter=f"{letter}:", label="", filesystem="", is_removable=True)
        root = Path(f"{letter}:\\")
        if not root.exists():
            print(f"Drive tidak ditemukan: {root}")
            return 1
        report = ScanReport(drive=drive, findings=run_all_rules(root))
        print(format_report(report))
        return 0

    return 1

