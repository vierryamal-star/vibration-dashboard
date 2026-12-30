import streamlit as st

_CSS = """<style>
section[data-testid="stSidebar"]{background:#e3e8ee;border:1px solid #d3dae3;border-radius:18px;
 margin:10px 0 10px 10px;height:calc(100vh - 20px)!important}
section[data-testid="stSidebar"] [data-testid="stPageLink"] a{border-radius:10px;padding:8px 12px}
section[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover{background:#d5dce5}
.sb-grup{font-size:11px;font-weight:600;color:#5b6778;letter-spacing:.08em;margin:14px 0 2px 12px}
section[data-testid="stSidebar"] [data-testid="stPageLink"] *,section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *{color:#172033!important}
</style>"""


def render_app_sidebar():
    from utils import _alarm_summary, _threshold_signature, _try_login, check_role

    n_d, n_c = _alarm_summary(_threshold_signature())
    badge = f"  :red-badge[{n_d}]" if n_d else ""
    menu = {
        "MONITORING": [
            ("app.py", "Monitor Vibrasi" + badge, "monitor_heart"),
            ("pages/1_Analisis.py", "Analisis Vibrasi", "show_chart"),
            ("pages/3_Kelola_Pompa.py", "Jam Operasi", "schedule"),
            ("pages/4_Rotor_Balance.py", "Rotor Balancing", "cyclone"),
        ],
        "DATA": [
            ("pages/2_Data_Kelola.py", "Data & Kelola", "database"),
            ("pages/5_Datasheet.py", "Datasheet", "description"),
        ],
    }
    st.markdown(_CSS, unsafe_allow_html=True)
    with st.sidebar:
        try:
            st.image("assets/logo_pln_ip.png", width=190)
        except Exception:
            pass
        st.markdown("### ⚡ PLTU TBK")
        for grup, isi in menu.items():
            st.markdown(f'<div class="sb-grup">{grup}</div>', unsafe_allow_html=True)
            for halaman, label, ikon in isi:
                st.page_link(halaman, label=label, icon=f":material/{ikon}:")
        st.divider()
        st.caption(f"Alarm global: {n_d} Danger, {n_c} Warning")
        if st.button("Segarkan data", icon=":material/refresh:", width="stretch"):
            st.cache_data.clear()
            st.rerun()
        if check_role() == "editor":
            if st.button("Logout Editor", icon=":material/lock:", width="stretch"):
                st.session_state["role"] = "viewer"
                st.rerun()
        else:
            with st.expander("Login Editor"):
                pwd = st.text_input("Password", type="password", key="sb_pwd_input_main")
                if st.button("Login", key="sb_login_btn_main", width="stretch"):
                    err = _try_login(pwd)
                    if err:
                        st.error(err)
                    else:
                        st.rerun()
