"""Penerapan filter. Cakupan filter:
- tanggal: orders, items, okupansi, ulasan (lewat order_id). Tidak berlaku pada inventory.
- cabang: semua tabel.
- kategori: items dan menu. Pesanan dihitung bila memuat minimal satu item kategori terpilih.
  Tidak berlaku pada okupansi dan inventory.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Filters:
    start: pd.Timestamp
    end: pd.Timestamp
    cabang: tuple
    kategori: tuple


def default_filters(data: dict) -> Filters:
    return Filters(
        start=data["orders"]["tanggal"].min(),
        end=data["orders"]["tanggal"].max(),
        cabang=tuple(sorted(data["branches"]["branch_id"])),
        kategori=tuple(sorted(data["menu"]["kategori"].unique())),
    )


def apply_filters(data: dict, f: Filters) -> dict:
    start, end = pd.Timestamp(f.start), pd.Timestamp(f.end)
    all_kat = set(f.kategori) == set(data["menu"]["kategori"].unique())

    it = data["items"]
    it = it[(it.status == "Selesai") & it.tanggal.between(start, end) & it.branch_id.isin(f.cabang) & it.kategori.isin(f.kategori)]

    od = data["orders"]
    mask = (od.status == "Selesai") & od.tanggal.between(start, end) & od.branch_id.isin(f.cabang)
    if not all_kat:
        mask &= od.order_id.isin(it.order_id)
    od = od[mask]

    oc = data["occupancy"]
    oc = oc[oc.tanggal.between(start, end) & oc.branch_id.isin(f.cabang)]

    fb = data["feedback"]
    fb = fb[fb.order_id.isin(od.order_id)]

    inv = data["inventory"]
    inv = inv[inv.branch_id.isin(f.cabang)]

    menu = data["menu"]
    menu = menu[menu.kategori.isin(f.kategori)]
    return {"orders": od, "items": it, "occupancy": oc, "feedback": fb, "inventory": inv, "menu": menu,
            "branches": data["branches"]}
