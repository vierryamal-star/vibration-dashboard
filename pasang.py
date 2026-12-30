import re
import shutil
from pathlib import Path

for f in ("app.py", "utils.py", "ui_modern.py"):
    if not Path(f).exists():
        raise SystemExit(f"{f} tidak ditemukan. Jalankan di folder dashboard.")

app = Path("app.py").read_text(encoding="utf-8")
utils = Path("utils.py").read_text(encoding="utf-8")

if "ui_modern" in app or "ui_modern" in utils:
    raise SystemExit("Perubahan sudah pernah dipasang.")

utils, n1 = re.subn(
    r"def render_app_sidebar\(\):\n",
    "def render_app_sidebar():\n    from ui_modern import apply_modern_ui\n    apply_modern_ui()\n",
    utils)
app, n2 = re.subn(
    r"kpi_items = \[.*?st\.markdown\(kpi_html, unsafe_allow_html=True\)",
    "from ui_modern import render_health_overview\nrender_health_overview(n_a, n_b, n_c, n_d)",
    app, flags=re.S)

if n1 != 1 or n2 != 1:
    raise SystemExit("Kode berbeda dari yang diharapkan. Tidak ada file yang diubah.")

utils = utils.replace("def get_bearing_install() -> pd.DataFrame:",
                      "def get_bearing_install(silent: bool = False) -> pd.DataFrame:")

for name, text in (("app.py", app), ("utils.py", utils)):
    shutil.copy(name, name + ".bak")
    Path(name).write_text(text, encoding="utf-8")
print("Selesai. File lama disimpan sebagai app.py.bak dan utils.py.bak")
