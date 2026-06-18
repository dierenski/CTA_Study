"""合成期货数据生成器 —— 本项目的"教具"。

为什么不直接连公司 Wind 网盘：
  1. 网盘要内网（\\10.254.51.103），断网就学不了；
  2. 我可以在合成数据里**故意埋好教学场景**，真实数据没法保证这些边界恰好出现：
       - 一处"换月跳空地雷"：新主力不是昨天的次主力 → 后复权静默失效（对应我讲的 B-3）；
       - 两处"封板日"：high==low 锁死，回测里你根本成交不了（对应 C-1）；
       - RB 的期限结构从 contango 翻转到 backwardation（对应 D，carry 信号变号）；
       - IF 几乎零 carry，和 RB 形成对照。
  3. 它输出的列和 Wind CSV **一模一样**：date, symbol, contract, open, high, low,
     close, volume, amt, oi, settle, pre_settle。填完空翻开关 source="company" 就能跑真数据。

合成器对你也是教材：看懂"为什么连续价在换月点会跳"——因为合约 B 的价格水平和 A 不同。
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .contracts import SPECS

WIND_COLUMNS = ["date", "symbol", "contract", "open", "high", "low",
                "close", "volume", "amt", "oi", "settle", "pre_settle"]

ACTIVE_HORIZON = 200   # 合约挂牌生命：到期前 200 自然日内才"活着"
ROLL_BUFFER = 10       # 到期前 10 天内不再当主力（流动性已迁出）
BASE_OI = 100_000
_S0 = {"IF": 3900.0, "RB": 3600.0}


def _contract_codes(symbol, start, end):
    spec = SPECS[symbol]
    out = []
    for y in range(start.year - 1, end.year + 2):
        for m in spec["months"]:
            exp = pd.Timestamp(y, m, 15)
            if exp > start and (exp - pd.Timedelta(days=ACTIVE_HORIZON)) <= end:
                out.append((f"{symbol}{y % 100:02d}{m:02d}", exp))
    return sorted(out, key=lambda x: x[1])


def _daily_main(df):
    idx = df.groupby("date")["oi"].idxmax()
    return df.loc[idx, ["date", "contract"]].set_index("date")["contract"]


def generate(symbol, start, end, seed=0):
    """返回 (panel, truth)。panel 是 Wind schema 的逐日逐合约长表；truth 是答案键（仅测试/体检用）。"""
    symbol = symbol.upper()
    spec = SPECS[symbol]
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    bdays = pd.bdate_range(start, end)
    n = len(bdays)
    rng = np.random.default_rng(seed + (1 if symbol == "IF" else 2))

    # 标的路径 + 期限结构 carry：index 几乎为 0；commodity 从 +0.08(contango) 线性翻到 -0.08(back)
    S = _S0.get(symbol, 3000.0) * np.exp(np.cumsum(rng.normal(0, 0.011, n)))
    carry = (np.full(n, -0.001) if spec["asset"] == "index"
             else np.linspace(0.08, -0.08, n))

    contracts = _contract_codes(symbol, start, end)
    rows = []
    for i, d in enumerate(bdays):
        alive = [(code, exp, (exp - d).days) for code, exp in contracts
                 if 0 < (exp - d).days <= ACTIVE_HORIZON]
        if not alive:
            continue
        # OI：在册合约里，到期>buffer 的按"离到期越近 OI 越大"排序；快到期的给小 OI
        elig = sorted([a for a in alive if a[2] > ROLL_BUFFER], key=lambda a: a[2])
        oi_map = {code: int(BASE_OI * np.exp(-0.7 * r)) for r, (code, _, _) in enumerate(elig)}
        for code, _, dte in alive:
            if dte <= ROLL_BUFFER:
                oi_map[code] = int(BASE_OI * 0.02 * max(dte, 1) / ROLL_BUFFER)
        for code, _, dte in alive:
            close = float(S[i] * (1 + carry[i] * dte / 365.0))
            o = close * (1 + rng.normal(0, 0.0012))
            hi = max(o, close) * (1 + abs(rng.normal(0, 0.0018)))
            lo = min(o, close) * (1 - abs(rng.normal(0, 0.0018)))
            oi = oi_map[code]
            vol = int(max(oi, 1) * rng.uniform(0.2, 0.5))
            settle = close * (1 + rng.normal(0, 0.0003))
            rows.append(dict(date=d, symbol=symbol, contract=code, open=o, high=hi,
                             low=lo, close=close, volume=vol,
                             amt=close * vol * spec["multiplier"], oi=oi,
                             settle=settle, pre_settle=np.nan))

    df = pd.DataFrame(rows).sort_values(["contract", "date"])
    df["pre_settle"] = df.groupby("contract")["settle"].shift()
    df = df.sort_values(["date", "contract"]).reset_index(drop=True)

    truth = {"symbol": symbol, "roll_days": [], "landmine_date": None,
             "landmine_contract": None, "limit_days": [], "spec": spec}

    main = _daily_main(df)
    rolls = list(main[main != main.shift()].index[1:])

    # —— 埋"换月跳空地雷"（仅商品）：让中间某次换月的新主力在前一天还没挂牌 ——
    # 后果：昨天的次主力 != 今天的主力 → compute_adjfactor 的复权分支不触发 → 留一个未复权跳空。
    if spec["asset"] != "index" and len(rolls) >= 3:
        R = rolls[len(rolls) // 2]
        C = main.loc[R]
        df = df[~((df["contract"] == C) & (df["date"] < R))].reset_index(drop=True)
        main = _daily_main(df)
        truth["landmine_date"], truth["landmine_contract"] = R, C

    truth["roll_days"] = list(main[main != main.shift()].index[1:])

    # —— 埋"封板日"（仅商品，挑 3 月/9 月中旬，避开换月日）：锁死涨停，high==low ——
    if spec["asset"] != "index":
        for mth in (3, 9):
            cand = [d for d in main.index if d.month == mth and 16 <= d.day <= 20]
            cand = [d for d in cand if d not in truth["roll_days"] and d != truth["landmine_date"]]
            if not cand:
                continue
            ld, C = cand[0], main.loc[cand[0]]
            prev = df[(df["contract"] == C) & (df["date"] < ld)]["close"]
            if prev.empty:
                continue
            lim_close = float(prev.iloc[-1] * (1 + spec["limit_pct"]))
            m = (df["date"] == ld) & (df["contract"] == C)
            df.loc[m, ["open", "high", "low", "close", "settle"]] = lim_close
            df.loc[m, "volume"] = int(BASE_OI * 0.001)
            truth["limit_days"].append(ld)

    return df[WIND_COLUMNS].reset_index(drop=True), truth


def get_raw_panel(symbol, start, end, source="synthetic", seed=0):
    """统一入口。source="synthetic"(默认, 离线) / "company"(接公司 data.DataClient)。"""
    if source == "company":
        from .company import get_raw_panel_company
        return get_raw_panel_company(symbol, start, end)
    return generate(symbol, start, end, seed)[0]


def get_truth(symbol, start, end, seed=0):
    """答案键：埋点的真实位置。只给测试和"数据体检"对照用，不进你的 pipeline。"""
    return generate(symbol, start, end, seed)[1]
