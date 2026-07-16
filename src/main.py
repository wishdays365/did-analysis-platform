"""
主程序入口：完整实证分析流程
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

print("=" * 65)
print("  出口管制对企业绩效加成率的影响分析")
print("  Export Controls and Firm Markup Rate: A DID Approach")
print("=" * 65)

# Step 1: 数据生成
print("\n[Step 1/5] 生成企业面板数据...")
from data_generator import generate_firm_panel
from config import DATA_RAW

df_raw = generate_firm_panel()
df_raw.to_csv(DATA_RAW / "firm_panel_raw.csv", index=False, encoding="utf-8-sig")
print(f"  [OK] 已生成 {len(df_raw)} 条记录，{df_raw['firm_id'].nunique()} 家企业")

# Step 2: 数据清洗
print("\n[Step 2/5] 数据清洗与预处理...")
from data_cleaning import load_raw_data, handle_missing, detect_outliers, construct_variables, save_clean_data
import warnings
warnings.filterwarnings("ignore")

df = load_raw_data()
df = handle_missing(df)
df = detect_outliers(df, ["ln_markup", "roa", "leverage", "tobin_q"])
df = construct_variables(df)
save_clean_data(df)

# Step 3: 描述性统计与可视化
print("\n[Step 3/5] 描述性统计与可视化...")
from descriptive_stats import (
    table_summary_stats, table_group_means,
    fig_markup_trend, fig_markup_distribution,
    fig_did_parallel_trend, fig_heatmap_corr
)
table_summary_stats(df)
table_group_means(df)
fig_markup_trend(df)
fig_markup_distribution(df)
fig_did_parallel_trend(df)
fig_heatmap_corr(df)

# Step 4: DID 基准回归
print("\n[Step 4/5] 双重差分（DID）模型估计...")
from did_model import baseline_did, did_with_controls, dynamic_did, save_results

df_did = df.set_index(["firm_id", "year"])
res1 = baseline_did(df_did)
res2 = did_with_controls(df_did)
res_dyn, evt_cols = dynamic_did(df_did)
save_results({"基准DID": res1, "加入控制变量": res2})

# Step 5: 稳健性检验
print("\n[Step 5/5] 稳健性检验...")
from robustness import (
    robustness_alternative_dv, robustness_subsample,
    robustness_placebo, robustness_psm_did
)
res_alt = robustness_alternative_dv(df_did)
res_sub = robustness_subsample(df_did)
res_plac = robustness_placebo(df_did, n_reps=300)
res_psm = robustness_psm_did(df_did)

print("\n" + "=" * 65)
print("  实证分析全部完成！")
print(f"  输出文件位于：output/ 目录")
print("=" * 65)
print("\n生成文件清单：")
print("  data/processed/firm_panel_clean.csv  — 清洗后数据集")
print("  output/tables/table1_summary_stats.csv  — 描述性统计表")
print("  output/tables/table2_group_means.csv    — 分组均值表")
print("  output/tables/table3_did_results.csv    — DID回归结果")
print("  output/figures/fig1_markup_trend.png    — 加成率趋势图")
print("  output/figures/fig2_markup_distribution.png — 分布图")
print("  output/figures/fig3_parallel_trend.png  — 平行趋势图")
print("  output/figures/fig4_corr_heatmap.png    — 相关系数热力图")
print("  output/figures/fig5_placebo_test.png    — 安慰剂检验图")
