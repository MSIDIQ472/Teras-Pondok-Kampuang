"""Aturan bisnis insight otomatis (Tabel 7 laporan)."""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from fmt import num, pct
from metrics import kpis, low_margin_menu, slowest_station, waste_by_bahan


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
        slow = slowest_station(it)
        st_name = f"; {slow[0]} rata-rata {num(slow[1], 1)} menit" if slow else ""
        out.append(Alert("delay", "kritis", "Delay Alert", f"Pesanan terlambat {pct(k['late'])} (batas 10%){st_name}.",
                         "Tambah staf di station yang paling lambat.", "Operasional"))
    if k["stok_kritis"] > 0:
        kr = inv[inv.stok_kritis].groupby("branch_id").size().sort_values(ascending=False)
        out.append(Alert("stock", "kritis", "Critical Stock Alert",
                         f"{k['stok_kritis']} dari {k['stok_total']} item di bawah stok minimum, {int(kr.iloc[0])} di {cab[kr.index[0]]}.",
                         "Buat pesanan pengadaan segera.", "Inventaris"))
    m, low, share = low_margin_menu(ap)
    if len(low):
        out.append(Alert("margin", "kritis", "Low Margin Alert",
                         f"{len(low)} dari {len(m)} menu bermargin < 25%; terendah {low.iloc[0].nama_menu} {pct(low.iloc[0].margin_pct * 100)}; {pct(share)} porsi terjual.",
                         "Naikkan harga atau turunkan food cost.", "Keuangan & Menu"))
    pk = oc[(oc.zona == "Pondok") & oc.akhir_pekan & oc.jam.isin([12, 13])]
    hot = [(b, v) for b, v in ((b, _wocc(g)) for b, g in pk.groupby("branch_id")) if v is not None and v > 0.9]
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
        top = ", ".join(f"{n.lower()} {pct(v)}" for n, v in waste_by_bahan(inv).head(2).items())
        out.append(Alert("waste", "waspada", "Waste Alert",
                         f"Food waste {pct(k['waste'])} (batas 5%); {top}.",
                         "Kurangi pembelian bahan segar.", "Inventaris"))
    return out


# ---------------------------------------------------------------- detail peringatan (wireframe 08)

RULES = {
    "delay": "Pesanan terlambat (waktu persiapan lebih dari 15 menit) di atas 10% dari pesanan selesai.",
    "stock": "Ada bahan dengan stok akhir di bawah stok minimum.",
    "margin": "Ada menu dengan margin di bawah 25% dari harga jual.",
    "peak": "Okupansi zona Pondok di atas 90% pada akhir pekan pukul 12.00-13.59.",
    "underused": "Okupansi zona Teras di bawah 40% pada hari kerja pukul 12.00-13.59.",
    "waste": "Food waste (terbuang dibagi dibeli dalam 14 hari) di atas 5%.",
}


@dataclass(frozen=True)
class AlertDetail:
    rule: str
    metrics: list  # [(label, nilai)]
    table_title: str
    table: pd.DataFrame


def _branch_ids(ap: dict) -> list:
    """Cabang yang sedang dipilih. Inventaris memuat semua cabang dan hanya difilter menurut cabang."""
    return sorted(ap["inventory"].branch_id.unique())


def alert_detail(key: str, ap: dict) -> AlertDetail:
    """Nilai dan rincian per cabang untuk satu aturan, dihitung dari data hasil filter."""
    od, it, oc, inv = ap["orders"], ap["items"], ap["occupancy"], ap["inventory"]
    kota = ap["branches"].set_index("branch_id").kota
    ids = _branch_ids(ap)
    k = kpis(ap)

    if key == "delay":
        slow = slowest_station(it)
        rows = [{"Cabang": kota[b], "Pesanan": num(len(g := od[od.branch_id == b])),
                 "Terlambat (%)": pct((g.waktu_persiapan_menit > 15).mean() * 100) if len(g) else "-"} for b in ids]
        return AlertDetail(RULES[key], [("Pesanan terlambat", pct(k["late"])),
                                        ("Station paling lambat", f"{slow[0]} ({num(slow[1], 1)} menit)" if slow else "-")],
                           "Pesanan terlambat per cabang", pd.DataFrame(rows))

    if key == "stock":
        kr = inv[inv.stok_kritis].groupby("branch_id").size()
        top = kr.idxmax() if len(kr) else None
        rows = [{"Cabang": kota[b], "Item stok": num(int((inv.branch_id == b).sum())),
                 "Di bawah minimum": num(int(kr.get(b, 0)))} for b in ids]
        return AlertDetail(RULES[key], [("Item stok kritis", f"{k['stok_kritis']} dari {k['stok_total']}"),
                                        ("Cabang terbanyak", f"{kota[top]} ({int(kr[top])} item)" if top else "-")],
                           "Stok kritis per cabang", pd.DataFrame(rows))

    if key == "margin":
        m, low, share = low_margin_menu(ap)
        rows = []
        for b in ids:
            g = it[it.branch_id == b]
            lp = int(g[g.menu_id.isin(low.menu_id)].qty.sum())
            rows.append({"Cabang": kota[b], "Porsi menu margin < 25%": num(lp),
                         "Dari porsi cabang (%)": pct(lp / g.qty.sum() * 100) if g.qty.sum() else "-"})
        return AlertDetail(RULES[key], [("Menu margin < 25%", f"{len(low)} dari {len(m)}"), ("Porsi terjual", pct(share))],
                           "Porsi menu bermargin rendah per cabang", pd.DataFrame(rows))

    if key in ("peak", "underused"):
        zona, weekend, limit = ("Pondok", True, 0.9) if key == "peak" else ("Teras", False, 0.4)
        sub = oc[(oc.zona == zona) & (oc.akhir_pekan == weekend) & oc.jam.isin([12, 13])]
        vals = {b: _wocc(sub[sub.branch_id == b]) for b in ids}
        col = f"Okupansi {zona} (%)"
        rows = [{"Cabang": kota[b], col: pct(v * 100) if v is not None else "-",
                 "Di luar batas": "-" if v is None else ("Ya" if (v > limit if key == "peak" else v < limit) else "Tidak")}
                for b, v in vals.items()]
        if key == "peak":
            known = {b: v for b, v in vals.items() if v is not None}
            top = max(known, key=known.get) if known else None
            metrics = [("Okupansi tertinggi", f"{pct(known[top] * 100)} ({kota[top]})" if top else "-"), ("Batas", "90%")]
            title = "Okupansi Pondok akhir pekan, 12.00-13.59, per cabang"
        else:
            metrics = [("Okupansi Teras", pct(_wocc(sub) * 100) if _wocc(sub) is not None else "-"), ("Batas", "40%")]
            title = "Okupansi Teras hari kerja, 12.00-13.59, per cabang"
        return AlertDetail(RULES[key], metrics, title, pd.DataFrame(rows))

    if key == "waste":
        g = waste_by_bahan(inv)
        rows = []
        for b in ids:
            x = inv[inv.branch_id == b]
            rows.append({"Cabang": kota[b], "Food waste (%)": pct(x.terbuang_14hari.sum() / x.dibeli_14hari.sum() * 100)
                         if x.dibeli_14hari.sum() else "-"})
        return AlertDetail(RULES[key], [("Food waste", pct(k["waste"])),
                                        ("Bahan tertinggi", f"{g.index[0]} ({pct(g.iloc[0])})" if len(g) else "-")],
                           "Food waste per cabang", pd.DataFrame(rows))

    raise KeyError(key)
