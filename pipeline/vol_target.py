"""Phase 1 框架 · 波动率定标(vol targeting)——CTA 实战里最重要的单一要素。

⚠️ Phase 1 预览框架，Phase 0 跑绿后再动。
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def realized_vol(ret: pd.Series, window: int = 33) -> pd.Series:
    """【BLANK P1-2】滚动年化已实现波动率。

    输入：持仓回报 ret（来自 back_adjust）。
    输出：年化波动率 Series = ret 的滚动 std × sqrt(252)。

    提示：ret.rolling(window).std() * np.sqrt(252)
    """
    raise NotImplementedError("请实现 realized_vol —— 见 solutions/vol_target.py 可对答案")


def vol_scaled_position(signal: pd.Series, ret: pd.Series, target_vol: float = 0.2) -> pd.Series:
    """【BLANK P1-3】把信号缩放成"目标波动率恒定"的仓位。

    输入：signal(∈{-1,0,1}) + ret + 目标年化波动 target_vol。
    输出：仓位 Series ≈ signal * target_vol / realized_vol(ret)。inf/NaN 用 0 填。

    ── 学什么 ──
    不同品种波动天差地别（螺纹 vs 股指），不做波动率定标，组合收益会被高波动品种主导。
    定标后每个品种贡献的风险大致相等——所以本函数的不变量是：信号非零时 |仓位|×已实现波动 ≈ target_vol。
    这就是为什么 CTA 被称作"按风险下注"而不是"按金额下注"。

    提示：用上面的 realized_vol；注意除零保护（.replace([np.inf,-np.inf],0).fillna(0)）。
    """
    raise NotImplementedError("请实现 vol_scaled_position —— 见 solutions/vol_target.py 可对答案")
