# Teras Pondok Kampuang: Dasbor Analitik Restoran

Proyek akhir Visualisasi Data (DIF61143), Informatika, Universitas Andalas.
Dasbor analitik untuk restoran fiktif Teras Pondok Kampuang (4 cabang di Sumatra Barat) berbasis Streamlit dan Plotly. Data bersifat sintetis, periode 1 sampai 14 November 2026.

## Menjalankan
Butuh Python 3.12 atau lebih baru (versi pustaka di `requirements.txt` sudah diuji dengan Python 3.12).

- Windows: jalankan `run.bat`
- macOS atau Linux: jalankan `./run.sh`

Skrip membuat `.venv`, memasang dependensi, lalu membuka dasbor di http://localhost:8501. Pada pemakaian pertama Streamlit bertanya alamat email di terminal; tekan Enter untuk melewatinya.

`.streamlit/config.toml` memakai `headless = true` agar server tidak menunggu input saat berjalan di Streamlit Community Cloud. Karena itu perintah lokal memakai `--server.headless false` supaya peramban tetap terbuka otomatis.
Cara manual:

```
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app/main.py --server.headless false
```

Di VS Code: buka folder ini, pilih interpreter `.venv`, lalu tekan F5 ("Jalankan dashboard (Streamlit)").

## Tes
```
python -m pip install -r requirements-dev.txt
python -m pytest -q
```
`requirements.txt` hanya berisi pustaka yang dibutuhkan dasbor saat berjalan. `requirements-dev.txt` menambahkan pytest, jupyter, dan nbconvert.
Tes membandingkan KPI dasbor dengan hitungan langsung dari CSV, memeriksa filter, dan memastikan seluruh halaman dapat dimuat pada mode terang dan gelap.

## Fitur
- Empat halaman: Overview, Operasional, Inventaris, Keuangan & Menu.
- Filter tanggal, cabang, dan kategori menu yang berlaku di semua halaman, dengan tombol Atur ulang filter.
- Tujuh KPI dengan target dan status, enam aturan peringatan bisnis, dan unduhan CSV mengikuti filter aktif.
- Mode terang dan gelap (tombol di sidebar). Di ponsel, sidebar dibuka lewat tombol Menu.

## Struktur
| Folder | Isi |
|---|---|
| `app/main.py` | Antarmuka Streamlit |
| `src/` | Pemuatan data, filter, KPI (`metrics.py`), aturan peringatan (`alerts.py`), grafik, tema |
| `data/raw`, `data/clean` | Data mentah (tidak diubah) dan data bersih yang dibaca dasbor |
| `notebooks/01_pembersihan_data.ipynb` | Pemeriksaan dan pembersihan data mentah langkah demi langkah, divalidasi terhadap `data/clean` (butuh `requirements-dev.txt`) |
| `tests/` | Tes KPI, filter, dan aplikasi |
| `docs/desain/wireframe` | Wireframe hitam putih: PNG, SVG (untuk Figma), PDF, dan catatan |
| `docs/desain/mockup` | Mockup berwarna: desktop terang, desktop gelap, ponsel |
| `docs/` | Catatan pemeriksaan dataset |
| `assets/` | Logo (`logo.png` transparan, `logo-sidebar.png` versi krem untuk sidebar) |
| `.vscode/`, `.streamlit/` | Konfigurasi VS Code dan tema Streamlit |

## Cakupan filter
- Tanggal: pesanan, item, okupansi, ulasan. Tidak berlaku pada stok.
- Cabang: semua data.
- Kategori menu: item dan menu; pesanan dihitung bila memuat minimal satu item kategori terpilih. Tidak berlaku pada okupansi dan stok.

## Keterbatasan data
- Data stok berupa ringkasan 14 hari tanpa tanggal.
- Ulasan tidak punya tanggal sendiri; tanggal diambil dari pesanan melalui `order_id`.
- Okupansi adalah data turunan, bukan hasil sensor.
- Tidak ada data staf, sehingga Delay Alert hanya menyarankan penambahan staf tanpa jumlah.
- Peta cabang memakai OpenStreetMap dan membutuhkan koneksi internet.

## Deploy ke Streamlit Community Cloud
Repo: https://github.com/MSIDIQ472/Teras-Pondok-Kampuang (cabang `main`).

1. Buka https://share.streamlit.io lalu masuk dengan akun GitHub pemilik repo.
2. Pilih **Create app**, lalu **Deploy a public app from GitHub**.
3. Isi: Repository `MSIDIQ472/Teras-Pondok-Kampuang`, Branch `main`, Main file path `app/main.py`.
4. Buka **Advanced settings** dan pilih Python **3.12**. Dasbor tidak memakai secrets, jadi kolom secrets dibiarkan kosong.
5. Opsional: isi App URL, misalnya `teras-pondok-kampuang`.
6. Tekan **Deploy**. Streamlit Cloud memasang paket dari `requirements.txt` lalu menjalankan dasbor.

Setiap push ke `main` akan memperbarui aplikasi secara otomatis. Data dibaca dari `data/clean` di repo, sehingga tidak perlu basis data. Peta memakai ubin OpenStreetMap dan membutuhkan koneksi internet di sisi pengguna.
