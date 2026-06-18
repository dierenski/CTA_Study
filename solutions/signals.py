"""参考实现 · signals。"""
from __future__ import annotations

import numpy as np
import pandas as pd


def tsmom_signal(adjusted: pd.DataFrame, lookback: int = 60) -> pd.Series:
    mom = adjusted["adj_close"].pct_change(lookback)
    return np.sign(mom).fillna(0.0)
