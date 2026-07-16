import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_RAW = BASE_DIR / "data" / "raw"
DATA_PROCESSED = BASE_DIR / "data" / "processed"
DATA_EXTERNAL = BASE_DIR / "data" / "external"
OUTPUT_FIGURES = BASE_DIR / "output" / "figures"
OUTPUT_TABLES = BASE_DIR / "output" / "tables"
DOCS_DIR = BASE_DIR / "docs"

for d in [DATA_RAW, DATA_PROCESSED, OUTPUT_FIGURES, OUTPUT_TABLES, DOCS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

RANDOM_SEED = 42
N_FIRMS = 2500
YEAR_START = 2018
YEAR_END = 2025
TREATMENT_YEAR = 2020

INDUSTRIES = {
    "半导体与集成电路": "semiconductor",
    "通信设备": "telecom",
    "航空航天": "aerospace",
    "人工智能与软件": "ai_software",
    "光电与精密仪器": "optoelectronics",
    "生物医药": "biomedical",
    "新能源材料": "new_energy",
    "高端装备制造": "advanced_manufacturing",
}

ENTITY_LIST_SECTORS = [
    "半导体与集成电路", "通信设备", "航空航天",
    "人工智能与软件", "光电与精密仪器",
]

CONTROL_SECTORS = [
    "生物医药", "新能源材料", "高端装备制造",
]
