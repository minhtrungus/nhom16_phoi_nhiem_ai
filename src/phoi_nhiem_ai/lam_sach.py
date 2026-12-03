"""Nối và làm sạch dữ liệu."""

import pandas as pd


class BoNoiDuLieu:
    """Nối các nguồn dữ liệu."""


class BoLamSach:
    """Làm sạch bảng dữ liệu."""


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Làm sạch bảng dữ liệu."""
    raise NotImplementedError


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thống kê kết quả làm sạch."""
    raise NotImplementedError
