# USB Drive Guard (Windows 11)

Utilitas ringan berbasis terminal untuk memeriksa *removable drive* (flashdisk) yang baru terpasang **sebelum** membuka file di dalamnya. Aplikasi berjalan dalam **mode baca-saja (*read-only*)**: tidak menulis, memindahkan, atau menghapus isi drive.

## Fitur (MVP)

- Mendeteksi *removable drive* yang terhubung di Windows 11.
- Pemeriksaan dasar di *root drive*:
  - `autorun.inf`
  - Shortcut `.lnk` di root (mengarah ke skrip/program)
  - Ekstensi ganda (*double extension*), mis. `dokumen.pdf.exe` atau `foto.jpg.scr`
  - Ekstensi berisiko: `.vbs`, `.ps1`, `.bat`, `.cmd`, `.wsf`, `.hta`, `.exe`, `.scr`
- Ringkasan hasil di terminal (tingkat risiko & daftar temuan).

## Prinsip

- **Read-only by default** — hanya membaca nama file, metadata, dan atribut yang diperlukan.
- **Transparan** — setiap aturan deteksi disertai alasan yang jelas.

## Struktur Proyek

```text
usb-drive-guard/
├─ src/usb_drive_guard/      # Paket Python utama
│  ├─ cli.py                 # Entry point CLI (list, scan)
│  ├─ detector.py            # Deteksi removable drive
│  ├─ rules.py               # Aturan deteksi (read-only)
│  ├─ report.py              # Format laporan terminal
│  └─ models.py              # Dataclass / tipe data
├─ scripts/                  # Helper PowerShell (read-only)
│  ├─ list-removable-drives.ps1
│  └─ scan-drive.ps1
├─ tests/                    # Unit test (pytest)
├─ config/rules.json         # Daftar aturan & ekstensi berisiko
├─ docs/PRD.md               # Dokumen kebutuhan produk
├─ examples/sample-drive/    # Contoh struktur drive untuk uji aman
├─ pyproject.toml
└─ README.md
```

## Kebutuhan

- Windows 11
- Python 3.11+ (untuk aplikasi utama)
- Windows PowerShell 5.1+ (untuk skrip helper)

## Cara Menjalankan

Paling cepat di Windows - klik dua kali `scan-usb.bat` (atau jalankan dari terminal).
Batch ini otomatis mengatur `PYTHONPATH`, menampilkan daftar removable drive, lalu memindai drive pertama yang terdeteksi. Bisa juga memberi huruf drive manual:

```powershell
.\scan-usb.bat                              # auto-deteksi & scan removable drive
.\scan-usb.bat E:                           # paksa huruf drive
.\scan-usb.bat --path .\examples\sample-drive # uji coba folder lokal
.\scan-usb.bat E: --defender-scan --yes     # serahkan temuan ke Windows Defender
```


Jalankan dari root repo:

```powershell
# Tampilkan removable drive yang terdeteksi
python -m usb_drive_guard list

# Pindai satu drive (contoh: E:)
python -m usb_drive_guard scan E:

# Uji coba pada folder lokal (read-only, tanpa flashdisk)
python -m usb_drive_guard scan --path examples\sample-drive

# atau setelah install editable:
pip install -e .
usb-drive-guard list
usb-drive-guard scan E:
```

Helper PowerShell:

```powershell
.\scripts\list-removable-drives.ps1
.\scripts\scan-drive.ps1 -Drive E
```

## Penanganan dengan Windows Defender

USB Drive Guard tetap **read-only** secara default. Jika ingin temuan diserahkan ke antivirus
bawaan Windows, gunakan `--defender-scan` (memanggil `MpCmdRun.exe` resmi):

```powershell
python -m usb_drive_guard scan E: --defender-scan
python -m usb_drive_guard scan E: --defender-scan --yes
```

- Tanpa `--yes`, program meminta konfirmasi sebelum memindai temuan dengan Defender.
- Penghapusan/karantina file tetap dilakukan oleh Windows Defender, bukan oleh program ini.
- Jika `MpCmdRun.exe` tidak tersedia atau layanan Defender nonaktif, program menampilkan pesan gagal
  (jalankan terminal sebagai Administrator bila perlu).

## Menjalankan Tes

```powershell
pip install pytest
pytest
```

## Roadmap

- [x] Milestone 1 — Fondasi Repo (struktur, README, PRD)
- [ ] Milestone 2 — Deteksi Drive (*read-only*)
- [ ] Milestone 3 — Aturan Pindai Dasar (`autorun.inf`, *double extension*, `.lnk`, ekstensi berisiko)
- [ ] Milestone 4 — Laporan & Perapian (output rapi + skenario uji aman)

## Catatan Keamanan

Proyek ini **bukan antivirus**. Hasil pemindaian hanya indikasi awal berbasis pola nama file dan keberadaan file umum; tetap gunakan langkah keamanan lain untuk file yang mencurigakan.

## Lisensi

Proyek ini dilisensikan di bawah [MIT License](./LICENSE) — Copyright (c) 2027 falnashh.
