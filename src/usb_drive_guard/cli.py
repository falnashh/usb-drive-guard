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
    scan = sub.add_parser("scan", help="Pindai satu drive atau folder (read-only).")
    scan.add_argument("letter", nargs="?", help="Huruf drive, contoh: E:")
    scan.add_argument(
        "--path",
        help="Pindai folder/drive tertentu untuk uji coba (mis. contoh-drive).",
    )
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


def _cmd_scan_path(raw_path: str) -> int:
    root = Path(raw_path).expanduser()
    if not root.exists():
        print(f"Path tidak ditemukan: {root}")
        return 1
    if not root.is_dir():
        print(f"Path bukan folder: {root}")
        return 1

    drive = DriveInfo(
        letter=str(root),
        label="(path kustom)",
        filesystem="",
        is_removable=False,
    )
    report = ScanReport(drive=drive, findings=run_all_rules(root))
    print(format_report(report))
    return 0 if report.risk.value != "high" else 1


def _cmd_scan_letter(raw_letter: str) -> int:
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
        if args.path:
            return _cmd_scan_path(args.path)
        if not args.letter:
            print("Sertakan huruf drive (contoh: E:) atau gunakan --path <folder>.")
            return 2
        return _cmd_scan_letter(args.letter)
    return 1
