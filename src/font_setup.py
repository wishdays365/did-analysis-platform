import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from pathlib import Path

FONT_PATH = Path("C:/Windows/Fonts/msyh.ttc")
FONT_FALLBACK = Path("C:/Windows/Fonts/msyhbd.ttc")

for fp in [FONT_PATH, FONT_FALLBACK]:
    if fp.exists():
        try:
            fm.fontManager.addfont(str(fp))
        except Exception:
            pass

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
