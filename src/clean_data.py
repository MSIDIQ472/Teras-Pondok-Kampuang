"""
clean_data.py
Membersihkan data raw (Bab IV.4) dan menghitung metrik turunan (Bab IV.5).
Setiap langkah mencatat jumlah masalah sebelum dan sesudah ke reports/cleaning_log.csv.

Jalankan: python src/clean_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN, REP = ROOT / "data" / "raw", ROOT / "data" / "clean", ROOT / "reports"
CLEAN.mkdir(parents=True, exist_ok=True)
REP.mkdir(parents=True, exist_ok=True)

LATE_LIMIT = 15      # menit, batas pesanan terlambat
LOW_MARGIN = 0.25    # margin menu minimum
MAX_PREP = 120       # menit, batas wajar waktu persiapan

orders = pd.read_csv(RAW / "orders.csv")
order_items = pd.read_csv(RAW / "order_items.csv")
menu = pd.read_csv(RAW / "menu_cost.csv")
tables = pd.read_csv(RAW / "tables.csv")
branches = pd.read_csv(RAW / "branches.csv")
inventory = pd.read_csv(RAW / "inventory.csv")
feedback = pd.read_csv(RAW / "feedback.csv")

log = []


def catat(masalah, sebelum, teknik, alasan, sesudah):
    log.append({"masalah": masalah, "jumlah_ditemukan": sebelum, "teknik": teknik,
                "alasan": alasan, "jumlah_setelah": sesudah})


n_awal = len(orders)

# ---- 1. Data duplikat ------------------------------------------------------
dup = int(orders.duplicated().sum())
orders = orders.drop_duplicates().reset_index(drop=True)
catat("Data duplikat (baris pesanan identik)", dup, "drop_duplicates()",
      "Satu pesanan tidak boleh dihitung dua kali pada revenue dan jumlah order",
      int(orders.duplicated().sum()))

# ---- 2. Format tidak konsisten --------------------------------------------
def norm_layanan(s):
    s = str(s).strip().lower().replace("-", " ").replace("_", " ")
    s = " ".join(s.split())
    return {"dine in": "Dine-in", "take away": "Takeaway", "takeaway": "Takeaway",
            "delivery": "Delivery"}.get(s, s)

baku = {"Dine-in", "Takeaway", "Delivery"}
tl_salah = int((~orders["tipe_layanan"].isin(baku)).sum())
br_salah = int((~orders["branch_id"].isin(branches["branch_id"])).sum())
orders["tipe_layanan"] = orders["tipe_layanan"].map(norm_layanan)
orders["branch_id"] = orders["branch_id"].str.strip().str.upper()
catat("Format tidak konsisten (tipe_layanan dan branch_id)", tl_salah + br_salah,
      "strip, lower, mapping ke kategori baku, upper()",
      "Kategori yang berbeda penulisan akan terpecah pada grafik dan filter",
      int((~orders["tipe_layanan"].isin(baku)).sum() + (~orders["branch_id"].isin(branches["branch_id"])).sum()))

# ---- 3. Tipe data salah -----------------------------------------------------
tgl_salah = int(orders["tanggal"].astype(str).str.contains("/").sum())
total_salah = int(orders["total"].astype(str).str.contains("Rp").sum())
tgl_iso = pd.to_datetime(orders["tanggal"], format="%Y-%m-%d", errors="coerce")
tgl_dmy = pd.to_datetime(orders["tanggal"], format="%d/%m/%Y", errors="coerce")
orders["tanggal"] = tgl_iso.fillna(tgl_dmy)
orders["total"] = pd.to_numeric(
    orders["total"].astype(str).str.replace("Rp", "", regex=False).str.replace(".", "", regex=False).str.strip(),
    errors="coerce")
catat("Tipe data salah (tanggal teks dd/mm/yyyy, total berformat 'Rp')", tgl_salah + total_salah,
      "pd.to_datetime dengan dua format, hapus 'Rp' dan titik lalu to_numeric",
      "Tanggal dan total harus bertipe datetime dan numerik agar dapat diagregasi",
      int(orders["tanggal"].isna().sum() + orders["total"].isna().sum()))

# ---- 4. Outlier tidak wajar ---------------------------------------------------
prep = orders["waktu_persiapan_menit"]
outlier = int(((prep <= 0) | (prep > MAX_PREP)).sum())
orders.loc[(prep <= 0) | (prep > MAX_PREP), "waktu_persiapan_menit"] = np.nan  # jadikan kosong, diimputasi di bawah
catat(f"Outlier tidak wajar (waktu persiapan <= 0 atau > {MAX_PREP} menit)", outlier,
      "Ditandai sebagai kosong lalu diimputasi (lihat nilai kosong)",
      "Nilai tidak masuk akal secara operasional; bukan keterlambatan nyata, melainkan salah input",
      int(((orders["waktu_persiapan_menit"] <= 0) | (orders["waktu_persiapan_menit"] > MAX_PREP)).sum()))

# ---- 5. Nilai kosong -------------------------------------------------------------
orders["jam"] = orders["jam_pesan"].str[:2].astype(int)
kosong_prep = int(orders["waktu_persiapan_menit"].isna().sum())
med = orders.groupby(["branch_id", "jam"])["waktu_persiapan_menit"].transform("median")
orders["waktu_persiapan_menit"] = orders["waktu_persiapan_menit"].fillna(med)
orders["waktu_persiapan_menit"] = orders["waktu_persiapan_menit"].fillna(orders["waktu_persiapan_menit"].median())
catat("Nilai kosong (waktu_persiapan_menit, termasuk outlier yang dikosongkan)", kosong_prep,
      "Imputasi median per cabang dan jam",
      "Median tahan terhadap outlier dan menjaga pola jam sibuk per cabang",
      int(orders["waktu_persiapan_menit"].isna().sum()))

# Kolom table_id/jumlah_tamu/durasi kosong pada takeaway dan delivery adalah kosong yang sah (bukan masalah).

# ---- Validasi total dengan order_items -----------------------------------------------
tot_items = (order_items.assign(sub=order_items["qty"] * order_items["harga_satuan"])
             .groupby("order_id")["sub"].sum().rename("total_items"))
orders = orders.merge(tot_items, on="order_id", how="left")
selisih = int((orders["total"] != orders["total_items"]).sum())
orders["total"] = orders["total_items"].astype(float)
orders = orders.drop(columns="total_items")
catat("Total tidak sesuai jumlah order_items (validasi silang)", selisih,
      "Total dihitung ulang dari qty x harga_satuan",
      "order_items adalah sumber kebenaran harga per baris", int(0))

orders["waktu_persiapan_menit"] = orders["waktu_persiapan_menit"].round(1)

# ================================================================= METRIK TURUNAN
# Margin menu
menu["margin_rp"] = menu["harga_jual"] - menu["food_cost"]
menu["margin_pct"] = menu["margin_rp"] / menu["harga_jual"]
menu["margin_rendah"] = menu["margin_pct"] < LOW_MARGIN

# Item + biaya
oi = order_items.merge(menu[["menu_id", "nama_menu", "kategori", "food_cost"]], on="menu_id", how="left")
oi["revenue_item"] = oi["qty"] * oi["harga_satuan"]
oi["cost_item"] = oi["qty"] * oi["food_cost"]
oi = oi.merge(orders[["order_id", "branch_id", "tanggal", "jam", "status"]], on="order_id", how="inner")

# Pesanan terlambat
orders["terlambat"] = orders["waktu_persiapan_menit"] > LATE_LIMIT
orders["hari"] = orders["tanggal"].dt.day_name()
orders["akhir_pekan"] = orders["tanggal"].dt.dayofweek >= 5

# Okupansi meja per cabang, zona, tanggal, jam (hanya dine-in selesai)
dine = orders[(orders.tipe_layanan == "Dine-in") & (orders.status == "Selesai")].copy()
dine["mulai"] = dine["tanggal"] + pd.to_timedelta(dine["jam_pesan"] + ":00")
dine["selesai"] = dine["mulai"] + pd.to_timedelta(dine["durasi_makan_menit"], unit="m")
dine = dine.merge(tables[["table_id", "zona"]], on="table_id", how="left")

rows = []
tab_count = tables.groupby(["branch_id", "zona"]).size().rename("total_meja").reset_index()
for tgl in sorted(orders["tanggal"].dropna().unique()):
    for jam in range(10, 22):
        t0 = pd.Timestamp(tgl) + pd.Timedelta(hours=jam)
        t1 = t0 + pd.Timedelta(hours=1)
        aktif = dine[(dine.mulai < t1) & (dine.selesai > t0)]
        occ = aktif.groupby(["branch_id", "zona"])["table_id"].nunique().rename("meja_terisi")
        for _, r in tab_count.iterrows():
            terisi = int(occ.get((r.branch_id, r.zona), 0))
            rows.append([pd.Timestamp(tgl), jam, r.branch_id, r.zona, terisi, int(r.total_meja)])
occupancy = pd.DataFrame(rows, columns=["tanggal", "jam", "branch_id", "zona", "meja_terisi", "total_meja"])
occupancy["okupansi"] = occupancy["meja_terisi"] / occupancy["total_meja"]
occupancy["akhir_pekan"] = occupancy["tanggal"].dt.dayofweek >= 5

# Inventaris
inventory["stok_kritis"] = inventory["stok_akhir"] < inventory["stok_minimum"]
inventory["pct_terbuang"] = inventory["terbuang_14hari"] / inventory["dibeli_14hari"]

# Feedback: gabung cabang
feedback = feedback.merge(orders[["order_id", "branch_id", "terlambat"]], on="order_id", how="left")

# ------------------------------------------------------------------ simpan
orders.to_csv(CLEAN / "orders.csv", index=False)
order_items.to_csv(CLEAN / "order_items.csv", index=False)
oi.to_csv(CLEAN / "order_items_enriched.csv", index=False)
menu.to_csv(CLEAN / "menu_cost.csv", index=False)
tables.to_csv(CLEAN / "tables.csv", index=False)
branches.to_csv(CLEAN / "branches.csv", index=False)
inventory.to_csv(CLEAN / "inventory.csv", index=False)
feedback.to_csv(CLEAN / "feedback.csv", index=False)
occupancy.to_csv(CLEAN / "occupancy.csv", index=False)

log_df = pd.DataFrame(log)
log_df.to_csv(REP / "cleaning_log.csv", index=False)
print(f"Baris orders sebelum: {n_awal}, sesudah: {len(orders)}")
print(log_df.to_string(index=False))
