# Daftar Penyesuaian Laporan dengan Hasil Implementasi

Dokumen ini hanya mendaftar bagian laporan yang perlu disesuaikan, alasannya, dan usulan perubahannya. Isi laporan tidak ditulis ulang di sini.

**Keterbatasan dokumen ini.** Berkas laporan tidak ada di repo, sehingga nomor subbab di Bab V sampai IX belum dapat dipastikan. Rujukan bagian yang ditulis pasti hanya yang sudah disebut di `docs/01-pemeriksaan-dataset-dan-pemetaan.md` (Bab 1.3, Bab 6.2, Bab 6.4, Tabel 6, Tabel 7, FR-03, NFR-05). Kolom **Bagian laporan** yang bertanda "(cocokkan)" perlu diisi setelah laporan diperiksa.

Kode versi acuan: commit `6ea2f66` di cabang `main`.

## 1. Ringkasan prioritas

| Prioritas | Butir | Alasan singkat |
| --- | --- | --- |
| Tinggi | P-01 Jumlah visualisasi | Angka di laporan (9) berbeda dengan aplikasi (13) |
| Tinggi | P-02 Jumlah aturan peringatan | Bab 1.3 menyebut 5, aplikasi menjalankan 6 |
| Tinggi | P-12 Hasil pengujian | Bab pengujian harus memuat hasil nyata, bukan rencana |
| Sedang | P-03 sampai P-11 | Detail rancangan berubah saat implementasi |
| Rendah | P-13 sampai P-16 | Lingkungan, struktur folder, dan lampiran |

## 2. Daftar penyesuaian

| ID | Bagian laporan | Yang tertulis atau yang mungkin tertulis | Hasil implementasi (dapat diperiksa di repo) | Usulan perubahan |
| --- | --- | --- | --- | --- |
| P-01 | Bab 1.3, Bab 6.4, dan bab yang mendaftar visualisasi (cocokkan) | 9 visualisasi: 2 kualitatif, 6 kuantitatif, 1 geografis | 13 grafik: 2 kualitatif (word cloud, diagram alur), 1 geografis (peta titik), 10 kuantitatif (garis revenue harian, bar menu terlaris, heatmap okupansi, histogram waktu persiapan, box plot station, bar food waste, bar stok kritis per cabang, bar bahan paling mendekati habis, scatter margin dan porsi, bar distribusi rating). Ditambah 4 tabel atau daftar (tabel kerja stok, tabel menu margin rendah, daftar keluhan, daftar revenue per cabang) dan 1 angka ringkas pesanan terlambat | Ubah angka menjadi 13 dengan rincian di samping, atau hapus grafik pendukung bila tetap ingin 9. Grafik "Bahan paling mendekati habis" belum ada di hitungan desain sebelumnya (12) |
| P-02 | Bab 1.3; cocokkan juga dengan Tabel 7 dan FR-03 | Bab 1.3: 5 aturan insight; Tabel 7 dan FR-03: 6 aturan | 6 aturan aktif: Delay, Critical Stock, Low Margin, Peak Capacity, Underused Zone, Waste. Teks aturan ada di `RULES` pada `src/alerts.py` | Samakan Bab 1.3 menjadi 6 aturan. Periksa ambang di Tabel 7 sama dengan aplikasi: terlambat > 10%, stok akhir < minimum, margin < 25%, Pondok > 90% akhir pekan 12.00-13.59, Teras < 40% hari kerja 12.00-13.59, food waste > 5% |
| P-03 | Tabel 6 (KPI) | Target KPI | 7 KPI dengan target dan status. Ada status "Mendekati" dengan batas tambahan: waktu persiapan 8 sampai 10 menit, okupansi 30% sampai 40%, profit margin 36% sampai 40% (`src/metrics.py`). Revenue dan Orders berstatus "Dipantau" karena target +10% butuh periode pembanding yang tidak ada di dataset | Tambahkan batas "Mendekati" ke Tabel 6 atau ke penjelasan KPI. Jelaskan mengapa Revenue dan Orders tidak diberi status tercapai atau tidak |
| P-04 | Definisi okupansi (cocokkan) | Okupansi | Dasbor memakai rumus berbobot: jumlah meja terisi dibagi jumlah total meja (30,8%), bukan rata-rata kolom okupansi (30,1%) | Tulis rumus berbobot secara eksplisit agar angka 30,8% dapat ditelusuri |
| P-05 | Rancangan filter (cocokkan) | Cakupan filter | Tanggal tidak berlaku pada stok. Kategori tidak berlaku pada okupansi dan stok. Pesanan dihitung bila memuat minimal satu item kategori terpilih. Keterangan cakupan tampil di halaman Operasional dan Inventaris | Masukkan aturan cakupan filter. Di `docs/01` aturan kategori masih berstatus "menunggu persetujuan"; tuliskan keputusan akhirnya |
| P-06 | Rancangan antarmuka, kondisi khusus (cocokkan) | Wireframe 06 dan 07 | Kotak "Data tidak tersedia" dengan tombol Atur ulang filter, dan kotak "Rentang tanggal belum lengkap" dengan pesan di bawah kotak tanggal. Pemilih tanggal Streamlit tidak bisa menghasilkan tanggal akhir sebelum tanggal awal, jadi kondisi yang muncul di aplikasi adalah tanggal akhir belum dipilih | Sesuaikan uraian frame 07: pesan kesalahan di aplikasi adalah "Rentang tanggal belum lengkap", bukan "Tanggal akhir harus sama dengan atau setelah tanggal awal" |
| P-07 | Rancangan antarmuka, detail peringatan (cocokkan) | Wireframe 08: panel di sisi kanan | Detail tampil sebagai dialog di atas halaman (`st.dialog`), karena Streamlit tidak punya komponen panel samping. Isi sama dengan wireframe: aturan, dua nilai, rincian per cabang, tindakan, tombol ke halaman terkait, tombol Tutup | Sebutkan bahwa panel diimplementasikan sebagai dialog dan alasannya |
| P-08 | Uraian visualisasi diagram alur (PB-12) (cocokkan) | Diagram alur | Dibuat dengan HTML dan CSS, bukan Plotly, agar tersusun mendatar di desktop dan ke bawah di ponsel | Sesuaikan uraian teknik pembuatan bila laporan menyebut Plotly |
| P-09 | Uraian peta (PB-01) (cocokkan) | Peta titik berlabel | Peta tanpa label teks karena peta menyembunyikan label yang bertabrakan dengan nama kota bawaan. Nilai revenue per cabang tampil sebagai daftar di bawah peta dan saat kursor diarahkan ke titik | Sesuaikan uraian dan tangkapan layar peta |
| P-10 | Uraian keluhan pelanggan (PB-11) (cocokkan) | Tabel keluhan | Daftar keluhan dengan jumlah ulasan, bukan tabel, agar tidak terpotong di ponsel | Sesuaikan istilah dan tangkapan layar |
| P-11 | NFR-05 | Laptop dan tablet | Tampilan diperiksa di desktop 1440 px dan ponsel 390 px, mode terang dan gelap. Tablet belum diperiksa | Ubah NFR-05 menjadi desktop dan ponsel, atau tambahkan ponsel. Jangan menyatakan tablet sudah diuji |
| P-12 | Bab pengujian (cocokkan) | Rencana atau hasil pengujian | Tes otomatis: 39 tes lulus (`python -m pytest -q`). Uji fungsi: 46 kasus di `docs/pengujian/01-rencana-uji-fungsi.md`, belum dijalankan. Uji pengguna: instrumen di `docs/pengujian/02-instrumen-uji-pengguna.md`, belum ada peserta | Isi dengan hasil nyata setelah uji fungsi dan uji pengguna dijalankan. Pisahkan tes otomatis dari uji fungsi manual. Jangan menulis skor SUS atau tingkat keberhasilan sebelum ada data |
| P-13 | Bab implementasi, lingkungan dan pustaka (cocokkan) | Versi Python dan pustaka | Python 3.12. Pustaka saat berjalan: streamlit, plotly, pandas, numpy, wordcloud, matplotlib. Seaborn tidak dipakai dan sudah dihapus dari `requirements.txt`. Pytest, jupyter, nbconvert ada di `requirements-dev.txt` | Perbarui daftar pustaka dan versi Python. Hapus seaborn bila disebut |
| P-14 | Bab 6.2 (struktur folder) | Tidak memuat `tests/`, `docs/`, `notebooks/` | Struktur lengkap ada di tabel Struktur pada `README.md` | Tambahkan `tests/`, `docs/`, dan `notebooks/` |
| P-15 | Bab pembersihan data (cocokkan) | Langkah pembersihan | Notebook `notebooks/01_pembersihan_data.ipynb` mengulang langkah `src/clean_data.py` dan hasilnya identik byte per byte dengan `data/clean` untuk 9 tabel. Jumlah per langkah cocok dengan `reports/cleaning_log.csv` | Rujuk notebook sebagai bukti pembersihan dapat diulang |
| P-16 | Bab deployment (cocokkan) | Alamat aplikasi | Repo publik di GitHub. Langkah deploy ada di README. Deploy ke Streamlit Community Cloud belum dilakukan saat dokumen ini dibuat | Isi URL aplikasi setelah deploy, dan tangkapan layar dari URL tersebut |
| P-17 | Lampiran atau pernyataan penggunaan AI (bila diminta) | | `docs/catatan-penggunaan-ai.md` | Lampirkan atau rujuk catatan tersebut setelah bagian 4-nya diisi |

## 3. Yang perlu dicocokkan setelah laporan tersedia

1. Isi kolom **Bagian laporan** untuk butir yang bertanda "(cocokkan)".
2. Periksa setiap angka di Bab V sampai IX terhadap dasbor dengan filter bawaan. Angka acuan: revenue Rp497,96 jt, 4.805 pesanan, waktu persiapan 9,7 menit, terlambat 13,5%, okupansi 30,8%, profit margin 37,6%, food waste 5,9%, stok kritis 11 dari 48, menu margin < 25% 4 dari 30.
3. Ganti tangkapan layar yang dibuat sebelum perubahan 29 sampai 30 November 2026, karena tampilan kartu peringatan, diagram alur, peta, dan daftar keluhan sudah berubah.
