"""Pemuatan data bersih. Hanya membaca berkas, tanpa perhitungan KPI."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"


def load_all(path: Path | str = CLEAN) -> dict[str, pd.DataFrame]:
    p = Path(path)
    orders = pd.read_csv(p / "orders.csv", parse_dates=["tanggal"])
    items = pd.read_csv(p / "order_items_enriched.csv", parse_dates=["tanggal"])
    occ = pd.read_csv(p / "occupancy.csv", parse_dates=["tanggal"])
    fb = pd.read_csv(p / "feedback.csv").merge(orders[["order_id", "tanggal"]], on="order_id", how="left")
    return {
        "orders": orders,
        "items": items,
        "occupancy": occ,
        "feedback": fb,
        "inventory": pd.read_csv(p / "inventory.csv"),
        "menu": pd.read_csv(p / "menu_cost.csv"),
        "branches": pd.read_csv(p / "branches.csv"),
        "tables": pd.read_csv(p / "tables.csv"),
    }
