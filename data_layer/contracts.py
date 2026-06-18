"""合约规格与到期解析。

这一份是"给定的"，不挖空——因为它对应公司库里 common.py 的 parse_contract_expiry，
你已经在我讲解里见过它的坑（NOTES §5：郑商所 3 位年份、到期日近似当月 15 号）。
这里直接给你，省得重复造轮子；但请记住下面两个 docstring 里标注的精度边界。
"""
from __future__ import annotations

import re
import datetime as dt
from typing import Optional

import pandas as pd


# 教学用合约规格（近似真实值，够 Phase 0 用；做 Greeks/保证金请查交易所最新公告）。
SPECS = {
    # 股指期货：季月、无夜盘、现金交割、基差由分红/情绪驱动 → 我们让它的 carry 几乎为 0。
    "IF": {"multiplier": 300, "limit_pct": 0.10, "tick": 0.2,
           "months": [3, 6, 9, 12], "asset": "index"},
    # 螺纹钢：商品、term structure 由真实供需驱动 → 我们让它 contango→backwardation 翻转。
    "RB": {"multiplier": 10, "limit_pct": 0.07, "tick": 1.0,
           "months": list(range(1, 13)), "asset": "commodity"},
}


def parse_expiry(contract: str) -> Optional[pd.Timestamp]:
    """从合约名解析到期日（近似当月 15 号）。

    'IF2403' / 'RB2410' → 4 位 YYMM。
    精度边界：真实到期是"第三个周五(股指)"或交易所规定日，这里统一近似 15 号——
    **算期限结构斜率够用**（分母是时间间隔，差几天无所谓），**Phase 3 算 Greeks 不够**。
    """
    m = re.search(r"(\d{4})$", str(contract))
    if not m:
        return None
    digits = m.group(1)
    year = 2000 + int(digits[:2])
    month = int(digits[2:])
    if not (1 <= month <= 12):
        return None
    return pd.Timestamp(year, month, 15)


def days_to_expiry(contract: str, date) -> int:
    """current date 到合约到期的自然日数（可能为负，已到期）。"""
    exp = parse_expiry(contract)
    if exp is None:
        return 30
    return int((exp - pd.Timestamp(date)).days)
