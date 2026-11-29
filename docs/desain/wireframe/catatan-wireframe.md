# Catatan wireframe: Teras Pondok Kampuang

Wireframe hitam putih untuk dashboard analitik restoran (DIF61143). Semua nilai berupa placeholder; tidak ada angka hasil analisis.

## Sumber data
Dataset sintetis restoran 4 cabang (1 sampai 14 November 2026): orders, order_items_enriched, menu_cost, inventory, occupancy, feedback, branches.

## Keputusan yang perlu dipastikan
- Peta cabang dipertahankan karena branches memuat latitude dan longitude 4 cabang. Hapus bila dosen menganggap 4 titik belum memadai.
- Filter tanggal dan kategori dinonaktifkan di Inventaris (stok tidak bertanggal). Filter kategori tidak berlaku pada heatmap okupansi.
- Delay Alert tidak menghitung kebutuhan staf karena dataset tidak memuat data staf.

## Daftar frame

1. **Desktop / Overview** (Tampilan awal): Ringkasan kondisi restoran dan daftar peringatan yang perlu ditindak. Peringatan memakai enam aturan dari laporan. Revenue dan menu terlaris dihitung dari order_items_enriched (revenue_item, qty, nama_menu); peta cabang memakai latitude dan longitude di branches. Tombol Lihat detail membuka panel detail peringatan.

2. **Desktop / Operasional** (Tampilan awal): Menjawab kapan dan di mana meja penuh serta di tahap mana pesanan tertahan. Heatmap dari occupancy (zona, jam, meja_terisi, total_meja); histogram dan angka keterlambatan dari orders.waktu_persiapan_menit; box plot dari order_items_enriched.waktu_station_menit per station. Filter kategori tidak berlaku pada heatmap.

3. **Desktop / Inventaris** (Tampilan awal): Menentukan bahan yang perlu dipesan dan bahan yang banyak terbuang. Semua kolom berasal dari inventory (nama_bahan, branch_id, stok_akhir, stok_minimum, satuan, terbuang_14hari, dibeli_14hari, stok_kritis). Data tidak memiliki tanggal, sehingga filter tanggal dan kategori dinonaktifkan.

4. **Desktop / Keuangan & Menu** (Tampilan awal): Menilai apakah menu yang laris juga menguntungkan, dan keluhan pelanggan. Margin dari menu_cost (harga_jual, food_cost, margin_pct, margin_rendah); porsi dari order_items_enriched.qty; rating dan ulasan dari feedback. Ulasan tidak punya tanggal sendiri sehingga mengikuti tanggal pesanan melalui order_id.

5. **Desktop / Overview / Filter aktif** (Filter aktif): Kondisi setelah cabang dan kategori dipilih: nilai filter tampil di kotak dan sebagai tanda Filter aktif, tombol Reset filter menjadi aktif. Filter yang sama berlaku saat pindah halaman.

6. **Desktop / Overview / Data tidak tersedia** (Data tidak tersedia): Kondisi bila kombinasi filter tidak menghasilkan pesanan. Isi halaman diganti pesan dan tombol Reset filter.

7. **Desktop / Overview / Rentang tanggal tidak valid** (Masukan tidak valid): Kondisi bila tanggal akhir lebih awal dari tanggal awal. Kotak tanggal diberi garis tebal dan pesan kesalahan; isi halaman diredam sampai rentang diperbaiki.

8. **Desktop / Overview / Detail peringatan** (Detail informasi): Panel detail dari tombol Lihat detail. Memuat aturan, nilai, rincian per cabang dari orders, dan tautan ke grafik di halaman Operasional.

9. **Desktop / Inventaris / Item dipilih** (Interaksi tabel): Setelah baris bahan dicentang, bilah tindakan menampilkan jumlah item dan mengaktifkan Buat pesanan pengadaan, yang mengunduh draf CSV berisi item terpilih.

10. **Ponsel / Overview** (Tampilan awal): Urutan vertikal: peringatan, indikator, grafik. Navigasi dibuka lewat tombol Menu; filter dibuka lewat tombol Filter.

11. **Ponsel / Operasional** (Tampilan awal): Heatmap, alur proses, dan grafik waktu disusun vertikal. Alur proses menjadi daftar ke bawah.

12. **Ponsel / Inventaris** (Tampilan awal): Tabel lebar bergulir horizontal. Tombol Buat pesanan pengadaan berukuran penuh agar mudah disentuh.

13. **Ponsel / Keuangan & Menu** (Tampilan awal): Grafik sebar di atas, lalu tabel menu margin rendah yang bergulir horizontal, kemudian ulasan.

14. **Ponsel / Menu navigasi terbuka** (Navigasi): Navigasi penuh layar yang dapat ditutup; halaman aktif diberi bingkai tebal.

15. **Ponsel / Filter terbuka** (Filter): Filter muncul sebagai panel dari bawah dengan tombol Reset filter dan Terapkan.

## Berkas
- `png/`: satu gambar per frame.
- `svg/`: satu SVG per frame untuk diimpor ke Figma (File > Place image, atau seret berkas ke kanvas). Teks dari PDF dapat berubah menjadi bentuk vektor.
- `wireframe-dokumentasi.pdf`: satu halaman per frame beserta catatan di luar antarmuka.
- `sumber/`: HTML sumber dan generator.