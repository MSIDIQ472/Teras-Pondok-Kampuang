# Catatan Penggunaan AI

Dokumen ini mencatat bagian proyek yang dikerjakan dengan bantuan AI dan bagian yang diputuskan atau diperiksa sendiri oleh pemilik proyek.

## 1. Alat dan cakupan catatan

| Butir | Isi |
| --- | --- |
| Alat | Claude Code (asisten pemrograman berbasis AI dari Anthropic), dijalankan di VS Code |
| Periode yang tercatat | 29 sampai 30 November 2026 |
| Cara kerja | Pemilik memberi instruksi tertulis. AI membaca berkas, menjalankan perintah di terminal (pytest, Streamlit, git), menulis kode dan dokumen, lalu melaporkan hasil. Push ke GitHub hanya dilakukan setelah pemilik menyetujui |

Catatan pada bagian 2 dan 3 hanya mencakup sesi di atas. Pekerjaan sebelum sesi ini (pembuatan dataset sintetis, pemeriksaan dataset, wireframe, mockup, dan versi awal dasbor) tidak tercatat di sini dan perlu diisi sendiri oleh pemilik pada bagian 4.

## 2. Yang dikerjakan dengan bantuan AI pada sesi ini

| No | Pekerjaan | Yang dilakukan AI | Berkas terkait |
| --- | --- | --- | --- |
| 1 | Tinjauan kode | Membaca kode, menguji dugaan bug dengan skrip, melaporkan temuan, lalu memperbaiki bug kecil: batas 15 menit pada histogram, nilai hover peta, tema grafik yang bisa bocor antar sesi pengguna, diagram alur di mode gelap, Waste Alert dengan satu bahan, parameter Streamlit yang usang, key tabel stok, expander filter yang menutup sendiri | `app/main.py`, `src/charts.py`, `src/alerts.py`, `src/metrics.py` |
| 2 | Kondisi khusus | Menambahkan tampilan "Data tidak tersedia" dan "Rentang tanggal belum lengkap" mengikuti wireframe 06 dan 07 | `app/main.py` |
| 3 | Tampilan desktop dan ponsel | Mengambil screenshot 16 kombinasi tampilan dengan Playwright, mengukur gulir horizontal dan teks terpotong, lalu memperbaiki label grafik, diagram alur, daftar keluhan, dan daftar revenue cabang | `app/main.py`, `src/charts.py` |
| 4 | Detail peringatan | Membuat dialog "Lihat detail" berisi aturan, nilai, rincian per cabang, tindakan, dan tautan halaman | `src/alerts.py`, `app/main.py` |
| 5 | Tes otomatis | Menulis 28 tes baru (dari 11 menjadi 39) untuk setiap perbaikan dan fitur | `tests/test_perbaikan.py`, `tests/test_detail_peringatan.py`, `tests/test_app.py` |
| 6 | Notebook pembersihan data | Menyusun ulang langkah `src/clean_data.py` per sel, menjalankan notebook, dan membandingkan hasilnya dengan `data/clean` | `notebooks/01_pembersihan_data.ipynb`, `requirements-dev.txt` |
| 7 | Dokumen pengujian | Menyusun rencana uji fungsi (46 kasus) dan instrumen uji pengguna dengan kolom hasil kosong | `docs/pengujian/` |
| 8 | Persiapan deploy | Merapikan `requirements.txt`, menguji instalasi di environment bersih, menulis langkah deploy di README | `requirements.txt`, `requirements-dev.txt`, `README.md` |
| 9 | Git dan GitHub | Membuat repo lokal, memindai berkas dari rahasia sebelum commit, membuat commit atas nama pemilik, dan push setelah disetujui | `.gitignore` |

Hal yang **tidak** dikerjakan AI: AI tidak membuat atau mengubah data di `data/raw` dan `data/clean`, tidak mengisi hasil uji, tidak membuat tanggapan responden, dan tidak melakukan deploy ke Streamlit Community Cloud.

## 3. Yang diputuskan pemilik pada sesi ini

| No | Keputusan | Pilihan pemilik |
| --- | --- | --- |
| 1 | Urutan dan isi pekerjaan | Tujuh langkah kerja beserta aturannya ditentukan pemilik di awal sesi |
| 2 | Perilaku saat tanggal belum lengkap | Mengikuti wireframe 07 (isi halaman diredam) |
| 3 | Identitas git | Nama MSIDIQ472 dan email noreply GitHub milik pemilik |
| 4 | Isi commit awal | Dibuat setelah notebook pembersihan data selesai |
| 5 | Penggabungan dengan repo GitHub yang sudah berisi "Initial commit" | Rebase lokal, tanpa force push |
| 6 | Push ke GitHub | Disetujui per tahap oleh pemilik |
| 7 | Deploy | Dilakukan pemilik sendiri di Streamlit Community Cloud |

## 4. Diisi pemilik proyek

**Pekerjaan sebelum sesi ini**

| Pekerjaan | Memakai AI? (ya / tidak / sebagian) | Bagian yang dibantu AI | Yang dikerjakan atau diperiksa sendiri |
| --- | --- | --- | --- |
| Pembuatan dataset sintetis (`src/generate_data.py`) | | | |
| Pembersihan data (`src/clean_data.py`) | | | |
| Pemeriksaan dataset dan pemetaan ketentuan | | | |
| Wireframe | | | |
| Mockup | | | |
| Versi awal dasbor | | | |
| Penulisan laporan | | | |

**Pemeriksaan yang dilakukan sendiri atas hasil sesi ini**

| Pemeriksaan | Sudah? (ya / belum) | Catatan |
| --- | --- | --- |
| Membaca dan memahami perubahan kode di setiap commit | | |
| Menjalankan `python -m pytest -q` sendiri | | |
| Menjalankan dasbor dan mencoba setiap halaman | | |
| Menjalankan notebook pembersihan data sendiri | | |
| Mencocokkan angka dasbor dengan angka di laporan | | |
| Memeriksa tampilan di ponsel sungguhan | | |
| Memeriksa dasbor setelah deploy | | |
| Menjalankan uji fungsi dan uji pengguna dengan peserta nyata | | |
