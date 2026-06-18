"""Phase 0 交付物：跑通连续合约 pipeline + 输出"数据体检报告" + 期限结构图。

    cd cta_phase0
    python run_phase0.py                 # 跑你自己填的 pipeline
    python run_phase0.py --solutions     # 用参考实现演示成品长什么样
    python run_phase0.py --source company  # 内网真实数据（需公司 data 包）

填空没填完时会提示你"还差哪个 BLANK"。
"""
from __future__ import annotations

import argparse
import os
import sys

# Windows 控制台默认 GBK，可能编不了部分字符；统一走 UTF-8（VSCode 终端原生 UTF-8）
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_layer import get_raw_panel, get_truth, SPECS

START, END = "2024-01-02", "2024-12-31"


def load_impl(use_solutions):
    if use_solutions:
        from solutions import roll, adjust, quality, term_structure
    else:
        from pipeline import roll, adjust, quality, term_structure
    return roll, adjust, quality, term_structure


def run_symbol(sym, args, roll, adjust, quality, term_structure):
    panel = get_raw_panel(sym, START, END, source=args.source)
    truth = get_truth(sym, START, END) if args.source == "synthetic" else None
    ms = roll.select_main_sec(panel)
    rd = roll.identify_roll_days(ms)
    adj = adjust.back_adjust(ms)

    print(f"\n========== {sym} ({SPECS[sym]['asset']}) ==========")
    print(f"交易日数        : {panel['date'].nunique()}")
    print(f"出现过的合约数  : {panel['contract'].nunique()}")
    print(f"换月次数        : {int(rd.sum())}")

    jumps = quality.roll_jump_report(ms)
    print(f"\n[体检1] 后复权静默失效的换月日（B-3 地雷）: {len(jumps)} 处")
    for _, r in jumps.iterrows():
        print(f"   {r['date'].date()}  新主力 {r['contract']} 不是昨日次主力 {r['prev_sec']} → 留下未复权跳空")

    limits = quality.detect_limit_days(ms, sym)
    print(f"[体检2] 封板日（成交不了，回测要禁交易）        : {len(limits)} 处  "
          + ", ".join(str(d.date()) for d in limits["date"]))

    la = quality.lookahead_check(panel)
    print(f"[体检3] 用今日OI选主力的前视泄露 ，落在        : {len(la)} 天（即全部换月日）")

    carry = term_structure.annualized_carry(panel, ms)
    if not carry.empty:
        mc = carry["carry"].mean()
        if abs(mc) < 0.005:
            regime = "≈0（基差贴零，由分红/情绪驱动，不是供需）"
        elif mc > 0:
            regime = "backwardation(多头赚carry)"
        else:
            regime = "contango(多头流血)"
        print(f"[期限结构] 平均年化 carry = {mc:+.4f} → 总体 {regime}")

    if truth:
        ok_j = (set(jumps["date"]) == ({truth["landmine_date"]} if truth["landmine_date"] else set()))
        ok_l = (set(limits["date"]) == set(truth["limit_days"]))
        print(f"\n  对照答案键：地雷[{'OK' if ok_j else 'NG'}]  封板[{'OK' if ok_l else 'NG'}]")
    return ms, adj


def plot_continuous(sym, ms, adj, outdir):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception:
        print("(未装 matplotlib，跳过画图)")
        return
    # 图内文字用英文，避免 matplotlib 默认字体缺中文字形的告警与方块
    raw_stitched = ms["close"].values            # 直接接主力收盘 → 换月点有假跳空
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(ms["date"], raw_stitched, lw=0.9, alpha=0.7,
            label="raw stitched close (has roll jumps)")
    ax.plot(ms["date"], adj["adj_close"], lw=1.2,
            label="adj_close (continuous, for signals)")
    ax.set_title(f"{sym}: back-adjustment removes roll jumps")
    ax.set_xlabel("date")
    ax.set_ylabel("price")
    ax.legend()
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, f"continuous_{sym}.png")
    fig.savefig(path, dpi=110, bbox_inches="tight")
    print(f"  图已存：{path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solutions", action="store_true", help="用参考实现跑（演示成品）")
    ap.add_argument("--source", default="synthetic", choices=["synthetic", "company"])
    args = ap.parse_args()
    try:
        roll, adjust, quality, term_structure = load_impl(args.solutions)
        outdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
        for sym in ["RB", "IF"]:
            ms, adj = run_symbol(sym, args, roll, adjust, quality, term_structure)
            plot_continuous(sym, ms, adj, outdir)
        print("\n完成。下一步：把上面的体检结论写进你的 Phase 0 文档（为什么选 OI 口径 / 这个品种）。")
    except NotImplementedError as e:
        print(f"\n[!] 还有 BLANK 没填：{e}")
        print("    先去 pipeline/ 里把对应函数补全；或 python run_phase0.py --solutions 看成品。")


if __name__ == "__main__":
    main()
