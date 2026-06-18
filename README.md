# CTA_Study · Phase 0 填空式学习项目

> 给数据科学实习生（工程背景强、A 股因子研究熟、无系统金融训练）的**动手版** Phase 0。
> 不读书先做事：把"期货连续合约 pipeline"亲手写一遍，你后面所有回测的可信度都建在这一周的产出上。

这个仓库是一套**挖了空的 Python 项目**。脚手架（数据、测试、运行脚本）已经写好，
核心逻辑挖成 **7 个空（Phase 0）+ 4 个空（Phase 1 预览）**。你按顺序补全函数，
跑测试看绿，就把整条流程走通了。每个空的 docstring 里都写清了**"为什么挖这个空、你会学到什么"**。

---

## 0. 这个项目想教会你什么

期货不是股票。同一个品种同时有很多张月份合约，你得先决定"每天持哪一张"（换月），
再把它们接成一条能算信号、能算收益的连续序列。这一层处理对不对，**决定了回测可不可信**。
公司的 `data` 库其实已经把这层做得很好了——所以这里**不让你重造它**，而是让你：

1. **亲手实现一遍**核心逻辑（主力选择、后复权、期限结构）；
2. 用**不变量(invariant)测试**验证你的实现（填对概念才会绿，不是背答案）；
3. 把库**静默做了的取舍**和**故意留白的职责**亲手抓出来（数据体检），
   这正是把你做 A 股的 point-in-time / 幸存者偏差敏感度迁移到期货。

数据默认用**合成器**（离线、确定性、且故意埋好了教学场景）。翻开关 `--source company`
就能在公司真实期货数据上重跑同一条 pipeline。

---

## 1. 安装 & 第一次运行

```bash
cd cta_phase0
pip install -r requirements.txt

# 先看"成品"长什么样（用参考实现跑）：
python run_phase0.py --solutions

# 确认脚手架本身没问题（参考实现应全绿）：
CTA_USE_SOLUTIONS=1 pytest -q          # Windows PowerShell: $env:CTA_USE_SOLUTIONS=1; pytest -q
```

然后开始填空：编辑 `pipeline/` 里的函数，去掉 `raise NotImplementedError`，写你的实现。

```bash
pytest -q tests/test_phase0.py         # 跑你的实现，红→绿就是进度条
python run_phase0.py                    # 跑通后看体检报告 + 期限结构图
```

实在卡死了，再看 `solutions/` 里对应文件对答案——但**先自己写**，逆向推导的压力才是学习本身。

---

## 2. 填空顺序（这就是 Phase 0 的知识脉络）

按这个顺序填，每一步都依赖前一步：

| 顺序 | 文件 | 函数（BLANK） | 学到的核心概念 |
|---|---|---|---|
| 1 | `pipeline/roll.py` | `select_main_sec` | **主力 = 当日 OI 最大**，不是"离到期最近"。这个口径差异在公司库里值 ~30 点收益相关性 |
| 2 | `pipeline/roll.py` | `identify_roll_days` | 换月日是期货回测所有坑的集中地，先精确标出来 |
| 3 | `pipeline/adjust.py` | `back_adjust` | **铁律：信号用 adj_close、PnL 用 ret**；比例后复权公式 `sec/main`（写反砍 30% Sharpe）；以及故意留的"复权失效洞" |
| 4 | `pipeline/quality.py` | `roll_jump_report` | 抓第 3 步留的洞：新主力≠昨日次主力 → 未复权假跳空（最阴险的静默 bug） |
| 5 | `pipeline/quality.py` | `detect_limit_days` | 封板日你成交不了，回测要禁交易（成本现实性） |
| 6 | `pipeline/quality.py` | `lookahead_check` | "用今日 OI 选今日主力"的 0.5~1 天前视泄露住在换月日（公司库 NOTES §8 的 TODO） |
| 7 | `pipeline/term_structure.py` | `annualized_carry` | 展期收益 / contango↔backwardation 符号；看见 RB 翻转、IF 贴零的对照 |

填完 1–7，跑 `python run_phase0.py`，你会得到一份"数据体检报告" + 一张"后复权消除换月跳空"的图。
**这就是 Phase 0 的交付物。**

### Phase 1 预览（Phase 0 全绿后再碰）

`pipeline/signals.py · vol_target.py · backtest.py` 各有 1 个空：TSMOM 信号、波动率定标、gross/net 回测。
跑 `python run_phase1.py --solutions` 看预览。真正的 Phase 1 要在一篮子品种上做，这里只搭骨架。

---

## 3. 合成数据里埋了什么（你的"答案键"）

合成器（`data_layer/synthetic.py`）对 RB 故意制造了：

- **1 处换月跳空地雷**：某次换月的新主力前一天还没挂牌 → 后复权拿不到它昨天的价 → 静默失效（第 4 题抓它）；
- **2 处封板日**：3 月/9 月中旬各一天 `high==low` 锁死涨停（第 5 题抓它们）；
- **期限结构翻转**：carry 从年初 +0.08(contango) 线性翻到年末 -0.08(backwardation)（第 7 题看它变号）。

IF 则保持"干净"：无地雷、无封板、carry 贴零——和 RB 形成对照，让你"看见"股指 vs 商品的差异。
这些埋点的真实位置由 `data_layer.get_truth()` 给出，**只有测试和体检报告用它对答案**，不进你的 pipeline。

---

## 4. 写作交付物（别省）

Phase 0 不只是代码。跑完后写一份**简短文档**（可以就写在这个 README 末尾或单独 md），回答：

1. 你为什么用 OI 口径选主力？（结合第 1 题和公司库 NOTES §1 的相关性证据）
2. 你选了比例后复权，它的 `ret` 隐含了什么假设？（提示：换月无成本、用 close 不用 settle）
3. 你的体检发现了哪些数据问题？上线真实品种时你会怎么处理封板日 / 换月跳空？
4. RB 和 IF 的 carry 为什么形态不同？这对"选什么品种做趋势"有什么启发？

---

## 5. 切到公司真实数据

填完空、合成数据全绿后：

```bash
python run_phase0.py --source company      # 需在内网 + 能 import 公司 data 包
```

把 `数据/get_data` 加进 `PYTHONPATH`，`data_layer/company.py` 会用 `data.DataClient` 取原始合约链，
喂给**你写的同一条 pipeline**。你的 `select_main_sec / back_adjust` 跑出来的结果，
应该和公司库 `get_daily_bars` 高度一致——那一刻你就真正读懂了那套库。

---

## 目录

```
cta_phase0/
├── README.md              ← 本文件
├── requirements.txt
├── conftest.py            ← 让 pytest 找得到包
├── run_phase0.py          ← Phase 0 交付物运行器（--solutions / --source company）
├── run_phase1.py          ← Phase 1 预览运行器
├── data_layer/            ← 数据源（给定，不挖空）
│   ├── synthetic.py       ← 合成器（教具，埋好教学场景）
│   ├── company.py         ← 公司 data 库薄封装
│   └── contracts.py       ← 合约规格 + 到期解析
├── pipeline/              ← 【你要填空的地方】
│   ├── roll.py            ← BLANK 1,2
│   ├── adjust.py          ← BLANK 3
│   ├── quality.py         ← BLANK 4,5,6
│   ├── term_structure.py  ← BLANK 7
│   ├── signals.py         ← BLANK P1-1
│   ├── vol_target.py      ← BLANK P1-2,3
│   └── backtest.py        ← BLANK P1-4
├── solutions/             ← 参考实现（卡死再看）
└── tests/                 ← 不变量自检
    ├── test_phase0.py
    └── test_phase1.py
```
