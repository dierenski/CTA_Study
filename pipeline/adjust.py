"""Phase 0 · 第 2 步：比例后复权（连续合约的核心）。

这是整个 Phase 0 最重要的一步，也是我反复强调的那条铁律的落点：
    **信号用复权连续价 (adj_close) 算，PnL 用持仓回报 (ret) 算。两者别混用。**
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def back_adjust(main_sec: pd.DataFrame) -> pd.DataFrame:
    """【BLANK 3】计算后复权因子 adjfactor，并产出连续价 adj_close 与持仓回报 ret。

    输入：select_main_sec 的输出（含 contract, close, sec_contract, sec_close）。
    输出：在输入基础上**新增三列**返回：
        adjfactor : 后复权因子，首行 = 1.0
        adj_close : close / adjfactor —— 跨换月日连续，**只用来算信号**
        ret       : adj_close 的 pct_change，首行 = 0 —— 这才是**持仓回报，用来算 PnL**

    ── 复权因子的正确公式（务必理解，别背）──
    设 t-1 持合约 A、t 切到 B。我们要让 (adj_close[t]/adj_close[t-1]) 等于"真实持有 B 的回报"
    = close_B[t]/close_B[t-1]，而不是把 A 的收盘价直接接到 B 上造出一个假跳空。推导得：
        adjfactor[t] = adjfactor[t-1] * close_B[t-1] / close_A[t-1]
    其中 close_B[t-1] = 昨天次主力的收盘价 = sec_close[t-1]，close_A[t-1] = 昨天主力收盘价 = close[t-1]。
    **注意是 sec/main，不是 main/sec。** 公司库 NOTES §2 实测：写反了 OOS Sharpe 直接砍掉 30%。
    非换月日：adjfactor[t] = adjfactor[t-1]（不变）。

    ── 一个你必须留的"洞"（这是后面 quality 要抓的地雷）──
    只有当"今天的主力 == 昨天的次主力"(contract[t] == sec_contract[t-1]) 时，上面的公式才成立
    （因为 close_B[t-1] 只能从昨天的次主力收盘价拿到）。如果今天的主力昨天根本不是次主力
    （新挂牌、或 OI 跳变越级），就**拿不到 close_B[t-1]，只能让 adjfactor 不变** —— 于是这天会
    留下一个**未被复权的真实跳空**，伪装成一笔巨大日收益。先按这个逻辑写（别去硬补），
    下一步 quality.roll_jump_report 的任务就是把这种天揪出来。

    ── 为什么挖这个空 / 你学到什么 ──
    公司库 get_daily_bars 已经替你算好了这三列，你平时直接拿来用。亲手写一遍，你才会真正知道：
    ret 是"持仓回报序列"而**不是某张可交易合约的价格序列**；adj_close 往回推会偏离真实价位，
    所以拿 adj_close 当 PnL、或拿它的绝对价位下单，都是错的。

    提示：按行循环或向量化都行；对照公司库 common.py 的 compute_adjfactor 逐行验证你的实现。
    """
    raise NotImplementedError("请实现 back_adjust —— 见 solutions/adjust.py 可对答案")
