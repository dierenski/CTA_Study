"""参考实现 · vol_target。"""
from __future__ import annotations

import numpy as np
import pandas as pd


def realized_vol(ret: pd.Series, window: int = 33) -> pd.Series:
    return ret.rolling(window).std() * np.sqrt(252)


def vol_scaled_position(signal: pd.Series, ret: pd.Series, target_vol: float = 0.2) -> pd.Series:
    rv = realized_vol(ret)
    pos = signal * target_vol / rv
    return pos.replace([np.inf, -np.inf], 0.0).fillna(0.0)
