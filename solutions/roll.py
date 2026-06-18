"""参考实现 · roll。对答案前先自己写！"""
from __future__ import annotations

import pandas as pd


def select_main_sec(panel: pd.DataFrame) -> pd.DataFrame:
    p = panel.sort_values(["date", "oi"], ascending=[True, False]).copy()
    p["_rank"] = p.groupby("date").cumcount()        # 0=主力, 1=次主力, ...
    main = p[p["_rank"] == 0].copy()
    sec = (p[p["_rank"] == 1][["date", "contract", "close"]]
           .rename(columns={"contract": "sec_contract", "close": "sec_close"}))
    out = main.merge(sec, on="date", how="left")
    out["sec_contract"] = out["sec_contract"].fillna(out["contract"])
    out["sec_close"] = out["sec_close"].fillna(out["close"])
    cols = ["date", "contract", "open", "high", "low", "close", "volume", "oi",
            "sec_contract", "sec_close"]
    return out[cols].sort_values("date").reset_index(drop=True)


def identify_roll_days(main_sec: pd.DataFrame) -> pd.Series:
    changed = main_sec["contract"] != main_sec["contract"].shift(1)
    changed.iloc[0] = False
    return changed
