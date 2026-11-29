"""
eda_kpi.py
Eksplorasi awal (Bab IV.3) dan nilai awal KPI (Bab I.6) dari data bersih.
Jalankan: python src/eda_kpi.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
C = ROOT / "data" / "clean"
R = ROOT / "data" / "raw"
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)

orders = pd.read_csv(C / "orders.csv", parse_dates=["tanggal"])
oi = pd.read_csv(C / "order_items_enriched.csv", parse_dates=["tanggal"])
menu = pd.read_csv(C / "menu_cost.csv")
occ = pd.read_csv(C / "occupancy.csv", parse_dates=["tanggal"])
inv = pd.read_csv(C / "inventory.csv")
fb = pd.read_csv(C / "feedback.csv")
branches = pd.read_csv(C / "branches.csv")
raw_orders = pd.read_csv(R / "orders.csv")

print("=== INFO RAW orders ===")
raw_orders.info()
print("\n=== INFO CLEAN orders ===")
orders.info()
print("\n=== DESCRIBE orders (clean) ===")
print(orders[["jumlah_tamu", "durasi_makan_menit", "waktu_persiapan_menit", "total"]].describe().round(2))

sel = orders[orders.status == "Selesai"]
oi_sel = oi[oi.status == "Selesai"]

print("\n=== KPI (14 hari, pesanan Selesai) ===")
rev = sel["total"].sum()
cost = oi_sel["cost_item"].sum()
print("Total orders (semua status):", len(orders), "| selesai:", len(sel),
      "| dibatalkan:", int((orders.status == 'Dibatalkan').sum()))
print("Total revenue:", int(rev))
print("Avg order value:", round(sel["total"].mean()))
print("Avg preparation time:", round(sel["waktu_persiapan_menit"].mean(), 2))
print("Median preparation time:", round(sel["waktu_persiapan_menit"].median(), 2))
print("Delayed orders %:", round(sel["terlambat"].mean() * 100, 1))
print("Profit margin (revenue - food cost)/revenue %:", round((rev - cost) / rev * 100, 1))
print("Food waste % (terbuang/dibeli):", round(inv.terbuang_14hari.sum() / inv.dibeli_14hari.sum() * 100, 1))
fresh = inv[inv.jenis == "Segar"]
print("Food waste bahan segar %:", round(fresh.terbuang_14hari.sum() / fresh.dibeli_14hari.sum() * 100, 1))
print("Rating rata-rata:", round(fb.rating.mean(), 2), "| jumlah ulasan:", len(fb))

print("\n=== Revenue per cabang ===")
print(sel.groupby("branch_id")["total"].agg(["count", "sum"]).join(branches.set_index("branch_id")["kota"]))

print("\n=== Revenue per hari (weekday vs weekend) per cabang ===")
print(sel.pivot_table(index="branch_id", columns="akhir_pekan", values="total", aggfunc="sum"))

print("\n=== Layanan ===")
print(sel["tipe_layanan"].value_counts(normalize=True).round(3))

print("\n=== Terlambat per jam ===")
print((sel.groupby("jam")["terlambat"].mean() * 100).round(1))
lunch = sel[sel.jam.between(12, 13)]
print("Terlambat 12.00-13.59 %:", round(lunch.terlambat.mean() * 100, 1))
print("Terlambat jam lain %:", round(sel[~sel.jam.between(12, 13)].terlambat.mean() * 100, 1))

print("\n=== Waktu station (menit) ===")
print(oi_sel.groupby("station")["waktu_station_menit"].agg(["count", "mean", "median"]).round(1))

print("\n=== Margin menu ===")
low = menu[menu.margin_rendah][["nama_menu", "harga_jual", "food_cost", "margin_pct"]]
print(low.assign(margin_pct=(low.margin_pct * 100).round(1)))
vol = oi_sel.groupby("nama_menu")["qty"].sum()
print("Terjual menu margin rendah:", int(vol[low.nama_menu].sum()), "dari", int(vol.sum()),
      "->", round(vol[low.nama_menu].sum() / vol.sum() * 100, 1), "%")
print("Top 5 menu terjual:\n", vol.sort_values(ascending=False).head(5))

print("\n=== Okupansi (rata-rata) ===")
occ_jam = occ[occ.jam.between(11, 14)]
print("Okupansi zona, akhir pekan 12.00-14.00 (rata-rata, semua cabang):")
print(occ[(occ.akhir_pekan) & (occ.jam.between(12, 13))].groupby("zona")["okupansi"].mean().round(3))
print("Okupansi zona, hari kerja 12.00-14.00:")
print(occ[(~occ.akhir_pekan) & (occ.jam.between(12, 13))].groupby("zona")["okupansi"].mean().round(3))
print("Okupansi puncak per cabang x zona (maks per jam, akhir pekan 12-13):")
print(occ[(occ.akhir_pekan) & (occ.jam.between(12, 13))].groupby(["branch_id", "zona"])["okupansi"].mean().unstack().round(2))
print("Okupansi keseluruhan (semua jam, semua meja) %:",
      round(occ.meja_terisi.sum() / occ.total_meja.sum() * 100, 1))
print("Okupansi keseluruhan jam puncak (12-13 & 18-19) %:",
      round(occ[occ.jam.isin([12, 13, 18, 19])].meja_terisi.sum() / occ[occ.jam.isin([12, 13, 18, 19])].total_meja.sum() * 100, 1))

print("\n=== Inventaris ===")
print("Bahan stok kritis:", int(inv.stok_kritis.sum()), "dari", len(inv))
print(inv.groupby("branch_id")["stok_kritis"].sum())
print("Waste per bahan (top 5):")
print(inv.groupby("nama_bahan")[["dibeli_14hari", "terbuang_14hari"]].sum().assign(
    pct=lambda d: (d.terbuang_14hari / d.dibeli_14hari * 100).round(1)).sort_values("pct", ascending=False).head(5))
print("Waste % per cabang:")
print((inv.groupby("branch_id")["terbuang_14hari"].sum() / inv.groupby("branch_id")["dibeli_14hari"].sum() * 100).round(1))

print("\n=== Feedback ===")
print(fb.groupby("terlambat")["rating"].mean().round(2))
print(fb.rating.value_counts().sort_index())
