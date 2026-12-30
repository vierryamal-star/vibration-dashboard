import html

import altair as alt
import pandas as pd
import streamlit as st

from utils import (ZB, ZC, STALE_DAYS, add_zone_cols, age_label, days_since,
                   get_threshold, load_history, render_app_sidebar)

st.set_page_config(page_title="Monitor Vibrasi — PLTU TBK", page_icon="⚡", layout="wide")

st.markdown("""<style>
[data-testid="stSidebarNav"]{display:none}
.block-container{padding-top:2.5rem;max-width:1440px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin:8px 0 14px}
.stats div{background:#fff;border:1px solid #dde3ea;border-radius:14px;padding:16px 18px;font-size:12px}
.stats span{font-weight:700;opacity:.75}.stats small{opacity:.7}
.stats b{display:block;font-size:32px;font-weight:800;line-height:1}
div[class*="st-key-card_"]{position:relative;background:#fff;border:1px solid #dde3ea;border-radius:16px;padding:16px;border-left:5px solid #94a3b8}
div[class*="st-key-card_"]:hover,div[class*="st-key-card_"]:focus-within{border-color:#0f766e;box-shadow:0 0 0 1px #0f766e}
div[class*="st-key-open_"]{position:absolute;inset:0;z-index:2}
div[class*="st-key-open_"] *{width:100%;height:100%}
div[class*="st-key-open_"] button{opacity:0;cursor:pointer}
div[class*="st-key-card_"]{padding:20px 22px !important;box-sizing:border-box;margin-bottom:8px}
div[class*="st-key-card_"] [data-testid="stMarkdownContainer"]{margin-bottom:0 !important}
</style>""", unsafe_allow_html=True)

def umur(tanggal):
    hari = days_since(tanggal)
    c = "#15803d" if hari <= 7 else "#b45309" if hari <= 14 else "#c2410c" if hari <= 30 else "#dc2626"
    return (f'<span style="color:{c};background:{c}18;border:1px solid {c}55;border-radius:99px;'
            f'padding:1px 8px;font-weight:700;white-space:nowrap">🕒 {age_label(hari)}</span>')


render_app_sidebar()
st.title("Monitor vibrasi")

df = load_history()
if df.empty:
    st.info("Belum ada data. Upload Excel di menu Data & Kelola.")
    st.stop()
last = df["date"].max()
st.markdown(f"Data terakhir {last:%d %b %Y} " + umur(last), unsafe_allow_html=True)
if days_since(last) > STALE_DAYS:
    st.warning("Data sudah usang. Cek apakah hasil ukur terbaru sudah di-upload.")

c1, c2, c3 = st.columns([3, 2, 2])
unit = c1.selectbox("Bagian unit", ["Semua"] + sorted(df["unit"].dropna().unique()))
daftar = df if unit == "Semua" else df[df["unit"] == unit]
cari = c2.selectbox("Equipment", ["Semua"] + sorted(daftar["equipment"].dropna().unique()))
tgl = c3.date_input("Tanggal ukur (kosong = terbaru)", value=None)

view = df if unit == "Semua" else df[df["unit"] == unit]
if cari != "Semua":
    view = view[view["equipment"] == cari]
if tgl:
    view = view[view["date"].dt.date == tgl]
if view.empty:
    st.info("Tidak ada data untuk filter ini.")
    st.stop()

keys = ["unit", "equipment", "titik", "direction"]
latest = add_zone_cols(view.sort_values("date", kind="stable").drop_duplicates(keys, keep="last"))

NAMES = {"ZONE D": "Danger", "ZONE C": "Warning", "ZONE B": "Pre Warning", "ZONE A": "Accepted"}
def kartu(judul, nilai, baris1, baris2, c):
    return (f'<div style="border-left:4px solid {c}"><span>{judul}</span><b style="color:{c}">{nilai}</b>'
            f'{baris1}<br><small>{baris2}</small></div>')


jml_eq = len(latest[["unit", "equipment"]].drop_duplicates())
blok = kartu("📊 Total titik", len(latest), f"{jml_eq} equipment",
             f'{latest["unit"].nunique()} bagian unit', "#0d9488")
for z, ikon in zip(NAMES, ["🔴", "🟡", "🟢", "🔵"]):
    g = latest[latest["zone"] == z]
    detail = "Tidak ada titik"
    if not g.empty:
        m = g.loc[g["value"].idxmax()]
        detail = f'Tertinggi {m["value"]:.2f} mm/s<br>{html.escape(str(m["equipment"]))}, {html.escape(str(m["titik"]))} ({m["direction"]})'
    blok += kartu(f"{ikon} {NAMES[z]} ({z[-1]})", len(g),
                  f'{len(g) / len(latest):.0%} dari titik, {len(g[["unit", "equipment"]].drop_duplicates())} equipment',
                  detail, ZC[z])
st.markdown(f'<div class="stats">{blok}</div>', unsafe_allow_html=True)


@st.dialog("Tren vibrasi", width="large")
def show_trend(unit_name, eq, awal):
    st.subheader(eq)
    st.caption(unit_name)
    data = df[(df["unit"] == unit_name) & (df["equipment"] == eq)]
    dirs = sorted(data["direction"].unique())
    arah = st.radio("Arah", dirs, index=dirs.index(awal), horizontal=True, key=f"arah_{unit_name}_{eq}")
    data = data[data["direction"] == arah]
    thr = get_threshold(eq)
    line = alt.Chart(data).mark_line(point=True).encode(
        x=alt.X("date:T", title=None), y=alt.Y("value:Q", title="mm/s"),
        color=alt.Color("titik:N", title="Titik", legend=alt.Legend(orient="bottom")),
        tooltip=[alt.Tooltip("date:T"), "titik:N", alt.Tooltip("value:Q", format=".3f")])
    limits = pd.DataFrame({"y": [thr["B"], thr["C"]], "c": [ZC["ZONE C"], ZC["ZONE D"]]})
    rules = alt.Chart(limits).mark_rule(strokeDash=[6, 4]).encode(
        y="y:Q", color=alt.Color("c:N", scale=None))
    st.altair_chart((line + rules).resolve_scale(color="independent"), width="stretch")
    st.caption(f"Garis putus-putus: batas Warning {thr['B']} dan Danger {thr['C']} mm/s")
    table = data.pivot_table(index="date", columns="titik", values="value").sort_index(ascending=False)
    table.index = table.index.strftime("%d %b %Y")
    st.dataframe(table, width="stretch")


tab_card, tab_table = st.tabs(["Equipment", "Semua titik"])
with tab_card:
    pilih = st.segmented_control("Status", ["Semua"] + list(NAMES.values()), default="Semua")
    # nilai tertinggi tiap mesin, diurutkan dari yang paling parah
    worst = latest.sort_values("value", ascending=False).drop_duplicates(["unit", "equipment"])
    rank = {z: i for i, z in enumerate(NAMES)}
    worst = worst.assign(r=worst["zone"].map(rank)).sort_values(["r", "value"], ascending=[True, False])
    if pilih and pilih != "Semua":
        worst = worst[worst["zone_label"] == pilih]
    st.caption("Klik kartu untuk melihat tren.")
    cols = st.columns(3)
    for i, r in enumerate(worst.itertuples()):
        with cols[i % 3], st.container(key=f"card_{i}"):
            color = ZC.get(r.zone, "#6b7280")
            thr = get_threshold(r.equipment)
            data = latest[(latest["unit"] == r.unit) & (latest["equipment"] == r.equipment)]
            pills = ""
            for d in "HVA":
                sub = data[data["direction"] == d]
                if sub.empty:
                    pills += f'<div style="background:#8881">{d}<br><b>–</b><br>–</div>'
                    continue
                m = sub.loc[sub["value"].idxmax()]
                c = ZC.get(m["zone"], "#6b7280")
                pills += (f'<div style="color:{c};background:{ZB.get(m["zone"])};border:1px solid {c}40">'
                          f'{d} (mm/s)<br><b style="font-size:15px">{m["value"]:.2f}</b><br>'
                          f'{html.escape(str(m["titik"]))}</div>')
            bar = min(r.value / (thr["C"] * 1.2), 1) * 100
            st.markdown(f"""
<style>.st-key-card_{i}{{border-left-color:{color} !important}}</style>
<div style="display:flex;justify-content:space-between;gap:8px">
<div><div style="font-size:15px;font-weight:800">{html.escape(str(r.equipment))}</div>
<div style="font-size:11px;color:#5b6778">{html.escape(str(r.unit))}, 📅 {r.date:%d %b %Y} {umur(r.date)}</div></div>
<span style="height:fit-content;white-space:nowrap;font-size:11px;font-weight:700;color:{color};background:{ZB.get(r.zone)};border:1px solid {color}50;border-radius:99px;padding:3px 8px">{r.zone_label}</span></div>
<div style="display:flex;justify-content:space-between;font-size:12px;margin-top:6px">
<span>Max ({html.escape(str(r.titik))}, {r.direction})</span><b style="color:{color}">{r.value:.3f} mm/s</b></div>
<div style="height:4px;background:#8883;margin:4px 0 8px"><div style="height:4px;width:{bar}%;background:{color}"></div></div>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;text-align:center;font-size:10px">
{pills.replace('<div style="', '<div style="border-radius:8px;padding:6px 3px;')}</div>""", unsafe_allow_html=True)
            if st.button(f"Lihat tren {r.equipment}", key=f"open_{i}"):
                show_trend(r.unit, r.equipment, r.direction)
with tab_table:
    st.dataframe(latest[keys + ["value", "zone_label", "date"]].sort_values("value", ascending=False),
                 hide_index=True, width="stretch",
                 column_config={"value": st.column_config.NumberColumn("mm/s", format="%.3f"),
                                "zone_label": "Status",
                                "date": st.column_config.DateColumn("Tanggal", format="DD MMM YYYY")})
