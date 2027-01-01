from pathlib import Path

from usb_drive_guard.models import RiskLevel
from usb_drive_guard.rules import (
    check_autorun,
    check_double_extension,
    check_risky_extensions,
    check_root_shortcuts,
    run_all_rules,
)


def test_detects_autorun(tmp_path: Path) -> None:
    (tmp_path / "autorun.inf").write_text("[autorun]", encoding="utf-8")
    findings = check_autorun(tmp_path)
    assert len(findings) == 1
    assert findings[0].rule == "autorun.inf"
    assert findings[0].risk is RiskLevel.HIGH


def test_detects_autorun_case_insensitive(tmp_path: Path) -> None:
    (tmp_path / "AUTORUN.INF").write_text("[autorun]", encoding="utf-8")
    findings = check_autorun(tmp_path)
    assert len(findings) == 1


def test_no_autorun_on_clean_drive(tmp_path: Path) -> None:
    (tmp_path / "readme.txt").write_text("aman", encoding="utf-8")
    assert check_autorun(tmp_path) == []


def test_detects_double_extension(tmp_path: Path) -> None:
    (tmp_path / "dokumen.pdf.exe").write_bytes(b"")
    findings = check_double_extension(tmp_path)
    assert {f.rule for f in findings} == {"double-extension"}
    assert findings[0].risk is RiskLevel.HIGH


def test_detects_uppercase_double_extension(tmp_path: Path) -> None:
    (tmp_path / "FOTO.JPG.SCR").write_bytes(b"")
    findings = check_double_extension(tmp_path)
    assert len(findings) == 1


def test_ignores_ordinary_single_extension(tmp_path: Path) -> None:
    (tmp_path / "laporan.pdf").write_bytes(b"")
    (tmp_path / "setup.exe").write_bytes(b"")
    assert check_double_extension(tmp_path) == []


def test_detects_root_shortcut(tmp_path: Path) -> None:
    (tmp_path / "buka.lnk").write_bytes(b"")
    findings = check_root_shortcuts(tmp_path)
    assert len(findings) == 1
    assert findings[0].rule == "root-shortcut"


def test_ignores_shortcut_in_subfolder(tmp_path: Path) -> None:
    sub = tmp_path / "folder"
    sub.mkdir()
    (sub / "buka.lnk").write_bytes(b"")
    assert check_root_shortcuts(tmp_path) == []


def test_detects_risky_extension(tmp_path: Path) -> None:
    sub = tmp_path / "folder"
    sub.mkdir()
    (sub / "script.vbs").write_text("'", encoding="utf-8")
    findings = check_risky_extensions(tmp_path)
    assert any(f.rule == "risky-extension" for f in findings)


def test_detects_hidden_and_nested_risky_extensions(tmp_path: Path) -> None:
    (tmp_path / "run.bat").write_bytes(b"")
    nested = tmp_path / "a" / "b"
    nested.mkdir(parents=True)
    (nested / "payload.hta").write_bytes(b"")
    findings = check_risky_extensions(tmp_path)
    names = sorted(Path(f.path).name for f in findings)
    assert names == ["payload.hta", "run.bat"]


def test_run_all_rules_combines_every_rule(tmp_path: Path) -> None:
    (tmp_path / "autorun.inf").write_text("[autorun]", encoding="utf-8")
    (tmp_path / "dokumen.pdf.exe").write_bytes(b"")
    (tmp_path / "buka.lnk").write_bytes(b"")
    (tmp_path / "script.vbs").write_bytes(b"")

    findings = run_all_rules(tmp_path)

    rules = {f.rule for f in findings}
    assert rules == {"autorun.inf", "double-extension", "root-shortcut", "risky-extension"}


def test_run_all_rules_clean_directory(tmp_path: Path) -> None:
    (tmp_path / "foto.jpg").write_bytes(b"")
    assert run_all_rules(tmp_path) == []
