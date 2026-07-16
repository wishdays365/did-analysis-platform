"""
双重差分模型（DID）：出口管制对企业加成率的影响
基准模型：ln(markup)_it = α + β·(Treat×Post)_it + γX_it + μ_i + λ_t + ε_it
"""
import pandas as pd
import numpy as np
import statsmodels.api as sm
from statsmodels.iolib.summary2 import summary_col
from linearmodels.panel import PanelOLS
from config import DATA_PROCESSED, OUTPUT_TABLES, RANDOM_SEED

def load_data():
    df = pd.read_csv(DATA_PROCESSED / "firm_panel_clean.csv")
    df["year"] = df["year"].astype(int)
    df = df.set_index(["firm_id", "year"])
    return df

def baseline_did(df):
    """基准 DID 模型：ln(markup) = α + β·Treat×Post + μ_i + λ_t"""
    y = df["ln_markup"]
    exog_vars = ["did"]
    exog = sm.add_constant(df[exog_vars])
    # 实体效应 + 时间效应
    mod = PanelOLS(y, exog, entity_effects=True, time_effects=True, drop_absorbed=True)
    res = mod.fit(cov_type="clustered", cluster_entity=True)
    print("=" * 60)
    print("基准 DID 回归结果")
    print("=" * 60)
    print(res)
    return res

def did_with_controls(df):
    """加入控制变量的 DID 模型"""
    y = df["ln_markup"]
    controls = ["did", "ln_tfp", "rd_intensity", "leverage",
                 "tobin_q", "ln_asset_std", "age", "age_sq"]
    exog = sm.add_constant(df[controls])
    mod = PanelOLS(y, exog, entity_effects=True, time_effects=True, drop_absorbed=True)
    res = mod.fit(cov_type="clustered", cluster_entity=True)
    print("\n" + "=" * 60)
    print("加入控制变量的 DID 回归结果")
    print("=" * 60)
    print(res)
    return res

def dynamic_did(df):
    """动态 DID：考察逐年处理效应（事件研究法）"""
    df = df.copy()
    years = sorted(df.index.get_level_values("year").unique())
    rel_years = [y - 2020 for y in years]
    for ry in rel_years:
        df[f"event_{ry}"] = 0
    for idx in df.index:
        firm, yr = idx
        treated_status = df.loc[idx, "treated"]
        if treated_status == 1:
            ry = yr - 2020
            if f"event_{ry}" in df.columns:
                df.at[idx, f"event_{ry}"] = 1
    # 以 event_-1 为基期
    event_cols = [f"event_{ry}" for ry in rel_years if ry != -1]
    y = df["ln_markup"]
    exog = sm.add_constant(df[event_cols])
    mod = PanelOLS(y, exog, entity_effects=True, time_effects=False, drop_absorbed=True)
    res = mod.fit(cov_type="clustered", cluster_entity=True)
    print("\n" + "=" * 60)
    print("动态 DID（事件研究法）结果")
    print("=" * 60)
    print(res)
    return res, event_cols

def save_results(results_dict):
    path = OUTPUT_TABLES / "table3_did_results.csv"
    rows = []
    for name, res in results_dict.items():
        row = {
            "模型": name,
            "DID系数": res.params.get("did", None),
            "标准误": res.std_errors.get("did", None),
            "t值": res.tstats.get("did", None),
            "p值": res.pvalues.get("did", None),
            "R²(组内)": round(res.rsquared_within, 4),
            "观测数": res.nobs,
        }
        rows.append(row)
    df_out = pd.DataFrame(rows)
    df_out.to_csv(path, index=False, encoding="utf-8-sig")
    print(f"\nDID 结果已保存：{path}")

def main():
    df = load_data()
    res1 = baseline_did(df)
    res2 = did_with_controls(df)
    res_dyn, evt_cols = dynamic_did(df)
    save_results({
        "基准DID": res1,
        "加入控制变量": res2,
    })
    print("\nDID 实证分析完成！")

if __name__ == "__main__":
    main()
