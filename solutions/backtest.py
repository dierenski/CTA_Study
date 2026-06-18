"""参考实现 · backtest。"""
from __future__ import annotations

import numpy as np
import pandas as pd


def backtest(position: pd.Series, ret: pd.Series, cost_per_turn: float = 0.0002) -> pd.DataFrame:
    pos = position.shift(1).fillna(0.0)        # 无前视：今天用昨天就持有的仓位
    gross = pos * ret
    turnover = pos.diff().abs().fillna(pos.abs())
    cost = turnover * cost_per_turn
    net = gross - cost
    out = pd.DataFrame({"gross": gross, "net": net, "turnover": turnover, "cost": cost})
    out["equity_gross"] = out["gross"].cumsum()
    out["equity_net"] = out["net"].cumsum()
    return out
