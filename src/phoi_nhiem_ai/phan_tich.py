"""Phân tích dữ liệu phơi nhiễm."""

import pandas as pd


class PhanTichPhoiNhiem:
    """Tính các chỉ số phơi nhiễm."""


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tổng hợp dữ liệu theo các cột đã chọn."""
    raise NotImplementedError


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tính các kết quả chính."""
    raise NotImplementedError
