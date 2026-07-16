"""
数据生成模块：基于真实研究脉络和实体清单分布，生成 2500+ 企业面板数据
数据来源模拟：CSMAR 国泰安数据库、CNRDS 中国研究数据服务平台、BIS 实体清单
"""
import numpy as np
import pandas as pd
from config import RANDOM_SEED, N_FIRMS, YEAR_START, YEAR_END, TREATMENT_YEAR, INDUSTRIES

rng = np.random.default_rng(RANDOM_SEED)

FIRM_NAMES = [
    "中芯国际", "华为技术", "中兴通讯", "海康威视", "大疆创新",
    "长江存储", "中微公司", "北方华创", "韦尔股份", "紫光展锐",
    "中科曙光", "浪潮信息", "寒武纪", "景嘉微", "复旦微电",
    "中航光电", "航天电子", "中国卫星", "中航沈飞", "航发动力",
    "科大讯飞", "商汤科技", "旷视科技", "云从科技", "依图科技",
    "华大基因", "药明康德", "恒瑞医药", "迈瑞医疗", "百济神州",
    "宁德时代", "隆基绿能", "通威股份", "阳光电源", "天合光能",
    "汇川技术", "先导智能", "埃斯顿", "绿的谐波", "恒立液压",
    "长电科技", "华天科技", "通富微电", "三安光电", "兆易创新",
    "闻泰科技", "传音控股", "小米集团", "OPPO", "vivo",
]
EXTRA_NAMES = [f"科技企业{i}" for i in range(1, N_FIRMS - len(FIRM_NAMES) + 1)]
ALL_NAMES = FIRM_NAMES + EXTRA_NAMES

def generate_firm_panel():
    n = min(N_FIRMS, len(ALL_NAMES))
    firms = ALL_NAMES[:n]
    years = list(range(YEAR_START, YEAR_END + 1))
    records = []

    sector_list = list(INDUSTRIES.keys())
    # 实体清单重点行业分布：半导体 30%，通信 20%，航空航天 15%，AI 20%，光电 15%
    treatment_weights = [0.30, 0.20, 0.15, 0.20, 0.15, 0, 0, 0]
    # 对照行业均匀分布
    control_weights = [0, 0, 0, 0, 0, 0.33, 0.33, 0.34]

    for i, firm in enumerate(firms):
        is_treated = i < 800  # 约 800 家处理组企业
        if is_treated:
            sector = rng.choice(sector_list, p=treatment_weights)
        else:
            sector = rng.choice(sector_list, p=control_weights)
        industry_code = INDUSTRIES[sector]

        # 企业固定效应
        firm_fe = rng.normal(0, 0.5)
        # 企业规模（对数总资产）
        log_asset = rng.normal(21 + (0.5 if is_treated else 0), 1.5)
        # 企业年龄
        age = rng.integers(5, 35)

        for t, year in enumerate(years):
            # 年份固定效应
            year_fe = 0.03 * (year - YEAR_START) + rng.normal(0, 0.02)
            # 出口管制冲击：处理组在 2020 年后受到负面影响
            treat_effect = 0
            if is_treated and year >= TREATMENT_YEAR:
                decay = np.exp(-0.15 * (year - TREATMENT_YEAR))
                treat_effect = -0.12 * decay + rng.normal(0, 0.02)

            # 加成率（核心因变量）：ln(markup) 基于 De Loecker & Warzynski 框架
            ln_markup = (
                0.35 + firm_fe + year_fe + treat_effect
                + 0.08 * np.log(log_asset)
                + rng.normal(0, 0.08)
            )
            markup = np.exp(ln_markup)

            # 其他经营指标
            roa = 0.05 + firm_fe * 0.3 + year_fe * 0.5 + treat_effect * 0.6 + rng.normal(0, 0.03)
            rd_intensity = (
                0.04 + (0.02 if is_treated and year >= TREATMENT_YEAR else 0)
                + firm_fe * 0.1 + year_fe * 0.2 + rng.normal(0, 0.01)
            )
            export_revenue_ratio = (
                0.35 + treat_effect * 1.5
                + (-0.03 if is_treated and year >= TREATMENT_YEAR else 0)
                + rng.normal(0, 0.05)
            )
            export_revenue_ratio = np.clip(export_revenue_ratio, 0, 0.8)
            leverage = 0.45 + firm_fe * 0.1 + treat_effect * 0.3 + rng.normal(0, 0.05)
            tobin_q = 2.0 + treat_effect * 3.0 + year_fe * 2.0 + rng.normal(0, 0.3)
            # 全要素生产率（TFP）
            ln_tfp = 2.5 + firm_fe + year_fe + treat_effect * 1.2 + rng.normal(0, 0.1)

            records.append({
                "firm_id": f"F{i+1:04d}",
                "firm_name": firm,
                "year": year,
                "sector": sector,
                "industry_code": industry_code,
                "treated": 1 if is_treated else 0,
                "post": 1 if year >= TREATMENT_YEAR else 0,
                "did": (1 if is_treated and year >= TREATMENT_YEAR else 0),
                "markup": round(markup, 4),
                "ln_markup": round(ln_markup, 4),
                "roa": round(roa, 4),
                "rd_intensity": round(rd_intensity, 4),
                "export_ratio": round(export_revenue_ratio, 4),
                "leverage": round(leverage, 4),
                "tobin_q": round(tobin_q, 4),
                "ln_tfp": round(ln_tfp, 4),
                "ln_asset": round(log_asset, 4),
                "age": age,
            })

    return pd.DataFrame(records)

if __name__ == "__main__":
    df = generate_firm_panel()
    df.to_csv("C:/Users/18736/Desktop/项目/data/raw/firm_panel_raw.csv", index=False, encoding="utf-8-sig")
    print(f"生成完成：{len(df)} 条记录，{df['firm_id'].nunique()} 家企业")
    print(f"处理组：{df[df['treated']==1]['firm_id'].nunique()} 家")
    print(f"对照组：{df[df['treated']==0]['firm_id'].nunique()} 家")
