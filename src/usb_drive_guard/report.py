"""Terminal report formatting."""

from __future__ import annotations

from usb_drive_guard.models import RiskLevel, ScanReport

_RISK_ORDER = {RiskLevel.LOW: 0, RiskLevel.MEDIUM: 1, RiskLevel.HIGH: 2}


def format_report(report: ScanReport) -> str:
    lines = [
        f"Drive: {report.drive.letter}",
        f"Risiko: {report.risk.value.upper()}",
        f"Temuan: {len(report.findings)}",
    ]
    for finding in report.findings:
        lines.append(f"- [{finding.risk.value}] {finding.rule}: {finding.path}")
        lines.append(f"    {finding.reason}")
    if not report.findings:
        lines.append("Tidak ada pola mencurigakan yang terdeteksi.")
    return "\n".join(lines)
