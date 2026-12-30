import streamlit as st

_CSS = """
<style>
:root{ --line:color-mix(in srgb, currentColor 13%, transparent);
       --soft:color-mix(in srgb, currentColor 4%, transparent); }
.block-container{ padding-top:2.2rem; max-width:1440px; }
section[data-testid="stSidebar"]{ border-right:1px solid var(--line); }
[data-testid="stPageLink"] a{ border-radius:8px; padding:7px 10px; }
[data-testid="stPageLink"] a:hover{ background:color-mix(in srgb,#0d9488 12%,transparent); }

/* Kartu equipment */
.eq-card-modern{ border-radius:10px; border:1px solid var(--line);
  background:var(--soft); box-shadow:none; padding:16px; transition:border-color .15s; }
.eq-card-modern:hover{ transform:none; box-shadow:none; border-color:#0d9488; }
.pill-item{ border-radius:6px; }
details.eq-details summary:focus-visible{ outline:2px solid #0d9488; }

/* Tabel */
.vt-wrap{ border-radius:10px; box-shadow:none; overflow-x:auto; }
.vt thead th{ font-size:12px; font-weight:600; }
.vt tbody tr:hover{ filter:none; background:var(--soft); }

/* Ringkasan kondisi */
.hl{ border:1px solid var(--line); border-radius:10px; padding:18px 20px; margin:8px 0 16px; }
.hl-bar{ display:flex; gap:2px; height:14px; border-radius:4px; overflow:hidden; margin:12px 0 14px; }
.hl-grid{ display:grid; grid-template-columns:repeat(auto-fit,minmax(120px,1fr)); gap:12px; }
.hl-n{ font-size:28px; font-weight:700; line-height:1.1; }
.hl-l{ font-size:12px; opacity:.75; }
.hl-dot{ display:inline-block; width:8px; height:8px; border-radius:2px; margin-right:6px; }
</style>
"""


def apply_modern_ui():
    st.markdown(_CSS, unsafe_allow_html=True)


def render_health_overview(n_a, n_b, n_c, n_d):
    items = [("Danger (D)", n_d, "#e5484d"), ("Warning (C)", n_c, "#d9860b"),
             ("Pre Warning (B)", n_b, "#10a37f"), ("Accepted (A)", n_a, "#3b82f6")]
    total = n_a + n_b + n_c + n_d
    bar = "".join(f'<div title="{l}: {n}" style="flex:{n};min-width:4px;background:{c}"></div>'
                  for l, n, c in items if n)
    cells = "".join(
        f'<div><div class="hl-n">{n}</div><div class="hl-l">'
        f'<span class="hl-dot" style="background:{c}"></span>{l} · {n / max(total, 1):.0%}</div></div>'
        for l, n, c in items)
    st.markdown(
        f'<div class="hl"><b>Kondisi {total} titik ukur</b>'
        f'<div class="hl-bar">{bar}</div><div class="hl-grid">{cells}</div></div>',
        unsafe_allow_html=True)
