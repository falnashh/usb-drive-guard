from pathlib import Path

from usb_drive_guard import defender


def test_find_mpcmdrun_returns_path_or_none() -> None:
    exe = defender.find_mpcmdrun()
    assert exe is None or Path(exe).is_file()


def test_find_mpcmdrun_checks_programfiles(monkeypatch, tmp_path: Path) -> None:
    fake_dir = tmp_path / "Windows Defender"
    fake_dir.mkdir()
    fake = fake_dir / "MpCmdRun.exe"
    fake.write_bytes(b"")

    monkeypatch.setenv("ProgramFiles", str(tmp_path))
    monkeypatch.setenv("ProgramFiles(x86)", str(tmp_path / "missing"))
    monkeypatch.setenv("ProgramData", str(tmp_path / "programdata"))

    assert defender.find_mpcmdrun() == str(fake)


def test_find_mpcmdrun_none_when_missing(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("ProgramFiles", str(tmp_path))
    monkeypatch.setenv("ProgramFiles(x86)", str(tmp_path / "missing"))
    monkeypatch.setenv("ProgramData", str(tmp_path / "programdata"))

    assert defender.find_mpcmdrun() is None


def test_scan_path_invokes_mpcmdrun(monkeypatch, tmp_path: Path) -> None:
    captured = {}

    def fake_run(args, capture_output, text, timeout):
        captured["args"] = args
        captured["timeout"] = timeout

        class R:
            returncode = 2
            stdout = "found threat"
            stderr = ""

        return R()

    monkeypatch.setattr(defender, "find_mpcmdrun", lambda: r"C:\Defender\MpCmdRun.exe")
    monkeypatch.setattr(defender.subprocess, "run", fake_run)

    result = defender.scan_path(tmp_path / "virus.exe")

    assert captured["args"] == [
        r"C:\Defender\MpCmdRun.exe",
        "-Scan",
        "-ScanType",
        "3",
        "-File",
        str(tmp_path / "virus.exe"),
    ]
    assert result.returncode == 2
    assert result.threat_detected is True
    assert result.clean is False
    assert "found threat" in result.output


def test_scan_path_raises_without_mpcmdrun(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(defender, "find_mpcmdrun", lambda: None)
    try:
        defender.scan_path(tmp_path)
    except FileNotFoundError:
        pass
    else:
        raise AssertionError("FileNotFoundError expected")


def test_defender_result_classifies_error() -> None:
    r = defender.DefenderResult(
        exe="x", path="p", returncode=-2147467259, output="CmdTool: Failed with hr = 0x80004005."
    )
    assert r.error is True
    assert r.threat_detected is False
    assert r.clean is False


def test_defender_result_classifies_threat_output() -> None:
    r = defender.DefenderResult(
        exe="x", path="p", returncode=2, output="Threat information...\nThreat : Virus:DOS/EICAR_Test_String"
    )
    assert r.error is False
    assert r.threat_detected is True


def test_defender_service_running_parses_sc_output(monkeypatch) -> None:
    class P:
        stdout = "        STATE              : 4  RUNNING\n"
        stderr = ""

    monkeypatch.setattr(defender.subprocess, "run", lambda *a, **k: P())
    assert defender.defender_service_running() is True

    class S:
        stdout = "        STATE              : 1  STOPPED\n"
        stderr = ""

    monkeypatch.setattr(defender.subprocess, "run", lambda *a, **k: S())
    assert defender.defender_service_running() is False
