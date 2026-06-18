"""data_layer —— 原始期货面板数据源（合成 / 公司）。"""
from .synthetic import get_raw_panel, get_truth, generate, WIND_COLUMNS
from .contracts import SPECS, parse_expiry, days_to_expiry

__all__ = ["get_raw_panel", "get_truth", "generate", "WIND_COLUMNS",
           "SPECS", "parse_expiry", "days_to_expiry"]
