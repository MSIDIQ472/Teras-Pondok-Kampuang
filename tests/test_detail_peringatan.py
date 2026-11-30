"""Tes detail peringatan (langkah 3, wireframe 08)."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from alerts import RULES, alert_detail, compute_alerts
from data_loader import load_all
from filters import Filters, apply_filters, default_filters

APP = str(Path(__file__).resolve().parents[1] / "app" / "main.py")


@pytest.fixture(scope="module")
def data():
    return load_all()


@pytest.fixture(scope="module")
def full(data):
    return apply_filters(data, default_filters(data))


def _pct_to_float(s):
    return float(s.replace("%", "").replace(".", "").replace(",", "."))


@pytest.mark.parametrize("key", list(RULES))
def test_detail_lengkap_untuk_setiap_aturan(full, key):
    d = alert_detail(key, full)
    assert d.rule and d.table_title and len(d.metrics) == 2
    assert list(d.table.Cabang) == sorted(full["branches"].kota, key=lambda k: list(full["branches"].kota).index(k))
    assert "-" not in d.table.iloc[:, 1].tolist()


def test_detail_delay_cocok_dengan_hitungan_langsung(full):
    t = alert_detail("delay", full).table.set_index("Cabang")
    od = full["orders"]
    kota = full["branches"].set_index("branch_id").kota
    for b, g in od.groupby("branch_id"):
        assert _pct_to_float(t.loc[kota[b], "Terlambat (%)"]) == pytest.approx((g.waktu_persiapan_menit > 15).mean() * 100, abs=0.05)


def test_detail_peak_dan_underused(full):
    peak = alert_detail("peak", full)
    assert peak.metrics[0][1] == "92,9% (Bukittinggi)"  # angka dokumen pemeriksaan
    assert (peak.table["Di luar batas"] == "Ya").sum() == 1
    under = alert_detail("underused", full)
    assert under.metrics[0][1] == "31,6%"


def test_detail_stok_jumlah_sama_dengan_kpi(full):
    t = alert_detail("stock", full).table
    assert t["Di bawah minimum"].astype(int).sum() == int(full["inventory"].stok_kritis.sum())


def test_detail_mengikuti_filter_cabang(data):
    d = default_filters(data)
    ap = apply_filters(data, Filters(d.start, d.end, ("BR02",), d.kategori))
    for key in RULES:
        assert list(alert_detail(key, ap).table.Cabang) == ["Bukittinggi"]


def test_tombol_lihat_detail_membuka_dialog_dan_tautan_halaman():
    at = AppTest.from_file(APP, default_timeout=60).run()
    keys = {b.key for b in at.button}
    assert {"det_delay", "det_stock"} <= keys
    at.button(key="det_stock").click().run()
    assert not at.exception
    assert any("Aturan: Ada bahan dengan stok akhir" in m.value for m in at.markdown)
    assert len(at.dataframe) == 1
    at.button(key="dlg_go").click().run()
    assert not at.exception
    assert at.session_state["page"] == "Inventaris"
    assert not any("Aturan:" in m.value for m in at.markdown)


def test_tombol_tutup_menutup_dialog():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.button(key="det_waste").click().run()
    assert any("Aturan:" in m.value for m in at.markdown)
    at.button(key="dlg_close").click().run()
    assert not any("Aturan:" in m.value for m in at.markdown)
    assert at.session_state["page"] == "Overview"


def test_semua_peringatan_punya_aturan(full):
    assert {a.key for a in compute_alerts(full)} <= set(RULES)
