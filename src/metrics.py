"""Perhitungan KPI sesuai Tabel 6 laporan."""
from __future__ import annotations

import pandas as pd

LATE_MINUTES = 15
TARGETS = {"prep": 8.0, "late": 10.0, "occ": 40.0, "margin": 40.0, "waste": 5.0}


def kpis(ap: dict) -> dict:
    od, it, oc, inv = ap["orders"], ap["items"], ap["occupancy"], ap["inventory"]
    revenue = float(it.revenue_item.sum()) if len(it) else None
    cost = float(it.cost_item.sum()) if len(it) else None
    margin = (revenue - cost) / revenue * 100 if revenue else None
    prep = float(od.waktu_persiapan_menit.mean()) if len(od) else None
    late = float((od.waktu_persiapan_menit > LATE_MINUTES).mean() * 100) if len(od) else None
    occ = float(oc.meja_terisi.sum() / oc.total_meja.sum() * 100) if len(oc) and oc.total_meja.sum() else None
    waste = float(inv.terbuang_14hari.sum() / inv.dibeli_14hari.sum() * 100) if len(inv) else None
    return {
        "revenue": revenue,
        "orders": int(od.order_id.nunique()),
        "prep": prep,
        "late": late,
        "occ": occ,
        "margin": margin,
        "waste": waste,
        "stok_kritis": int(inv.stok_kritis.sum()),
        "stok_total": int(len(inv)),
    }


# Batas "Mendekati" di luar target utama
NEAR = {"prep": 10.0, "occ": 30.0, "margin": 36.0}


def status(key: str, value: float | None) -> tuple[str, str]:
    """Mengembalikan (kode, teks) status KPI terhadap target."""
    if key in ("revenue", "orders", "stok", "low"):
        return "dipantau", "Dipantau"
    if value is None:
        return "netral", "Tidak ada data"
    if key in ("late", "waste"):
        return ("ok", "Tercapai") if value <= TARGETS[key] else ("bad", "Di luar target")
    if key == "prep":
        if value <= TARGETS["prep"]:
            return "ok", "Tercapai"
        return ("warn", "Mendekati") if value <= NEAR["prep"] else ("bad", "Di luar target")
    if key in ("occ", "margin"):
        if value >= TARGETS[key]:
            return "ok", "Tercapai"
        return ("warn", "Mendekati") if value >= NEAR[key] else ("bad", "Di luar target")
    return "netral", ""


def menu_with_popularity(ap: dict) -> pd.DataFrame:
    pop = ap["items"].groupby("menu_id").qty.sum()
    m = ap["menu"].copy()
    m["porsi"] = m.menu_id.map(pop).fillna(0).astype(int)
    return m


def low_margin_menu(ap: dict) -> tuple[pd.DataFrame, pd.DataFrame, float]:
    """(semua menu dengan porsi, menu margin < 25% urut margin naik, persen porsi menu margin rendah)."""
    m = menu_with_popularity(ap)
    low = m[m.margin_rendah].sort_values("margin_pct")
    total = m.porsi.sum()
    share = float(low.porsi.sum() / total * 100) if total else 0.0
    return m, low, share


def slowest_station(items: pd.DataFrame) -> tuple[str, float] | None:
    """Station dengan rata-rata waktu terlama, atau None bila tidak ada item."""
    if not len(items):
        return None
    m = items.groupby("station").waktu_station_menit.mean().sort_values(ascending=False)
    return str(m.index[0]), float(m.iloc[0])


def critical_stock(inv: pd.DataFrame) -> pd.DataFrame:
    """Bahan di bawah stok minimum, diurutkan dari rasio stok akhir terhadap minimum yang paling kecil."""
    k = inv[inv.stok_kritis].copy()
    k["rasio"] = k.stok_akhir / k.stok_minimum
    return k.sort_values("rasio")


def revenue_by_branch(ap: dict) -> pd.Series:
    """Revenue per kota cabang, urut dari terbesar. Cabang tanpa penjualan bernilai 0."""
    rev = ap["items"].groupby("branch_id").revenue_item.sum()
    b = ap["branches"].set_index("branch_id")
    return b.index.to_series().map(rev).fillna(0.0).set_axis(b.kota).sort_values(ascending=False)


def waste_by_bahan(inv: pd.DataFrame) -> pd.Series:
    g = inv.groupby("nama_bahan")[["terbuang_14hari", "dibeli_14hari"]].sum()
    return (g.terbuang_14hari / g.dibeli_14hari * 100).sort_values(ascending=False)
