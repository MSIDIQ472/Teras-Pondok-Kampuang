"""Visualisasi Plotly. Setiap fungsi menerima data hasil filter dan mengembalikan Figure."""
from __future__ import annotations

import re
import threading
from collections import Counter

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from fmt import num
from metrics import LATE_MINUTES, critical_stock, menu_with_popularity, waste_by_bahan
from theme import BRAND, DARK, HEAT_SCALE, HEAT_SCALE_DARK

# Tema disimpan per thread. Streamlit menjalankan setiap sesi pengguna di thread sendiri dalam satu proses,
# sehingga variabel global biasa akan membuat mode gelap satu pengguna ikut terpakai oleh pengguna lain.
_LOCAL = threading.local()


def is_dark() -> bool:
    return getattr(_LOCAL, "dark", False)


def set_theme(dark: bool) -> None:
    _LOCAL.dark = bool(dark)


class _Palette:
    """Akses warna seperti dict, mengikuti tema thread yang sedang berjalan."""

    def __getitem__(self, key: str) -> str:
        return (DARK if is_dark() else BRAND)[key]


C = _Palette()


def heat_scale() -> list:
    return HEAT_SCALE_DARK if is_dark() else HEAT_SCALE

def _style(fig: go.Figure, h: int = 320, legend: bool = False) -> go.Figure:
    fig.update_layout(legend_font_color=C["ink"], height=h, margin=dict(l=8, r=48, t=8, b=8), font=dict(family="Inter, Segoe UI, sans-serif", color=C["ink"], size=13), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", showlegend=legend)
    fig.update_xaxes(gridcolor=C["line"], zeroline=False)
    fig.update_yaxes(gridcolor=C["line"], zeroline=False)
    return fig


def revenue_line(ap: dict, per_cabang: bool = False) -> go.Figure:
    it = ap["items"]
    fig = go.Figure()
    if len(it):
        if per_cabang:
            kota = ap["branches"].set_index("branch_id").kota
            d = it.groupby(["tanggal", "branch_id"]).revenue_item.sum().reset_index()
            palette = [C["primary"], C["secondary"], C["olive"], C["danger"]]
            for i, (b, g) in enumerate(d.groupby("branch_id")):
                fig.add_trace(go.Scatter(x=g.tanggal, y=g.revenue_item / 1e6, mode="lines+markers", name=kota[b],
                                         line=dict(color=palette[i % 4], width=2.5)))
        else:
            d = it.groupby("tanggal").revenue_item.sum().reset_index()
            fig.add_trace(go.Scatter(x=d.tanggal, y=d.revenue_item / 1e6, mode="lines+markers", name="Total",
                                     line=dict(color=C["primary"], width=3)))
        for t in sorted(it.tanggal.unique()):
            if pd.Timestamp(t).day_of_week >= 5:
                fig.add_vrect(x0=pd.Timestamp(t) - pd.Timedelta(hours=12), x1=pd.Timestamp(t) + pd.Timedelta(hours=12),
                              fillcolor=C["secondary"], opacity=0.18, line_width=0)
    fig.update_yaxes(title="Revenue (Rp juta)", rangemode="tozero")
    fig.update_xaxes(title="Tanggal (area krem = akhir pekan)", tickformat="%d %b")
    return _style(fig, 320, legend=per_cabang)


def top_menu(ap: dict, n: int = 8) -> go.Figure:
    d = ap["items"].groupby("nama_menu").qty.sum().sort_values(ascending=False).head(n).iloc[::-1]
    fig = go.Figure(go.Bar(x=d.values, y=d.index, orientation="h", marker_color=C["primary"],
                           text=[num(v) for v in d.values], textposition="outside", cliponaxis=False))
    fig.update_xaxes(title="Porsi terjual")
    return _style(fig, 340)


def branch_map(ap: dict) -> go.Figure:
    rev = ap["items"].groupby("branch_id").revenue_item.sum() / 1e6
    b = ap["branches"].copy()
    b["rev"] = b.branch_id.map(rev).fillna(0.0)
    b["label"] = b.kota + "<br>Rp" + b.rev.map(lambda v: num(v, 1)) + " jt"
    b["size"] = b.rev.clip(lower=1)  # ukuran titik minimal 1 agar cabang kecil tetap terlihat
    b["rev_txt"] = b.rev.map(lambda v: num(v, 2))
    kw = dict(lat="latitude", lon="longitude", size="size", size_max=38, hover_name="kota", text="label",
              custom_data=["rev_txt"], zoom=7, center=dict(lat=-0.6, lon=100.45), color_discrete_sequence=[C["primary"]])
    try:
        fig = px.scatter_map(b, map_style="open-street-map", **kw)
    except AttributeError:  # plotly < 5.24
        fig = px.scatter_mapbox(b, mapbox_style="open-street-map", **kw)
    fig.update_traces(textposition="middle right", hovertemplate="%{hovertext}<br>Revenue: Rp%{customdata[0]} jt<extra></extra>")
    return _style(fig, 340)


def occupancy_heatmap(ap: dict) -> go.Figure:
    oc = ap["occupancy"]
    zones = ["Teras", "Pondok", "Lesehan"]
    hours = list(range(10, 22))
    g = oc.groupby(["zona", "jam"])[["meja_terisi", "total_meja"]].sum()
    z = [[(g.loc[(zn, h), "meja_terisi"] / g.loc[(zn, h), "total_meja"]) if (zn, h) in g.index else np.nan for h in hours] for zn in zones]
    fig = go.Figure(go.Heatmap(z=z, x=[f"{h:02d}.00" for h in hours], y=zones, zmin=0, zmax=0.8, colorscale=heat_scale(),
                               texttemplate="%{z:.0%}", xgap=2, ygap=2, colorbar=dict(title="Okupansi", tickformat=".0%")))
    fig.update_xaxes(type="category")
    fig.update_yaxes(autorange="reversed")
    fig.add_shape(type="rect", x0=1.5, x1=3.5, y0=-0.5, y1=0.5, line=dict(color=C["danger"], width=2.5, dash="dot"))
    return _style(fig, 260)


def flow_diagram(slowest: tuple[str, float] | None = None) -> go.Figure:
    steps = [("Pesanan masuk", "kasir atau aplikasi"), ("Dicatat", "sistem kasir"), ("Dapur", "4 station"),
             ("Siap saji", "semua item selesai"), ("Disajikan", "meja atau kurir"), ("Dibayar", "selesai")]
    fig = go.Figure()
    w, gap = 14.0, 3.2
    for i, (a, b) in enumerate(steps):
        x0 = i * (w + gap)
        hot = i == 2
        fig.add_shape(type="rect", x0=x0, x1=x0 + w, y0=8, y1=20, line=dict(color=C["primary"], width=2 if hot else 1),
                      fillcolor=C["secondary"] if hot else (C["panel"] if is_dark() else "#FFFFFF"), layer="below")
        fig.add_annotation(x=x0 + w / 2, y=16, text=f"<b>{a}</b>", showarrow=False, font=dict(size=13))
        fig.add_annotation(x=x0 + w / 2, y=11.5, text=b, showarrow=False, font=dict(size=11, color=C["neutral"]))
        if i < len(steps) - 1:
            fig.add_annotation(x=x0 + w + gap - 0.3, y=14, ax=x0 + w + 0.3, ay=14, xref="x", yref="y", axref="x", ayref="y",
                               showarrow=True, arrowhead=2, arrowwidth=2, arrowcolor=C["primary"], text="")
    if slowest:
        fig.add_annotation(x=2 * (w + gap) + w / 2, y=3, text=f"<b>Hambatan: {slowest[0]} rata-rata {num(slowest[1], 1)} menit</b>",
                           showarrow=False, font=dict(color=C["danger"], size=13))
    fig.update_xaxes(visible=False, range=[-0.5, 6 * (w + gap)])
    fig.update_yaxes(visible=False, range=[0, 24])
    return _style(fig, 170)


def prep_hist(ap: dict) -> go.Figure:
    s = ap["orders"].waktu_persiapan_menit
    edges = [0, 5, 10, 15, 20, 25, 30, np.inf]
    labels = ["0-5", "5-10", "10-15", "15-20", "20-25", "25-30", "30+"]
    # Interval tertutup di kanan, (10, 15] dan seterusnya: nilai tepat 15 menit belum terlambat (terlambat = > 15)
    cnt = pd.cut(s, edges, right=True, include_lowest=True).value_counts().sort_index()
    colors = [C["danger"] if e >= LATE_MINUTES else C["secondary"] for e in edges[:-1]]
    fig = go.Figure(go.Bar(x=labels, y=cnt.values, marker_color=colors, text=[num(v) for v in cnt.values], textposition="outside", cliponaxis=False))
    fig.update_xaxes(title="Waktu persiapan (menit); merah = terlambat (> 15 menit)")
    fig.update_yaxes(title="Jumlah pesanan")
    return _style(fig, 320)


def station_box(ap: dict) -> go.Figure:
    it = ap["items"]
    order = it.groupby("station").waktu_station_menit.mean().sort_values(ascending=False).index.tolist()
    fig = px.box(it, x="station", y="waktu_station_menit", category_orders={"station": order},
                 color_discrete_sequence=[C["secondary"]], points="outliers")
    fig.add_hline(y=LATE_MINUTES, line_dash="dash", line_color=C["danger"], annotation_text="batas 15 menit",
                  annotation_position="top right")
    fig.update_yaxes(title="Waktu station (menit)", range=[0, 35])
    fig.update_xaxes(title="")
    return _style(fig, 320)


def stock_chart(ap: dict, n: int = 6) -> go.Figure:
    inv = ap["inventory"]
    kota = ap["branches"].set_index("branch_id").kota
    k = critical_stock(inv).head(n).iloc[::-1]
    names = k.nama_bahan + " (" + k.branch_id.map(kota) + ")"
    fig = go.Figure()
    fig.add_trace(go.Bar(x=k.stok_akhir, y=names, orientation="h", name="Stok akhir", marker_color=C["danger"],
                         text=[f"{num(a, 1)} / min {num(b, 1)} {s}" for a, b, s in zip(k.stok_akhir, k.stok_minimum, k.satuan)], textposition="outside", cliponaxis=False))
    fig.add_trace(go.Scatter(x=k.stok_minimum, y=names, mode="markers", name="Stok minimum",
                             marker=dict(symbol="line-ns", size=26, color=C["ink"], line=dict(width=3, color=C["ink"]))))
    fig.update_xaxes(title="Jumlah (satuan sesuai bahan)", range=[0, max(k.stok_minimum.max() * 1.7, 1)] if len(k) else None)
    return _style(fig, 330, legend=True)


def waste_bar(ap: dict, n: int = 6) -> go.Figure:
    w = waste_by_bahan(ap["inventory"]).head(n).iloc[::-1]
    fig = go.Figure(go.Bar(x=w.values, y=w.index, orientation="h", marker_color=[C["danger"] if v > 5 else C["primary"] for v in w.values],
                           text=[num(v, 1) + "%" for v in w.values], textposition="outside", cliponaxis=False))
    fig.add_vline(x=5, line_dash="dash", line_color=C["danger"], annotation_text="batas 5%")
    fig.update_xaxes(title="Bahan terbuang (% dari dibeli)")
    return _style(fig, 300)


def stock_by_branch(ap: dict) -> go.Figure:
    inv = ap["inventory"]
    kota = ap["branches"].set_index("branch_id").kota
    c = inv[inv.stok_kritis].groupby("branch_id").size().reindex(sorted(inv.branch_id.unique()), fill_value=0)
    fig = go.Figure(go.Bar(x=c.values, y=[kota[b] for b in c.index], orientation="h",
                           marker_color=[C["danger"] if v > 5 else C["primary"] for v in c.values],
                           text=[f"{v} item" for v in c.values], textposition="outside", cliponaxis=False))
    fig.update_xaxes(title="Jumlah item di bawah stok minimum", dtick=2)
    fig.update_yaxes(autorange="reversed")
    return _style(fig, 240)


def menu_scatter(ap: dict) -> go.Figure:
    m = menu_with_popularity(ap)
    m["margin"] = m.margin_pct * 100
    m["warna"] = np.where(m.margin_rendah, "Margin < 25%", "Margin >= 25%")
    fig = px.scatter(m, x="porsi", y="margin", color="warna", hover_name="nama_menu",
                     color_discrete_map={"Margin < 25%": C["danger"], "Margin >= 25%": C["secondary"]},
                     hover_data={"harga_jual": ":,", "porsi": True, "margin": ":.1f", "warna": False})
    low = m[m.margin_rendah]
    fig.add_trace(go.Scatter(x=low.porsi, y=low.margin, mode="text", text=low.nama_menu, textposition=["top center", "bottom center", "middle right", "middle left"] * 5,
                             textfont=dict(color=C["danger"], size=11), showlegend=False, hoverinfo="skip"))
    fig.update_traces(marker=dict(size=11, line=dict(width=1, color=C["primary"])), selector=dict(mode="markers"))
    fig.add_hline(y=25, line_dash="dash", line_color=C["danger"], annotation_text="batas margin 25%", annotation_position="bottom right")
    fig.update_xaxes(title="Jumlah porsi terjual")
    fig.update_yaxes(title="Margin menu (%)")
    return _style(fig, 400, legend=True)


def rating_bar(ap: dict) -> go.Figure:
    c = ap["feedback"].rating.value_counts().reindex([1, 2, 3, 4, 5], fill_value=0)
    cols = [C["danger"], C["danger"], C["secondary"], C["olive"], C["olive"]]
    fig = go.Figure(go.Bar(x=[str(i) for i in c.index], y=c.values, marker_color=cols, text=[num(v) for v in c.values], textposition="outside", cliponaxis=False))
    fig.update_xaxes(title="Rating (1-5)")
    fig.update_yaxes(title="Jumlah ulasan")
    return _style(fig, 280)


STOP = {"dan", "yang", "di", "pada", "saat", "untuk", "dari", "ke", "dengan", "padahal", "masih", "terasa", "seperti", "agak",
        "sesuai", "pas", "harus", "untuk", "terlalu", "datang", "keluar", "jam"}
NEG = {"lama", "panas", "mahal", "kehabisan", "menunggu", "penuh", "antrean", "panjang", "kurang"}
NEG_PHRASE = re.compile("|".join(sorted(NEG)))


def word_frequencies(fb: pd.DataFrame) -> Counter:
    words: Counter = Counter()
    for t in fb.ulasan.dropna():
        for w in re.findall(r"[a-zA-Z]+", t.lower()):
            if w not in STOP and len(w) > 2:
                words[w] += 1
    return words


def wordcloud_image(fb: pd.DataFrame):
    """Mengembalikan gambar PIL, atau None bila ulasan kosong atau pustaka wordcloud tidak ada."""
    freq = word_frequencies(fb)
    if not freq:
        return None
    try:
        from wordcloud import WordCloud
    except ImportError:
        return None

    def color(word, **kw):
        return C["danger"] if word in NEG else (C["olive"] if word in {"teras", "pondok", "kampung", "bersih", "sejuk"} else C["primary"])

    wc = WordCloud(width=900, height=420, background_color=("#2B1D16" if is_dark() else "white"), color_func=color, prefer_horizontal=1.0, max_words=40, max_font_size=64, min_font_size=12,
                   relative_scaling=0.5, random_state=42).generate_from_frequencies(dict(freq))
    return wc.to_image()


def top_complaints(fb: pd.DataFrame, n: int = 4) -> pd.DataFrame:
    s = fb.ulasan.dropna().str.split(r"\. ").explode().str.strip()
    s = s[s.str.contains(NEG_PHRASE)]
    c = s.value_counts().head(n)
    return pd.DataFrame({"Keluhan": c.index, "Jumlah ulasan": c.values})
