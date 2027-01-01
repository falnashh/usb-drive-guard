from usb_drive_guard import detector
from usb_drive_guard.models import DriveInfo


def test_list_removable_drives_filters_by_type(monkeypatch) -> None:
    monkeypatch.setattr(detector, "_logical_drive_letters", lambda: ["C", "D", "E"])
    monkeypatch.setattr(
        detector, "_drive_type", lambda letter: {"C": 3, "D": 5, "E": 2}[letter]
    )
    monkeypatch.setattr(
        detector, "_volume_label_and_filesystem", lambda letter: ("FLASH", "FAT32")
    )

    drives = detector.list_removable_drives()

    assert [d.letter for d in drives] == ["E:"]
    assert drives[0] == DriveInfo(
        letter="E:", label="FLASH", filesystem="FAT32", is_removable=True
    )


def test_list_removable_drives_empty(monkeypatch) -> None:
    monkeypatch.setattr(detector, "_logical_drive_letters", lambda: [])
    assert detector.list_removable_drives() == []


def test_drive_info_from_missing_volume_returns_empty_metadata(monkeypatch) -> None:
    monkeypatch.setattr(detector, "_logical_drive_letters", lambda: ["F"])
    monkeypatch.setattr(detector, "_drive_type", lambda letter: 2)
    monkeypatch.setattr(detector, "_volume_label_and_filesystem", lambda letter: ("", ""))

    drives = detector.list_removable_drives()

    assert len(drives) == 1
    assert drives[0].letter == "F:"
    assert drives[0].label == ""
