"""接公司 data 库的薄封装。

填完所有空、在合成数据上跑绿之后，翻这个开关就能在真实期货数据上重跑同一条 pipeline：
    panel = get_raw_panel("RB", "2024-01-01", "2024-12-31", source="company")

前提：在公司内网，能 import 到 data 包（你给我的那套），且能挂 \\10.254.51.103 网盘。
注意：这里只取"原始逐合约面板"（和合成器同 schema），主力选择/后复权由你写的 pipeline 完成
——这正是学习目的：你的 select_main_sec / back_adjust 应该跑出和公司库 get_daily_bars 一致的结果。
"""
from __future__ import annotations

import pandas as pd

from .synthetic import WIND_COLUMNS


def get_raw_panel_company(symbol, start, end):
    try:
        from data import DataClient  # 公司数据库
    except ImportError as e:
        raise ImportError(
            "没找到公司 data 包。先把 数据/get_data/data 加入 PYTHONPATH，并确保在内网。"
        ) from e

    client = DataClient(futures_source="wind")
    adapter = client.futures  # WindFuturesAdapter
    dates = pd.bdate_range(start, end)
    frames = []
    for d in dates:
        ymd = d.strftime("%Y-%m-%d")
        chain = adapter.get_full_chain(symbol, ymd)  # 单日全合约链
        if chain is not None and not chain.empty:
            frames.append(chain)
    if not frames:
        return pd.DataFrame(columns=WIND_COLUMNS)

    df = pd.concat(frames, ignore_index=True)
    df["date"] = pd.to_datetime(df["date"])
    df["symbol"] = df["symbol"].astype(str).str.upper()
    for col in WIND_COLUMNS:
        if col not in df.columns:
            df[col] = pd.NA
    return df[WIND_COLUMNS].sort_values(["date", "contract"]).reset_index(drop=True)
