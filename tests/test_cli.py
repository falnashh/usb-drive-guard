from pathlib import Path

from usb_drive_guard import cli
from usb_drive_guard.models import DriveInfo


def _fake_drive(monkeypatch, letter: str = "E") -> None:
    monkeypatch.setattr(
        cli,
        "list_removable_drives",
        lambda: [DriveInfo(letter=f"{letter}:", label="FLASH", filesystem="FAT32", is_removable=True)],
    )


def test_scan_rejects_non_removable_drive(monkeypatch, capsys) -> None:
    monkeypatch.setattr(cli, "list_removable_drives", lambda: [])
    code = cli.main(["scan", "E:"])
    assert code == 1
    assert "bukan removable drive" in capsys.readouterr().out


def test_scan_rejects_invalid_letter(capsys) -> None:
    assert cli.main(["scan", "xyz"]) == 2
    assert "tidak valid" in capsys.readouterr().out


def test_scan_reports_findings(monkeypatch, tmp_path: Path, capsys) -> None:
    (tmp_path / "autorun.inf").write_text("[autorun]", encoding="utf-8")
    (tmp_path / "dokumen.pdf.exe").write_bytes(b"")

    _fake_drive(monkeypatch)
    monkeypatch.setattr(cli, "Path", lambda _: tmp_path)

    code = cli.main(["scan", "E"])

    out = capsys.readouterr().out
    assert "E:" in out
    assert "Risiko: HIGH" in out
    assert "autorun.inf" in out
    assert "dokumen.pdf.exe" in out
    assert code == 1


def test_scan_clean_drive_returns_zero(monkeypatch, tmp_path: Path, capsys) -> None:
    (tmp_path / "foto.jpg").write_bytes(b"")

    _fake_drive(monkeypatch)
    monkeypatch.setattr(cli, "Path", lambda _: tmp_path)

    code = cli.main(["scan", "E"])

    out = capsys.readouterr().out
    assert "Temuan: 0" in out
    assert "Tidak ada pola mencurigakan" in out
    assert code == 0


def test_list_prints_detected_drives(monkeypatch, capsys) -> None:
    _fake_drive(monkeypatch)
    assert cli.main(["list"]) == 0
    out = capsys.readouterr().out
    assert "E:" in out
    assert "FLASH" in out

def test_scan_path_reports_findings(tmp_path: Path, capsys) -> None:
    (tmp_path / "autorun.inf").write_text("[autorun]", encoding="utf-8")
    (tmp_path / "virus.exe").write_bytes(b"")
    (tmp_path / "dokumen.pdf.exe").write_bytes(b"")

    code = cli.main(["scan", "--path", str(tmp_path)])

    out = capsys.readouterr().out
    assert "autorun.inf" in out
    assert "dokumen.pdf.exe" in out
    assert "Risiko: HIGH" in out
    assert code == 1


def test_scan_path_clean_returns_zero(tmp_path: Path, capsys) -> None:
    (tmp_path / "foto.jpg").write_bytes(b"")
    code = cli.main(["scan", "--path", str(tmp_path)])
    out = capsys.readouterr().out
    assert "Tidak ada pola mencurigakan" in out
    assert code == 0


def test_scan_path_missing_directory(tmp_path: Path, capsys) -> None:
    missing = tmp_path / "tidak-ada"
    assert cli.main(["scan", "--path", str(missing)]) == 1
    assert "Path tidak ditemukan" in capsys.readouterr().out


def test_scan_without_arguments_shows_hint(capsys) -> None:
    assert cli.main(["scan"]) == 2
    assert "Sertakan huruf drive" in capsys.readouterr().out

from pathlib import Path

from usb_drive_guard import cli, defender
from usb_drive_guard.defender import DefenderResult


def _fake_drive(monkeypatch, letter: str = "E") -> None:
    from usb_drive_guard.models import DriveInfo

    monkeypatch.setattr(
        cli,
        "list_removable_drives",
        lambda: [DriveInfo(letter=f"{letter}:", label="FLASH", filesystem="FAT32", is_removable=True)],
    )


def test_scan_path_without_defender_does_not_call_defender(monkeypatch, tmp_path: Path, capsys) -> None:
    (tmp_path / "virus.exe").write_bytes(b"")
    called = []
    monkeypatch.setattr(defender, "find_mpcmdrun", lambda: called.append(1) or None)

    cli.main(["scan", "--path", str(tmp_path)])

    assert called == []
    assert "defender" not in capsys.readouterr().out.lower()


def test_scan_path_with_defender_scan_clean(monkeypatch, tmp_path: Path, capsys) -> None:
    (tmp_path / "virus.exe").write_bytes(b"")
    monkeypatch.setattr(defender, "find_mpcmdrun", lambda: r"C:\MpCmdRun.exe")
    monkeypatch.setattr(defender, "defender_service_running", lambda: True)
    monkeypatch.setattr(defender, "defender_service_running", lambda: True)
    monkeypatch.setattr(
        defender,
        "scan_path",
        lambda target: DefenderResult(exe="x", path=str(target), returncode=0, output="clean"),
    )

    code = cli.main(["scan", "--path", str(tmp_path), "--defender-scan", "--yes"])

    out = capsys.readouterr().out
    assert "memindai" in out
    assert "Bersih" in out
    assert code == 0  # temuan .exe hanya risiko medium


def test_scan_path_with_defender_scan_threat(monkeypatch, tmp_path: Path, capsys) -> None:
    (tmp_path / "dokumen.pdf.exe").write_bytes(b"")
    monkeypatch.setattr(defender, "find_mpcmdrun", lambda: r"C:\MpCmdRun.exe")
    monkeypatch.setattr(defender, "defender_service_running", lambda: True)
    monkeypatch.setattr(
        defender,
        "scan_path",
        lambda target: DefenderResult(exe="x", path=str(target), returncode=2, output="threat"),
    )

    code = cli.main(["scan", "--path", str(tmp_path), "--defender-scan", "--yes"])

    out = capsys.readouterr().out
    assert "ANCAMAN terdeteksi" in out
    assert code == 1


def test_scan_path_with_defender_scan_missing_exe(monkeypatch, tmp_path: Path, capsys) -> None:
    (tmp_path / "virus.exe").write_bytes(b"")
    monkeypatch.setattr(defender, "find_mpcmdrun", lambda: None)

    code = cli.main(["scan", "--path", str(tmp_path), "--defender-scan", "--yes"])

    out = capsys.readouterr().out
    assert "tidak ditemukan" in out
    assert code == 1


def test_scan_path_with_defender_scan_cancel(monkeypatch, tmp_path: Path, capsys) -> None:
    (tmp_path / "virus.exe").write_bytes(b"")
    monkeypatch.setattr(defender, "find_mpcmdrun", lambda: r"C:\MpCmdRun.exe")
    monkeypatch.setattr(defender, "defender_service_running", lambda: True)
    monkeypatch.setattr("builtins.input", lambda _prompt: "n")

    code = cli.main(["scan", "--path", str(tmp_path), "--defender-scan"])

    out = capsys.readouterr().out
    assert "Dibatalkan" in out
    assert code == 1


def test_scan_path_with_defender_scan_no_findings(monkeypatch, tmp_path: Path, capsys) -> None:
    (tmp_path / "foto.jpg").write_bytes(b"")
    monkeypatch.setattr(defender, "find_mpcmdrun", lambda: None)

    code = cli.main(["scan", "--path", str(tmp_path), "--defender-scan", "--yes"])

    out = capsys.readouterr().out
    assert "Tidak ada temuan" in out
    assert code == 0


def test_scan_letter_calls_defender(monkeypatch, tmp_path: Path, capsys) -> None:
    (tmp_path / "autorun.inf").write_text("[autorun]", encoding="utf-8")
    _fake_drive(monkeypatch)
    monkeypatch.setattr(cli, "Path", lambda _: tmp_path)
    monkeypatch.setattr(defender, "find_mpcmdrun", lambda: r"C:\MpCmdRun.exe")
    monkeypatch.setattr(defender, "defender_service_running", lambda: True)
    monkeypatch.setattr(
        defender,
        "scan_path",
        lambda target: DefenderResult(exe="x", path=str(target), returncode=0, output="clean"),
    )

    code = cli.main(["scan", "E", "--defender-scan", "--yes"])
    out = capsys.readouterr().out
    assert "memindai" in out
    assert code == 1
