"""Data models shared across the package."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


_RISK_ORDER = {RiskLevel.LOW: 0, RiskLevel.MEDIUM: 1, RiskLevel.HIGH: 2}


@dataclass(frozen=True)
class DriveInfo:
    letter: str
    label: str
    filesystem: str
    is_removable: bool


@dataclass(frozen=True)
class Finding:
    rule: str
    path: str
    reason: str
    risk: RiskLevel


@dataclass
class ScanReport:
    drive: DriveInfo
    findings: list[Finding] = field(default_factory=list)

    @property
    def risk(self) -> RiskLevel:
        if not self.findings:
            return RiskLevel.LOW
        return max((f.risk for f in self.findings), key=_RISK_ORDER.get)
