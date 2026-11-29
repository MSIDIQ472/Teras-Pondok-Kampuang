# Pemeriksaan dataset dan pemetaan ketentuan (Tahap 1 dan 2)

Proyek: Dasbor Analitik Restoran Teras Pondok Kampuang (DIF61143). Semua data pada proyek ini sintetis dan fiktif.

## 1. Ringkasan dataset

Sumber: `tpk/data/raw` (data mentah, tidak diubah) dan `tpk/data/clean` (salinan yang sudah dibersihkan oleh `src/clean_data.py`). Periode 1 sampai 14 November 2026, 4 cabang.

| Berkas bersih | Baris | Kolom | Nilai kosong | Duplikat |
| --- | --- | --- | --- | --- |
| orders | 5.000 | 15 | 5.745 (sah, lihat catatan) | 0 |
| order_items | 14.372 | 6 | 0 | 0 |
| order_items_enriched | 14.372 | 15 | 0 | 0 |
| menu_cost | 30 | 9 | 0 | 0 |
| inventory | 48 | 11 | 0 | 0 |
| tables | 80 | 4 | 0 | 0 |
| branches | 4 | 6 | 0 | 0 |
| feedback | 1.922 | 5 | 0 | 0 |
| occupancy (turunan) | 2.016 | 8 | 0 | 0 |

Catatan nilai kosong: 5.745 sel kosong pada orders berasal dari `table_id`, `jumlah_tamu`, dan `durasi_makan_menit` untuk 1.915 pesanan takeaway dan delivery. Kosong ini sah karena pesanan tersebut tidak memakai meja. Seluruh pesanan dine-in memiliki `table_id`.

Pemeriksaan lain yang dijalankan: rentang `waktu_persiapan_menit` pada data bersih 1,1 sampai 57,0 menit; `total` pesanan sama dengan jumlah `qty x harga_satuan` pada order_items (selisih maksimum 0); semua `order_id` pada feedback ada pada pesanan berstatus Selesai.

## 2. Verifikasi angka laporan terhadap data

Semua angka berikut dihitung ulang dari `data/clean` dan cocok dengan laporan.

| Ukuran | Hasil hitung | Laporan |
| --- | --- | --- |
| Pesanan selesai | 4.805 dari 5.000 | 4.805 |
| Total revenue | Rp497.962.000 | Rp497,96 juta |
| Rata-rata waktu persiapan | 9,71 menit (median 8,6) | 9,7 |
| Pesanan terlambat (> 15 menit) | 13,5% | 13,5% |
| Terlambat pukul 12.00-13.59 / jam lain | 23,8% / 8,7% | 23,8% / 8,7% |
| Profit margin | 37,6% | 37,6% |
| Food waste (segar / kering) | 5,9% (8,6% / 1,9%) | 5,9% (8,6%) |
| Stok kritis | 11 dari 48 (9 Bukittinggi, 2 Payakumbuh) | 11 dari 48, 9 di Bukittinggi |
| Menu margin < 25% | 4 dari 30, 14,1% porsi | sama |
| Okupansi seluruh meja dan jam | 30,8% | 30,8% |
| Okupansi jam puncak (12-13 dan 18-19) | 42,9% | 42,9% |
| Pondok Bukittinggi akhir pekan 12.00-13.59 | 92,9% | 93% |
| Teras hari kerja 12.00-13.59 | 31,6% | 32% |

Definisi okupansi yang cocok dengan laporan: `jumlah meja_terisi dibagi jumlah total_meja`, dijumlahkan pada seluruh baris (berbobot jumlah meja). Rata-rata sederhana kolom `okupansi` memberi 30,1%, sehingga dashboard harus memakai rumus berbobot.

## 3. Masalah kualitas data

Sumber: `reports/cleaning_log.csv`. Semua sudah tertangani pada data bersih.

| Masalah | Ditemukan | Penanganan |
| --- | --- | --- |
| Duplikat baris pesanan | 85 | drop_duplicates |
| Format tidak konsisten (tipe_layanan, branch_id) | 460 | strip, huruf kecil, pemetaan, huruf besar |
| Tipe data salah (tanggal teks, total berformat Rp) | 350 | konversi dua format tanggal, hapus Rp dan titik |
| Outlier waktu persiapan (<= 0 atau > 120 menit) | 30 | dikosongkan lalu diimputasi |
| Nilai kosong waktu persiapan | 130 (termasuk 30 outlier) | median per cabang dan jam |
| Total tidak cocok dengan item | 0 | tidak diperlukan |

## 4. Cakupan filter yang diusulkan

Dataset menentukan apa yang dapat difilter. Keputusan ini mengubah rancangan sehingga bilah filter di desain menampilkan keterangan pada halaman yang terpengaruh.

| Filter | Berlaku pada | Tidak berlaku pada |
| --- | --- | --- |
| Tanggal | orders, order_items, okupansi, ulasan (lewat order_id) | inventory (data snapshot 14 hari tanpa tanggal) |
| Cabang | semua tabel | tidak ada |
| Kategori menu | grafik tingkat item (menu terlaris, margin, scatter); revenue dihitung dari revenue_item; jumlah pesanan dihitung dari pesanan yang memuat minimal satu item kategori terpilih | heatmap okupansi, inventory |
| Jenis bahan (Segar/Kering) | hanya halaman Inventaris, menggantikan kategori | halaman lain |

Dasar keputusan: orders tidak punya kolom kategori, sedangkan inventory tidak punya tanggal. Aturan kategori pada KPI tingkat pesanan mengubah arti KPI saat filter aktif, jadi perlu Anda setujui sebelum implementasi.

## 5. Perbedaan laporan, dataset, dan ketentuan

| No | Perbedaan | Dampak |
| --- | --- | --- |
| 1 | Bab 1.3 menyebut 5 aturan insight, Tabel 7 dan FR-03 menyebut 6 | Desain memakai 6 aturan. Teks Bab 1.3 perlu diubah menjadi 6. |
| 2 | NFR-05 menyebut laptop dan tablet, ketentuan tahap ini meminta desktop dan ponsel, dan persona 1 memakai ponsel | Wireframe dan mockup ponsel dibuat. NFR-05 perlu menyebut ponsel. Tablet tetap ada pada wireframe. |
| 3 | Bab 1.3 menyebut 9 visualisasi (2 kualitatif, 6 kuantitatif, 1 geografis). Desain memuat 12: 2 kualitatif (word cloud, diagram alur), 1 peta, 9 kuantitatif (garis, bar menu, heatmap, histogram, box plot, scatter, bar food waste, bar stok per cabang, distribusi rating) | Pilih satu: ubah angka di Bab 1.3 dan 6.4, atau buang grafik pendukung (bar stok per cabang dan distribusi rating). |
| 4 | Struktur folder Bab 6.2 tidak memuat `tests/` dan `docs/` | Ditambahkan tanpa memindahkan folder yang sudah ada. |
| 5 | Stok tidak punya tanggal, ulasan tidak punya tanggal sendiri | Lihat bagian 4. |

## 6. Hal yang tidak dapat dijawab dataset

- Kebutuhan jumlah staf. Dataset tidak memuat data karyawan, sehingga peringatan Delay Alert hanya menyarankan penambahan staf di station tertentu tanpa jumlah.
- Tren stok dan food waste harian. Inventory hanya satu snapshot 14 hari.
- Okupansi bersumber dari turunan masa pakai meja pada pesanan dine-in, bukan sensor atau pencatatan meja.

## 7. Catatan putaran pemeriksaan desain

Pemeriksaan dilakukan dengan merender setiap papan ke gambar dan memeriksanya secara visual. Kontras warna belum diukur dengan alat, dan belum ada uji pengguna.

Perubahan yang benar-benar dilakukan setelah putaran ini:
1. Logo tidak tampil pada berkas ekspor, jalur gambar diperbaiki.
2. Label cabang pada peta saling menumpuk, aturan peletakan label diubah.
3. Halaman Operasional memiliki ruang kosong besar di bawah heatmap, tata letak diubah: heatmap dan diagram alur ditumpuk di kolom kiri, catatan di kanan.
4. Tab bar ponsel menimpa KPI, diganti posisi statis di akhir layar.
5. Bilah aksi pada Inventaris ponsel menimpa daftar, dipindah ke bawah daftar.
6. Daftar stok diurutkan menurut selisih mutlak antarsatuan berbeda (butir dan kg), diganti rasio stok terhadap minimum.
7. Lencana nomor 1 dan 2 pada wireframe terpotong di tepi, posisinya digeser.
8. Anotasi heatmap bertumpuk pada lebar ponsel, anotasi dipindah ke tepi kanan.
9. Antrean tindakan Overview terlalu panjang dibanding kolom kanan, butir peringatan waspada diringkas dan daftar menu terlaris ditambah menjadi 8.
10. Deretan KPI dengan 2 item meregang selebar halaman, dibatasi lebarnya.
11. Kondisi khusus ditambah: rentang tanggal tidak valid dan filter tidak berlaku.

## 8. Status tahap

| Tahap | Status |
| --- | --- |
| 1 Periksa dataset | Selesai |
| 2 Struktur dashboard | Struktur dan cakupan filter ditentukan, menunggu persetujuan aturan kategori |
| 3 Wireframe | Selesai: desktop (4 halaman), tablet, ponsel (4 halaman dan lembar filter), kondisi khusus |
| 4 Mockup | Selesai: desktop (4 halaman dan kondisi khusus), ponsel (4 halaman dan lembar filter) |
| 5 Prototype klik | Belum dikerjakan |
| 6 Implementasi dashboard | Belum dikerjakan |
| 7 Pengujian | Belum dikerjakan |
| 8 Repositori dan deployment | Belum dikerjakan |
| 9 Dokumentasi | Belum dikerjakan |

Angka pada wireframe dan mockup dihitung dari `data/clean`. Grafik pada desain adalah gambar statis, bukan keluaran dashboard yang sudah berjalan.
