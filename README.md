# Teras Pondok Kampuang: Dasbor Analitik Restoran

Proyek akhir Visualisasi Data (DIF61143), Informatika, Universitas Andalas.
Dasbor analitik untuk restoran fiktif Teras Pondok Kampuang (4 cabang di Sumatra Barat) berbasis Streamlit dan Plotly. Data bersifat sintetis, periode 1 sampai 14 November 2026.

## Menjalankan
Butuh Python 3.10 atau lebih baru.

- Windows: jalankan `run.bat`
- macOS atau Linux: jalankan `./run.sh`

Skrip membuat `.venv`, memasang dependensi, lalu membuka dasbor di http://localhost:8501.
Cara manual:

```
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app/main.py
```

Di VS Code: buka folder ini, pilih interpreter `.venv`, lalu tekan F5 ("Jalankan dashboard (Streamlit)").

## Tes
```
python -m pytest -q
```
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
