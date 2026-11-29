"""KPI di dashboard dibandingkan dengan hitungan langsung dari CSV bersih."""
import pandas as pd
import pytest

from alerts import compute_alerts
from data_loader import CLEAN, load_all
from filters import Filters, apply_filters, default_filters
from metrics import kpis, status


@pytest.fixture(scope="module")
def data():
    return load_all()


@pytest.fixture(scope="module")
def full(data):
    return apply_filters(data, default_filters(data))


def test_kpi_sama_dengan_hitungan_langsung(full):
    k = kpis(full)
    od = pd.read_csv(CLEAN / "orders.csv")
    od = od[od.status == "Selesai"]
    it = pd.read_csv(CLEAN / "order_items_enriched.csv")
    it = it[it.status == "Selesai"]
    oc = pd.read_csv(CLEAN / "occupancy.csv")
    inv = pd.read_csv(CLEAN / "inventory.csv")
    assert k["orders"] == od.order_id.nunique()
    assert k["revenue"] == pytest.approx(it.revenue_item.sum())
    assert k["margin"] == pytest.approx((it.revenue_item.sum() - it.cost_item.sum()) / it.revenue_item.sum() * 100)
    assert k["prep"] == pytest.approx(od.waktu_persiapan_menit.mean())
    assert k["late"] == pytest.approx((od.waktu_persiapan_menit > 15).mean() * 100)
    assert k["occ"] == pytest.approx(oc.meja_terisi.sum() / oc.total_meja.sum() * 100)
    assert k["waste"] == pytest.approx(inv.terbuang_14hari.sum() / inv.dibeli_14hari.sum() * 100)


def test_filter_cabang_mengurangi_data(data):
    d = default_filters(data)
    one = apply_filters(data, Filters(d.start, d.end, (d.cabang[0],), d.kategori))
    allb = apply_filters(data, d)
    assert 0 < len(one["orders"]) < len(allb["orders"])
    assert set(one["orders"].branch_id) == {d.cabang[0]}


def test_filter_tanggal(data):
    d = default_filters(data)
    f = apply_filters(data, Filters(d.start, d.start, d.cabang, d.kategori))
    assert (f["orders"].tanggal == d.start).all()


def test_filter_kategori_mengecilkan_revenue(data):
    d = default_filters(data)
    kat = apply_filters(data, Filters(d.start, d.end, d.cabang, (d.kategori[0],)))
    assert kpis(kat)["revenue"] < kpis(apply_filters(data, d))["revenue"]
    assert set(kat["items"].kategori) == {d.kategori[0]}


def test_filter_kosong_tidak_error(data):
    d = default_filters(data)
    f = apply_filters(data, Filters(d.start, d.end, (), d.kategori))
    k = kpis(f)
    assert k["orders"] == 0 and k["revenue"] is None
    assert compute_alerts(f) is not None


def test_status_target():
    assert status("prep", 7.9)[0] == "ok"
    assert status("prep", 9)[0] == "warn"
    assert status("prep", 11)[0] == "bad"
    assert status("late", 12)[0] == "bad"
    assert status("margin", None)[0] == "netral"


def test_aturan_insight_ada(full):
    keys = {a.key for a in compute_alerts(full)}
    assert keys <= {"delay", "stock", "margin", "peak", "underused", "waste"}
    assert "stock" in keys
