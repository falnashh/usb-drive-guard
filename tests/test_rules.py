from pathlib import Path

from usb_drive_guard.rules import (
    check_autorun,
    check_double_extension,
    check_risky_extensions,
    check_root_shortcuts,
)


def test_detects_autorun(tmp_path: Path) -> None:
    (tmp_path / "autorun.inf").write_text("[autorun]", encoding="utf-8")
    findings = check_autorun(tmp_path)
    assert len(findings) == 1
    assert findings[0].rule == "autorun.inf"


def test_detects_double_extension(tmp_path: Path) -> None:
    (tmp_path / "dokumen.pdf.exe").write_bytes(b"")
    findings = check_double_extension(tmp_path)
    assert {f.rule for f in findings} == {"double-extension"}


def test_detects_root_shortcut(tmp_path: Path) -> None:
    (tmp_path / "buka.lnk").write_bytes(b"")
    findings = check_root_shortcuts(tmp_path)
    assert len(findings) == 1


def test_detects_risky_extension(tmp_path: Path) -> None:
    sub = tmp_path / "folder"
    sub.mkdir()
    (sub / "script.vbs").write_text("'", encoding="utf-8")
    findings = check_risky_extensions(tmp_path)
    assert any(f.rule == "risky-extension" for f in findings)
