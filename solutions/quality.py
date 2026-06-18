"""参考实现 · quality。"""
from __future__ import annotations

import numpy as np
import pandas as pd

from data_layer.contracts import SPECS


def roll_jump_report(main_sec: pd.DataFrame) -> pd.DataFrame:
    m = main_sec.sort_values("date").reset_index(drop=True)
    prev_main = m["contract"].shift(1)
    prev_sec = m["sec_contract"].shift(1)
    is_roll = m["contract"] != prev_main
    applicable = m["contract"] == prev_sec      # 后复权能生效的正常换月
    suspect = is_roll & (~applicable) & prev_main.notna()
    out = m.loc[suspect, ["date", "contract"]].copy()
    out["prev_main"] = prev_main[suspect].values
    out["prev_sec"] = prev_sec[suspect].values
    return out.reset_index(drop=True)


def detect_limit_days(main_sec: pd.DataFrame, symbol: str) -> pd.DataFrame:
    limit = SPECS[symbol.upper()]["limit_pct"]
    m = main_sec.sort_values("date").reset_index(drop=True).copy()
    m["ret"] = m["close"].pct_change()
    locked = m["high"] == m["low"]
    hit = m["ret"].abs() >= (limit - 1e-9)
    flag = locked | hit
    return m.loc[flag, ["date", "contract", "close", "high", "low", "ret"]].reset_index(drop=True)


def lookahead_check(panel: pd.DataFrame) -> pd.DataFrame:
    idx = panel.groupby("date")["oi"].idxmax()
    main_today = panel.loc[idx, ["date", "contract"]].set_index("date")["contract"].sort_index()
    held_if_lagged = main_today.shift(1)
    diff = (main_today != held_if_lagged) & held_if_lagged.notna()
    return pd.DataFrame({
        "date": main_today.index[diff],
        "main_by_today_oi": main_today[diff].values,
        "held_if_lagged": held_if_lagged[diff].values,
    }).reset_index(drop=True)
