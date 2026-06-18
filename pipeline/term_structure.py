"""Phase 0 · 第 4 步：期限结构 / 展期收益(roll yield)。

商品期货的长期收益里，roll yield 往往比价格涨跌更重要。库给了你全部原料
（同一天所有月份合约的价格），但（按设计）不替你算信号——这一步你自己算。
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from data_layer.contracts import parse_expiry, days_to_expiry


def annualized_carry(panel: pd.DataFrame, main_sec: pd.DataFrame) -> pd.DataFrame:
    """【BLANK 7】计算每日年化 carry（展期收益），并隐含 contango / backwardation 的方向。

    输入：原始面板 panel + select_main_sec 的输出 main_sec（用来定"近月=当日主力"）。
    输出：DataFrame，列 ['date','near_contract','far_contract','near','far','carry']。
          只在"主力之后还存在更远月合约"的日子产出行。

    定义（near = 主力，far = 比主力到期更晚的、最近的那张合约）：
        tau = days_to_expiry / 365
        carry = (near_price - far_price) / far_price / (tau_far - tau_near)
    符号约定（务必记对，做 carry 信号天天用）：
        contango（近低远高，near < far）⇒ carry < 0 ⇒ 多头滚动**流血**；
        backwardation（近高远低，near > far）⇒ carry > 0 ⇒ 多头滚动**赚**正展期收益。

    ── 为什么挖这个空 / 你学到什么 ──
    你会亲手"看见"RB 这个合成品种从 contango 翻转到 backwardation（carry 由负转正），
    而 IF 的 carry 几乎贴着 0——同样的换月机制，商品由真实供需驱动、股指由分红/情绪驱动，
    经济含义完全不同。这正是你 Phase 0 文档里"为什么选这个 roll 方法 / 这个品种"的素材。
    精度提醒：这里到期日用 parse_expiry 的近似（当月 15 号），算斜率够用，算 Greeks 不够（Phase 3 再换）。

    提示：逐日取出 panel 中该日所有合约，按 parse_expiry 排序找 near(=主力) 之后最近的 far。
    """
    raise NotImplementedError("请实现 annualized_carry —— 见 solutions/term_structure.py 可对答案")
