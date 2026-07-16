"""
稳健性检验模块
1. 更换因变量：ROA、TFP 作为替代绩效指标
2. 子样本回归：剔除极端行业、分行业子样本
3. 安慰剂检验：随机分配处理组
4. PSM-DID：倾向得分匹配后再次 DID
"""
import pandas as pd
import numpy as np
from linearmodels.panel import PanelOLS
import statsmodels.api as sm
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import NearestNeighbors
from config import DATA_PROCESSED, OUTPUT_TABLES, OUTPUT_FIGURES, RANDOM_SEED
import matplotlib.pyplot as plt
from font_setup import *  # 必须在所有 sns/plt 设置之后

rng = np.random.default_rng(RANDOM_SEED)

def load_data():
    df = pd.read_csv(DATA_PROCESSED / "firm_panel_clean.csv")
    df["year"] = df["year"].astype(int)
    df = df.set_index(["firm_id", "year"])
    return df

def robustness_alternative_dv(df):
    """替换因变量为 ROA 和 lnTFP"""
    results = {}
    for dv, label in [("roa", "ROA"), ("ln_tfp", "lnTFP")]:
        y = df[dv]
        controls = ["did", "leverage", "ln_asset_std", "age", "age_sq"]
        exog = sm.add_constant(df[controls])
        mod = PanelOLS(y, exog, entity_effects=True, time_effects=True, drop_absorbed=True)
        res = mod.fit(cov_type="clustered", cluster_entity=True)
        results[label] = res
        print(f"\n替代因变量：{label}")
        print(f"DID 系数：{res.params['did']:.4f}，p值：{res.pvalues['did']:.4f}")
    return results

def robustness_subsample(df):
    """子样本回归：剔除半导体行业（最大行业）"""
    df_no_semi = df[df["sector"] != "半导体与集成电路"].copy()
    y = df_no_semi["ln_markup"]
    controls = ["did", "ln_tfp", "rd_intensity", "leverage", "tobin_q", "ln_asset_std"]
    exog = sm.add_constant(df_no_semi[controls])
    mod = PanelOLS(y, exog, entity_effects=True, time_effects=True, drop_absorbed=True)
    res = mod.fit(cov_type="clustered", cluster_entity=True)
    print(f"\n子样本（剔除半导体）：DID 系数 {res.params['did']:.4f}，p值 {res.pvalues['did']:.4f}")
    return {"sub_no_semiconductor": res}

def robustness_placebo(df, n_reps=500):
    """安慰剂检验：随机分配处理状态"""
    firms = df.index.get_level_values("firm_id").unique()
    true_effect = df["did"].values
    placebo_effects = []
    for _ in range(n_reps):
        shuffled = rng.permutation(true_effect)
        df_placebo = df.copy()
        df_placebo["did_placebo"] = shuffled
        y = df_placebo["ln_markup"]
        controls = ["did_placebo", "ln_tfp", "leverage", "ln_asset_std"]
        exog = sm.add_constant(df_placebo[controls])
        try:
            mod = PanelOLS(y, exog, entity_effects=True, time_effects=True, drop_absorbed=True)
            res = mod.fit(cov_type="clustered", cluster_entity=True)
            placebo_effects.append(res.params["did_placebo"])
        except Exception:
            continue
    # 获取基准 DID 系数
    y = df["ln_markup"]
    controls = ["did", "ln_tfp", "leverage", "ln_asset_std"]
    exog = sm.add_constant(df[controls])
    mod = PanelOLS(y, exog, entity_effects=True, time_effects=True, drop_absorbed=True)
    real_res_obj = mod.fit(cov_type="clustered", cluster_entity=True)
    real_effect = real_res_obj.params["did"]

    # 绘图
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(placebo_effects, bins=30, alpha=0.6, color="gray", edgecolor="black")
    ax.axvline(real_effect, color="red", ls="--", lw=2, label=f"真实 DID 效应 = {real_effect:.4f}")
    ax.axvline(0, color="blue", ls=":", alpha=0.5, label="零效应线")
    ax.set_xlabel("DID 系数估计值", fontsize=12)
    ax.set_ylabel("频数", fontsize=12)
    ax.set_title(f"安慰剂检验（{n_reps} 次随机抽样）", fontsize=14)
    ax.legend(fontsize=11)
    fig.tight_layout()
    fig.savefig(OUTPUT_FIGURES / "fig5_placebo_test.png", dpi=300)
    plt.close()

    p_val = (np.abs(placebo_effects) >= np.abs(real_effect)).mean()
    print(f"\n安慰剂检验完成（{n_reps} 次）")
    print(f"真实 DID 系数：{real_effect:.4f}")
    print(f"安慰剂效应小于真实效应的比例：{1-p_val:.4f}")
    return {"placebo_p_value": p_val}

def robustness_psm_did(df):
    """PSM-DID：倾向得分匹配后做 DID"""
    pre = df.xs(2019, level="year").copy()
    pre["treat"] = pre["treated"]
    X = pre[["ln_asset_std", "age", "tobin_q"]].dropna()
    y_treat = pre.loc[X.index, "treat"]
    logit = LogisticRegression(max_iter=1000, random_state=RANDOM_SEED)
    logit.fit(X, y_treat)
    pre["pscore"] = logit.predict_proba(X)[:, 1]
    treated_pscore = pre[pre["treat"] == 1]["pscore"].values.reshape(-1, 1)
    control_pscore = pre[pre["treat"] == 0]["pscore"].values.reshape(-1, 1)
    nn = NearestNeighbors(n_neighbors=1, metric="euclidean")
    nn.fit(control_pscore)
    distances, indices = nn.kneighbors(treated_pscore)
    matched_control_ids = pre[pre["treat"] == 0].iloc[indices.flatten()].index
    matched_ids = list(pre[pre["treat"] == 1].index) + list(matched_control_ids)
    df_matched = df[df.index.get_level_values("firm_id").isin(matched_ids)].copy()
    y = df_matched["ln_markup"]
    controls = ["did", "ln_tfp", "rd_intensity", "leverage", "ln_asset_std"]
    exog = sm.add_constant(df_matched[controls])
    mod = PanelOLS(y, exog, entity_effects=True, time_effects=True, drop_absorbed=True)
    res = mod.fit(cov_type="clustered", cluster_entity=True)
    print(f"\nPSM-DID：DID 系数 {res.params['did']:.4f}，p值 {res.pvalues['did']:.4f}")
    return {"psm_did": res}

def main():
    df = load_data()
    res_alt = robustness_alternative_dv(df)
    res_sub = robustness_subsample(df)
    res_plac = robustness_placebo(df, n_reps=300)
    res_psm = robustness_psm_did(df)
    print("\n稳健性检验全部完成！")

if __name__ == "__main__":
    main()
