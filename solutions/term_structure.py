"""参考实现 · term_structure。"""
from __future__ import annotations

import numpy as np
import pandas as pd

from data_layer.contracts import parse_expiry, days_to_expiry


def annualized_carry(panel: pd.DataFrame, main_sec: pd.DataFrame) -> pd.DataFrame:
    main_by_date = main_sec.set_index("date")["contract"]
    rows = []
    for d, day in panel.groupby("date"):
        if d not in main_by_date.index:
            continue
        near_c = main_by_date.loc[d]
        prices = dict(zip(day["contract"], day["close"]))
        near_exp = parse_expiry(near_c)
        if near_c not in prices or near_exp is None:
            continue
        fars = [(c, parse_expiry(c)) for c in day["contract"]]
        fars = [(c, e) for c, e in fars if e is not None and e > near_exp]
        if not fars:
            continue
        far_c = min(fars, key=lambda x: x[1])[0]
        near, far = prices[near_c], prices[far_c]
        tau_near = days_to_expiry(near_c, d) / 365.0
        tau_far = days_to_expiry(far_c, d) / 365.0
        if tau_far <= tau_near or far <= 0:
            continue
        carry = (near - far) / far / (tau_far - tau_near)
        rows.append(dict(date=d, near_contract=near_c, far_contract=far_c,
                         near=near, far=far, carry=carry))
    return pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
