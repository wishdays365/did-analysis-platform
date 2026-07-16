"""
数据清洗与预处理模块
功能：缺失值处理、异常值检测、变量构造、数据格式化
"""
import pandas as pd
import numpy as np
from scipy import stats
from config import DATA_RAW, DATA_PROCESSED, RANDOM_SEED

def load_raw_data():
    path = DATA_RAW / "firm_panel_raw.csv"
    df = pd.read_csv(path, encoding="utf-8-sig")
    df["year"] = df["year"].astype(int)
    print(f"原始数据加载：{df.shape[0]} 行 × {df.shape[1]} 列")
    return df

def handle_missing(df):
    before = len(df)
    na_counts = df.isna().sum()
    na_cols = na_counts[na_counts > 0]
    if len(na_cols) > 0:
        print("缺失值统计：")
        print(na_cols)
        df = df.dropna(subset=["markup", "ln_markup", "roa"])
    print(f"缺失值处理后：{len(df)} 行（移除 {before - len(df)} 行）")
    return df

def detect_outliers(df, cols, n_std=4):
    before = len(df)
    mask = pd.Series(True, index=df.index)
    for col in cols:
        if col in df.columns:
            z = np.abs(stats.zscore(df[col].dropna()))
            col_mask = pd.Series(True, index=df.index)
            col_mask.loc[df[col].dropna().index[z > n_std]] = False
            mask = mask & col_mask
    df_clean = df[mask].copy()
    print(f"异常值检测（{n_std}σ）：移除 {before - len(df_clean)} 条记录")
    return df_clean

def construct_variables(df):
    df = df.copy()
    df["post"] = (df["year"] >= 2020).astype(int)
    df["did"] = (df["treated"] == 1) & (df["post"] == 1)
    df["year_fe"] = df["year"].astype("category")
    df["firm_fe"] = df["firm_id"].astype("category")
    df["ln_asset_std"] = (df["ln_asset"] - df["ln_asset"].mean()) / df["ln_asset"].std()
    df["age_sq"] = df["age"] ** 2
    df["rd_intensity_pct"] = df["rd_intensity"] * 100
    return df

def save_clean_data(df):
    path = DATA_PROCESSED / "firm_panel_clean.csv"
    df.to_csv(path, index=False, encoding="utf-8-sig")
    print(f"清洗数据已保存：{path}")
    return df

def main():
    df = load_raw_data()
    df = handle_missing(df)
    df = detect_outliers(df, ["ln_markup", "roa", "leverage", "tobin_q"])
    df = construct_variables(df)
    save_clean_data(df)
    print(f"\n最终数据集：{df['firm_id'].nunique()} 家企业，{len(df)} 条观测")
    print(f"处理组：{df[df['treated']==1]['firm_id'].nunique()} 家")
    print(f"对照组：{df[df['treated']==0]['firm_id'].nunique()} 家")

if __name__ == "__main__":
    main()
