"""Aturan bisnis insight otomatis (Tabel 7 laporan)."""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from fmt import num, pct
from metrics import kpis, menu_with_popularity, waste_by_bahan


@dataclass(frozen=True)
class Alert:
    key: str
    level: str  # "kritis" atau "waspada"
    title: str
    evidence: str
    action: str
    page: str


def _wocc(df: pd.DataFrame) -> float | None:
    return float(df.meja_terisi.sum() / df.total_meja.sum()) if len(df) and df.total_meja.sum() else None


def compute_alerts(ap: dict) -> list[Alert]:
    k = kpis(ap)
    out: list[Alert] = []
    od, it, oc, inv = ap["orders"], ap["items"], ap["occupancy"], ap["inventory"]
    cab = ap["branches"].set_index("branch_id").kota

    if k["late"] is not None and k["late"] > 10:
        st_name = ""
        if len(it):
            m = it.groupby("station").waktu_station_menit.mean().sort_values(ascending=False)
            st_name = f"; {m.index[0]} rata-rata {num(m.iloc[0], 1)} menit"
        out.append(Alert("delay", "kritis", "Delay Alert", f"Pesanan terlambat {pct(k['late'])} (batas 10%){st_name}.",
                         "Tambah staf di station yang paling lambat.", "Operasional"))
    if k["stok_kritis"] > 0:
        kr = inv[inv.stok_kritis].groupby("branch_id").size().sort_values(ascending=False)
        out.append(Alert("stock", "kritis", "Critical Stock Alert",
                         f"{k['stok_kritis']} dari {k['stok_total']} item di bawah stok minimum, {int(kr.iloc[0])} di {cab[kr.index[0]]}.",
                         "Buat pesanan pengadaan segera.", "Inventaris"))
    m = menu_with_popularity(ap)
    low = m[m.margin_rendah].sort_values("margin_pct")
    if len(low):
        share = low.porsi.sum() / m.porsi.sum() * 100 if m.porsi.sum() else 0
        out.append(Alert("margin", "kritis", "Low Margin Alert",
                         f"{len(low)} dari {len(m)} menu bermargin < 25%; terendah {low.iloc[0].nama_menu} {pct(low.iloc[0].margin_pct * 100)}; {pct(share)} porsi terjual.",
                         "Naikkan harga atau turunkan food cost.", "Keuangan & Menu"))
    pk = oc[(oc.zona == "Pondok") & oc.akhir_pekan & oc.jam.isin([12, 13])]
    hot = [(b, _wocc(g)) for b, g in pk.groupby("branch_id") if _wocc(g) and _wocc(g) > 0.9]
    if hot:
        b, v = max(hot, key=lambda t: t[1])
        out.append(Alert("peak", "waspada", "Peak Capacity Alert",
                         f"Pondok {cab[b]} {pct(v * 100, 0)} pada akhir pekan pukul 12.00-13.59 (batas 90%).",
                         "Aktifkan reservasi rombongan atau alihkan ke Lesehan.", "Operasional"))
    te = oc[(oc.zona == "Teras") & (~oc.akhir_pekan) & oc.jam.isin([12, 13])]
    v = _wocc(te)
    if v is not None and v < 0.4:
        out.append(Alert("underused", "waspada", "Underused Zone Alert",
                         f"Teras hari kerja pukul 12.00-13.59 hanya {pct(v * 100, 0)} (batas 40%).",
                         "Beri promo siang untuk zona Teras.", "Operasional"))
    if k["waste"] is not None and k["waste"] > 5:
        g = waste_by_bahan(inv)
        out.append(Alert("waste", "waspada", "Waste Alert",
                         f"Food waste {pct(k['waste'])} (batas 5%); {g.index[0].lower()} {pct(g.iloc[0])}, {g.index[1].lower()} {pct(g.iloc[1])}.",
                         "Kurangi pembelian bahan segar.", "Inventaris"))
    return out
