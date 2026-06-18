"""Phase 1 框架自检（轻量）。Phase 0 跑绿后再来管这些。"""
import os

import numpy as np
import pandas as pd
import pytest

from data_layer import get_raw_panel

if os.environ.get("CTA_USE_SOLUTIONS") == "1":
    from solutions import roll, adjust, signals, vol_target, backtest
else:
    from pipeline import roll, adjust, signals, vol_target, backtest

START, END = "2024-01-02", "2024-12-31"


@pytest.fixture(scope="module")
def adjusted():
    panel = get_raw_panel("RB", START, END)
    ms = roll.select_main_sec(panel)
    return adjust.back_adjust(ms)


def test_signal_is_ternary(adjusted):
    s = signals.tsmom_signal(adjusted)
    assert set(pd.unique(s.dropna())).issubset({-1.0, 0.0, 1.0})


def test_realized_vol_nonneg(adjusted):
    v = vol_target.realized_vol(adjusted["ret"])
    assert (v.dropna() >= 0).all()


def test_vol_scaling_invariant(adjusted):
    """信号非零时 |仓位| × 已实现波动 ≈ target_vol —— 这就是"按风险下注"。"""
    s = signals.tsmom_signal(adjusted)
    rv = vol_target.realized_vol(adjusted["ret"])
    pos = vol_target.vol_scaled_position(s, adjusted["ret"], target_vol=0.2)
    mask = (s != 0) & (rv > 0) & rv.notna()
    realized = (pos[mask].abs() * rv[mask])
    assert np.allclose(realized.dropna(), 0.2, atol=1e-9)


def test_backtest_gross_net_and_no_lookahead(adjusted):
    s = signals.tsmom_signal(adjusted)
    pos = vol_target.vol_scaled_position(s, adjusted["ret"])
    bt = backtest.backtest(pos, adjusted["ret"], cost_per_turn=0.0002)
    for col in ["gross", "net", "turnover", "cost", "equity_gross", "equity_net"]:
        assert col in bt.columns
    assert (bt["net"] <= bt["gross"] + 1e-12).all(), "成本只会拉低 net"
    assert bt["gross"].iloc[0] == 0.0, "第一天没有昨日仓位 → 无前视，gross=0"
