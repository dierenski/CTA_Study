"""Phase 1 框架 · 回测：gross / net 双列（你一贯重视的）。

⚠️ Phase 1 预览框架，Phase 0 跑绿后再动。
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def backtest(position: pd.Series, ret: pd.Series, cost_per_turn: float = 0.0002) -> pd.DataFrame:
    """【BLANK P1-4】把仓位和持仓回报跑成净值，分别给 gross 和 net。

    输入：position（vol_scaled_position 的输出）、ret（持仓回报）、单边换手成本 cost_per_turn。
    输出：DataFrame，列至少含
        gross        : 当日毛收益 = 昨日仓位 × 今日回报
        net          : gross - 当日成本
        turnover     : |仓位变化|
        cost         : turnover × cost_per_turn
        equity_gross : gross 累计
        equity_net   : net 累计

    ── 学什么 / 两个不可妥协的点 ──
    1. **无前视**：今天的收益只能用**昨天就持有的**仓位 → position.shift(1)。
       所以第一天 gross 必为 0（昨天没有仓位）。这条对应你贯穿始终在意的前视偏差。
    2. **gross / net 分开看**：换月成本、滑点会吃掉相当一部分趋势收益。只看 gross 会自欺。
       商品期货的冲击成本常被低估——这就是为什么要把成本显式建模成一列，而不是事后拍脑袋打折。

    提示：pos = position.shift(1).fillna(0)；turnover = pos.diff().abs()；net = gross - cost。
    """
    raise NotImplementedError("请实现 backtest —— 见 solutions/backtest.py 可对答案")
