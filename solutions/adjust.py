"""参考实现 · adjust。逐行对应公司库 common.py 的 compute_adjfactor。"""
from __future__ import annotations

import numpy as np
import pandas as pd


def back_adjust(main_sec: pd.DataFrame) -> pd.DataFrame:
    m = main_sec.sort_values("date").reset_index(drop=True).copy()
    close = m["close"].to_numpy()
    contract = m["contract"].to_numpy()
    sec_contract = m["sec_contract"].to_numpy()
    sec_close = m["sec_close"].to_numpy()

    n = len(m)
    af = np.ones(n)
    for t in range(1, n):
        if contract[t] == contract[t - 1]:
            af[t] = af[t - 1]
            continue
        # 换月日：close_B[t-1] 只能从昨天的次主力拿；要求昨天次主力==今天主力
        prev_main = close[t - 1]               # = close_A[t-1]
        if sec_contract[t - 1] == contract[t]:
            prev_new = sec_close[t - 1]         # = close_B[t-1]
        else:
            prev_new = np.nan                   # 拿不到 → 留洞（quality 会抓）
        if np.isnan(prev_new) or prev_new <= 0 or prev_main <= 0:
            af[t] = af[t - 1]
        else:
            af[t] = af[t - 1] * prev_new / prev_main   # sec/main，别写反

    m["adjfactor"] = af
    m["adj_close"] = m["close"] / m["adjfactor"]
    m["ret"] = m["adj_close"].pct_change().fillna(0.0)
    return m
