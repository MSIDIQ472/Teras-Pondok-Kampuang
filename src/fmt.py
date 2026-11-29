"""Pemformatan angka gaya Indonesia (titik ribuan, koma desimal)."""
from __future__ import annotations


def num(x: float | int | None, dec: int = 0) -> str:
    if x is None:
        return "-"
    s = f"{x:,.{dec}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def pct(x: float | None, dec: int = 1) -> str:
    return "-" if x is None else num(x, dec) + "%"


def rupiah_juta(x: float | None, dec: int = 2) -> str:
    return "-" if x is None else "Rp" + num(x / 1e6, dec) + " jt"


def rupiah(x: float | None) -> str:
    return "-" if x is None else "Rp" + num(x, 0)
