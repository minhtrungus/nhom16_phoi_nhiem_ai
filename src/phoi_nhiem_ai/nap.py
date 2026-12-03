"""Nạp dữ liệu từ các tệp nguồn."""

from pathlib import Path

import pandas as pd

from .lop_co_so import NguonDuLieu


class NguonILOSTAT(NguonDuLieu):
    """Nguồn dữ liệu việc làm ILOSTAT."""

    def nap(self) -> pd.DataFrame:
        raise NotImplementedError


class NguonDiemPhoiNhiem(NguonDuLieu):
    """Nguồn điểm phơi nhiễm ILO–NASK."""

    def nap(self) -> pd.DataFrame:
        raise NotImplementedError


class NguonWorldBank(NguonDuLieu):
    """Nguồn thông tin quốc gia World Bank."""

    def nap(self) -> pd.DataFrame:
        raise NotImplementedError


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nạp dữ liệu từ tệp."""
    raise NotImplementedError
