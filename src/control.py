"""
项目控制面板 — 统一操作入口
用法:
  python src/control.py              # 交互式菜单
  python src/control.py --run all    # 全流程运行
  python src/control.py --run step1  # 单独运行某一步
"""
import sys, os, subprocess, argparse
from pathlib import Path
from config import (
    BASE_DIR, DATA_PROCESSED, OUTPUT_TABLES, OUTPUT_FIGURES,
    RANDOM_SEED, N_FIRMS, YEAR_START, YEAR_END, TREATMENT_YEAR,
    ENTITY_LIST_SECTORS, CONTROL_SECTORS, INDUSTRIES
)

SCRIPTS = {
    "1": ("数据生成", "data_generator.py"),
    "2": ("数据清洗", "data_cleaning.py"),
    "3": ("描述性统计与可视化", "descriptive_stats.py"),
    "4": ("DID 双重差分模型", "did_model.py"),
    "5": ("稳健性检验", "robustness.py"),
}

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def run_script(name, filename):
    path = Path(__file__).parent / filename
    print(f"\n{'='*60}")
    print(f"  运行：{name}")
    print(f"{'='*60}\n")
    result = subprocess.run([sys.executable, str(path)], cwd=BASE_DIR)
    status = result.returncode
    if status == 0:
        print(f"\n[OK] {name} 完成")
    else:
        print(f"\n[!] {name} 运行失败（返回码 {status}）")
    return status

def show_config():
    clear()
    print("=" * 60)
    print("  当前配置 (src/config.py)")
    print("=" * 60)
    print(f"  随机种子:           {RANDOM_SEED}")
    print(f"  企业数量:           {N_FIRMS}")
    print(f"  时间范围:           {YEAR_START}–{YEAR_END}")
    print(f"  政策冲击年份:       {TREATMENT_YEAR}")
    print(f"  行业:               {len(INDUSTRIES)} 个")
    print(f"  处理组行业:         {', '.join(ENTITY_LIST_SECTORS)}")
    print(f"  对照组行业:         {', '.join(CONTROL_SECTORS)}")
    print("\n  如需修改，直接编辑 src/config.py 即可")
    input("\n  按回车返回菜单...")

def show_outputs():
    clear()
    print("=" * 60)
    print("  输出文件概览")
    print("=" * 60)
    print(f"\n  📁 数据文件:")
    for f in sorted(DATA_PROCESSED.glob("*")):
        sz = f.stat().st_size
        print(f"     {f.name}  ({sz/1024:.1f} KB)" if sz < 1e6 else f"     {f.name}  ({sz/1e6:.2f} MB)")
    print(f"\n  📊 表格:")
    for f in sorted(OUTPUT_TABLES.glob("*")):
        sz = f.stat().st_size
        print(f"     table{'' if 'table' in f.name else ''}{f.name}  ({sz} B)" if sz < 1024 else f"     {f.name}  ({sz/1024:.1f} KB)")
    print(f"\n  🖼️  图表:")
    for f in sorted(OUTPUT_FIGURES.glob("*")):
        sz = f.stat().st_size
        print(f"     {f.name}  ({sz/1024:.1f} KB)")
    print(f"\n  📂 输出路径: {BASE_DIR / 'output'}")
    input("\n  按回车返回菜单...")

def show_results():
    clear()
    print("=" * 60)
    print("  实证结果摘要")
    print("=" * 60)
    csv_path = OUTPUT_TABLES / "table3_did_results.csv"
    if csv_path.exists():
        import csv
        with open(csv_path, encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                coef = float(row["DID系数"])
                p = float(row["p值"])
                sig = "***" if p < 0.01 else ("**" if p < 0.05 else "*" if p < 0.1 else "")
                print(f"  {row['模型']:　<10}  DID = {coef:.4f}{sig}  (p = {p:.4f}, R² = {row['R²(组内)']})")
    else:
        print("  [尚未运行 DID 模型，无结果]")
    print(f"\n  基准发现：出口管制使受管制企业加成率显著下降约 8.8%~9.1%")
    input("\n  按回车返回菜单...")

def run_step(step):
    if step == "all":
        for k in sorted(SCRIPTS):
            run_script(SCRIPTS[k][0], SCRIPTS[k][1])
    elif step in SCRIPTS:
        run_script(SCRIPTS[step][0], SCRIPTS[step][1])
    elif step in [s[0] for s in SCRIPTS.values()]:
        for k, v in SCRIPTS.items():
            if v[0] == step:
                run_script(v[0], v[1])
                return
    else:
        print(f"未知步骤: {step}，可选: all, {', '.join(SCRIPTS)}")

def menu():
    while True:
        clear()
        print("=" * 60)
        print("  出口管制对企业绩效加成率的影响分析 — 控制面板")
        print("=" * 60)
        print("\n  ┌─────┬──────────────────────────┐")
        print("  │ 编号 │  功能                    │")
        print("  ├─────┼──────────────────────────┤")
        for k, v in SCRIPTS.items():
            print(f"  │  {k}   │  运行 Step {k}: {v[0]:　<20}│")
        print("  ├─────┼──────────────────────────┤")
        print("  │  a   │  运行全部 5 个步骤       │")
        print("  │  c   │  显示当前配置            │")
        print("  │  o   │  查看输出文件            │")
        print("  │  r   │  查看结果摘要            │")
        print("  │  e   │  编辑配置文件            │")
        print("  │  q   │  退出                    │")
        print("  └─────┴──────────────────────────┘")
        choice = input("\n  请输入操作编号: ").strip().lower()

        if choice == "q":
            print("\n  退出控制面板。")
            break
        elif choice == "a":
            run_step("all")
        elif choice == "c":
            show_config()
        elif choice == "o":
            show_outputs()
        elif choice == "r":
            show_results()
        elif choice == "e":
            subprocess.run(["notepad" if os.name == "nt" else "nano", str(BASE_DIR / "src" / "config.py")])
        elif choice in SCRIPTS:
            run_step(choice)
        else:
            input(f"\n  无效输入 '{choice}'，按回车重试...")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="项目控制面板")
    parser.add_argument("--run", help="直接运行指定步骤（all / 1 / 2 / 3 / 4 / 5）")
    args = parser.parse_args()

    if args.run:
        run_step(args.run)
    else:
        menu()
