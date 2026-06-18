"""Phase 0 自检。

用法：
    cd cta_phase0
    pytest tests/test_phase0.py            # 跑你填的 pipeline（没填完会红，正常）
    CTA_USE_SOLUTIONS=1 pytest tests/...   # 跑参考实现，应全绿（确认脚手架本身没问题）

这些断言都是"不变量(invariant)"而不是死记的答案——填对了概念才会绿。
"""
import os

import numpy as np
import pandas as pd
import pytest

from data_layer import get_raw_panel, get_truth

if os.environ.get("CTA_USE_SOLUTIONS") == "1":
    from solutions import roll, adjust, quality, term_structure
else:
    from pipeline import roll, adjust, quality, term_structure

START, END = "2024-01-02", "2024-12-31"


@pytest.fixture(scope="module")
def rb():
    return get_raw_panel("RB", START, END), get_truth("RB", START, END)


@pytest.fixture(scope="module")
def index_fut():
    return get_raw_panel("IF", START, END), get_truth("IF", START, END)


# ---------- BLANK 1 / 2：主力选择 + 换月日 ----------

def test_main_is_max_oi(rb):
    panel, _ = rb
    ms = roll.select_main_sec(panel)
    assert len(ms) == panel["date"].nunique()
    ref = (panel.loc[panel.groupby("date")["oi"].idxmax()][["date", "contract"]]
           .reset_index(drop=True))
    got = ms[["date", "contract"]].reset_index(drop=True)
    pd.testing.assert_frame_equal(got, ref)


def test_roll_days_match_truth(rb):
    panel, truth = rb
    ms = roll.select_main_sec(panel)
    rd = roll.identify_roll_days(ms)
    assert bool(rd.iloc[0]) is False
    assert set(ms.loc[rd, "date"]) == set(truth["roll_days"])


# ---------- BLANK 3：后复权 ----------

def test_back_adjust_holding_invariant(rb):
    panel, _ = rb
    ms = roll.select_main_sec(panel)
    adj = adjust.back_adjust(ms)
    rd = roll.identify_roll_days(ms)
    contract = ms["contract"].values
    sec_contract = ms["sec_contract"].values
    close = ms["close"].values
    sec_close = ms["sec_close"].values
    ret = adj["ret"].values
    af = adj["adjfactor"].values
    checked = 0
    for t in range(1, len(ms)):
        if rd.iloc[t]:
            if contract[t] == sec_contract[t - 1]:          # 正常换月：复权后=B 自己的回报
                assert abs(ret[t] - (close[t] / sec_close[t - 1] - 1)) < 1e-9
                checked += 1
        else:                                               # 非换月日：复权因子不变
            assert af[t] == af[t - 1]
    assert checked > 0


def test_adjust_removes_contract_gap(rb):
    panel, truth = rb
    ms = roll.select_main_sec(panel)
    adj = adjust.back_adjust(ms)
    rd = roll.identify_roll_days(ms)
    normal = [t for t in range(1, len(ms))
              if rd.iloc[t] and ms["date"].iloc[t] != truth["landmine_date"]
              and ms["contract"].iloc[t] == ms["sec_contract"].iloc[t - 1]]
    assert normal, "应至少有一个正常换月日"
    t = normal[0]
    level_gap = abs(ms["close"].iloc[t - 1] / ms["sec_close"].iloc[t - 1] - 1)
    assert level_gap > 1e-4, "两张合约确实在不同价位，不复权就会有假跳空"
    raw_stitch = ms["close"].iloc[t] / ms["close"].iloc[t - 1] - 1     # 错误：直接接 A→B
    b_return = ms["close"].iloc[t] / ms["sec_close"].iloc[t - 1] - 1   # 正确：B 自己
    assert abs(adj["ret"].iloc[t] - b_return) < 1e-9
    assert abs(raw_stitch - b_return) > 1e-5, "复权确实消掉了跨合约价位差"


# ---------- BLANK 4 / 5 / 6：数据体检 ----------

def test_roll_jump_report_flags_landmine(rb):
    panel, truth = rb
    ms = roll.select_main_sec(panel)
    flagged = set(quality.roll_jump_report(ms)["date"])
    assert truth["landmine_date"] in flagged
    normal_rolls = set(truth["roll_days"]) - {truth["landmine_date"]}
    assert flagged & normal_rolls == set(), "正常换月不该被误报"


def test_detect_limit_days(rb):
    panel, truth = rb
    ms = roll.select_main_sec(panel)
    assert len(truth["limit_days"]) >= 1
    assert set(quality.detect_limit_days(ms, "RB")["date"]) == set(truth["limit_days"])


def test_lookahead_lives_on_roll_days(rb):
    panel, truth = rb
    rep = quality.lookahead_check(panel)
    assert len(rep) > 0
    assert set(rep["date"]) == set(truth["roll_days"])


# ---------- BLANK 7：期限结构 ----------

def test_carry_regime_flip_rb(rb):
    panel, _ = rb
    ms = roll.select_main_sec(panel)
    c = term_structure.annualized_carry(panel, ms).set_index("date")
    early = c[c.index.month <= 2]["carry"].mean()
    late = c[c.index.month >= 11]["carry"].mean()
    assert early < 0, "年初 contango：多头滚动流血 (carry<0)"
    assert late > 0, "年末 backwardation：多头赚 carry (carry>0)"


def test_carry_if_near_zero(index_fut):
    panel, _ = index_fut
    ms = roll.select_main_sec(panel)
    c = term_structure.annualized_carry(panel, ms)
    assert c["carry"].abs().mean() < 0.02, "股指 carry 应贴近 0（基差由分红/情绪驱动，不是供需）"
