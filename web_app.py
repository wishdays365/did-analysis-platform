"""
出口管制与企业绩效加成率 — Web 控制面板
运行: python web_app.py
访问: http://127.0.0.1:5000
"""
import sys, os, json, subprocess, csv, io
from pathlib import Path
from datetime import datetime
import pandas as pd
import flask    
from flask import Flask, render_template, request, jsonify, send_from_directory, send_file

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__, template_folder=BASE_DIR / "templates", static_folder=BASE_DIR / "static")
app.config["SECRET_KEY"] = "opencode-project-dashboard"
app.config["UPLOAD_FOLDER"] = BASE_DIR / "data" / "raw"
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024

SCRIPTS = {
    "1": ("数据生成", "data_generator.py"),
    "2": ("数据清洗", "data_cleaning.py"),
    "3": ("描述性统计与可视化", "descriptive_stats.py"),
    "4": ("DID 双重差分模型", "did_model.py"),
    "5": ("稳健性检验", "robustness.py"),
}

def load_clean_data():
    path = BASE_DIR / "data" / "processed" / "firm_panel_clean.csv"
    if path.exists():
        return pd.read_csv(path)
    return None

def load_config():
    from src.config import (
        RANDOM_SEED, N_FIRMS, YEAR_START, YEAR_END, TREATMENT_YEAR,
        ENTITY_LIST_SECTORS, CONTROL_SECTORS,
    )
    return {
        "RANDOM_SEED": RANDOM_SEED,
        "N_FIRMS": N_FIRMS,
        "YEAR_START": YEAR_START,
        "YEAR_END": YEAR_END,
        "TREATMENT_YEAR": TREATMENT_YEAR,
        "ENTITY_LIST_SECTORS": ENTITY_LIST_SECTORS,
        "CONTROL_SECTORS": CONTROL_SECTORS,
    }

# ─── 页面路由 ───────────────────────────────────────────────

@app.route("/")
def index():
    df = load_clean_data()
    stats = {}
    if df is not None:
        stats["rows"] = len(df)
        stats["cols"] = len(df.columns)
        stats["firms"] = df["firm_id"].nunique()
        stats["years"] = f"{int(df['year'].min())}–{int(df['year'].max())}"
        stats["treated"] = int(df["treated"].sum() / df["year"].nunique())
        stats["control"] = stats["firms"] - stats["treated"]

    tables_dir = BASE_DIR / "output" / "tables"
    figs_dir = BASE_DIR / "output" / "figures"
    stats["tables"] = len(list(tables_dir.glob("*.csv"))) if tables_dir.exists() else 0
    stats["figures"] = len(list(figs_dir.glob("*.png"))) if figs_dir.exists() else 0
    stats["config"] = load_config()
    return render_template("index.html", stats=stats)

@app.route("/data")
def data_page():
    df = load_clean_data()
    schema = None
    preview = None
    if df is not None:
        buf = io.StringIO()
        df.head(50).to_html(buf, classes="table table-sm table-striped", index=False, float_format="%.4f")
        preview = buf.getvalue()
        schema = []
        for col in df.columns:
            schema.append({
                "name": col,
                "dtype": str(df[col].dtype),
                "nunique": int(df[col].nunique()) if df[col].nunique() < 100 else f"{df[col].nunique():,}",
                "missing": int(df[col].isna().sum()),
                "sample": str(df[col].dropna().iloc[0]) if len(df[col].dropna()) > 0 else "",
            })
    return render_template("data.html", schema=schema, preview=preview, config=load_config())

@app.route("/output")
def output_page():
    tables = []
    tables_dir = BASE_DIR / "output" / "tables"
    if tables_dir.exists():
        for f in sorted(tables_dir.glob("*.csv")):
            tables.append({
                "name": f.name, "size": f"{f.stat().st_size:,} B",
                "mtime": datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d %H:%M"),
            })
    figures = []
    figs_dir = BASE_DIR / "output" / "figures"
    if figs_dir.exists():
        for f in sorted(figs_dir.glob("*.png")):
            figures.append({
                "name": f.name, "size": f"{f.stat().st_size // 1024} KB",
                "mtime": datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d %H:%M"),
            })
    return render_template("output.html", tables=tables, figures=figures)

# ─── API 接口 ───────────────────────────────────────────────

@app.route("/api/tables/<name>")
def api_table(name):
    path = BASE_DIR / "output" / "tables" / name
    if not path.exists():
        return jsonify({"error": "文件不存在"}), 404
    df = pd.read_csv(path, header=None)
    df = df.dropna(how="all").fillna("")
    cols = []
    for c in range(df.shape[1]):
        parts = [str(df.iloc[r, c]).strip() for r in range(min(2, len(df))) if str(df.iloc[r, c]).strip()]
        cols.append("_".join(parts) if parts else f"col{c}")
    df = df.iloc[2:].reset_index(drop=True) if len(df) > 2 else df
    df.columns = cols
    return jsonify({"columns": cols, "data": df.to_dict(orient="records")})

@app.route("/api/figures/<name>")
def api_figure(name):
    path = BASE_DIR / "output" / "figures" / name
    if not path.exists():
        return jsonify({"error": "文件不存在"}), 404
    return send_file(str(path), mimetype="image/png")

@app.route("/api/run/<step>", methods=["POST"])
def api_run(step):
    if step == "all":
        steps_to_run = sorted(SCRIPTS.keys())
    elif step in SCRIPTS:
        steps_to_run = [step]
    else:
        return jsonify({"error": f"无效步骤: {step}"}), 400

    results = []
    for s in steps_to_run:
        name, filename = SCRIPTS[s]
        script_path = BASE_DIR / "src" / filename
        try:
            result = subprocess.run(
                [sys.executable, str(script_path)],
                cwd=BASE_DIR, capture_output=True, text=True, timeout=300,
            )
            results.append({
                "step": s, "name": name,
                "success": result.returncode == 0,
                "stdout": result.stdout[-1000:] if result.stdout else "",
                "stderr": result.stderr[-500:] if result.stderr else "",
            })
        except subprocess.TimeoutExpired:
            results.append({"step": s, "name": name, "success": False, "stdout": "", "stderr": "超时（300秒）"})
        except Exception as e:
            results.append({"step": s, "name": name, "success": False, "stdout": "", "stderr": str(e)})
    return jsonify({"results": results})

@app.route("/api/upload", methods=["POST"])
def api_upload():
    if "file" not in request.files:
        return jsonify({"error": "未上传文件"}), 400
    f = request.files["file"]
    if f.filename == "":
        return jsonify({"error": "文件名为空"}), 400
    if not f.filename.endswith(".csv"):
        return jsonify({"error": "仅支持 CSV 文件"}), 400
    save_path = BASE_DIR / "data" / "raw" / f.filename
    f.save(str(save_path))
    return jsonify({"message": f"已上传: {f.filename}", "path": str(save_path)})

@app.route("/api/generate", methods=["POST"])
def api_generate():
    data = request.json or {}
    n_firms = data.get("n_firms", 2500)
    seed = data.get("seed", 42)
    script_path = BASE_DIR / "src" / "data_generator.py"
    env = os.environ.copy()
    env["OVERRIDE_N_FIRMS"] = str(n_firms)
    env["OVERRIDE_SEED"] = str(seed)
    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=BASE_DIR, capture_output=True, text=True, timeout=120,
        env=env,
    )
    return jsonify({
        "success": result.returncode == 0,
        "message": "数据生成完成" if result.returncode == 0 else "生成失败",
        "stdout": result.stdout[-500:],
        "stderr": result.stderr[-500:],
    })

@app.route("/api/reload-data")
def api_reload():
    from src.data_cleaning import main as clean_main
    from src.descriptive_stats import main as stats_main
    try:
        clean_main()
        stats_main()
        return jsonify({"success": True, "message": "数据已重新加载并完成清洗与统计"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

# ─── 文件下载 ───────────────────────────────────────────────

@app.route("/download/tables/<name>")
def download_table(name):
    return send_file(str(BASE_DIR / "output" / "tables" / name), as_attachment=True)

@app.route("/download/data/<name>")
def download_data(name):
    return send_file(str(BASE_DIR / "data" / "processed" / name), as_attachment=True)

if __name__ == "__main__":
    print(f"\n{'='*60}")
    print("  出口管制与企业绩效加成率 — Web 控制面板")
    print(f"  访问地址: http://127.0.0.1:5000")
    print(f"{'='*60}\n")
    app.run(debug=False, host="127.0.0.1", port=5000)
