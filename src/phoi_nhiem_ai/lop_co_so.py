"""Các lớp cơ sở của dự án."""

from abc import ABC, abstractmethod

import pandas as pd


class LoiDuLieu(Exception):
    """Lỗi dữ liệu."""


class ThieuCotError(LoiDuLieu):
    """Lỗi thiếu cột dữ liệu."""


class BangRongError(LoiDuLieu):
    """Lỗi bảng dữ liệu rỗng."""


class LoiCauHinh(Exception):
    """Lỗi cấu hình dự án."""


class NguonDuLieu(ABC):
    """Lớp cơ sở cho các nguồn dữ liệu."""

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Nạp dữ liệu từ nguồn."""
        raise NotImplementedError


class BoDuLieuPhoiNhiem:
    """Tập hợp các nguồn dữ liệu."""
