"""Dashboard Analitik Restoran Teras Pondok Kampuang. Jalankan: streamlit run app/main.py"""
from __future__ import annotations

import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

import charts  # noqa: E402
from alerts import alert_detail, compute_alerts  # noqa: E402
from data_loader import load_all  # noqa: E402
from filters import Filters, apply_filters, default_filters  # noqa: E402
from fmt import num, pct, rupiah, rupiah_juta  # noqa: E402
from metrics import critical_stock, kpis, low_margin_menu, revenue_by_branch, slowest_station, status  # noqa: E402
from theme import BRAND, DARK  # noqa: E402

st.set_page_config(page_title="Teras Pondok Kampuang", page_icon=str(ROOT / "assets" / "logo.png"), layout="wide", initial_sidebar_state="auto")


st.session_state.setdefault("dark", False)
IS_DARK = bool(st.session_state["dark"])
charts.set_theme(IS_DARK)
BRAND = DARK if IS_DARK else BRAND  # palet aktif untuk CSS
if IS_DARK:
    TH = dict(page="#120B08", side="#2A1710", panelbg="#1E1511", card="#2B1D16", card2="#2B1D16", pill="#2B1D16",
              first="#D09870", firsttxt="#1A100C", btn="#2B1D16")
else:
    TH = dict(page="#EFE5D6", side="#602818", panelbg="#FFFDF9", card="#F3EDE4", card2="#F8F3EB", pill="#F3EDE4",
              first="#602818", firsttxt="#FFFFFF", btn="#FFFFFF")
P, S, LINE = BRAND["primary"], BRAND["secondary"], BRAND["line"]
HEAD = "#602818" if not IS_DARK else "#D09870"
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Lora:wght@600;700&display=swap');
html, body, [class*="css"] {{ font-family: Inter, 'Segoe UI', sans-serif; }}
h1, h2, h3, .kpi b, .ttl {{ font-family: Lora, Georgia, serif; }}
.stApp {{ background: {TH['page']}; color: {BRAND['ink']}; }}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stSidebar"] {{ background: {TH['side']}; width: 300px !important; }}
[data-testid="stSidebar"] * {{ color: #FFFFFF; }}
[data-testid="stSidebar"] span[data-baseweb="tag"] {{ background: #D09870; }}
[data-testid="stSidebar"] span[data-baseweb="tag"] * {{ color: #2B1D16; }}
[data-testid="stSidebar"] .stButton button {{ background: #fff; border: 0; border-radius: 999px; padding: .55rem 1rem; font-weight: 600; }}
[data-testid="stSidebar"] .stButton button * {{ color: #602818; }}
[data-testid="stSidebar"] div[role="radiogroup"] {{ gap: 4px; }}
[data-testid="stSidebar"] div[role="radiogroup"] {{ width: 100%; }}
[data-testid="stSidebar"] div[role="radiogroup"] label {{ padding: 10px 16px; border-radius: 14px; width: 100%; cursor: pointer; }}
[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div {{ width: 100%; margin: 0; }}
[data-testid="stSidebar"] label[data-testid="stRadioOption"]:hover {{ background: rgba(255,255,255,.12); }}
[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div > div:first-child:not([data-testid]) {{ display: none; }}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{ background: #fff; }}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) * {{ color: {P}; font-weight: 700; }}
[data-testid="stSidebar"] [data-baseweb="select"] > div, [data-testid="stSidebar"] [data-baseweb="base-input"], [data-testid="stSidebar"] [data-baseweb="input"] {{ background: rgba(255,255,255,.12) !important; border: 0 !important; border-radius: 12px !important; }}
[data-testid="stSidebar"] [data-baseweb="select"] > div {{ max-height: 84px; overflow-y: auto; }}
[data-testid="stSidebar"] [data-testid="stDateInput"] [role="spinbutton"], [data-testid="stSidebar"] [data-testid="stDateInput"] input, [data-testid="stSidebar"] [data-baseweb="select"] input {{ color: #2B1D16 !important; -webkit-text-fill-color: #2B1D16 !important; }}
[data-testid="stSidebar"] [data-testid="stExpander"] {{ background: rgba(255,255,255,.10); border: 0; border-radius: 14px; }}
[data-testid="stSidebar"] [data-testid="stExpander"] summary {{ padding: 8px 12px; background: transparent !important; }}
[data-testid="stSidebar"] [data-testid="stExpander"] summary:hover {{ background: rgba(255,255,255,.08) !important; }}
[data-testid="stSidebar"] [data-baseweb="select"] svg {{ fill: #2B1D16; }}
[data-testid="stSidebar"] [data-testid="stImage"] {{ padding: 8px 12px 4px; }}
.sb-h {{ font-size: .7rem; font-weight: 700; letter-spacing: .08em; opacity: .7; margin: 22px 0 8px; }}
.bar {{ height: 4px; background: rgba(255,255,255,.28); border-radius: 4px; margin: 4px 0 10px; }}
.bar i {{ display: block; height: 4px; background: #fff; border-radius: 4px; }}
.block-container {{ max-width: none; width: calc(100% - 14px); margin: 14px 14px 14px 0; padding: 1.6rem 2.2rem 2rem; background: {TH['panelbg']}; border-radius: 38px; min-height: calc(100vh - 28px); height: auto !important; flex: none !important; }}
.ttl {{ font-size: 2rem; font-weight: 700; color: {HEAD}; margin: 0; line-height: 1.1; }}
.pill {{ background: {TH['pill']}; border-radius: 999px; padding: 11px 22px; font-size: .88rem; color: {BRAND['neutral']}; display: block; }}
.sectionhead {{ font-weight: 700; font-size: .95rem; letter-spacing: .04em; text-transform: uppercase; margin: 26px 0 2px; color: {BRAND['ink']}; }}
.pb {{ color: {BRAND['neutral']}; font-size: .75rem; font-weight: 500; margin-bottom: 6px; }}
[class*="st-key-qc_"] {{ position: relative; background: {TH['card']}; border-radius: 18px; padding: 16px 18px 10px; height: 100%; justify-content: space-between; gap: .2rem; margin-top: 10px; }}
[class*="st-key-qc_"]::before {{ content: ""; position: absolute; left: 0; top: -9px; width: 64px; height: 12px; background: inherit; border-radius: 10px 10px 0 0; }}
[class*="st-key-qc_"][class*="_first"] {{ background: {TH['first']}; }}
[data-testid="stColumn"]:has([class*="st-key-qc_"]) > div {{ height: 100%; }}
.qc {{ font-size: .86rem; line-height: 1.45; }}
.qc.first {{ color: {TH['firsttxt']}; }}
.qc .lv {{ font-weight: 700; font-size: .7rem; letter-spacing: .06em; }}
.qc b {{ display: block; font-size: 1rem; margin: 6px 0 4px; font-family: Lora, serif; }}
.qc .lv-kritis {{ color: {BRAND['danger']}; }} .qc .lv-waspada {{ color: {BRAND['warning']}; }}
.qc.first .lv {{ color: {TH['firsttxt']}; }}
.qc .pg {{ display: block; margin-top: 8px; font-size: .72rem; font-weight: 600; opacity: .75; }}
[class*="st-key-qc_"] .qc .pg {{ margin-bottom: 4px; }}
[class*="st-key-qc_"] .stButton {{ margin-top: 6px; }}
.block-container [class*="st-key-qc_"] .stButton button {{ background: transparent; border: 0; padding: 0; min-height: 0; text-decoration: underline; text-underline-offset: 3px; }}
.block-container [class*="st-key-qc_"] .stButton button p {{ font-weight: 700; font-size: .82rem; color: {HEAD}; }}
.block-container [class*="st-key-qc_"][class*="_first"] .stButton button p {{ color: {TH['firsttxt']}; }}
[data-testid="stDialog"] > div, [data-testid="stDialog"] section {{ background: {TH['panelbg']}; }}
[data-testid="stDialog"] h2, [data-testid="stDialog"] p, [data-testid="stDialog"] label, [data-testid="stDialog"] div[data-testid="stMarkdownContainer"] {{ color: {BRAND['ink']}; }}
[data-testid="stDialog"] section > div > button, [data-testid="stDialog"] button[aria-label="Close"] {{ color: {BRAND['ink']}; }}
[data-testid="stDialog"] .stButton button {{ border-radius: 12px; font-weight: 600; background: {TH['btn']}; border: 1px solid {LINE}; }}
[data-testid="stDialog"] .stButton button[kind="primary"] {{ background: {HEAD}; border-color: {HEAD}; }}
[data-testid="stDialog"] .stButton button[kind="primary"] p {{ color: {TH['firsttxt']}; }}
.dt-rule {{ color: {BRAND['neutral']}; font-size: .9rem; margin: -4px 0 12px; }}
.dt-m {{ min-height: 0; }}
.kpi {{ background: {TH['card']}; border-radius: 16px; padding: 12px 14px; min-height: 126px; }}
.kpi small {{ color: {BRAND['neutral']}; font-weight: 600; display: block; min-height: 32px; line-height: 1.25; }}
.kpi b {{ font-size: 1.2rem; display: block; margin: 4px 0; white-space: nowrap; }}
.kpi i {{ font-style: normal; color: {BRAND['neutral']}; font-size: .74rem; display: block; }}
.kpi u {{ text-decoration: none; font-weight: 700; font-size: .78rem; }}
.s-bad {{ color: {BRAND['danger']}; }} .s-warn {{ color: {BRAND['warning']}; }} .s-ok {{ color: {BRAND['success']}; }} .s-dipantau, .s-netral {{ color: {BRAND['neutral']}; }}
.alert {{ border-top: 1px solid {LINE}; padding: 10px 0; font-size: .88rem; line-height: 1.4; }}
.alert .lv {{ font-weight: 700; font-size: .72rem; letter-spacing: .04em; }}
.lv-kritis {{ color: {BRAND['danger']}; }} .lv-waspada {{ color: {BRAND['warning']}; }}
.queue {{ background: {TH['card']}; border-radius: 18px; padding: 14px 18px; }}
div[data-testid="stPlotlyChart"] {{ background: {TH['card2']}; border-radius: 18px; padding: 8px; }}
div[data-testid="stDataFrame"], div[data-testid="stDataEditor"] {{ border-radius: 14px; overflow: hidden; }}
.stDownloadButton button, .block-container .stButton button {{ border-radius: 12px; font-weight: 600; }}
.stDownloadButton button[kind="primary"] {{ background: {HEAD}; border-color: {HEAD}; }}
.stDownloadButton button[kind="primary"] * {{ color: {TH['firsttxt']}; }}
.block-container .stDownloadButton button, .block-container .stButton button {{ background: {TH['btn']}; border: 1px solid {LINE}; }}
.block-container .stDownloadButton button p {{ color: inherit; }}
.block-container, .block-container p, .block-container label, .block-container li, .block-container h1, .block-container h2, .block-container h3, .block-container div[data-testid="stCaptionContainer"] {{ color: {BRAND['ink']}; }}
.qc.first * {{ color: {TH['firsttxt']}; }}
.qc.first .lv {{ color: {TH['firsttxt']}; }}
[data-testid="stSidebar"] label[data-testid="stRadioOption"]:has(input:checked) * {{ color: #602818 !important; }}
.block-container .stDownloadButton button[kind="primary"] {{ background: {HEAD}; border-color: {HEAD}; }}
.block-container .stDownloadButton button[kind="primary"] * {{ color: {TH['firsttxt']} !important; }}
div[data-testid="stDataFrame"], div[data-testid="stDataEditor"] {{ {'filter: invert(1) hue-rotate(180deg);' if IS_DARK else ''} }}
.st-key-empty_box {{ border: 1.5px dashed {LINE}; border-radius: 18px; background: {TH['card2']}; padding: 48px 24px 40px; margin-top: 22px; align-items: center; }}
.empty {{ text-align: center; }}
.empty b {{ display: block; font-family: Lora, Georgia, serif; font-size: 1.35rem; margin-bottom: 8px; color: {BRAND['ink']}; }}
.empty span {{ color: {BRAND['neutral']}; }}
.flow {{ display: flex; align-items: stretch; gap: 6px; background: {TH['card2']}; border-radius: 18px; padding: 18px 14px; }}
.flow-step {{ flex: 1 1 0; min-width: 0; border: 1px solid; border-radius: 12px; padding: 10px 6px; text-align: center; color: {BRAND['ink']}; }}
.flow-step.hot {{ border-width: 2px; }}
.flow-step b {{ display: block; font-size: .86rem; line-height: 1.25; }}
.flow-step span {{ display: block; font-size: .72rem; color: {BRAND['neutral']}; line-height: 1.25; margin-top: 2px; }}
.flow-step.hot span {{ color: {BRAND['ink']}; }}
.flow-arrow {{ align-self: center; font-size: .7rem; }}
.flow-note {{ font-weight: 700; font-size: .9rem; margin: 8px 2px 0; }}
.cl {{ list-style: none; margin: 0; padding: 4px 16px; background: {TH['card']}; border-radius: 14px; }}
.cl li {{ display: flex; justify-content: space-between; gap: 12px; padding: 10px 0; border-top: 1px solid {LINE}; font-size: .88rem; line-height: 1.35; }}
.cl li:first-child {{ border-top: 0; }}
.cl li b {{ font-variant-numeric: tabular-nums; }}
.cl .cl-h {{ color: {BRAND['neutral']}; font-size: .75rem; font-weight: 600; }}
.cl .cl-h b {{ font-weight: 600; }}
.sb-count {{ font-size: .78rem; opacity: .8; margin-top: -6px; }}
.date-err {{ font-weight: 700; font-size: .85rem; line-height: 1.35; margin: -6px 0 10px; }}
/* ---- tata letak responsif ----
   Kolom Streamlit tidak pernah turun baris di atas 640 px. Kolom di area isi dibuat boleh turun baris
   bila lebarnya kurang dari 300 px, sehingga laptop kecil dan tablet tidak memaksa kolom sempit. */
.block-container {{ container-type: inline-size; }}
.block-container [data-testid="stHorizontalBlock"] {{ flex-wrap: wrap; row-gap: 1rem; }}
.block-container [data-testid="stColumn"] {{ min-width: min(100%, 300px); }}
.st-key-topbar [data-testid="stColumn"] {{ min-width: 0; }}
.st-key-topbar [data-testid="stColumn"]:nth-child(1) {{ flex: 1 1 200px !important; }}
.st-key-topbar [data-testid="stColumn"]:nth-child(2) {{ flex: 3 1 280px !important; }}
.st-key-topbar [data-testid="stColumn"]:nth-child(3) {{ flex: 1 1 150px !important; max-width: 220px; }}
.ttl {{ white-space: nowrap; }}
/* KPI: grid yang turun baris sendiri */
.kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin: 10px 0 4px; }}
.kpis.few {{ grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); }}
.kpis.two {{ max-width: 620px; }}
.kpis.seven {{ grid-template-columns: repeat(7, minmax(0, 1fr)); }}
@container (max-width: 900px) {{ .kpis.seven {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }} }}
@container (max-width: 520px) {{ .kpis.seven {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
/* kartu peringatan: grid 3 / 2 / 1 kolom menurut lebar area isi, tinggi kartu sama per baris */
.st-key-qgrid {{ display: grid !important; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px 18px; margin-top: 8px; }}
.st-key-qgrid > div {{ height: 100%; }}
@container (max-width: 860px) {{ .st-key-qgrid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
@container (max-width: 520px) {{ .st-key-qgrid {{ grid-template-columns: 1fr; }} }}
/* desktop lebar: sidebar selalu terlihat */
@media (min-width: 1025px) {{
  [data-testid="stSidebarCollapseButton"], [data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] {{ display: none !important; }}
  section[data-testid="stSidebar"] {{ transform: none !important; margin-left: 0 !important; min-width: 300px !important; visibility: visible !important; }}
}}
/* tablet dan ponsel: sidebar dibuka lewat tombol Menu */
@media (max-width: 1024px) {{
  .block-container {{ padding-top: 3.4rem !important; }}
  [data-testid="stExpandSidebarButton"] > * {{ display: none !important; }}
  [data-testid="stExpandSidebarButton"] {{ width: auto !important; height: auto !important; }}
  [data-testid="stExpandSidebarButton"]::after {{ content: "☰  Menu"; font-weight: 700; font-size: .9rem; color: {BRAND['ink']}; padding: 9px 16px; border: 1px solid {LINE}; border-radius: 12px; background: {TH['card']}; display: inline-block; }}
}}
@media (max-width: 768px) {{
  .block-container {{ width: calc(100% - 16px) !important; margin: 8px !important; padding: 3.2rem 1rem 1.5rem !important; border-radius: 24px !important; min-height: 0; }}
  .ttl {{ font-size: 1.6rem; }}
  .pill {{ font-size: .8rem; padding: 9px 14px; }}
  .kpi {{ min-height: 0; }}
  .kpi b {{ white-space: normal; }}
  .flow {{ flex-direction: column; }}
  .flow-step {{ flex: none; display: flex; justify-content: space-between; align-items: baseline; gap: 8px; text-align: left; padding: 8px 12px; }}
  .flow-step span {{ margin: 0; text-align: right; }}
  .flow-arrow {{ transform: rotate(90deg); }}
}}
</style>
""", unsafe_allow_html=True)

DATA = st.cache_data(load_all)()
DEF = default_filters(DATA)
KOTA = DATA["branches"].set_index("branch_id").kota
GLYPH = {"ok": "✓", "warn": "◆", "bad": "▲", "dipantau": "●", "netral": "●"}
NAV = ["Overview", "Operasional", "Inventaris", "Keuangan & Menu"]
NAV_ICON = {"Overview": "▦\u2003Overview", "Operasional": "◷\u2003Operasional", "Inventaris": "▤\u2003Inventaris", "Keuangan & Menu": "◈\u2003Keuangan & Menu"}


def init_state() -> None:
    st.session_state.setdefault("f_date", (DEF.start.date(), DEF.end.date()))
    st.session_state.setdefault("f_cabang", list(DEF.cabang))
    st.session_state.setdefault("f_kategori", list(DEF.kategori))


def reset_filters() -> None:
    st.session_state["f_date"] = (DEF.start.date(), DEF.end.date())
    st.session_state["f_cabang"] = list(DEF.cabang)
    st.session_state["f_kategori"] = list(DEF.kategori)


def section(title: str, pb: str) -> None:
    st.markdown(f'<div class="sectionhead">{title}</div><div class="pb">{pb}</div>', unsafe_allow_html=True)


LEVEL = {"kritis": "■ KRITIS", "waspada": "▲ WASPADA"}
# label, keterangan target (Tabel 6 laporan), fungsi format nilai
KPI_SPEC = {
    "revenue": ("Total Revenue", "Target +10% · Lagging", rupiah_juta),
    "orders": ("Total Orders", "Target +10% · Lagging", num),
    "prep": ("Avg. Preparation Time", "Target 8 mnt · Leading", lambda v: "-" if v is None else num(v, 1) + " mnt"),
    "late": ("Delayed Orders", "Target < 10% · Leading", pct),
    "occ": ("Occupancy Rate", "Target 40% · Leading", pct),
    "margin": ("Profit Margin", "Target 40% · Lagging", pct),
    "waste": ("Food Waste", "Target < 5% · Leading", pct),
}


def kpi_card(label: str, value: str, target: str, key: str, raw) -> str:
    code, text = status(key, raw)
    return f'<div class="kpi"><small>{label}</small><b>{value}</b><i>{target}</i><u class="s-{code}">{GLYPH[code]} {text}</u></div>'


def kpi_row(cards: list[str], cls: str = "") -> None:
    st.markdown(f'<div class="kpis {cls}">{"".join(cards)}</div>', unsafe_allow_html=True)


def kpi(key: str) -> str:
    label, target, fmt_value = KPI_SPEC[key]
    return kpi_card(label, fmt_value(K[key]), target, key, K[key])


def alert_html(a) -> str:
    return (f'<div class="alert"><span class="lv lv-{a.level}">{LEVEL[a.level]}</span><br><b>{a.title}</b><br>{a.evidence}'
            f'<br>Tindakan: {a.action}<br><span class="pb">Lihat grafik di halaman {a.page}</span></div>')


def quick_card(a, first: bool) -> str:
    return (f'<div class="qc{" first" if first else ""}"><span class="lv lv-{a.level}">{LEVEL[a.level]}</span><b>{a.title}</b>{a.evidence}'
            f'<br>Tindakan: {a.action}<span class="pg">Halaman {a.page}</span></div>')


def go_to_page(page: str) -> None:
    st.session_state["page"] = page


def show_alert_detail(a) -> None:
    """Detail peringatan (wireframe 08): aturan, nilai, rincian per cabang, tindakan, tautan ke halaman terkait."""

    def body():
        d = alert_detail(a.key, AP)
        st.markdown(f'<span class="lv lv-{a.level}" style="font-weight:700;font-size:.75rem">{LEVEL[a.level]}</span>'
                    f'<div class="dt-rule">Aturan: {d.rule}</div>', unsafe_allow_html=True)
        kpi_row([f'<div class="kpi dt-m"><small>{label}</small><b>{html.escape(value)}</b></div>' for label, value in d.metrics], "few")
        section(d.table_title, "Dihitung dari data sesuai filter aktif")
        st.dataframe(d.table, hide_index=True, width="stretch")
        section("Tindakan yang disarankan", "")
        st.markdown(a.action)
        c1, c2 = st.columns(2)
        if c1.button(f"Lihat grafik di {a.page}", type="primary", on_click=go_to_page, args=(a.page,), key="dlg_go", width="stretch"):
            st.rerun()
        if c2.button("Tutup", key="dlg_close", width="stretch"):
            st.rerun()

    st.dialog(a.title, width="large")(body)()


def empty_state(title: str, message: str) -> None:
    """Kondisi khusus (wireframe 06 dan 07): isi halaman diganti pesan dan tombol atur ulang filter."""
    with st.container(key="empty_box"):
        st.markdown(f'<div class="empty"><b>{title}</b><span>{message}</span></div>', unsafe_allow_html=True)
        st.button("Atur ulang filter", on_click=reset_filters, key="reset_main")


init_state()

# ---------------- sidebar: logo, navigasi, filter ----------------
with st.sidebar:
    st.image(str(ROOT / "assets" / "logo-sidebar.png"), width="stretch")
    st.button("Atur ulang filter", on_click=reset_filters, width="stretch")
    st.toggle("Mode gelap", key="dark")
    st.markdown('<div class="sb-h">HALAMAN</div>', unsafe_allow_html=True)
    PAGE = st.radio("Halaman", NAV, format_func=lambda p: NAV_ICON[p], label_visibility="collapsed", key="page")
    st.markdown('<div class="sb-h">FILTER (BERLAKU DI SEMUA HALAMAN)</div>', unsafe_allow_html=True)
    st.date_input("Tanggal", min_value=DEF.start.date(), max_value=DEF.end.date(), key="f_date", format="DD/MM/YYYY")
    rng = st.session_state["f_date"]
    DATE_OK = isinstance(rng, (tuple, list)) and len(rng) == 2
    if not DATE_OK:
        st.markdown('<div class="date-err">Rentang tanggal belum lengkap. Pilih tanggal akhir.</div>'
                    '<style>[data-testid="stSidebar"] [data-testid="stDateInput"] [data-baseweb="input"]'
                    ' { outline: 2px solid #FFFFFF; }</style>', unsafe_allow_html=True)
    # Label expander dibuat tetap: label yang berubah membuat expander menutup setiap kali pilihan diubah.
    with st.expander("Cabang"):
        st.multiselect("Cabang", options=list(DEF.cabang), format_func=lambda b: KOTA[b], key="f_cabang", label_visibility="collapsed", placeholder="Pilih cabang")
    with st.expander("Kategori menu"):
        st.multiselect("Kategori menu", options=list(DEF.kategori), key="f_kategori", label_visibility="collapsed", placeholder="Pilih kategori")
    st.markdown(f'<div class="sb-count">{len(st.session_state["f_cabang"])} dari {len(DEF.cabang)} cabang · '
                f'{len(st.session_state["f_kategori"])} dari {len(DEF.kategori)} kategori dipilih</div>', unsafe_allow_html=True)

CAB, KAT = tuple(st.session_state["f_cabang"]), tuple(st.session_state["f_kategori"])
PROBLEM = None  # (judul, pesan) bila isi halaman tidak dapat ditampilkan
AP = None
if DATE_OK:
    start, end = pd.Timestamp(rng[0]), pd.Timestamp(rng[1])
if not DATE_OK:
    PROBLEM = ("Rentang tanggal belum lengkap", "Pilih tanggal akhir pada filter Tanggal. Isi halaman tampil lagi setelah rentang lengkap.")
elif not CAB or not KAT:
    PROBLEM = ("Data tidak tersedia", "Pilih minimal satu cabang dan satu kategori menu.")
else:
    F = Filters(start, end, CAB, KAT)
    AP = apply_filters(DATA, F)
    if AP["orders"].empty:
        PROBLEM = ("Data tidak tersedia", "Tidak ada pesanan yang cocok dengan filter. Ubah rentang tanggal, cabang, atau kategori menu.")

# ---------------- bilah atas ----------------
with st.container(key="topbar"):
    t1, t2, t3 = st.columns([2.2, 4, 1.3], vertical_alignment="center")
t1.markdown(f'<div class="ttl">{PAGE}</div>', unsafe_allow_html=True)
periode = f"Menampilkan {start:%d %b} - {end:%d %b %Y}" if DATE_OK else "Rentang tanggal belum lengkap"
t2.markdown(f'<span class="pill">{periode} · {len(CAB)} cabang · {len(KAT)} kategori · data fiktif</span>', unsafe_allow_html=True)
csv = b"" if PROBLEM else AP["orders"].drop(columns=["jam", "hari"], errors="ignore").to_csv(index=False).encode("utf-8-sig")
t3.download_button("Unduh CSV", csv, file_name="pesanan_terfilter.csv", mime="text/csv", width="stretch",
                   help="Pesanan selesai sesuai filter aktif", disabled=PROBLEM is not None)

if PROBLEM:
    empty_state(*PROBLEM)
    st.stop()

K = kpis(AP)
ALERTS = compute_alerts(AP)

with st.sidebar:
    st.markdown('<div class="sb-h">KONDISI CEPAT</div>', unsafe_allow_html=True)
    sk = K["stok_kritis"] / max(K["stok_total"], 1) * 100
    st.markdown(f'Stok kritis<div class="bar"><i style="width:{sk:.0f}%"></i></div><small>{K["stok_kritis"]} dari {K["stok_total"]} item di bawah minimum</small>', unsafe_allow_html=True)
    wv = min((K["waste"] or 0) / 10 * 100, 100)
    st.markdown(f'<div style="margin-top:12px">Food waste</div><div class="bar"><i style="width:{wv:.0f}%"></i></div><small>{pct(K["waste"])} (batas 5%)</small>', unsafe_allow_html=True)

# ---------------- Overview ----------------
if PAGE == "Overview":
    section("Antrean tindakan", f"{len(ALERTS)} aturan aktif dari 6")
    if ALERTS:
        opened = None
        with st.container(key="qgrid"):
            for i, a in enumerate(ALERTS):
                with st.container(key=f"qc_{a.key}{'_first' if i == 0 else ''}"):
                    st.markdown(quick_card(a, i == 0), unsafe_allow_html=True)
                    if st.button("Lihat detail", key=f"det_{a.key}"):
                        opened = a
        if opened:
            show_alert_detail(opened)
    else:
        st.success("Tidak ada tindakan hari ini. Semua aturan bisnis berada dalam batas.")
    section("Ringkasan KPI", "Target dan status mengikuti Tabel 6 laporan")
    kpi_row([kpi(k) for k in KPI_SPEC], "seven")
    section("Revenue harian", "PB-01 · Line chart")
    mode = st.radio("Tampilan", ["Total", "Per cabang"], horizontal=True, label_visibility="collapsed", key="rev_mode")
    st.plotly_chart(charts.revenue_line(AP, per_cabang=mode == "Per cabang"), width="stretch")
    a, b = st.columns(2)
    with a:
        section("Menu terlaris (porsi terjual)", "PB-02 · Bar chart")
        st.plotly_chart(charts.top_menu(AP), width="stretch")
    with b:
        section("Revenue per cabang", "PB-01 · Peta titik")
        st.plotly_chart(charts.branch_map(AP), width="stretch")
        rows = "".join(f"<li><span>{html.escape(k)}</span><b>{rupiah_juta(v)}</b></li>" for k, v in revenue_by_branch(AP).items())
        st.markdown(f'<ol class="cl"><li class="cl-h"><span>Cabang</span><b>Revenue</b></li>{rows}</ol>', unsafe_allow_html=True)

# ---------------- Operasional ----------------
if PAGE == "Operasional":
    st.caption("Filter kategori tidak memengaruhi heatmap okupansi.")
    kpi_row([kpi(k) for k in ("prep", "late", "occ")], "few")
    lc, rc = st.columns([2.3, 1])
    with lc:
        section("Kapan dan di mana meja penuh? Okupansi per zona dan jam", "PB-03, PB-06 · Heatmap")
        st.plotly_chart(charts.occupancy_heatmap(AP), width="stretch")
        section("Alur proses pesanan", "PB-12 · Diagram alur (kualitatif)")
        st.markdown(charts.flow_html(slowest_station(AP["items"])), unsafe_allow_html=True)
    with rc:
        sel = [a for a in ALERTS if a.key in ("peak", "underused", "delay")]
        body = "".join(alert_html(a) for a in sel) or '<div class="alert">Tidak ada peringatan operasional.</div>'
        st.markdown(f'<div class="queue"><b style="font-family:Lora,serif">Catatan dari data</b>{body}</div>', unsafe_allow_html=True)
    a, b, c = st.columns([1.3, 1.1, 0.8])
    with a:
        section("Sebaran waktu persiapan", "PB-04 · Histogram · merah = terlambat (> 15 menit)")
        st.plotly_chart(charts.prep_hist(AP), width="stretch")
    with b:
        section("Waktu per station dapur", "PB-05 · Box plot")
        st.plotly_chart(charts.station_box(AP), width="stretch")
        st.caption(f"Nilai maksimum {num(AP['items'].waktu_station_menit.max(), 1)} menit berada di luar skala grafik.")
    with c:
        section("Pesanan terlambat", "PB-04 · Angka ringkas")
        od = AP["orders"]
        lunch = od.jam.between(12, 13)
        st.markdown(f"<div style='font-family:Lora,serif;font-size:3rem;font-weight:700'>{pct(K['late'])}</div>pesanan melewati 15 menit (batas 10%)", unsafe_allow_html=True)
        if lunch.any() and (~lunch).any():
            st.markdown(f"**{pct((od[lunch].waktu_persiapan_menit > 15).mean() * 100)}** pada 12.00-13.59<br>**{pct((od[~lunch].waktu_persiapan_menit > 15).mean() * 100)}** pada jam lain", unsafe_allow_html=True)

# ---------------- Inventaris ----------------
if PAGE == "Inventaris":
    st.caption("Stok adalah data snapshot 14 hari tanpa tanggal. Filter tanggal dan kategori menu tidak berlaku di halaman ini; filter cabang berlaku.")
    kpi_row([kpi_card("Item stok kritis", f"{K['stok_kritis']} dari {K['stok_total']}", "stok akhir < stok minimum", "stok", None),
             kpi("waste")], "few two")
    lc, rc = st.columns([2, 1])
    with lc:
        section("Daftar bahan yang perlu dipesan", "PB-07 · Tabel kerja")
        inv = AP["inventory"]
        t = critical_stock(inv)
        t["Cabang"] = t.branch_id.map(KOTA)
        t["Kurang"] = (t.stok_minimum - t.stok_akhir).round(1)
        t["Terbuang 14 hr (%)"] = (t.pct_terbuang * 100).round(1)
        t.insert(0, "Pilih", [i < 3 for i in range(len(t))])
        view = t[["Pilih", "nama_bahan", "Cabang", "stok_akhir", "stok_minimum", "Kurang", "satuan", "Terbuang 14 hr (%)"]].rename(
            columns={"nama_bahan": "Bahan", "stok_akhir": "Stok akhir", "stok_minimum": "Minimum", "satuan": "Satuan"})
        if view.empty:
            st.success("Tidak ada bahan di bawah stok minimum pada cabang terpilih.")
        else:
            edited = st.data_editor(view, hide_index=True, width="stretch", disabled=[c for c in view.columns if c != "Pilih"], key="tbl_stok_" + "_".join(F.cabang))  # key per cabang agar centang tidak pindah ke bahan lain
            pick = edited[edited["Pilih"]].drop(columns=["Pilih"])
            st.caption(f"{len(pick)} item dipilih. Draf pesanan berisi bahan terpilih beserta jumlah kekurangannya.")
            st.download_button("Buat pesanan pengadaan (unduh draf CSV)", pick.to_csv(index=False).encode("utf-8-sig"),
                               file_name="draf_pesanan_pengadaan.csv", mime="text/csv", type="primary", disabled=pick.empty)
    with rc:
        section("Food waste per bahan (batas 5%)", "PB-08 · Bar chart · garis putus = batas 5%")
        st.plotly_chart(charts.waste_bar(AP), width="stretch")
        section("Item stok kritis per cabang", "PB-07 · Bar chart")
        st.plotly_chart(charts.stock_by_branch(AP), width="stretch")
    section("Bahan paling mendekati habis", "PB-07 · Bar chart")
    if inv.stok_kritis.any():
        st.plotly_chart(charts.stock_chart(AP), width="stretch")

# ---------------- Keuangan & Menu ----------------
if PAGE == "Keuangan & Menu":
    m, low, share = low_margin_menu(AP)
    kpi_row([kpi("margin"), kpi_card("Menu margin < 25%", f"{len(low)} dari {len(m)}", f"{pct(share)} porsi terjual", "low", None)], "few two")
    lc, rc = st.columns([2, 1])
    with lc:
        section("Apakah menu laris juga menguntungkan?", "PB-10 · Scatter plot")
        st.plotly_chart(charts.menu_scatter(AP), width="stretch")
    with rc:
        section(f"{len(low)} menu bermargin di bawah 25%", "PB-09 · Tabel")
        if low.empty:
            st.success("Tidak ada menu bermargin di bawah 25% pada kategori terpilih.")
        else:
            tab = pd.DataFrame({"Menu": low.nama_menu, "Harga": low.harga_jual.map(rupiah), "Margin": (low.margin_pct * 100).map(lambda v: pct(v)), "Porsi": low.porsi.map(num)})
            st.dataframe(tab, hide_index=True, width="stretch")
            st.download_button("Tinjau harga: unduh daftar menu (CSV)", low[["nama_menu", "kategori", "harga_jual", "food_cost", "margin_pct", "porsi"]].to_csv(index=False).encode("utf-8-sig"),
                               file_name="menu_margin_rendah.csv", mime="text/csv", type="primary")
    a, b, c = st.columns([1.5, 1, 1.2])
    with a:
        section("Kata yang sering muncul di ulasan", "PB-11 · Word cloud (kualitatif)")
        img = charts.wordcloud_image(AP["feedback"])
        if img is not None:
            st.image(img, width="stretch")
            st.caption("Merah = keluhan. Ukuran = frekuensi di ulasan.")
        else:
            st.info("Tidak ada ulasan pada filter ini.")
    with b:
        section("Distribusi rating", "PB-11 · Bar chart")
        st.plotly_chart(charts.rating_bar(AP), width="stretch")
        if len(AP["feedback"]):
            st.caption(f"Rata-rata rating {num(AP['feedback'].rating.mean(), 1)} dari {num(len(AP['feedback']))} ulasan.")
    with c:
        section("Keluhan terbanyak", "PB-11 · Daftar")
        kel = charts.top_complaints(AP["feedback"])
        if kel.empty:
            st.info("Tidak ada keluhan pada filter ini.")
        else:
            # Daftar HTML agar teks keluhan turun baris dan jumlah ulasan selalu terlihat, juga di ponsel
            rows = "".join(f"<li><span>{html.escape(k)}</span><b>{num(v)}</b></li>" for k, v in zip(kel.Keluhan, kel.Ulasan))
            st.markdown(f'<ol class="cl"><li class="cl-h"><span>Keluhan</span><b>Ulasan</b></li>{rows}</ol>', unsafe_allow_html=True)
