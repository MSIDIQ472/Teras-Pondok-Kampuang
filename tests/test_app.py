"""Uji asap: aplikasi Streamlit dapat dimuat tanpa pengecualian."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app" / "main.py")


def test_app_berjalan_tanpa_error():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception, at.exception
    assert len(at.sidebar.radio(key='page').options) == 4


def test_reset_dan_filter_cabang_kosong():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.multiselect(key="f_cabang").set_value([]).run()
    assert not at.exception
    assert any("minimal satu cabang" in m.value and 'class="empty"' in m.value for m in at.markdown)


def test_semua_halaman_dapat_dibuka():
    at = AppTest.from_file(APP, default_timeout=60).run()
    for p in ["Operasional", "Inventaris", "Keuangan & Menu", "Overview"]:
        at.sidebar.radio(key="page").set_value(p).run()
        assert not at.exception, (p, at.exception)


def test_mode_gelap_berjalan():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.sidebar.toggle(key="dark").set_value(True).run()
    assert not at.exception, at.exception
    for p in ["Operasional", "Inventaris", "Keuangan & Menu"]:
        at.sidebar.radio(key="page").set_value(p).run()
        assert not at.exception, (p, at.exception)
