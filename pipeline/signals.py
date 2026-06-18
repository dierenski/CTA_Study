"""Phase 1 框架 · 信号：时序动量(TSMOM)。

⚠️ 这是 Phase 1 的预览框架，等你 Phase 0 全部跑绿、心里有底了再动它（你自己的计划也是这个顺序）。
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def tsmom_signal(adjusted: pd.DataFrame, lookback: int = 60) -> pd.Series:
    """【BLANK P1-1】时序动量信号：过去 lookback 日 adj_close 的涨跌方向。

    输入：back_adjust 的输出（含 adj_close）。
    输出：取值 ∈ {-1, 0, +1} 的 Series（与输入同 index）。NaN（窗口不足）用 0 填。

    ── 学什么 ──
    TSMOM（Moskowitz-Ooi-Pedersen 2012）是 CTA 的内核：过去涨就做多、过去跌就做空。
    关键 1：信号必须建在**连续复权价 adj_close** 上（这就是 Phase 0 那条铁律的回报——
            若你用了带换月跳空的原始价，动量信号会被假跳空污染）。
    关键 2：信号在 t 日收盘算出，**下一日才能建仓**——这个 shift 放在 backtest 里做，别在这里偷看。

    提示：np.sign(adjusted['adj_close'].pct_change(lookback)).fillna(0)
    """
    raise NotImplementedError("请实现 tsmom_signal —— 见 solutions/signals.py 可对答案")
