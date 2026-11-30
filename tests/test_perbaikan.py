"""Tes untuk perbaikan hasil tinjauan kode (langkah 1)."""
import datetime as dt
import threading
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import charts
from alerts import compute_alerts
from data_loader import load_all
from filters import Filters, apply_filters, default_filters
from metrics import LATE_MINUTES, critical_stock, low_margin_menu, slowest_station
from theme import BRAND, DARK

ROOT = Path(__file__).resolve().parents[1]
APP = str(ROOT / "app" / "main.py")


@pytest.fixture(scope="module")
def data():
    return load_all()


@pytest.fixture(scope="module")
def full(data):
    return apply_filters(data, default_filters(data))


# ---------- grafik ----------

def test_histogram_merah_sama_dengan_pesanan_terlambat(full):
    """Nilai tepat 15 menit tidak terlambat, jadi tidak boleh masuk batang merah."""
    charts.set_theme(False)
    bar = charts.prep_hist(full).data[0]
    merah = sum(y for y, c in zip(bar.y, bar.marker.color) if c == BRAND["danger"])
    od = full["orders"]
    assert (od.waktu_persiapan_menit == LATE_MINUTES).any()  # kasus batas memang ada di data
    assert merah == int((od.waktu_persiapan_menit > LATE_MINUTES).sum())
    assert sum(bar.y) == len(od)


def test_hover_peta_memakai_revenue_asli(data):
    """Revenue di bawah Rp1 juta tidak boleh tampil sebagai 1,0 jt karena ukuran titik di-clip."""
    d = default_filters(data)
    ap = apply_filters(data, Filters(d.start, d.start, d.cabang, ("Dessert",)))
    rev = ap["items"].groupby("branch_id").revenue_item.sum() / 1e6
    assert (rev < 1).any()
    fig = charts.branch_map(ap)
    kota_ke_id = ap["branches"].set_index("kota").branch_id
    for kota, cd in zip(fig.data[0].hovertext, fig.data[0].customdata):
        expected = f"{rev.get(kota_ke_id[kota], 0.0):.2f}".replace(".", ",")
        assert cd[0] == expected
    assert "customdata[0]" in fig.data[0].hovertemplate


def test_tema_tidak_bocor_antar_thread():
    """Setiap sesi Streamlit berjalan di thread sendiri; tema satu sesi tidak boleh memengaruhi sesi lain."""
    charts.set_theme(False)
    hasil = {}

    def sesi_gelap():
        charts.set_theme(True)
        hasil["gelap"] = charts.C["ink"]

    t = threading.Thread(target=sesi_gelap)
    t.start()
    t.join()
    assert hasil["gelap"] == DARK["ink"]
    assert charts.C["ink"] == BRAND["ink"]


def test_diagram_alur_mode_gelap_tidak_putih():
    charts.set_theme(True)
    try:
        html = charts.flow_html(("Gorengan & Bakar", 9.0))
    finally:
        charts.set_theme(False)
    assert "#FFFFFF" not in html
    assert html.count('class="flow-step') == 6
    assert "Gorengan &amp; Bakar rata-rata 9,0 menit" in html


# ---------- aturan peringatan dan hitungan bersama ----------

def test_waste_alert_dengan_satu_bahan(full):
    ap = dict(full)
    inv = full["inventory"]
    ap["inventory"] = inv[inv.nama_bahan == inv.nama_bahan.iloc[0]].copy()
    ap["inventory"]["terbuang_14hari"] = ap["inventory"]["dibeli_14hari"] * 0.5
    waste = [a for a in compute_alerts(ap) if a.key == "waste"]
    assert len(waste) == 1
    assert inv.nama_bahan.iloc[0].lower() in waste[0].evidence


def test_menu_margin_rendah(full):
    m, low, share = low_margin_menu(full)
    assert len(m) == 30 and len(low) == int(full["menu"].margin_rendah.sum())
    assert low.margin_pct.is_monotonic_increasing
    assert share == pytest.approx(low.porsi.sum() / m.porsi.sum() * 100)


def test_station_terlama(full):
    nama, menit = slowest_station(full["items"])
    g = full["items"].groupby("station").waktu_station_menit.mean()
    assert nama == g.idxmax() and menit == pytest.approx(g.max())
    assert slowest_station(full["items"].iloc[0:0]) is None


def test_stok_kritis_urut_rasio(full):
    k = critical_stock(full["inventory"])
    assert len(k) == int(full["inventory"].stok_kritis.sum())
    assert k.rasio.is_monotonic_increasing


# ---------- aplikasi ----------

def test_tidak_memakai_parameter_usang():
    src = (ROOT / "app" / "main.py").read_text(encoding="utf-8") + (ROOT / "src" / "charts.py").read_text(encoding="utf-8")
    assert "use_container_width" not in src
    assert ".dayofweek" not in src


def _empty_box(at):
    return [m.value for m in at.markdown if 'class="empty"' in m.value]


def test_data_tidak_tersedia_punya_tombol_atur_ulang():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.multiselect(key="f_cabang").set_value([]).run()
    assert not at.exception
    assert any("Data tidak tersedia" in v for v in _empty_box(at))
    assert len(at.get("plotly_chart")) == 0
    at.button(key="reset_main").click().run()
    assert not at.exception
    assert len(at.multiselect(key="f_cabang").value) == 4
    assert not _empty_box(at)


def test_tanggal_belum_lengkap_meredam_isi():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.date_input(key="f_date").set_value((dt.date(2026, 11, 3),)).run()
    assert not at.exception
    assert any("Rentang tanggal belum lengkap" in v for v in _empty_box(at))
    assert any("date-err" in m.value for m in at.sidebar.markdown)
    assert len(at.get("plotly_chart")) == 0
    assert at.get("download_button")[0].proto.disabled
    at.date_input(key="f_date").set_value((dt.date(2026, 11, 3), dt.date(2026, 11, 5))).run()
    assert not _empty_box(at) and len(at.get("plotly_chart")) > 0


def test_tabel_stok_punya_key_per_cabang():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.sidebar.radio(key="page").set_value("Inventaris").run()
    at.multiselect(key="f_cabang").set_value(["BR02"]).run()
    assert not at.exception
    assert "tbl_stok_BR02" in at.session_state


def test_label_expander_filter_tetap():
    """Label yang berubah membuat Streamlit menganggap expander baru sehingga menutup setiap kali pilihan diubah."""
    at = AppTest.from_file(APP, default_timeout=60).run()
    awal = [e.label for e in at.sidebar.expander]
    at.multiselect(key="f_cabang").set_value(["BR01"]).run()
    assert [e.label for e in at.sidebar.expander] == awal == ["Cabang", "Kategori menu"]
    assert any("1 dari 4 cabang" in m.value for m in at.sidebar.markdown)


def test_revenue_per_cabang(full):
    from metrics import revenue_by_branch
    r = revenue_by_branch(full)
    assert len(r) == 4 and r.is_monotonic_decreasing
    assert r.sum() == pytest.approx(full["items"].revenue_item.sum())
    assert set(r.index) == set(full["branches"].kota)


def test_daftar_keluhan_dan_revenue_cabang_tampil():
    """Daftar HTML menggantikan tabel agar angka tidak terpotong di layar sempit."""
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert any('class="cl"' in m.value and "Revenue" in m.value for m in at.markdown)
    at.sidebar.radio(key="page").set_value("Keuangan & Menu").run()
    assert not at.exception
    assert any('class="cl"' in m.value and "Ulasan" in m.value for m in at.markdown)
