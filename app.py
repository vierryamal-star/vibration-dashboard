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
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));background:#fff;
 border:1px solid #dde3ea;border-radius:14px;margin:6px 0 14px}
.stats div{padding:16px 20px;font-size:13px;color:#5b6778}
.stats b{display:block;font-size:32px;line-height:1.1}
div[class*="st-key-card_"]{position:relative;background:#fff;border:1px solid #dde3ea;border-radius:14px;padding:16px}
div[class*="st-key-card_"]:hover,div[class*="st-key-card_"]:focus-within{border-color:#0f766e;box-shadow:0 0 0 1px #0f766e}
div[class*="st-key-open_"]{position:absolute;inset:0;z-index:2}
div[class*="st-key-open_"] *{width:100%;height:100%}
div[class*="st-key-open_"] button{opacity:0;cursor:pointer}
</style>""", unsafe_allow_html=True)

render_app_sidebar()
st.title("Monitor vibrasi")

df = load_history()
if df.empty:
    st.info("Belum ada data. Upload Excel di menu Data & Kelola.")
    st.stop()
last = df["date"].max()
st.caption(f"Data terakhir {last:%d %b %Y} ({age_label(days_since(last))})")
if days_since(last) > STALE_DAYS:
    st.warning("Data sudah usang. Cek apakah hasil ukur terbaru sudah di-upload.")

c1, c2, c3 = st.columns([3, 2, 2])
unit = c1.selectbox("Bagian unit", ["Semua"] + sorted(df["unit"].dropna().unique()))
cari = c2.text_input("Cari equipment", placeholder="Ketik nama mesin")
tgl = c3.date_input("Tanggal ukur (kosong = terbaru)", value=None)

view = df if unit == "Semua" else df[df["unit"] == unit]
if cari:
    view = view[view["equipment"].str.contains(cari, case=False, regex=False)]
if tgl:
    view = view[view["date"].dt.date == tgl]
if view.empty:
    st.info("Tidak ada data untuk filter ini.")
    st.stop()

keys = ["unit", "equipment", "titik", "direction"]
latest = add_zone_cols(view.sort_values("date", kind="stable").drop_duplicates(keys, keep="last"))

NAMES = {"ZONE D": "Danger", "ZONE C": "Warning", "ZONE B": "Pre Warning", "ZONE A": "Accepted"}
stats = "".join(f'<div><b style="color:{ZC[z]}">{int((latest["zone"] == z).sum())}</b>{n} (titik)</div>'
                for z, n in NAMES.items())
st.markdown(f'<div class="stats">{stats}</div>', unsafe_allow_html=True)


@st.dialog("Tren vibrasi", width="large")
def show_trend(unit_name, eq):
    st.subheader(eq)
    st.caption(unit_name)
    data = df[(df["unit"] == unit_name) & (df["equipment"] == eq)]
    dirs = sorted(data["direction"].unique())
    arah = st.radio("Arah", dirs, horizontal=True)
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
            st.markdown(f"""
<div style="display:flex;justify-content:space-between;gap:8px">
<b>{html.escape(str(r.equipment))}</b>
<span style="color:{color};background:{ZB.get(r.zone)};border-radius:99px;padding:2px 10px;font-size:12px;white-space:nowrap">{r.zone_label}</span></div>
<div style="font-size:30px;font-weight:800;color:{color}">{r.value:.2f} <small style="font-size:13px">mm/s</small></div>
<div style="font-size:12px;color:#5b6778">{html.escape(str(r.titik))}, arah {r.direction}<br>
{html.escape(str(r.unit))}, {r.date:%d %b %Y}</div>""", unsafe_allow_html=True)
            if st.button(f"Lihat tren {r.equipment}", key=f"open_{i}"):
                show_trend(r.unit, r.equipment)
with tab_table:
    st.dataframe(latest[keys + ["value", "zone_label", "date"]].sort_values("value", ascending=False),
                 hide_index=True, width="stretch",
                 column_config={"value": st.column_config.NumberColumn("mm/s", format="%.3f"),
                                "zone_label": "Status",
                                "date": st.column_config.DateColumn("Tanggal", format="DD MMM YYYY")})
