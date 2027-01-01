"""Windows Defender CLI integration (MpCmdRun.exe).

Penghapusan/karantina file diserahkan sepenuhnya kepada Windows Defender;
modul ini hanya memanggil CLI resminya.
"""

from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

_SCAN_TYPES = {"quick": 1, "full": 2, "custom": 3}
_OUTPUT_LIMIT = 2000


@dataclass(frozen=True)
class DefenderResult:
    exe: str
    path: str
    returncode: int
    output: str

    @property
    def threat_detected(self) -> bool:
        lowered = self.output.lower()
        if "threat" in lowered or "ancaman" in lowered:
            return True
        return self.returncode == 2 and "0x8000" not in self.output

    @property
    def clean(self) -> bool:
        return self.returncode == 0

    @property
    def error(self) -> bool:
        return self.returncode not in (0, 2) or "failed with hr" in self.output.lower()


def find_mpcmdrun() -> str | None:
    """Return path to MpCmdRun.exe if Windows Defender is available."""
    candidates: list[Path] = []
    pf = os.environ.get("ProgramFiles", "")
    pf86 = os.environ.get("ProgramFiles(x86)", "")
    for base in (pf, pf86):
        if base:
            candidates.append(Path(base) / "Windows Defender" / "MpCmdRun.exe")

    platform = Path(os.environ.get("ProgramData", "")) / "Microsoft" / "Windows Defender" / "Platform"
    if platform.is_dir():
        versions = sorted(platform.iterdir(), key=lambda p: p.name, reverse=True)
        for version in versions:
            candidates.append(version / "MpCmdRun.exe")

    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return None


def scan_path(path: str | Path, scan_type: str = "custom", timeout: int = 600) -> DefenderResult:
    """Run Defender scan on *path* (remediation handled by Defender itself)."""
    exe = find_mpcmdrun()
    if exe is None:
        raise FileNotFoundError("MpCmdRun.exe tidak ditemukan di sistem.")

    target = str(Path(path))
    type_code = _SCAN_TYPES.get(scan_type, 3)
    proc = subprocess.run(
        [exe, "-Scan", "-ScanType", str(type_code), "-File", target],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    output = ((proc.stdout or "") + (proc.stderr or ""))[:_OUTPUT_LIMIT]
    return DefenderResult(exe=exe, path=target, returncode=proc.returncode, output=output)

def defender_service_running() -> bool | None:
    """Return True/False if WinDefend service status can be queried, else None."""
    try:
        import subprocess

        proc = subprocess.run(
            ["sc.exe", "query", "WinDefend"],
            capture_output=True,
            text=True,
            timeout=15,
        )
    except Exception:  # noqa: BLE001
        return None
    out = proc.stdout.lower()
    if "running" in out and "stopped" not in out:
        return True
    if "stopped" in out:
        return False
    return None
