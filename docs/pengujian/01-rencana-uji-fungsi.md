# Rencana Uji Fungsi Dasbor Teras Pondok Kampuang

Dokumen ini berisi kasus uji fungsi (black box) untuk dasbor. Kolom **Hasil aktual** dan **Status** sengaja dikosongkan dan diisi oleh penguji saat pengujian dijalankan.

## 1. Lingkup dan lingkungan

| Butir | Isi |
| --- | --- |
| Aplikasi | Dasbor Streamlit, `app/main.py` |
| Versi kode | (isi hash commit yang diuji, `git log -1 --format=%h`) |
| Data | `data/clean`, periode 1 sampai 14 November 2026, data sintetis |
| Lingkungan desktop | (isi peramban dan versinya, sistem operasi, lebar layar) |
| Lingkungan ponsel | (isi perangkat atau mode emulasi, lebar layar, peramban) |
| Alamat yang diuji | (isi: lokal `http://localhost:8501` atau URL Streamlit Community Cloud) |
| Penguji | |
| Tanggal uji | |

Selain uji manual ini, repo memuat tes otomatis (`python -m pytest -q`). Tes otomatis tidak menggantikan uji manual karena tidak memeriksa tampilan di peramban.

**Kondisi awal setiap kasus**, kecuali disebut lain: buka dasbor di tab baru, filter dalam keadaan bawaan (1 sampai 14 November 2026, 4 cabang, 8 kategori), mode terang, halaman Overview.

**Status**: tulis `Lulus`, `Gagal`, atau `Tidak diuji`. Untuk `Gagal`, catat nomor kasus di bagian 4.

## 2. Kasus uji

### 2.1 Navigasi dan tampilan umum

| ID | Fitur | Langkah | Hasil yang diharapkan | Hasil aktual | Status |
| --- | --- | --- | --- | --- | --- |
| UF-01 | Memuat dasbor | Buka alamat dasbor | Halaman Overview tampil tanpa pesan galat. Bilah atas menampilkan "Menampilkan 01 Nov - 14 Nov 2026 · 4 cabang · 8 kategori · data fiktif" | | |
| UF-02 | Navigasi halaman | Klik Operasional, Inventaris, Keuangan & Menu, lalu Overview di sidebar | Judul halaman berganti sesuai menu yang diklik dan menu aktif diberi latar putih | | |
| UF-03 | Mode gelap | Aktifkan "Mode gelap" lalu buka keempat halaman | Latar dan grafik berganti ke warna gelap, semua teks tetap terbaca | | |
| UF-04 | Mode gelap kembali terang | Matikan "Mode gelap" | Tampilan kembali ke warna terang tanpa memuat ulang halaman | | |
| UF-05 | Filter bertahan antarhalaman | Pilih cabang Padang saja, lalu pindah ke Operasional | Bilah atas di Operasional menampilkan "1 cabang" | | |

### 2.2 Filter

| ID | Fitur | Langkah | Hasil yang diharapkan | Hasil aktual | Status |
| --- | --- | --- | --- | --- | --- |
| UF-06 | Filter tanggal | Ubah tanggal menjadi 03/11/2026 sampai 05/11/2026 | Bilah atas menampilkan "03 Nov - 05 Nov 2026". Grafik Revenue harian hanya memuat 3 tanggal | | |
| UF-07 | Filter cabang | Buka "Cabang", sisakan Bukittinggi | KPI dan grafik berubah. Keterangan di bawah filter menampilkan "1 dari 4 cabang" | | |
| UF-08 | Expander tetap terbuka | Buka "Cabang", hapus dua cabang satu per satu | Expander tetap terbuka setelah setiap penghapusan | | |
| UF-09 | Filter kategori | Buka "Kategori menu", sisakan Minuman | Menu terlaris hanya berisi menu Minuman. Total Revenue turun | | |
| UF-10 | Atur ulang filter | Ubah tanggal, cabang, dan kategori, lalu klik "Atur ulang filter" di sidebar | Filter kembali ke 1 sampai 14 November 2026, 4 cabang, 8 kategori | | |
| UF-11 | Cabang kosong | Hapus semua cabang | Isi halaman diganti kotak "Data tidak tersedia" dengan tombol "Atur ulang filter". Tombol Unduh CSV nonaktif | | |
| UF-12 | Atur ulang dari kotak kosong | Lanjutan UF-11, klik "Atur ulang filter" di dalam kotak | Isi halaman tampil kembali dengan 4 cabang | | |
| UF-13 | Kategori kosong | Hapus semua kategori | Kotak "Data tidak tersedia" tampil seperti UF-11 | | |
| UF-14 | Tanggal belum lengkap | Buka kalender, klik satu tanggal saja, lalu tutup kalender | Pesan tebal "Rentang tanggal belum lengkap. Pilih tanggal akhir." muncul di bawah kotak tanggal. Isi halaman diganti kotak "Rentang tanggal belum lengkap". Tombol Unduh CSV nonaktif | | |
| UF-15 | Tanggal dilengkapi | Lanjutan UF-14, pilih tanggal akhir | Isi halaman tampil kembali sesuai rentang baru | | |
| UF-16 | Cakupan filter di Inventaris | Buka Inventaris, ubah tanggal ke 01/11/2026 sampai 02/11/2026 | Angka stok kritis tetap "11 dari 48" karena stok tidak bertanggal. Keterangan cakupan filter tampil di atas KPI | | |

### 2.3 Overview

| ID | Fitur | Langkah | Hasil yang diharapkan | Hasil aktual | Status |
| --- | --- | --- | --- | --- | --- |
| UF-17 | KPI data penuh | Lihat Ringkasan KPI dengan filter bawaan | Total Revenue Rp497,96 jt; Total Orders 4.805; Avg. Preparation Time 9,7 mnt; Delayed Orders 13,5%; Occupancy Rate 30,8%; Profit Margin 37,6%; Food Waste 5,9% | | |
| UF-18 | Status KPI | Lihat baris status di setiap KPI | Delayed Orders dan Food Waste "Di luar target"; Avg. Preparation Time, Occupancy Rate, Profit Margin "Mendekati"; Revenue dan Orders "Dipantau" | | |
| UF-19 | Antrean tindakan | Lihat bagian Antrean tindakan dengan filter bawaan | Keterangan "6 aturan aktif dari 6". Enam kartu: Delay, Critical Stock, Low Margin, Peak Capacity, Underused Zone, Waste | | |
| UF-20 | Aturan mengikuti filter | Ubah tanggal ke 02/11/2026 sampai 06/11/2026 (hari kerja) | Kartu Peak Capacity Alert tidak tampil karena tidak ada akhir pekan dalam rentang | | |
| UF-21 | Lihat detail | Klik "Lihat detail" pada Peak Capacity Alert | Dialog terbuka berisi aturan, nilai "92,9% (Bukittinggi)" dan "90%", tabel 4 cabang dengan Bukittinggi "Ya" pada kolom Di luar batas, dan tindakan yang disarankan | | |
| UF-22 | Tautan ke halaman terkait | Di dialog UF-21, klik "Lihat grafik di Operasional" | Dialog tertutup dan halaman Operasional terbuka | | |
| UF-23 | Tutup dialog | Buka detail Waste Alert, klik "Tutup" | Dialog tertutup, halaman tetap Overview | | |
| UF-24 | Detail mengikuti filter | Pilih cabang Bukittinggi saja, buka detail Delay Alert | Tabel rincian hanya berisi baris Bukittinggi | | |
| UF-25 | Revenue harian per cabang | Pilih "Per cabang" di atas grafik Revenue harian | Grafik menampilkan satu garis per cabang dengan legenda nama kota | | |
| UF-26 | Peta dan daftar revenue cabang | Arahkan kursor ke titik cabang di peta | Keterangan hover menampilkan nama kota dan revenue. Daftar di bawah peta memuat 4 cabang, Bukittinggi tertinggi | | |
| UF-27 | Unduh CSV pesanan | Klik "Unduh CSV" | Berkas `pesanan_terfilter.csv` terunduh dan berisi 4.805 baris data pesanan selesai | | |

### 2.4 Operasional

| ID | Fitur | Langkah | Hasil yang diharapkan | Hasil aktual | Status |
| --- | --- | --- | --- | --- | --- |
| UF-28 | Heatmap okupansi | Buka Operasional | Heatmap 3 zona x 12 jam (10 sampai 21) dengan persentase di setiap sel | | |
| UF-29 | Diagram alur | Lihat Alur proses pesanan | Enam tahap dari "Pesanan masuk" sampai "Dibayar", tahap Dapur disorot, dan catatan "Hambatan: Gorengan & Bakar rata-rata 9,8 menit" | | |
| UF-30 | Histogram waktu persiapan | Lihat Sebaran waktu persiapan | Batang 15-20 menit ke atas berwarna merah | | |
| UF-31 | Angka keterlambatan | Lihat Pesanan terlambat | 13,5% keseluruhan; 23,8% pada 12.00-13.59; 8,7% pada jam lain | | |

### 2.5 Inventaris

| ID | Fitur | Langkah | Hasil yang diharapkan | Hasil aktual | Status |
| --- | --- | --- | --- | --- | --- |
| UF-32 | Daftar bahan kritis | Buka Inventaris | Tabel berisi 11 bahan di bawah stok minimum, diurutkan dari rasio stok terkecil | | |
| UF-33 | Pilih bahan | Centang dua bahan tambahan | Keterangan jumlah item dipilih bertambah 2 | | |
| UF-34 | Draf pesanan pengadaan | Klik "Buat pesanan pengadaan (unduh draf CSV)" | Berkas `draf_pesanan_pengadaan.csv` terunduh berisi bahan yang dicentang saja | | |
| UF-35 | Tidak ada item dipilih | Hapus semua centang | Tombol draf pesanan nonaktif | | |
| UF-36 | Centang tidak berpindah | Centang satu bahan, ganti filter cabang, lalu kembalikan | Centang tidak berpindah ke bahan lain | | |

### 2.6 Keuangan & Menu

| ID | Fitur | Langkah | Hasil yang diharapkan | Hasil aktual | Status |
| --- | --- | --- | --- | --- | --- |
| UF-37 | KPI keuangan | Buka Keuangan & Menu | Profit Margin 37,6%; Menu margin < 25% "4 dari 30" dengan 14,1% porsi terjual | | |
| UF-38 | Scatter dan tabel margin | Arahkan kursor ke titik merah di scatter | Hover menampilkan nama menu. Tabel di sebelahnya memuat 4 menu yang sama | | |
| UF-39 | Unduh daftar menu | Klik "Tinjau harga: unduh daftar menu (CSV)" | Berkas `menu_margin_rendah.csv` terunduh berisi 4 menu | | |
| UF-40 | Ulasan | Lihat word cloud, distribusi rating, dan keluhan terbanyak | Rating 1 sampai 5 tampil semua. Daftar keluhan menampilkan 4 keluhan beserta jumlah ulasan | | |

### 2.7 Tampilan ponsel (lebar 390 px)

| ID | Fitur | Langkah | Hasil yang diharapkan | Hasil aktual | Status |
| --- | --- | --- | --- | --- | --- |
| UF-41 | Tombol Menu | Buka dasbor di ponsel | Sidebar tertutup. Tombol "☰ Menu" di kiri atas membuka sidebar | | |
| UF-42 | Tanpa gulir samping | Gulir setiap halaman dari atas ke bawah | Halaman tidak bergeser ke samping | | |
| UF-43 | Tabel lebar | Di Inventaris, geser tabel bahan ke kiri | Tabel dapat digulir horizontal dan kolom kanan terlihat | | |
| UF-44 | Diagram alur ponsel | Buka Operasional | Alur proses tersusun ke bawah, teks tidak terpotong | | |
| UF-45 | Kartu dan dialog ponsel | Di Overview, klik "Lihat detail" pada salah satu kartu | Kartu tersusun satu kolom. Dialog detail memenuhi layar dan dapat ditutup | | |
| UF-46 | Teks terpotong | Periksa label grafik di keempat halaman, mode terang dan gelap | Tidak ada label atau angka yang terpotong | | |

## 3. Ringkasan hasil

| Butir | Jumlah |
| --- | --- |
| Kasus diuji | |
| Lulus | |
| Gagal | |
| Tidak diuji | |

## 4. Catatan kegagalan

| ID kasus | Uraian masalah | Langkah untuk mengulang | Tangkapan layar (nama berkas) | Tindak lanjut |
| --- | --- | --- | --- | --- |
| | | | | |
| | | | | |
| | | | | |
