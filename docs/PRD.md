# PRD: USB Drive Guard

## 1. Ringkasan Proyek
**USB Drive Guard** adalah utilitas ringan berbasis terminal untuk **Windows 11** yang membantu memeriksa *removable drive* (seperti flashdisk) yang baru terpasang sebelum pengguna membuka file di dalamnya. Fokus utamanya adalah **mode baca-saja (*read-only*)**, jelas, dan mudah dipahami/dikembangkan bertahap.

## 2. Tujuan Utama
- Mendeteksi *removable drive* yang terhubung ke Windows 11 tanpa memodifikasi, memindahkan, atau menghapus isi *drive*.
- Memberikan peringatan awal jika ditemukan pola file atau konfigurasi yang umum dipakai ancaman/file mencurigakan pada media lepasan.
- Menjaga alur pengembangan tetap kecil, terukur, dan terdokumentasi rapi di GitHub.

## 3. Ruang Lingkup (MVP / Versi Awal)

### Yang Masuk Cakupan (In-Scope)
- Membaca daftar *drive* aktif di Windows 11 dan menyaring *removable drive*.
- Memindai isi *drive* dalam mode **baca-saja** (tidak ada operasi tulis/hapus otomatis).
- Pengecekan dasar:
  - Keberadaan file `autorun.inf` di *root drive*.
  - File *shortcut* (`.lnk`) di *root drive* yang mengarah ke skrip/program.
  - Ekstensi ganda (*double extension*), misalnya `dokumen.pdf.exe` atau `foto.jpg.scr`.
  - File skrip atau *executable* yang mencurigakan/tersembunyi (seperti `.vbs`, `.ps1`, `.bat`, `.cmd`, `.wsf`, `.hta`, `.exe`, `.scr`).
- Menampilkan ringkasan hasil pemindaian yang jelas di terminal (tingkat risiko / temuan).

### Yang Belum Masuk Cakupan (Out-of-Scope untuk Awal)
- Antivirus penuh, *real-time kernel driver*, atau karantina/penghapusan file otomatis.
- Antarmuka grafis (GUI) yang kompleks.
- Dukungan lintas sistem operasi (fokus awal hanya Windows 11).

## 4. Prinsip Keamanan & Etika
- **Read-only by default:** Aplikasi hanya membaca metadata/nama file/atribut seperlunya dan tidak mengubah isi flashdisk.
- **Transparan:** Setiap aturan deteksi harus jelas alasannya agar tidak membingungkan pengguna.

## 5. Rencana Tahapan Pengembangan (Milestone)
- **Milestone 1 — Fondasi Repo:** Struktur folder, `README.md`, dan `PRD.md` tersimpan serta ter-*push* ke GitHub.
- **Milestone 2 — Deteksi Drive:** Skrip mampu mendeteksi *removable drive* di Windows 11 secara *read-only*.
- **Milestone 3 — Aturan Pindai Dasar:** Implementasi cek `autorun.inf`, *double extension*, `.lnk`, dan ekstensi berisiko.
- **Milestone 4 — Laporan & Perapian:** Format output rapi di terminal serta pengujian dengan skenario uji aman.
