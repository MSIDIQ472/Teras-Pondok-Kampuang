"""
generate_data.py
Membuat dataset sintetis Teras Pondok Kampuang (4 cabang, 14 hari).

Keluaran (data/raw/): branches, tables, menu_cost, orders, order_items,
inventory, feedback. Data "raw" sengaja diberi masalah kualitas data
(nilai kosong, duplikat, tipe salah, outlier, format tidak konsisten)
agar tahap pembersihan (Bab IV.4) dapat didemonstrasikan.

Jalankan: python src/generate_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

START = pd.Timestamp("2026-11-01")   # Minggu
N_DAYS = 14
N_ORDERS = 5000
LATE_LIMIT = 15  # menit

# ---------------------------------------------------------------- branches
branches = pd.DataFrame(
    [
        ["BR01", "Teras Pondok Kampuang Padang", "Padang", -0.9436, 100.3517, 20],
        ["BR02", "Teras Pondok Kampuang Bukittinggi", "Bukittinggi", -0.3055, 100.3692, 20],
        ["BR03", "Teras Pondok Kampuang Padang Panjang", "Padang Panjang", -0.4655, 100.4000, 20],
        ["BR04", "Teras Pondok Kampuang Payakumbuh", "Payakumbuh", -0.2299, 100.6331, 20],
    ],
    columns=["branch_id", "nama_cabang", "kota", "latitude", "longitude", "jumlah_meja"],
)
BR_IDS = branches["branch_id"].tolist()

# ------------------------------------------------------------------ tables
ZONES = [("Teras", 8, 4), ("Pondok", 7, 8), ("Lesehan", 5, 10)]  # zona, jumlah, kapasitas
rows = []
for b in BR_IDS:
    n = 1
    for zona, jumlah, kap in ZONES:
        for _ in range(jumlah):
            rows.append([f"{b}-T{n:02d}", b, zona, kap])
            n += 1
tables = pd.DataFrame(rows, columns=["table_id", "branch_id", "zona", "kapasitas"])

# --------------------------------------------------------------------- menu
S_GR, S_GB, S_SL, S_MD = "Gulai & Rendang", "Gorengan & Bakar", "Sambal & Lauk", "Minuman & Dessert"
menu_rows = [
    # nama, kategori, station, harga_jual, food_cost, bobot_populer
    ("Rendang Daging", "Makanan Utama", S_GR, 35000, 21000, 9),
    ("Rendang Porsi Besar", "Makanan Utama", S_GR, 58000, 45000, 6),
    ("Gulai Ikan", "Makanan Utama", S_GR, 32000, 19000, 5),
    ("Gulai Kambing", "Makanan Utama", S_GR, 45000, 30000, 3),
    ("Gulai Tunjang", "Makanan Utama", S_GR, 38000, 26000, 3),
    ("Gulai Cubadak", "Lauk", S_GR, 22000, 11000, 3),
    ("Kalio Ayam", "Makanan Utama", S_GR, 30000, 17000, 4),
    ("Gulai Telur", "Lauk", S_GR, 18000, 9500, 3),
    ("Ayam Pop", "Makanan Utama", S_GB, 30000, 18000, 9),
    ("Ayam Goreng Lado Hijau", "Makanan Utama", S_GB, 28000, 17000, 6),
    ("Dendeng Balado", "Makanan Utama", S_GB, 40000, 30500, 7),
    ("Sate Padang", "Sate dan Bakar", S_GB, 30000, 17000, 6),
    ("Ikan Bakar Sambal", "Sate dan Bakar", S_GB, 45000, 32000, 3),
    ("Perkedel", "Gorengan", S_GB, 8000, 3000, 4),
    ("Tahu Tempe Goreng", "Gorengan", S_GB, 9000, 3500, 3),
    ("Itik Lado Mudo", "Makanan Utama", S_GB, 42000, 32500, 2),
    ("Nasi Putih", "Pelengkap", S_SL, 6000, 2000, 10),
    ("Sambal Lado", "Pelengkap", S_SL, 7000, 2500, 4),
    ("Daun Singkong Rebus", "Pelengkap", S_SL, 10000, 4000, 4),
    ("Terong Balado", "Lauk", S_SL, 14000, 6000, 3),
    ("Telur Balado", "Lauk", S_SL, 12000, 6500, 4),
    ("Paket Nasi Rendang", "Paket", S_SL, 45000, 31500, 6),
    ("Paket Nasi Padang Komplit", "Paket", S_SL, 55000, 43000, 5),
    ("Teh Talua", "Minuman", S_MD, 15000, 6000, 4),
    ("Es Tebak", "Minuman", S_MD, 14000, 6000, 3),
    ("Teh Tarik", "Minuman", S_MD, 12000, 4500, 4),
    ("Es Teh Manis", "Minuman", S_MD, 6000, 1500, 9),
    ("Kopi Kawa Daun", "Minuman", S_MD, 13000, 5000, 3),
    ("Es Cendol", "Dessert", S_MD, 14000, 6500, 3),
    ("Pisang Goreng Kipas", "Dessert", S_MD, 12000, 5000, 3),
]
menu = pd.DataFrame(menu_rows, columns=["nama_menu", "kategori", "station", "harga_jual", "food_cost", "bobot"])
menu.insert(0, "menu_id", [f"M{i:02d}" for i in range(1, len(menu) + 1)])
menu_cost = menu.drop(columns="bobot")
menu_prob = (menu["bobot"] / menu["bobot"].sum()).to_numpy()

# waktu persiapan rata-rata per station (menit)
STATION_MEAN = {S_GR: 5.0, S_GB: 8.0, S_SL: 3.2, S_MD: 2.6}

# --------------------------------------------------------------- orders
dates = pd.date_range(START, periods=N_DAYS)
is_weekend = np.array([d.dayofweek in (5, 6) for d in dates])

# bobot cabang x hari (Bukittinggi = cabang wisata, melonjak di akhir pekan)
branch_base = {"BR01": 0.30, "BR02": 0.28, "BR03": 0.20, "BR04": 0.22}
day_w = np.where(is_weekend, 1.55, 1.0)

HOUR_W = {10: 1, 11: 3, 12: 6.5, 13: 6.5, 14: 3, 15: 1.5, 16: 2, 17: 3, 18: 5, 19: 5.5, 20: 3.5, 21: 1.2}
hours = np.array(list(HOUR_W))
hour_p = np.array(list(HOUR_W.values()), dtype=float)
hour_p /= hour_p.sum()

orders, items = [], []
oid = 0
for _ in range(N_ORDERS):
    oid += 1
    di = rng.choice(N_DAYS, p=day_w / day_w.sum())
    d = dates[di]
    wk = bool(is_weekend[di])
    bw = np.array([branch_base[b] for b in BR_IDS])
    if wk:
        bw = bw * np.array([1.0, 1.9, 1.0, 1.0])  # lonjakan wisata Bukittinggi
    b = rng.choice(BR_IDS, p=bw / bw.sum())
    jam = int(rng.choice(hours, p=hour_p))
    menit = int(rng.integers(0, 60))

    layanan = rng.choice(["Dine-in", "Takeaway", "Delivery"], p=[0.62, 0.18, 0.20])
    table_id, tamu, durasi = None, None, None
    if layanan == "Dine-in":
        if wk:
            tamu = int(rng.choice([1, 2, 3, 4, 5, 6, 8, 10, 12], p=[.04, .14, .12, .16, .14, .14, .12, .08, .06]))
        else:
            tamu = int(rng.choice([1, 2, 3, 4, 5, 6, 8], p=[.12, .30, .20, .16, .10, .08, .04]))
        if tamu <= 3:
            zona = rng.choice(["Teras", "Pondok", "Lesehan"], p=[0.50, 0.40, 0.10] if wk else [0.80, 0.15, 0.05])
        elif tamu <= 8:
            zona = rng.choice(["Pondok", "Lesehan", "Teras"], p=[0.74, 0.18, 0.08])
        else:
            zona = "Lesehan"
        # siang hari kerja: Teras kurang diminati (panas)
        if (not wk) and 11 <= jam <= 14 and zona == "Teras" and rng.random() < 0.55:
            zona = "Pondok"
        cand = tables[(tables.branch_id == b) & (tables.zona == zona)]["table_id"].to_numpy()
        table_id = str(rng.choice(cand))
        durasi = int(np.clip(rng.normal(65 if tamu >= 4 else 50, 15), 25, 120))

    n_item = int(rng.choice([1, 2, 3, 4, 5], p=[.12, .28, .30, .20, .10]))
    mids = rng.choice(len(menu), size=n_item, replace=False, p=menu_prob)
    busy = 12 <= jam <= 14
    prep_max = 0.0
    total = 0
    for mi in mids:
        row = menu.iloc[mi]
        qty = int(rng.choice([1, 2, 3], p=[.65, .27, .08]))
        mean = STATION_MEAN[row.station]
        if busy:
            mean *= 1.55 if row.station == S_GB else 1.15
        if wk and b == "BR02" and busy:
            mean *= 1.15
        t = float(rng.gamma(shape=5, scale=mean / 5))
        prep_max = max(prep_max, t)
        total += qty * int(row.harga_jual)
        items.append([oid, row.menu_id, qty, int(row.harga_jual), row.station, round(t, 1)])
    prep = round(prep_max + float(rng.uniform(0.5, 2.0)), 1)
    status = "Selesai" if rng.random() > 0.04 else "Dibatalkan"
    orders.append(
        [oid, b, d, f"{jam:02d}:{menit:02d}", layanan, table_id, tamu, durasi, prep, total, status]
    )

orders = pd.DataFrame(
    orders,
    columns=["order_id", "branch_id", "tanggal", "jam_pesan", "tipe_layanan", "table_id", "jumlah_tamu",
             "durasi_makan_menit", "waktu_persiapan_menit", "total", "status"],
)
order_items = pd.DataFrame(
    items, columns=["order_id", "menu_id", "qty", "harga_satuan", "station", "waktu_station_menit"]
)

# -------------------------------------------------------------- feedback
POS = [
    "Rendangnya empuk dan bumbunya meresap",
    "Suasana teras nyaman dan sejuk",
    "Pelayanan ramah dan cepat",
    "Porsi pas dan harga sesuai",
    "Sambalnya mantap dan pedasnya pas",
    "Pondok kayunya bersih dan terasa seperti di kampung",
    "Ayam pop gurih dan sambalnya enak",
    "Teh talua hangat dan khas",
]
NEG = [
    "Pesanan datang terlalu lama saat jam makan siang",
    "Pondok penuh dan harus menunggu lama",
    "Dendeng kurang panas saat disajikan",
    "Menu kehabisan padahal masih sore",
    "Harga agak mahal untuk porsinya",
    "Teras terlalu panas pada siang hari",
    "Antrean pembayaran panjang",
    "Gorengan terlalu lama keluar dari dapur",
]
done = orders[orders.status == "Selesai"].copy()
fb_rows = []
for _, r in done.sample(frac=0.40, random_state=SEED).iterrows():
    late = r.waktu_persiapan_menit > LATE_LIMIT
    p_low = 0.55 if late else 0.12
    if rng.random() < p_low:
        rating = int(rng.choice([1, 2, 3], p=[.15, .35, .50]))
        text = str(rng.choice(NEG))
        if rng.random() < 0.3:
            text += ". " + str(rng.choice(POS))
    else:
        rating = int(rng.choice([4, 5], p=[.35, .65]))
        text = str(rng.choice(POS))
        if rng.random() < 0.2:
            text += ". " + str(rng.choice(NEG))
    fb_rows.append([int(r.order_id), rating, text])
feedback = pd.DataFrame(fb_rows, columns=["order_id", "rating", "ulasan"]).sort_values("order_id")

# ------------------------------------------------------------- inventory
BAHAN = [
    # nama, satuan, segar?, stok_min, beli_14hari, waste_rata
    ("Daging sapi", "kg", True, 18, 110, 0.07),
    ("Ayam", "kg", True, 20, 120, 0.08),
    ("Ikan segar", "kg", True, 10, 55, 0.13),
    ("Cabai merah", "kg", True, 12, 70, 0.11),
    ("Cabai hijau", "kg", True, 8, 45, 0.10),
    ("Kelapa", "butir", True, 40, 260, 0.06),
    ("Daun singkong", "kg", True, 6, 35, 0.14),
    ("Terong", "kg", True, 6, 30, 0.10),
    ("Telur", "kg", True, 10, 60, 0.04),
    ("Beras", "kg", False, 60, 380, 0.01),
    ("Minyak goreng", "liter", False, 25, 150, 0.01),
    ("Teh dan kopi", "kg", False, 5, 28, 0.01),
]
inv_rows = []
for b in BR_IDS:
    scale = {"BR01": 1.0, "BR02": 1.05, "BR03": 0.7, "BR04": 0.75}[b]
    for i, (nama, sat, segar, smin, beli, w) in enumerate(BAHAN, start=1):
        beli_b = round(beli * scale * rng.uniform(0.9, 1.1), 1)
        buang = round(beli_b * float(np.clip(rng.normal(w, 0.02), 0.003, 0.25)), 1)
        smin_b = round(smin * scale, 1)
        # BR02 (cabang wisata) cenderung kekurangan stok bahan segar di akhir pekan
        faktor = rng.uniform(0.45, 0.95) if (b == "BR02" and segar and rng.random() < 0.75) else rng.uniform(0.9, 2.2)
        stok = round(smin_b * faktor, 1)
        inv_rows.append([f"INV-{b}-{i:02d}", nama, b, sat, "Segar" if segar else "Kering",
                         stok, smin_b, beli_b, buang])
inventory = pd.DataFrame(
    inv_rows,
    columns=["item_id", "nama_bahan", "branch_id", "satuan", "jenis", "stok_akhir", "stok_minimum",
             "dibeli_14hari", "terbuang_14hari"],
)

# =============================================================================
# Menyuntikkan masalah kualitas data ke tabel orders (hanya pada salinan raw)
# =============================================================================
raw_orders = orders.copy()
raw_orders["tanggal"] = raw_orders["tanggal"].dt.strftime("%Y-%m-%d")
raw_orders["total"] = raw_orders["total"].astype("object")
n = len(raw_orders)
idx = np.arange(n)

# (1) nilai kosong pada waktu_persiapan_menit (pesanan selesai)
sel = rng.choice(raw_orders.index[raw_orders.status == "Selesai"], size=int(0.02 * n), replace=False)
raw_orders.loc[sel, "waktu_persiapan_menit"] = np.nan

# (2) outlier tidak wajar (salah input): sangat besar atau negatif
out_idx = rng.choice(np.setdiff1d(idx, sel), size=30, replace=False)
vals = list(rng.choice([180.0, 240.0, 300.0, 210.0, -5.0, -12.0, 0.0, 195.0], size=30))
raw_orders.loc[out_idx, "waktu_persiapan_menit"] = vals

# (3) tipe data salah: tanggal dd/mm/yyyy dan total "Rp xx.xxx" (string)
t_idx = rng.choice(idx, size=int(0.04 * n), replace=False)
raw_orders.loc[t_idx, "tanggal"] = pd.to_datetime(raw_orders.loc[t_idx, "tanggal"]).dt.strftime("%d/%m/%Y")
r_idx = rng.choice(idx, size=int(0.03 * n), replace=False)
raw_orders.loc[r_idx, "total"] = raw_orders.loc[r_idx, "total"].map(lambda v: "Rp " + f"{int(v):,}".replace(",", "."))

# (4) format tidak konsisten: tipe_layanan dan branch_id
variants = {
    "Dine-in": ["dine in", "DINE-IN", "Dine In"],
    "Takeaway": ["take away", "TAKEAWAY", "Take Away"],
    "Delivery": ["delivery", "DELIVERY", "Delivery "],
}
f_idx = rng.choice(idx, size=int(0.08 * n), replace=False)
raw_orders.loc[f_idx, "tipe_layanan"] = [
    rng.choice(variants[v]) for v in raw_orders.loc[f_idx, "tipe_layanan"]
]
b_idx = rng.choice(idx, size=int(0.012 * n), replace=False)
raw_orders.loc[b_idx, "branch_id"] = raw_orders.loc[b_idx, "branch_id"].str.lower()

# (5) duplikat: 1,7% baris pesanan tercatat dua kali
dup = raw_orders.sample(int(0.017 * n), random_state=SEED)
raw_orders = pd.concat([raw_orders, dup], ignore_index=True).sample(frac=1, random_state=SEED).reset_index(drop=True)
raw_orders = raw_orders.sort_values("order_id", kind="stable").reset_index(drop=True)

# ------------------------------------------------------------------ simpan
branches.to_csv(RAW / "branches.csv", index=False)
tables.to_csv(RAW / "tables.csv", index=False)
menu_cost.to_csv(RAW / "menu_cost.csv", index=False)
raw_orders.to_csv(RAW / "orders.csv", index=False)
order_items.to_csv(RAW / "order_items.csv", index=False)
inventory.to_csv(RAW / "inventory.csv", index=False)
feedback.to_csv(RAW / "feedback.csv", index=False)

print("Dataset raw dibuat di", RAW)
for name, df in [("branches", branches), ("tables", tables), ("menu_cost", menu_cost), ("orders", raw_orders),
                 ("order_items", order_items), ("inventory", inventory), ("feedback", feedback)]:
    print(f"{name:12s} {len(df):5d} baris, {df.shape[1]} kolom")
