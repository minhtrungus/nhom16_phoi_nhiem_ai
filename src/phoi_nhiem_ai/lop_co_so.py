"""Các lớp cơ sở của dự án."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd
import yaml

class CauHinhDuAn:
    """Đọc và kiểm tra cấu hình YAML dùng chung của dự án."""

    def __init__(self, du_lieu: dict, thu_muc_goc: Path):
        self._du_lieu = du_lieu
        self._thu_muc_goc = thu_muc_goc
        self._kiem_tra()

    @property
    def du_lieu(self) -> dict:
        """Lấy dữ liệu cấu hình."""
        return self._du_lieu

    @property
    def thu_muc_goc(self) -> Path:
        """Lấy thư mục gốc của dự án."""
        return self._thu_muc_goc

    @classmethod
    def tu_tep(cls, duong_dan: str | Path) -> "CauHinhDuAn":
        """Đọc YAML từ tệp."""
        tep_cau_hinh = Path(duong_dan)

        if not tep_cau_hinh.is_file():
            raise LoiCauHinh(f"Không có tệp YAML: {tep_cau_hinh}")

        try:
            with tep_cau_hinh.open(encoding="utf-8") as tep:
                du_lieu = yaml.safe_load(tep)
        except Exception as loi:
            raise LoiCauHinh(f"Không đọc được tệp YAML: {tep_cau_hinh}") from loi

        return cls(du_lieu, tep_cau_hinh.parent)

    def duong_dan(self, ten: str | Path) -> Path:
        """Tạo đường dẫn đến một tệp trong dự án."""
        return self.thu_muc_goc / ten

    def _kiem_tra(self):
        """Kiểm tra các mục cấu hình chính."""
        if not isinstance(self.du_lieu, dict):
            raise LoiCauHinh("Nội dung YAML phải là một dictionary")

        cac_muc = [
            "duong_dan",
            "lam_sach",
            "phan_tich",
            "bieu_do",
            "thong_tin",
        ]

        for muc in cac_muc:
            if not isinstance(self.du_lieu.get(muc), dict):
                raise LoiCauHinh(f"Không có mục cấu hình: {muc}")

        nam_dau = self.du_lieu["lam_sach"].get("nam_bat_dau")
        nam_cuoi = self.du_lieu["lam_sach"].get("nam_ket_thuc")

        if (
            not isinstance(nam_dau, int)
            or not isinstance(nam_cuoi, int)
            or nam_dau > nam_cuoi
        ):
            raise LoiCauHinh(
                f"Năm bắt đầu và kết thúc không hợp lệ: {nam_dau} - {nam_cuoi}"
            )

        dpi = self.du_lieu["bieu_do"].get("dpi")

        if not isinstance(dpi, int) or dpi <= 150:
            raise LoiCauHinh(f"bieu_do.dpi phải là số nguyên lớn hơn 150: {dpi}")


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
