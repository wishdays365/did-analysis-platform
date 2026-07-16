"""
描述性统计与可视化模块
功能：面板数据概览、分组统计、趋势图、分布图
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from config import DATA_PROCESSED, OUTPUT_FIGURES, OUTPUT_TABLES, RANDOM_SEED
sns.set_style("whitegrid")
sns.set_palette("Set2")
from font_setup import *

def load_data():
    df = pd.read_csv(DATA_PROCESSED / "firm_panel_clean.csv")
    return df

def table_summary_stats(df):
    vars_show = ["markup", "ln_markup", "roa", "rd_intensity", "export_ratio",
                 "leverage", "tobin_q", "ln_tfp", "ln_asset", "age"]
    stats = df[vars_show].describe().T
    stats["p50"] = df[vars_show].median()
    stats = stats[["count", "mean", "std", "min", "p50", "max"]]
    stats.columns = ["观测数", "均值", "标准差", "最小值", "中位数", "最大值"]
    stats = stats.round(4)
    stats.to_csv(OUTPUT_TABLES / "table1_summary_stats.csv", encoding="utf-8-sig")
    print("表1 描述性统计已保存")

def table_group_means(df):
    group_cols = ["markup", "ln_markup", "roa", "rd_intensity", "ln_tfp"]
    gb = df.groupby(["treated", "post"])[group_cols].agg(["mean", "std"]).round(4)
    gb.to_csv(OUTPUT_TABLES / "table2_group_means.csv", encoding="utf-8-sig")
    print("表2 分组均值已保存")

def fig_markup_trend(df):
    fig, ax = plt.subplots(figsize=(10, 5))
    trend = df.groupby(["year", "treated"])["markup"].mean().reset_index()
    trend["group"] = trend["treated"].map({0: "对照组", 1: "处理组"})
    for label, grp in trend.groupby("group"):
        ax.plot(grp["year"], grp["markup"], marker="o", label=label, lw=2)
    ax.axvline(x=2020, color="red", ls="--", alpha=0.5, label="出口管制强化（2020）")
    ax.set_xlabel("年份", fontsize=12)
    ax.set_ylabel("平均加成率", fontsize=12)
    ax.set_title("出口管制与企业加成率：处理组 vs 对照组", fontsize=14)
    ax.legend(fontsize=11)
    fig.tight_layout()
    fig.savefig(OUTPUT_FIGURES / "fig1_markup_trend.png", dpi=300)
    plt.close()
    print("图1 加成率趋势已保存")

def fig_markup_distribution(df):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    for ax, (label, grp) in zip(axes, df.groupby("treated")):
        group_name = "处理组" if label == 1 else "对照组"
        sns.histplot(grp["ln_markup"], bins=50, kde=True, ax=ax, alpha=0.6)
        ax.set_title(f"{group_name} (ln加成率)", fontsize=12)
        ax.set_xlabel("ln(加成率)", fontsize=11)
        ax.set_ylabel("频数", fontsize=11)
        mu, std = grp["ln_markup"].mean(), grp["ln_markup"].std()
        ax.text(0.05, 0.95, f"均值={mu:.3f}\n标准差={std:.3f}",
                transform=ax.transAxes, fontsize=10, va="top")
    fig.tight_layout()
    fig.savefig(OUTPUT_FIGURES / "fig2_markup_distribution.png", dpi=300)
    plt.close()
    print("图2 加成率分布已保存")

def fig_did_parallel_trend(df):
    fig, ax = plt.subplots(figsize=(10, 5))
    yearly = df.groupby(["year", "treated"])["ln_markup"].mean().reset_index()
    yearly["group"] = yearly["treated"].map({0: "对照组", 1: "处理组"})
    for label, grp in yearly.groupby("group"):
        ax.plot(grp["year"], grp["ln_markup"], marker="s", label=label, lw=2)
    ax.axvline(x=2020, color="red", ls="--", alpha=0.6, label="政策冲击（2020）")
    ax.set_xlabel("年份", fontsize=12)
    ax.set_ylabel("ln(加成率) 均值", fontsize=12)
    ax.set_title("平行趋势检验：ln(加成率) 年度变化", fontsize=14)
    ax.legend(fontsize=11)
    fig.tight_layout()
    fig.savefig(OUTPUT_FIGURES / "fig3_parallel_trend.png", dpi=300)
    plt.close()
    print("图3 平行趋势已保存")

def fig_heatmap_corr(df):
    corr_vars = ["ln_markup", "roa", "rd_intensity", "export_ratio",
                 "leverage", "tobin_q", "ln_tfp", "ln_asset", "age"]
    corr = df[corr_vars].corr()
    fig, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(corr, annot=True, fmt=".3f", cmap="RdBu_r",
                center=0, square=True, ax=ax, cbar_kws={"shrink": 0.8})
    corr_labels = ["ln加成率", "ROA", "研发强度", "出口比",
                   "杠杆率", "托宾Q", "lnTFP", "ln资产", "年龄"]
    ax.set_xticklabels(corr_labels, rotation=30, ha="right", fontsize=10)
    ax.set_yticklabels(corr_labels, rotation=0, fontsize=10)
    ax.set_title("变量相关系数矩阵", fontsize=14)
    fig.tight_layout()
    fig.savefig(OUTPUT_FIGURES / "fig4_corr_heatmap.png", dpi=300)
    plt.close()
    print("图4 相关系数矩阵已保存")

def main():
    df = load_data()
    table_summary_stats(df)
    table_group_means(df)
    fig_markup_trend(df)
    fig_markup_distribution(df)
    fig_did_parallel_trend(df)
    fig_heatmap_corr(df)
    print("\n描述性统计与可视化全部完成！")

if __name__ == "__main__":
    main()
