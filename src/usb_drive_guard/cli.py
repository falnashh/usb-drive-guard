"""Command-line entry point for USB Drive Guard."""

from __future__ import annotations

import argparse
from pathlib import Path

from usb_drive_guard import defender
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
    scan.add_argument(
        "--defender-scan",
        action="store_true",
        help="Serahkan setiap temuan ke Windows Defender (MpCmdRun.exe) untuk ditangani.",
    )
    scan.add_argument(
        "--yes",
        action="store_true",
        help="Jawab ya otomatis untuk --defender-scan (tanpa konfirmasi).",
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


def _run_defender(report: ScanReport, assume_yes: bool) -> int:
    targets = sorted({f.path for f in report.findings})
    if not targets:
        print("Tidak ada temuan untuk dipindai Windows Defender.")
        return 0

    if defender.find_mpcmdrun() is None:
        print("MpCmdRun.exe (Windows Defender CLI) tidak ditemukan di sistem.")
        return 1

    if defender.defender_service_running() is False:
        print("Windows Defender (layanan WinDefend) sedang TIDAK AKTIF.")
        print("Aktifkan dulu: Settings > Privacy & security > Windows Security >")
        print("Virus & threat protection, atau pastikan antivirus lain tidak menonaktifkannya.")
        return 1

    if not assume_yes:
        print(f"Windows Defender akan memindai {len(targets)} path temuan dan dapat")
        print("menghapus/mengarantina file yang dianggap ancaman.")
        answer = input("Lanjutkan? [y/N]: ").strip().lower()
        if answer not in {"y", "ya"}:
            print("Dibatalkan.")
            return 1

    worst = 0
    for target in targets:
        print(f"\n[defender] memindai: {target}")
        try:
            result = defender.scan_path(target)
        except FileNotFoundError as exc:
            print(f"  Gagal: {exc}")
            return 1
        except Exception as exc:  # noqa: BLE001 - tampilkan error apapun dengan jelas
            print(f"  Gagal menjalankan Defender: {exc}")
            return 1

        if result.error:
            print(f"  Gagal menjalankan Defender (kode {result.returncode}).")
            body = result.output.strip()
            if body:
                print("  " + body.replace("\n", "\n  "))
            print("  Pastikan Windows Defender aktif dan terminal dijalankan sebagai Administrator.")
            worst = max(worst, 1)
        elif result.clean:
            print("  Bersih (tidak ada ancaman).")
        elif result.threat_detected:
            print("  ANCAMAN terdeteksi ? Windows Defender menanganinya.")
            worst = max(worst, 2)
        else:
            print(f"  Kode keluar tidak dikenal: {result.returncode}")
            print(result.output.strip()[:500])
    return 0 if worst == 0 else 1


def _scan_and_print(root: Path, drive: DriveInfo, defender_scan: bool, assume_yes: bool) -> int:
    report = ScanReport(drive=drive, findings=run_all_rules(root))
    print(format_report(report))
    if report.risk.value == "high":
        result = 1
    else:
        result = 0
    if defender_scan:
        defender_code = _run_defender(report, assume_yes)
        if defender_code != 0:
            return defender_code
    return result


def _cmd_scan_path(raw_path: str, defender_scan: bool, assume_yes: bool) -> int:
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
    return _scan_and_print(root, drive, defender_scan, assume_yes)


def _cmd_scan_letter(raw_letter: str, defender_scan: bool, assume_yes: bool) -> int:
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

    return _scan_and_print(root, drive, defender_scan, assume_yes)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "list":
        return _cmd_list()
    if args.command == "scan":
        if args.path:
            return _cmd_scan_path(args.path, args.defender_scan, args.yes)
        if not args.letter:
            print("Sertakan huruf drive (contoh: E:) atau gunakan --path <folder>.")
            return 2
        return _cmd_scan_letter(args.letter, args.defender_scan, args.yes)
    return 1
