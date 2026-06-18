"""Phase 0 · 第 3 步：数据体检（把库"没明说的取舍"亲手抓出来）。

公司库很强，但它有几处静默的假设和留白。这一步教你把你做 A 股时的 point-in-time / 幸存者偏差
敏感度迁移到期货——不是相信数据，而是**主动验证数据**。
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from data_layer.contracts import SPECS


def roll_jump_report(main_sec: pd.DataFrame) -> pd.DataFrame:
    """【BLANK 4】抓"后复权静默失效"的换月日（对应 adjust 里你留的那个洞，B-3 地雷）。

    输入：select_main_sec 的输出。
    输出：可疑换月日的 DataFrame，列 ['date','contract','prev_main','prev_sec']。

    判据：某天是换月日（contract != 前一日 contract），但**今天的主力 != 昨天的次主力**
    （contract[t] != sec_contract[t-1]）。这种天 back_adjust 的复权分支不会触发，
    留下未复权跳空 → 一笔假收益。正常换月（今天主力 == 昨天次主力）不该被标出来。

    ── 为什么挖这个空 / 你学到什么 ──
    这是最阴险的一类 bug：静默、只在个别品种个别日子发作、且会凭空造出巨大单日收益。
    上线任何新品种前都该跑这个体检。学到的是一种习惯：对"换月日的收益"永远多看一眼。

    提示：用 shift(1) 取昨天的 contract 和 sec_contract；首个换月日 prev_main 为 NaN 要排除。
    """
    raise NotImplementedError("请实现 roll_jump_report —— 见 solutions/quality.py 可对答案")


def detect_limit_days(main_sec: pd.DataFrame, symbol: str) -> pd.DataFrame:
    """【BLANK 5】抓"封板日"：涨跌停锁死、你实际上根本成交不了的日子。

    输入：select_main_sec 的输出，以及品种代码（取 SPECS[symbol]['limit_pct']）。
    输出：被判为封板的行，列 ['date','contract','close','high','low','ret']。

    判据（满足其一即标记）：
        (a) high == low（全天锁在一个价位，典型封板）；
        (b) |当日收益| >= 该品种涨跌停板幅度 limit_pct。

    ── 为什么挖这个空 / 你学到什么 ──
    国内期货有每日价格限制。封板那天行情上有价、成交上没量，回测里若假设能按收盘价成交，
    就会把"想进进不去、想出出不来"的损失漏掉。这是成本现实性的一部分，库不会替你管。
    Phase 1/2 做回测时，封板日要禁止换仓。

    提示：close.pct_change() 得日收益；high/low 直接比较；limit_pct 从 SPECS 取。
    """
    raise NotImplementedError("请实现 detect_limit_days —— 见 solutions/quality.py 可对答案")


def lookahead_check(panel: pd.DataFrame) -> pd.DataFrame:
    """【BLANK 6】量化"用今天 OI 选今天主力"带来的 0.5~1 天前视泄露。

    输入：原始逐合约面板 panel。
    输出：DataFrame，列 ['date','main_by_today_oi','held_if_lagged']，
          列出"用今日 OI 选出的主力" 与 "若改用昨日 OI（即昨天持的那张延续到今天）" 不一致的日子。

    ── 为什么挖这个空 / 你学到什么 ──
    盘中你不可能知道当天收盘后的 OI 排名，但"按当日 OI 选当日主力"恰恰用了这个未来信息。
    公司库 NOTES §8 自己把这点标成了 TODO（"用 oi[t-1] 而不是 oi[t] 选主力"）。
    日频趋势策略里这点泄露通常很小，但做严格 OOS 评估时必须知道它住在哪些天——答案：换月日。
    这就是你 A 股 point-in-time 敏感度在期货里的第一个落点。

    提示：每日 idxmax(oi) 得 main_by_today；把它 shift(1) 得 held_if_lagged；列出两者不同的日子。
    """
    raise NotImplementedError("请实现 lookahead_check —— 见 solutions/quality.py 可对答案")
