"""Phase 0 · 第 1 步：主力合约选择 + 换月点识别。

期货没有"一只股票一条价"。每个品种同时有很多张月份合约在交易，你必须先决定
"每天持哪一张" —— 这就是 roll（换月）。选错了，后面全错。
"""
from __future__ import annotations

import pandas as pd


def select_main_sec(panel: pd.DataFrame) -> pd.DataFrame:
    """【BLANK 1】每天按 OI 选出主力(rank1)和次主力(rank2)。

    输入 panel：逐日逐合约长表（data_layer 给你的，列见 WIND_COLUMNS）。
    输出：每个 date 一行，列 =
        ['date','contract','open','high','low','close','volume','oi',
         'sec_contract','sec_close']
    其中 contract/close 等是**主力**(当日 OI 最大)，sec_* 是**次主力**(当日 OI 第二大)。
    只有一张合约的日子，sec 用主力自己填充。按 date 升序、index 重置。

    ── 为什么挖这个空 / 你学到什么 ──
    国内"主力"的法律与商业口径是**当日持仓量(OI)最大**的合约，不是"离到期最近"。
    公司库 NOTES §1 实测：用"到期最近"口径跑回测，与 legacy DB 的收益相关性只有 0.4~0.6；
    改成"OI 最大"后涨到 0.93~0.999。你在这里亲手实现 OI 口径，就理解了这个 30 点相关性的来源。
    次主力(sec)不是摆设——下一步后复权要用它的收盘价，所以这里必须一起取出来。

    提示：panel.groupby('date') 后，每组按 oi 降序，第一条=main，第二条=sec。
          对照公司库 wind_adapter.py 的 _select_main_sec。
    """
    raise NotImplementedError("请实现 select_main_sec —— 见 solutions/roll.py 可对答案")


def identify_roll_days(main_sec: pd.DataFrame) -> pd.Series:
    """【BLANK 2】标出"换月日"：主力合约相对前一日发生变化的那些天。

    输入：select_main_sec 的输出。
    输出：布尔 Series（与 main_sec 同 index，长度相同）。第一行必须是 False（没有"前一日"）。

    ── 为什么挖这个空 / 你学到什么 ──
    期货回测里几乎所有的坑都集中在换月日：后复权在这天起作用、换月成本在这天发生、
    "新主力不是昨天次主力"的数据地雷也只在这天暴露。先把这些日子精确地标出来，
    后面每一步都会回头用到这个布尔掩码。

    提示：main_sec['contract'] 与它 shift(1) 比较；首行 fillna 成 False。
    """
    raise NotImplementedError("请实现 identify_roll_days —— 见 solutions/roll.py 可对答案")
