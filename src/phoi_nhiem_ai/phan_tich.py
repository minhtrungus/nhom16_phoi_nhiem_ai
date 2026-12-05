"""Phân tích dữ liệu phơi nhiễm."""

import sys
import pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path.cwd().parent))
from phoi_nhiem_ai.lop_co_so import CauHinhDuAn


class Nghe:
    """Một công việc trong NguonDiemPhoiNhiem"""
    def __init__(self, ten, ma_nghe):
        '''ten là cột Title, ma_nghe là cột ISCO_08'''
        self.ten = ten
        self.ma_nghe = ma_nghe

class NhiemVu(Nghe):
    """Một nhiệm vụ (task) của công việc"""
    def __init__(self, ten, ma_nghe, id, mo_ta, diem_phoi_nhiem):
        '''id là cột taskID, mo_ta là cột Task_ISCO, diem_phoi_nhiem chưa chốt'''
        super().__init__(ten, ma_nghe)
        self.id = id
        self.mo_ta = mo_ta
        self.diem_phoi_nhiem = diem_phoi_nhiem 

class PhanTichPhoiNhiem:
    """Tính các chỉ số phơi nhiễm."""
    def __init__(self, df: pd.DataFrame,
                 cau_hinh: CauHinhDuAn | None = None) -> None:
        ''''''
    @staticmethod
    def diem_co_trong_so(viec_lam: pd.Series, diem: pd.Series) -> float:
        ''''''



def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tổng hợp dữ liệu theo các cột đã chọn."""
    raise NotImplementedError


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tính các kết quả chính."""
    raise NotImplementedError
