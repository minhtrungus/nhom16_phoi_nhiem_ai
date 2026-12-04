"""Các lớp cơ sở của dự án."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinhDuAn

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
    
    def __init__(self, duong_dan: str | Path, cau_hinh: CauHinhDuAn | None = None) -> None:
        """Khởi tạo nguồn dữ liệu.
        
        Tham so:
            duong_dan: Đường dẫn đến tệp dữ liệu
            cau_hinh: Cấu hình dự án (tùy chọn)
        
        Tra ve:
            Khong có
        """
        self.duong_dan = Path(duong_dan)
        self.cau_hinh = cau_hinh or CauHinhDuAn.tu_tep("cau_hinh.yaml")

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Nạp dữ liệu từ nguồn, cam kết lớp con phải viết
        
        Tham so:
            Khong có
            
        Tra ve:
            DataFrame chứa dữ liệu đã nạp
            
        Ngoai le:
            NotImplementedError: Nếu lớp con không triển khai phương thức này
        """
        ...
    
    @staticmethod
    def kiem_tra_cot(df: pd.DataFrame, cot_bat_buoc: list[str]) -> None:
        """ Kiểm tra các cột bắt buộc trong DataFrame.
        Tham so:
            df: DataFrame cần kiểm tra
            cot_bat_buoc: Danh sách tên cột bắt buộc
        
        Tra ve:
            None nếu tất cả các cột bắt buộc đều có trong DataFrame
        
        Ngoai le:
            ThieuCotError: Nếu thiếu bất kỳ cột bắt buộc nào
        """
        cot_thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(f"Thiếu cột dữ liệu: {', '.join(cot_thieu)}")
    
    @property
    def ten_nguon(self) -> str:
        """Lấy tên nguồn dữ liệu (tên lớp).
        
        Tham so:
            Khong có
        
        Tra ve:
            Tên lớp của nguồn dữ liệu
        
        Ngoai le:
            Khong có
        """
        return self.__class__.__name__
    
    def __repr__(self) -> str:
        """Trả về chuỗi đại diện cho đối tượng.
        
        Tham so:
            Khong có
        
        Tra ve:
            Chuỗi đại diện cho đối tượng
        
        Ngoai le:
            Khong có
        """
        return f"{self.ten_nguon}(duong_dan={self.duong_dan})"


class BoDuLieuPhoiNhiem:
    """Tập hợp các nguồn dữ liệu."""
