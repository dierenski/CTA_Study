"""Phase 1 预览：在 RB 上跑一个最简 TSMOM + 波动率定标，输出 gross/net 净值。

⚠️ 这是预览。先把 Phase 0 全部跑绿、文档写完，再认真做 Phase 1（你自己的计划也是这个顺序）。

    cd cta_phase0
    python run_phase1.py --solutions
"""
from __future__ import annotations

import argparse
import os
import sys

import numpy as np

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_layer import get_raw_panel

START, END = "2024-01-02", "2024-12-31"


def load_impl(use_solutions):
    if use_solutions:
        from solutions import roll, adjust, signals, vol_target, backtest
    else:
        from pipeline import roll, adjust, signals, vol_target, backtest
    return roll, adjust, signals, vol_target, backtest


def sharpe(x):
    s = x.std()
    return float(x.mean() / s * np.sqrt(252)) if s > 0 else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solutions", action="store_true")
    ap.add_argument("--source", default="synthetic", choices=["synthetic", "company"])
    args = ap.parse_args()
    try:
        roll, adjust, signals, vol_target, backtest = load_impl(args.solutions)
        panel = get_raw_panel("RB", START, END, source=args.source)
        adj = adjust.back_adjust(roll.select_main_sec(panel))
        sig = signals.tsmom_signal(adj, lookback=60)
        pos = vol_target.vol_scaled_position(sig, adj["ret"], target_vol=0.2)
        bt = backtest.backtest(pos, adj["ret"], cost_per_turn=0.0002)

        print("\n===== RB · TSMOM(60) + vol target 20% =====")
        print(f"gross Sharpe : {sharpe(bt['gross']):.2f}")
        print(f"net   Sharpe : {sharpe(bt['net']):.2f}   (成本吃掉的差就是为什么要看双列)")
        print(f"net 累计收益 : {bt['equity_net'].iloc[-1]:+.3f}")
        print("\n注意：合成数据上的数字没有任何意义，这一步只验证'流程跑通且无前视'。"
              "\n      真正的 Phase 1 要在一篮子品种上做，并接 Phase 2 的组合构建。")
    except NotImplementedError as e:
        print(f"\n[!] 还有 BLANK 没填：{e}\n    先补 pipeline/ 里的 Phase 1 函数，或加 --solutions 看成品。")


if __name__ == "__main__":
    main()
